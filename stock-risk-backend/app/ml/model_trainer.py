"""
ML Model training for stock risk prediction
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import json
from datetime import datetime
from typing import Optional, Tuple, Dict
from sqlalchemy.orm import Session
from app.db_models.tables import StockFeature, MLModel
from app.config import get_settings
import logging
import os

logger = logging.getLogger(__name__)
settings = get_settings()


class ModelTrainer:
    """Train and manage ML models for stock risk prediction"""

    FEATURE_COLUMNS = [
        'ma_20', 'ma_50', 'ma_200',
        'rsi', 'macd', 'macd_signal',
        'bollinger_high', 'bollinger_low',
        'volatility_20', 'volatility_50',
        'volume_ma_20', 'volume_ratio'
    ]

    def __init__(self, db: Session):
        self.db = db
        self.model = None
        self.scaler = StandardScaler()
        self.model_dir = settings.MODEL_SAVE_PATH or "app/ml/saved_models"
        os.makedirs(self.model_dir, exist_ok=True)

    # -------------------------------
    # 1️⃣ Data Preparation
    # -------------------------------
    def prepare_training_data(self) -> Optional[Tuple[pd.DataFrame, pd.Series]]:
        """
        Prepare training data using StockFeature table.
        Creates a synthetic target based on future volatility change.
        """
        try:
            features = self.db.query(StockFeature).filter(
                StockFeature.volatility_20.isnot(None)
            ).all()

            if not features or len(features) < 20:
                logger.warning("Not enough data in StockFeature table.")
                return None

            # Convert DB rows into DataFrame
            df = pd.DataFrame([{
                "stock_id": f.stock_id,
                "date": f.date,
                "ma_20": f.ma_20,
                "ma_50": f.ma_50,
                "ma_200": f.ma_200,
                "rsi": f.rsi,
                "macd": f.macd,
                "macd_signal": f.macd_signal,
                "bollinger_high": f.bollinger_high,
                "bollinger_low": f.bollinger_low,
                "volatility_20": f.volatility_20,
                "volatility_50": f.volatility_50,
                "volume_ma_20": f.volume_ma_20,
                "volume_ratio": f.volume_ratio
            } for f in features])

            if df.empty:
                return None

            # Drop NaN values
            df = df.dropna(subset=self.FEATURE_COLUMNS)

            # 🧠 Create target column (next-day volatility change)
            df = df.sort_values(["stock_id", "date"])
            df["target"] = df.groupby("stock_id")["volatility_20"].shift(-1) - df["volatility_20"]
            df = df.dropna(subset=["target"])

            if df.empty:
                logger.warning("No valid target values found.")
                return None

            X = df[self.FEATURE_COLUMNS]
            y = df["target"]

            logger.info(f"Training data prepared: {len(X)} samples.")
            return X, y

        except Exception as e:
            logger.error(f"Error preparing training data: {str(e)}")
            return None

    # -------------------------------
    # 2️⃣ Model Training
    # -------------------------------
    def train_model(self, X: pd.DataFrame, y: pd.Series) -> Dict:
        """
        Train Random Forest model and evaluate it.
        """
        try:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)

            model = RandomForestRegressor(
                n_estimators=150,
                max_depth=10,
                min_samples_split=4,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )

            logger.info("Training RandomForest model...")
            model.fit(X_train_scaled, y_train)

            y_pred = model.predict(X_test_scaled)

            metrics = {
                "training_score": r2_score(y_train, model.predict(X_train_scaled)),
                "testing_score": r2_score(y_test, y_pred),
                "mae": mean_absolute_error(y_test, y_pred),
                "rmse": np.sqrt(mean_squared_error(y_test, y_pred)),
                "training_samples": len(X_train),
                "testing_samples": len(X_test)
            }

            logger.info(
                f"Model trained successfully (R2={metrics['testing_score']:.4f}, MAE={metrics['mae']:.4f})"
            )

            self.model = model
            return metrics

        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise

    # -------------------------------
    # 3️⃣ Save Model + DB Record
    # -------------------------------
    def save_model(self, metrics: Dict) -> str:
        """
        Save trained model and scaler to disk and record in DB.
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            model_filename = f"risk_model_{timestamp}.joblib"
            scaler_filename = f"scaler_{timestamp}.joblib"

            model_path = os.path.join(self.model_dir, model_filename)
            scaler_path = os.path.join(self.model_dir, scaler_filename)

            joblib.dump(self.model, model_path)
            joblib.dump(self.scaler, scaler_path)

            # Deactivate older models
            self.db.query(MLModel).update({"is_active": False})

            # Add new model record
            new_model = MLModel(
                model_name="RandomForestRegressor",
                model_version=timestamp,
                model_path=model_path,
                training_score=metrics["training_score"],
                testing_score=metrics["testing_score"],
                mae=metrics["mae"],
                rmse=metrics["rmse"],
                training_samples=metrics["training_samples"],
                features_used=json.dumps(self.FEATURE_COLUMNS),
                is_active=True,
                trained_at=datetime.now()
            )

            self.db.add(new_model)
            self.db.commit()

            logger.info(f"Model saved to {model_path}")
            return model_path

        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            raise

    # -------------------------------
    # 4️⃣ Load Model for Prediction
    # -------------------------------
    def load_model(self, model_path: Optional[str] = None) -> bool:
        """
        Load latest trained model (or from specific path).
        """
        try:
            if not model_path:
                latest = (
                    self.db.query(MLModel)
                    .filter(MLModel.is_active == True)
                    .order_by(MLModel.trained_at.desc())
                    .first()
                )
                if not latest:
                    logger.warning("No active model found in DB.")
                    return False
                model_path = latest.model_path

            self.model = joblib.load(model_path)
            self.scaler = joblib.load(model_path.replace("risk_model_", "scaler_"))

            logger.info(f"Loaded model from {model_path}")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False

    # -------------------------------
    # 5️⃣ Full Pipeline
    # -------------------------------
    def full_training_pipeline(self) -> Tuple[bool, str, Optional[Dict]]:
        """
        Complete flow: prepare data, train, evaluate, and save.
        """
        try:
            logger.info("Preparing data for model training...")
            data = self.prepare_training_data()

            if not data:
                return False, "Failed to prepare training data", None

            X, y = data

            metrics = self.train_model(X, y)
            model_path = self.save_model(metrics)

            return True, f"Model trained successfully and saved at {model_path}", metrics

        except Exception as e:
            logger.error(f"Training pipeline failed: {str(e)}")
            return False, f"Training failed: {str(e)}", None
