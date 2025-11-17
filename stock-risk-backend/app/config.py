"""
Configuration management for the Stock Risk Analysis Platform
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    DATABASE_URL: str = "sqlite:///./stock_risk_db.sqlite3"

    
    # Application
    APP_NAME: str = "Stock Risk Analysis Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG_MODE: bool = True
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Data refresh (in minutes)
    DATA_REFRESH_INTERVAL: int = 1
    
    # ML Model
    MODEL_RETRAIN_DAYS: int = 7
    MIN_TRAINING_SAMPLES: int = 100
    MODEL_SAVE_PATH: str = "data/models"
    
    # Risk Calculation
    RISK_FREE_RATE: float = 0.05  # 5% annual risk-free rate
    CONFIDENCE_LEVEL: float = 0.95
    
    # Technical Indicators Settings
    MA_PERIODS: list = [20, 50, 200]
    RSI_PERIOD: int = 14
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Returns cached settings instance
    Use this function to get settings throughout the application
    """
    return Settings()


# Create model directory if it doesn't exist
settings = get_settings()
os.makedirs(settings.MODEL_SAVE_PATH, exist_ok=True)