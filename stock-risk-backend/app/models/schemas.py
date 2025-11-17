"""
Pydantic models for API request/response validation
"""
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List


# ============= Stock Schemas =============
class StockBase(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=20)
    name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None


class StockCreate(StockBase):
    pass


class StockResponse(StockBase):
    id: int
    market_cap: Optional[float]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class StockWithPrice(StockResponse):
    current_price: Optional[float]
    price_change: Optional[float]
    price_change_percent: Optional[float]


# ============= Portfolio Schemas =============
class PortfolioHoldingBase(BaseModel):
    stock_id: int
    quantity: float = Field(..., gt=0)
    purchase_price: Optional[float] = Field(None, gt=0)
    purchase_date: Optional[datetime] = None


class PortfolioHoldingCreate(PortfolioHoldingBase):
    pass


class PortfolioHoldingUpdate(BaseModel):
    quantity: Optional[float] = Field(None, gt=0)
    purchase_price: Optional[float] = Field(None, gt=0)
    purchase_date: Optional[datetime] = None


class PortfolioHoldingResponse(PortfolioHoldingBase):
    id: int
    portfolio_id: int
    weight: Optional[float]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class PortfolioHoldingDetail(PortfolioHoldingResponse):
    stock: StockWithPrice
    current_value: float
    profit_loss: float
    profit_loss_percent: float


class PortfolioCreate(BaseModel):
    name: str = Field(default="My Portfolio", min_length=1, max_length=255)
    description: Optional[str] = None


class PortfolioResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class PortfolioSummary(PortfolioResponse):
    total_value: float
    total_cost: float
    total_profit_loss: float
    total_profit_loss_percent: float
    number_of_stocks: int
    holdings: List[PortfolioHoldingDetail]


# ============= Risk Analysis Schemas =============
class StockRiskScore(BaseModel):
    stock_id: int
    ticker: str
    risk_score: float = Field(..., ge=0, le=10)
    risk_category: str  # Low, Medium, High
    predicted_volatility: float
    confidence_score: float
    contribution_to_portfolio_risk: Optional[float] = None


class PortfolioRiskAnalysis(BaseModel):
    portfolio_id: int
    analysis_date: datetime
    overall_risk_score: float = Field(..., ge=0, le=10)
    overall_risk_category: str
    portfolio_volatility: float
    portfolio_var: float  # Value at Risk
    diversification_score: float = Field(..., ge=0, le=100)
    stock_risks: List[StockRiskScore]
    top_risky_stocks: List[StockRiskScore]
    recommendations: List[str]


# ============= Data Refresh Schemas =============
class DataRefreshRequest(BaseModel):
    tickers: Optional[List[str]] = None  # If None, refresh all
    force: bool = False  # Force refresh even if recently updated


class DataRefreshResponse(BaseModel):
    success: bool
    message: str
    updated_stocks: List[str]
    failed_stocks: List[str]
    timestamp: datetime


# ============= Price Data Schemas =============
class PriceDataPoint(BaseModel):
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    daily_return: Optional[float]


class PriceHistoryResponse(BaseModel):
    ticker: str
    data: List[PriceDataPoint]
    start_date: datetime
    end_date: datetime


# ============= ML Model Schemas =============
class MLModelInfo(BaseModel):
    id: int
    model_name: str
    model_version: str
    training_score: Optional[float]
    testing_score: Optional[float]
    mae: Optional[float]
    rmse: Optional[float]
    training_samples: Optional[int]
    is_active: bool
    trained_at: datetime
    
    class Config:
        from_attributes = True


class ModelRetrainRequest(BaseModel):
    force: bool = False  # Force retrain even if recently trained


class ModelRetrainResponse(BaseModel):
    success: bool
    message: str
    model_info: Optional[MLModelInfo]
    timestamp: datetime


# ============= General Response Schemas =============
class SuccessResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None