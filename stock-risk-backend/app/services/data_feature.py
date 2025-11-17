"""
Service for fetching stock data from yfinance
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from app.db_models.tables import Stock, StockPrice
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class DataFetcherService:
    """Service to fetch and store stock data from yfinance"""
    
    @staticmethod
    def fetch_stock_info(ticker: str) -> Optional[Dict]:
        """
        Fetch basic stock information (name, sector, industry, etc.)
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Dictionary with stock info or None if fetch fails
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            return {
                'ticker': ticker.upper(),
                'name': info.get('longName', ticker),
                'sector': info.get('sector'),
                'industry': info.get('industry'),
                'market_cap': info.get('marketCap')
            }
        except Exception as e:
            logger.error(f"Error fetching info for {ticker}: {str(e)}")
            return None
    
    @staticmethod
    def fetch_historical_data(
        ticker: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch historical price data for a stock
        
        Args:
            ticker: Stock ticker symbol
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
            
        Returns:
            DataFrame with OHLCV data or None if fetch fails
        """
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"No data received for {ticker}")
                return None
            
            # Calculate daily returns
            df['Daily_Return'] = df['Close'].pct_change()
            
            # Reset index to make Date a column
            df.reset_index(inplace=True)
            
            # Rename columns to match our database schema
            df.columns = [col.lower().replace(' ', '_') for col in df.columns]
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {ticker}: {str(e)}")
            return None
    
    @staticmethod
    def get_current_price(ticker: str) -> Optional[float]:
        """
        Get the current/latest price for a stock
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Current price or None if fetch fails
        """
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(period="1d")
            
            if data.empty:
                return None
            
            return float(data['Close'].iloc[-1])
            
        except Exception as e:
            logger.error(f"Error fetching current price for {ticker}: {str(e)}")
            return None
    
    @staticmethod
    def save_stock_to_db(db: Session, stock_info: Dict) -> Stock:
        """
        Save or update stock information in database
        
        Args:
            db: Database session
            stock_info: Dictionary with stock information
            
        Returns:
            Stock ORM object
        """
        # Check if stock already exists
        existing_stock = db.query(Stock).filter(
            Stock.ticker == stock_info['ticker']
        ).first()
        
        if existing_stock:
            # Update existing stock
            for key, value in stock_info.items():
                setattr(existing_stock, key, value)
            db.commit()
            db.refresh(existing_stock)
            return existing_stock
        else:
            # Create new stock
            new_stock = Stock(**stock_info)
            db.add(new_stock)
            db.commit()
            db.refresh(new_stock)
            return new_stock
    
    @staticmethod
    def save_price_data_to_db(
        db: Session,
        stock_id: int,
        price_df: pd.DataFrame
    ) -> int:
        """
        Save historical price data to database
        
        Args:
            db: Database session
            stock_id: Stock ID from stocks table
            price_df: DataFrame with price data
            
        Returns:
            Number of records inserted
        """
        records_inserted = 0
        
        for _, row in price_df.iterrows():
            # Check if this date already exists
            existing = db.query(StockPrice).filter(
                StockPrice.stock_id == stock_id,
                StockPrice.date == row['date']
            ).first()
            
            if not existing:
                price_record = StockPrice(
                    stock_id=stock_id,
                    date=row['date'],
                    open=float(row['open']) if pd.notna(row['open']) else None,
                    high=float(row['high']) if pd.notna(row['high']) else None,
                    low=float(row['low']) if pd.notna(row['low']) else None,
                    close=float(row['close']) if pd.notna(row['close']) else None,
                    volume=float(row['volume']) if pd.notna(row['volume']) else None,
                    daily_return=float(row['daily_return']) if pd.notna(row['daily_return']) else None
                )
                db.add(price_record)
                records_inserted += 1
        
        db.commit()
        return records_inserted
    
    @staticmethod
    def refresh_stock_data(
        db: Session,
        ticker: str,
        period: str = "1mo"
    ) -> Tuple[bool, str]:
        """
        Complete refresh of stock data - fetch info and prices
        
        Args:
            db: Database session
            ticker: Stock ticker symbol
            period: Period for historical data
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Fetch stock information
            stock_info = DataFetcherService.fetch_stock_info(ticker)
            if not stock_info:
                return False, f"Failed to fetch info for {ticker}"
            
            # Save stock to database
            stock = DataFetcherService.save_stock_to_db(db, stock_info)
            
            # Fetch historical data
            price_df = DataFetcherService.fetch_historical_data(ticker, period)
            if price_df is None or price_df.empty:
                return False, f"Failed to fetch price data for {ticker}"
            
            # Save price data
            records = DataFetcherService.save_price_data_to_db(
                db, stock.id, price_df
            )
            
            return True, f"Successfully refreshed {ticker}: {records} new price records"
            
        except Exception as e:
            logger.error(f"Error refreshing data for {ticker}: {str(e)}")
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def refresh_all_portfolio_stocks(
        db: Session,
        period: str = "1mo"
    ) -> Dict[str, List[str]]:
        """
        Refresh data for all stocks in user's portfolio
        
        Args:
            db: Database session
            period: Period for historical data
            
        Returns:
            Dictionary with 'success' and 'failed' lists of tickers
        """
        # Get all unique stocks from portfolio holdings
        stocks = db.query(Stock).join(Stock.portfolio_holdings).distinct().all()
        
        results = {
            'success': [],
            'failed': []
        }
        
        for stock in stocks:
            success, message = DataFetcherService.refresh_stock_data(
                db, stock.ticker, period
            )
            
            if success:
                results['success'].append(stock.ticker)
                logger.info(message)
            else:
                results['failed'].append(stock.ticker)
                logger.error(message)
        
        return results
    
    @staticmethod
    def get_latest_prices(db: Session, stock_ids: List[int]) -> Dict[int, float]:
        """
        Get latest prices for multiple stocks
        
        Args:
            db: Database session
            stock_ids: List of stock IDs
            
        Returns:
            Dictionary mapping stock_id to latest price
        """
        prices = {}
        
        for stock_id in stock_ids:
            latest_price = db.query(StockPrice).filter(
                StockPrice.stock_id == stock_id
            ).order_by(StockPrice.date.desc()).first()
            
            if latest_price:
                prices[stock_id] = latest_price.close
        
        return prices