"""
ML Model predictor for risk scoring
"""
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from app.db_models.tables import Stock, StockFeature, RiskPrediction, MLModel
from app.ml.model_trainer import ModelTrainer
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class RiskPredictor:
    """Make risk predictions using trained ML model"""
    
    def __init__(self, db: Session):
        self.db = db
        self.trainer = ModelTrainer(db)
        self.model_loaded = False
    
    def ensure_model_loaded(self) -> bool:
        """Ensure ML model is loaded and ready"""
        if not self.model_loaded:
            self.model_loaded = self.trainer.load_model()
        return self.model_loaded
    
    def predict_stock_risk(self, stock_id: int) -> Optional[Dict]:
        """
        Predict risk for a single stock
        
        Args:
            stock_id: Stock ID
            
        Returns:
            Dictionary with risk prediction or None
        """
        try:
            # Ensure model is loaded
            if not self.ensure_model_loaded():
                logger.error("Model not loaded")
                return None
            
            # Get latest features
            latest_features = self.db.query(StockFeature).filter(
                StockFeature.stock_id == stock_id
            ).order_by(StockFeature.date.desc()).first()
            
            if not latest_features:
                logger.warning(f"No features found for stock {stock_id}")
                return None
            
            # Prepare feature vector
            feature_dict = {
                'ma_20': latest_features.ma_20,
                'ma_50': latest_features.ma_50,
                'ma_200': latest_features.ma_200,
                'rsi': latest_features.rsi,
                'macd': latest_features.macd,
                'macd_signal': latest_features.macd_signal,
                'bollinger_high': latest_features.bollinger_high,
                'bollinger_low': latest_features.bollinger_low,
                'volatility_20': latest_features.volatility_20,
                'volatility_50': latest_features.volatility_50,
                'volume_ma_20': latest_features.volume_ma_20,
                'volume_ratio': latest_features.volume_ratio
            }
            
            # Check for missing values
            if any(v is None for v in feature_dict.values()):
                logger.warning(f"Missing features for stock {stock_id}")
                return None
            
            # Create DataFrame with correct column order
            X = pd.DataFrame([feature_dict])[ModelTrainer.FEATURE_COLUMNS]
            
            # Scale features
            X_scaled = self.trainer.scaler.transform(X)
            
            # Predict volatility
            predicted_volatility = self.trainer.model.predict(X_scaled)[0]
            
            # Convert volatility to risk score (0-10 scale)
            # Normalize volatility: typical range is 0.01 to 0.10
            risk_score = min(10, max(0, predicted_volatility * 100))
            
            # Determine risk category
            if risk_score <= 3:
                risk_category = "Low"
            elif risk_score <= 7:
                risk_category = "Medium"
            else:
                risk_category = "High"
            
            # Calculate confidence based on feature quality
            confidence_score = self._calculate_confidence(feature_dict)
            
            result = {
                'stock_id': stock_id,
                'prediction_date': datetime.now(),
                'risk_score': round(risk_score, 2),
                'predicted_volatility': round(predicted_volatility, 6),
                'risk_category': risk_category,
                'confidence_score': round(confidence_score, 2)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error predicting risk for stock {stock_id}: {str(e)}")
            return None
    
    def _calculate_confidence(self, features: Dict) -> float:
        """
        Calculate confidence score based on feature completeness and quality
        
        Args:
            features: Dictionary of feature values
            
        Returns:
            Confidence score (0-1)
        """
        # Start with base confidence
        confidence = 1.0
        
        # Penalize if RSI is at extremes (overextended)
        rsi = features.get('rsi', 50)
        if rsi < 20 or rsi > 80:
            confidence -= 0.1
        
        # Penalize if volume ratio is extreme
        volume_ratio = features.get('volume_ratio', 1.0)
        if volume_ratio < 0.5 or volume_ratio > 2.0:
            confidence -= 0.1
        
        # Ensure confidence is between 0 and 1
        return max(0.0, min(1.0, confidence))
    
    def save_prediction_to_db(self, prediction: Dict) -> bool:
        """
        Save prediction to database
        
        Args:
            prediction: Prediction dictionary
            
        Returns:
            True if successful
        """
        try:
            risk_prediction = RiskPrediction(
                stock_id=prediction['stock_id'],
                prediction_date=prediction['prediction_date'],
                risk_score=prediction['risk_score'],
                predicted_volatility=prediction['predicted_volatility'],
                confidence_score=prediction['confidence_score'],
                risk_category=prediction['risk_category']
            )
            
            self.db.add(risk_prediction)
            self.db.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error saving prediction: {str(e)}")
            self.db.rollback()
            return False
    
    def predict_all_portfolio_stocks(self, portfolio_id: int = 1) -> Dict[str, List]:
        """
        Predict risk for all stocks in portfolio
        
        Args:
            portfolio_id: Portfolio ID
            
        Returns:
            Dictionary with success and failed stock IDs
        """
        from app.db_models.tables import PortfolioHolding
        
        # Get all stocks in portfolio
        holdings = self.db.query(PortfolioHolding).filter(
            PortfolioHolding.portfolio_id == portfolio_id
        ).all()
        
        results = {
            'success': [],
            'failed': [],
            'predictions': []
        }
        
        for holding in holdings:
            prediction = self.predict_stock_risk(holding.stock_id)
            
            if prediction:
                # Save to database
                if self.save_prediction_to_db(prediction):
                    results['success'].append(holding.stock_id)
                    results['predictions'].append(prediction)
                else:
                    results['failed'].append(holding.stock_id)
            else:
                results['failed'].append(holding.stock_id)
        
        return results
    
    def get_latest_predictions(self, stock_ids: List[int]) -> Dict[int, Dict]:
        """
        Get latest predictions for multiple stocks
        
        Args:
            stock_ids: List of stock IDs
            
        Returns:
            Dictionary mapping stock_id to prediction
        """
        predictions = {}
        
        for stock_id in stock_ids:
            latest = self.db.query(RiskPrediction).filter(
                RiskPrediction.stock_id == stock_id
            ).order_by(RiskPrediction.prediction_date.desc()).first()
            
            if latest:
                predictions[stock_id] = {
                    'risk_score': latest.risk_score,
                    'risk_category': latest.risk_category,
                    'predicted_volatility': latest.predicted_volatility,
                    'confidence_score': latest.confidence_score,
                    'prediction_date': latest.prediction_date
                }
        
        return predictions
    
    def refresh_predictions(self) -> Dict:
        """
        Refresh predictions for all stocks with features
        
        Returns:
            Dictionary with results
        """
        # Get all stocks with recent features
        stocks = self.db.query(Stock).join(Stock.features).distinct().all()
        
        results = {
            'success': [],
            'failed': [],
            'total': len(stocks)
        }
        
        for stock in stocks:
            prediction = self.predict_stock_risk(stock.id)
            
            if prediction and self.save_prediction_to_db(prediction):
                results['success'].append(stock.ticker)
            else:
                results['failed'].append(stock.ticker)
        
        return results