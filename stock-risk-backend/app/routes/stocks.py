"""
API routes for stock management
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.db_models.tables import Stock, StockPrice
from app.models.schemas import (
    StockCreate, StockResponse, StockWithPrice,
    PriceHistoryResponse, PriceDataPoint,
    DataRefreshRequest, DataRefreshResponse
)
from app.services.data_feature import DataFetcherService
from app.services.feature_engineer import FeatureEngineerService
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/stocks", tags=["Stocks"])


@router.post("/add", response_model=StockResponse)
async def add_stock(
    stock: StockCreate,
    db: Session = Depends(get_db)
):
    """
    Add a new stock to the system
    Fetches initial data from yfinance
    """
    try:
        # Check if stock already exists
        existing = db.query(Stock).filter(Stock.ticker == stock.ticker.upper()).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"Stock {stock.ticker} already exists")
        
        # Fetch and save stock data
        success, message = DataFetcherService.refresh_stock_data(
            db, stock.ticker.upper(), period="1y"
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        # Get the saved stock
        new_stock = db.query(Stock).filter(Stock.ticker == stock.ticker.upper()).first()
        
        # Generate features
        FeatureEngineerService.generate_features_for_stock(db, new_stock.id)
        
        return new_stock
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding stock: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list", response_model=List[StockWithPrice])
async def list_stocks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    List all stocks in the system with current prices
    """
    stocks = db.query(Stock).offset(skip).limit(limit).all()
    
    result = []
    for stock in stocks:
        # Get latest price
        latest_price = db.query(StockPrice).filter(
            StockPrice.stock_id == stock.id
        ).order_by(StockPrice.date.desc()).first()
        
        # Get previous day price for change calculation
        prev_price = None
        if latest_price:
            prev_date = latest_price.date - timedelta(days=1)
            prev_price_obj = db.query(StockPrice).filter(
                StockPrice.stock_id == stock.id,
                StockPrice.date <= prev_date
            ).order_by(StockPrice.date.desc()).first()
            
            if prev_price_obj:
                prev_price = prev_price_obj.close
        
        # Calculate price change
        current_price = latest_price.close if latest_price else None
        price_change = None
        price_change_percent = None
        
        if current_price and prev_price:
            price_change = current_price - prev_price
            price_change_percent = (price_change / prev_price) * 100
        
        result.append({
            **stock.__dict__,
            'current_price': current_price,
            'price_change': price_change,
            'price_change_percent': price_change_percent
        })
    
    return result


@router.get("/{stock_id}", response_model=StockWithPrice)
async def get_stock(
    stock_id: int,
    db: Session = Depends(get_db)
):
    """
    Get details of a specific stock
    """
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Get latest price
    latest_price = db.query(StockPrice).filter(
        StockPrice.stock_id == stock.id
    ).order_by(StockPrice.date.desc()).first()
    
    # Get previous day price
    prev_price = None
    if latest_price:
        prev_date = latest_price.date - timedelta(days=1)
        prev_price_obj = db.query(StockPrice).filter(
            StockPrice.stock_id == stock.id,
            StockPrice.date <= prev_date
        ).order_by(StockPrice.date.desc()).first()
        
        if prev_price_obj:
            prev_price = prev_price_obj.close
    
    current_price = latest_price.close if latest_price else None
    price_change = None
    price_change_percent = None
    
    if current_price and prev_price:
        price_change = current_price - prev_price
        price_change_percent = (price_change / prev_price) * 100
    
    return {
        **stock.__dict__,
        'current_price': current_price,
        'price_change': price_change,
        'price_change_percent': price_change_percent
    }


@router.get("/{stock_id}/history", response_model=PriceHistoryResponse)
async def get_price_history(
    stock_id: int,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get historical price data for a stock
    """
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    cutoff_date = datetime.now() - timedelta(days=days)
    
    prices = db.query(StockPrice).filter(
        StockPrice.stock_id == stock_id,
        StockPrice.date >= cutoff_date
    ).order_by(StockPrice.date).all()
    
    if not prices:
        raise HTTPException(status_code=404, detail="No price history found")
    
    data_points = [
        PriceDataPoint(
            date=p.date,
            open=p.open,
            high=p.high,
            low=p.low,
            close=p.close,
            volume=p.volume,
            daily_return=p.daily_return
        )
        for p in prices
    ]
    
    return PriceHistoryResponse(
        ticker=stock.ticker,
        data=data_points,
        start_date=prices[0].date,
        end_date=prices[-1].date
    )


@router.post("/refresh", response_model=DataRefreshResponse)
async def refresh_stock_data(
    request: DataRefreshRequest,
    db: Session = Depends(get_db)
):
    """
    Refresh stock data from yfinance
    If tickers not provided, refreshes all portfolio stocks
    """
    try:
        updated_stocks = []
        failed_stocks = []
        
        if request.tickers:
            # Refresh specific tickers
            for ticker in request.tickers:
                success, message = DataFetcherService.refresh_stock_data(
                    db, ticker.upper(), period="1mo"
                )
                
                if success:
                    updated_stocks.append(ticker.upper())
                    # Generate features
                    stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
                    if stock:
                        FeatureEngineerService.generate_features_for_stock(db, stock.id)
                else:
                    failed_stocks.append(ticker.upper())
        else:
            # Refresh all portfolio stocks
            results = DataFetcherService.refresh_all_portfolio_stocks(db, period="1mo")
            updated_stocks = results['success']
            failed_stocks = results['failed']
            
            # Generate features for updated stocks
            for ticker in updated_stocks:
                stock = db.query(Stock).filter(Stock.ticker == ticker).first()
                if stock:
                    FeatureEngineerService.generate_features_for_stock(db, stock.id)
        
        return DataRefreshResponse(
            success=len(failed_stocks) == 0,
            message=f"Refreshed {len(updated_stocks)} stocks, {len(failed_stocks)} failed",
            updated_stocks=updated_stocks,
            failed_stocks=failed_stocks,
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error refreshing stock data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{stock_id}")
async def delete_stock(
    stock_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a stock from the system
    """
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Check if stock is in any portfolio
    from app.db_models.tables import PortfolioHolding
    holdings = db.query(PortfolioHolding).filter(
        PortfolioHolding.stock_id == stock_id
    ).count()
    
    if holdings > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete stock that is in a portfolio. Remove from portfolio first."
        )
    
    ticker = stock.ticker
    db.delete(stock)
    db.commit()
    
    return {"success": True, "message": f"Stock {ticker} deleted successfully"}


