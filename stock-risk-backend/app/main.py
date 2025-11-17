"""
Main FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import asynccontextmanager
import logging

from app.config import get_settings
from app.database import init_db, SessionLocal
from app.routes import stocks, portfolio, analysis
from app.services.data_feature import DataFetcherService
from app.services.feature_engineer import FeatureEngineerService
from app.ml.predictor import RiskPredictor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Background scheduler for automated tasks
scheduler = BackgroundScheduler()


def scheduled_data_refresh():
    """
    Scheduled task to refresh stock data every minute
    """
    logger.info("Running scheduled data refresh...")
    db = SessionLocal()
    
    try:
        # Refresh data for all portfolio stocks
        results = DataFetcherService.refresh_all_portfolio_stocks(db, period="1mo")
        logger.info(f"Data refresh: {len(results['success'])} succeeded, {len(results['failed'])} failed")
        
        # Generate features for updated stocks
        for ticker in results['success']:
            from app.db_models.tables import Stock
            stock = db.query(Stock).filter(Stock.ticker == ticker).first()
            if stock:
                FeatureEngineerService.generate_features_for_stock(db, stock.id)
        
        # Update risk predictions
        predictor = RiskPredictor(db)
        pred_results = predictor.refresh_predictions()
        logger.info(f"Risk predictions updated for {len(pred_results['success'])} stocks")
        
    except Exception as e:
        logger.error(f"Error in scheduled data refresh: {str(e)}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("Starting Stock Risk Analysis Platform...")
    
    # Initialize database
    logger.info("Initializing database...")
    init_db()
    
    # Start scheduler
    logger.info(f"Starting data refresh scheduler (interval: {settings.DATA_REFRESH_INTERVAL} minutes)...")
    scheduler.add_job(
        scheduled_data_refresh,
        'interval',
        minutes=settings.DATA_REFRESH_INTERVAL,
        id='data_refresh',
        replace_existing=True
    )
    scheduler.start()
    
    logger.info("Application startup complete!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Stock Risk Analysis Platform...")
    scheduler.shutdown()
    logger.info("Scheduler stopped")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API for stock portfolio risk analysis using ML",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stocks.router)
app.include_router(portfolio.router)
app.include_router(analysis.router)


@app.get("/")
async def root():
    """
    Root endpoint - API health check
    """
    return {
        "message": "Stock Risk Analysis API",
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "scheduler_running": scheduler.running
    }


@app.post("/trigger-refresh")
async def trigger_manual_refresh():
    """
    Manually trigger data refresh (for testing)
    """
    try:
        scheduled_data_refresh()
        return {
            "success": True,
            "message": "Manual data refresh triggered successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG_MODE
    )