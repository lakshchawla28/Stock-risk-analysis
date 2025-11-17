"""
API routes for risk analysis and ML model management
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models.schemas import (
    PortfolioRiskAnalysis, StockRiskScore,
    MLModelInfo, ModelRetrainRequest, ModelRetrainResponse
)
from app.services.risk_calculator import RiskCalculatorService
from app.ml.model_trainer import ModelTrainer
from app.ml.predictor import RiskPredictor
from app.db_models.tables import MLModel
import logging
from app.services.feature_engineer import FeatureEngineerService
from app.database import SessionLocal

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.get("/portfolio/{portfolio_id}/risk", response_model=PortfolioRiskAnalysis)
async def analyze_portfolio_risk(
    portfolio_id: int,
    db: Session = Depends(get_db)
):
    """
    Perform comprehensive risk analysis on portfolio
    """
    try:
        calculator = RiskCalculatorService(db)
        result = calculator.analyze_portfolio_risk(portfolio_id)
        
        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing portfolio risk: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stock/{stock_id}/risk", response_model=StockRiskScore)
async def analyze_stock_risk(
    stock_id: int,
    db: Session = Depends(get_db)
):
    """
    Get risk score for a single stock
    """
    try:
        predictor = RiskPredictor(db)
        
        # Generate fresh prediction
        prediction = predictor.predict_stock_risk(stock_id)
        
        if not prediction:
            raise HTTPException(
                status_code=404,
                detail="Unable to generate risk prediction. Ensure stock has sufficient data."
            )
        
        # Save to database
        predictor.save_prediction_to_db(prediction)
        
        # Get stock ticker
        from app.db_models.tables import Stock
        stock = db.query(Stock).filter(Stock.id == stock_id).first()
        
        return StockRiskScore(
            stock_id=prediction['stock_id'],
            ticker=stock.ticker if stock else 'Unknown',
            risk_score=prediction['risk_score'],
            risk_category=prediction['risk_category'],
            predicted_volatility=prediction['predicted_volatility'],
            confidence_score=prediction['confidence_score']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing stock risk: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refresh-predictions")
async def refresh_all_predictions(db: Session = Depends(get_db)):
    """
    Refresh risk predictions for all stocks
    """
    try:
        predictor = RiskPredictor(db)
        results = predictor.refresh_predictions()
        
        return {
            'success': True,
            'message': f"Refreshed predictions for {len(results['success'])} stocks",
            'successful_stocks': results['success'],
            'failed_stocks': results['failed'],
            'total_stocks': results['total'],
            'timestamp': datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Error refreshing predictions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/active", response_model=MLModelInfo)
async def get_active_model(db: Session = Depends(get_db)):
    """
    Get information about the currently active ML model
    """
    model = db.query(MLModel).filter(
        MLModel.is_active == True
    ).order_by(MLModel.trained_at.desc()).first()
    
    if not model:
        raise HTTPException(status_code=404, detail="No active model found")
    
    return model


@router.get("/models/list", response_model=List[MLModelInfo])
async def list_models(db: Session = Depends(get_db)):
    """
    List all ML models
    """
    models = db.query(MLModel).order_by(MLModel.trained_at.desc()).all()
    return models


@router.post("/models/train", response_model=ModelRetrainResponse)
async def train_model(
    request: ModelRetrainRequest,
    db: Session = Depends(get_db)
):
    """
    Train a new ML model
    """
    try:
        trainer = ModelTrainer(db)
        
        # Check if we should retrain
        if not request.force:
            # Check last training date
            latest_model = db.query(MLModel).order_by(MLModel.trained_at.desc()).first()
            
            if latest_model:
                days_since_training = (datetime.now() - latest_model.trained_at).days
                
                from app.config import get_settings
                settings = get_settings()
                
                if days_since_training < settings.MODEL_RETRAIN_DAYS:
                    return ModelRetrainResponse(
                        success=False,
                        message=f"Model was trained {days_since_training} days ago. Use force=true to retrain anyway.",
                        model_info=latest_model,
                        timestamp=datetime.now()
                    )
        
        # Run training pipeline
        success, message, metrics = trainer.full_training_pipeline()
        
        if not success:
            return ModelRetrainResponse(
                success=False,
                message=message,
                model_info=None,
                timestamp=datetime.now()
            )
        
        # Get the newly trained model
        new_model = db.query(MLModel).filter(
            MLModel.is_active == True
        ).first()
        
        return ModelRetrainResponse(
            success=True,
            message=message,
            model_info=new_model,
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error training model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    


@router.post("/models/{model_id}/activate")
async def activate_model(
    model_id: int,
    db: Session = Depends(get_db)
):
    """
    Activate a specific model
    """
    model = db.query(MLModel).filter(MLModel.id == model_id).first()
    
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Deactivate all models
    db.query(MLModel).update({'is_active': False})
    
    # Activate this model
    model.is_active = True
    db.commit()
    
    return {
        'success': True,
        'message': f"Activated model {model.model_name} v{model.model_version}"
    }


@router.get("/correlation-matrix/{portfolio_id}")
async def get_correlation_matrix(
    portfolio_id: int,
    db: Session = Depends(get_db)
):
    """
    Get correlation matrix for portfolio stocks
    """
    try:
        calculator = RiskCalculatorService(db)
        
        # Get portfolio stock IDs
        from app.db_models.tables import PortfolioHolding
        holdings = db.query(PortfolioHolding).filter(
            PortfolioHolding.portfolio_id == portfolio_id
        ).all()
        
        if not holdings:
            raise HTTPException(status_code=404, detail="No holdings in portfolio")
        
        stock_ids = [h.stock_id for h in holdings]
        
        # Calculate correlation matrix
        correlation_matrix = calculator.calculate_correlation_matrix(stock_ids)
        
        if correlation_matrix.empty:
            raise HTTPException(
                status_code=400,
                detail="Insufficient data to calculate correlation"
            )
        
        # Convert to dictionary for JSON response
        result = {
            'tickers': correlation_matrix.columns.tolist(),
            'matrix': correlation_matrix.values.tolist()
        }
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating correlation matrix: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/features/generate", summary="Generate Features for All Stocks")
def generate_all_features():
    """
    Generate or refresh all technical indicators for every stock.
    """
    db = SessionLocal()
    try:
        results = FeatureEngineerService.generate_features_for_all_stocks(db)
        return {
            "success": True,
            "processed": len(results['success']),
            "failed": len(results['failed']),
            "success_tickers": results['success'],
            "failed_tickers": results['failed']
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
    finally:
        db.close()
