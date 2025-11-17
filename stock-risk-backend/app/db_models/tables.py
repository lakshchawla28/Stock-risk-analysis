"""
SQLAlchemy ORM models for database tables
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Stock(Base):
    """Stock master table - stores basic stock information"""
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(255))
    sector = Column(String(100))
    industry = Column(String(100))
    market_cap = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    price_data = relationship("StockPrice", back_populates="stock", cascade="all, delete-orphan")
    portfolio_holdings = relationship("PortfolioHolding", back_populates="stock", cascade="all, delete-orphan")
    features = relationship("StockFeature", back_populates="stock", cascade="all, delete-orphan")
    risk_predictions = relationship("RiskPrediction", back_populates="stock", cascade="all, delete-orphan")


class StockPrice(Base):
    """Historical price data for stocks"""
    __tablename__ = "stock_prices"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    
    # OHLCV data
    date = Column(DateTime, nullable=False, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float, nullable=False)
    volume = Column(Float)
    
    # Calculated fields
    daily_return = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="price_data")


class Portfolio(Base):
    """User portfolio - single user system, but kept for extensibility"""
    __tablename__ = "portfolios"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, default="My Portfolio")
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    holdings = relationship("PortfolioHolding", back_populates="portfolio", cascade="all, delete-orphan")


class PortfolioHolding(Base):
    """Stocks held in portfolio with quantities"""
    __tablename__ = "portfolio_holdings"
    
    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    
    # Holding details
    quantity = Column(Float, nullable=False)
    purchase_price = Column(Float)
    purchase_date = Column(DateTime)
    
    # Calculated weight (updated by backend)
    weight = Column(Float)  # Portfolio weight percentage
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="holdings")
    stock = relationship("Stock", back_populates="portfolio_holdings")


class StockFeature(Base):
    """Engineered features for ML model"""
    __tablename__ = "stock_features"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    date = Column(DateTime, nullable=False, index=True)
    
    # Technical indicators
    ma_20 = Column(Float)
    ma_50 = Column(Float)
    ma_200 = Column(Float)
    rsi = Column(Float)
    macd = Column(Float)
    macd_signal = Column(Float)
    bollinger_high = Column(Float)
    bollinger_low = Column(Float)
    
    # Volatility measures
    volatility_20 = Column(Float)
    volatility_50 = Column(Float)
    
    # Volume indicators
    volume_ma_20 = Column(Float)
    volume_ratio = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="features")


class RiskPrediction(Base):
    """ML model predictions for stock risk"""
    __tablename__ = "risk_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    
    # Prediction details
    prediction_date = Column(DateTime, nullable=False, index=True)
    risk_score = Column(Float, nullable=False)  # 0-10 scale
    predicted_volatility = Column(Float)
    confidence_score = Column(Float)
    
    # Risk category
    risk_category = Column(String(20))  # Low, Medium, High
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="risk_predictions")


class MLModel(Base):
    """Track ML model versions and performance"""
    __tablename__ = "ml_models"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(50), nullable=False)
    model_path = Column(String(255), nullable=False)
    
    # Performance metrics
    training_score = Column(Float)
    testing_score = Column(Float)
    mae = Column(Float)  # Mean Absolute Error
    rmse = Column(Float)  # Root Mean Squared Error
    
    # Training details
    training_samples = Column(Integer)
    features_used = Column(Text)  # JSON string of features
    
    is_active = Column(Boolean, default=False)
    
    trained_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())