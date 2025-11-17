"""
Service for calculating technical indicators and features for ML model
"""
import pandas as pd
import numpy as np
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta
from app.db_models.tables import Stock, StockPrice, StockFeature
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class FeatureEngineerService:
    """Service to calculate technical indicators and features"""
    
    @staticmethod
    def get_price_dataframe(db: Session, stock_id: int, days: int = 365) -> Optional[pd.DataFrame]:
        """
        Get price data as DataFrame for calculations
        
        Args:
            db: Database session
            stock_id: Stock ID
            days: Number of days of data to retrieve
            
        Returns:
            DataFrame with price data or None
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        prices = db.query(StockPrice).filter(
            and_(
                StockPrice.stock_id == stock_id,
                StockPrice.date >= cutoff_date
            )
        ).order_by(StockPrice.date).all()
        
        if not prices:
            return None
        
        # Convert to DataFrame
        data = {
            'date': [p.date for p in prices],
            'open': [p.open for p in prices],
            'high': [p.high for p in prices],
            'low': [p.low for p in prices],
            'close': [p.close for p in prices],
            'volume': [p.volume for p in prices],
            'daily_return': [p.daily_return for p in prices]
        }
        
        df = pd.DataFrame(data)
        df.set_index('date', inplace=True)
        return df
    
    @staticmethod
    def calculate_moving_averages(df: pd.DataFrame, periods: List[int] = [20, 50, 200]) -> pd.DataFrame:
        """Calculate simple moving averages"""
        for period in periods:
            df[f'ma_{period}'] = df['close'].rolling(window=period).mean()
        return df
    
    @staticmethod
    def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """
        Calculate Relative Strength Index (RSI)
        
        RSI = 100 - (100 / (1 + RS))
        where RS = Average Gain / Average Loss
        """
        delta = df['close'].diff()
        
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        rs = avg_gain / avg_loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        return df
    
    @staticmethod
    def calculate_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """
        Calculate MACD (Moving Average Convergence Divergence)
        
        MACD = 12-day EMA - 26-day EMA
        Signal = 9-day EMA of MACD
        """
        exp1 = df['close'].ewm(span=fast, adjust=False).mean()
        exp2 = df['close'].ewm(span=slow, adjust=False).mean()
        
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=signal, adjust=False).mean()
        
        return df
    
    @staticmethod
    def calculate_bollinger_bands(df: pd.DataFrame, period: int = 20, std_dev: float = 2.0) -> pd.DataFrame:
        """
        Calculate Bollinger Bands
        
        Middle Band = 20-day SMA
        Upper Band = Middle Band + (2 * std deviation)
        Lower Band = Middle Band - (2 * std deviation)
        """
        middle_band = df['close'].rolling(window=period).mean()
        std = df['close'].rolling(window=period).std()
        
        df['bollinger_high'] = middle_band + (std_dev * std)
        df['bollinger_low'] = middle_band - (std_dev * std)
        
        return df
    
    @staticmethod
    def calculate_volatility(df: pd.DataFrame, periods: List[int] = [20, 50]) -> pd.DataFrame:
        """
        Calculate historical volatility (standard deviation of returns)
        """
        for period in periods:
            df[f'volatility_{period}'] = df['daily_return'].rolling(window=period).std()
        
        return df
    
    @staticmethod
    def calculate_volume_indicators(df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
        """Calculate volume-based indicators"""
        # Volume moving average
        df['volume_ma_20'] = df['volume'].rolling(window=period).mean()
        
        # Volume ratio (current volume / average volume)
        df['volume_ratio'] = df['volume'] / df['volume_ma_20']
        
        return df
    
    @staticmethod
    def calculate_all_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all technical indicators and features
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            DataFrame with all calculated features
        """
        # Calculate all indicators
        df = FeatureEngineerService.calculate_moving_averages(df, settings.MA_PERIODS)
        df = FeatureEngineerService.calculate_rsi(df, settings.RSI_PERIOD)
        df = FeatureEngineerService.calculate_macd(df)
        df = FeatureEngineerService.calculate_bollinger_bands(df)
        df = FeatureEngineerService.calculate_volatility(df)
        df = FeatureEngineerService.calculate_volume_indicators(df)
        
        return df
    
    @staticmethod
    def save_features_to_db(db: Session, stock_id: int, features_df: pd.DataFrame) -> int:
        """
        Save calculated features to database
        
        Args:
            db: Database session
            stock_id: Stock ID
            features_df: DataFrame with calculated features
            
        Returns:
            Number of records inserted
        """
        records_inserted = 0
        
        # Only save rows where all critical features are available
        features_df = features_df.dropna(subset=['ma_20', 'rsi', 'volatility_20'])
        
        for date, row in features_df.iterrows():
            # Check if features for this date already exist
            existing = db.query(StockFeature).filter(
                and_(
                    StockFeature.stock_id == stock_id,
                    StockFeature.date == date
                )
            ).first()
            
            if existing:
                # Update existing record
                for col in features_df.columns:
                    if col in ['open', 'high', 'low', 'close', 'volume', 'daily_return']:
                        continue  # Skip price data columns
                    if pd.notna(row[col]):
                        setattr(existing, col, float(row[col]))
            else:
                # Create new record
                feature_record = StockFeature(
                    stock_id=stock_id,
                    date=date,
                    ma_20=float(row['ma_20']) if pd.notna(row['ma_20']) else None,
                    ma_50=float(row['ma_50']) if pd.notna(row['ma_50']) else None,
                    ma_200=float(row['ma_200']) if pd.notna(row['ma_200']) else None,
                    rsi=float(row['rsi']) if pd.notna(row['rsi']) else None,
                    macd=float(row['macd']) if pd.notna(row['macd']) else None,
                    macd_signal=float(row['macd_signal']) if pd.notna(row['macd_signal']) else None,
                    bollinger_high=float(row['bollinger_high']) if pd.notna(row['bollinger_high']) else None,
                    bollinger_low=float(row['bollinger_low']) if pd.notna(row['bollinger_low']) else None,
                    volatility_20=float(row['volatility_20']) if pd.notna(row['volatility_20']) else None,
                    volatility_50=float(row['volatility_50']) if pd.notna(row['volatility_50']) else None,
                    volume_ma_20=float(row['volume_ma_20']) if pd.notna(row['volume_ma_20']) else None,
                    volume_ratio=float(row['volume_ratio']) if pd.notna(row['volume_ratio']) else None
                )
                db.add(feature_record)
                records_inserted += 1
        
        db.commit()
        return records_inserted
    
    @staticmethod
    def generate_features_for_stock(db: Session, stock_id: int) -> tuple[bool, str]:
        """
        Generate all features for a stock
        
        Args:
            db: Database session
            stock_id: Stock ID
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Get stock
            stock = db.query(Stock).filter(Stock.id == stock_id).first()
            if not stock:
                return False, f"Stock with ID {stock_id} not found"
            
            # Get price data
            df = FeatureEngineerService.get_price_dataframe(db, stock_id, days=365)
            if df is None or df.empty:
                return False, f"No price data available for {stock.ticker}"
            
            # Calculate features
            features_df = FeatureEngineerService.calculate_all_features(df)
            
            # Save to database
            records = FeatureEngineerService.save_features_to_db(db, stock_id, features_df)
            
            return True, f"Generated features for {stock.ticker}: {records} records"
            
        except Exception as e:
            logger.error(f"Error generating features for stock {stock_id}: {str(e)}")
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def generate_features_for_all_stocks(db: Session) -> dict:
        """
        Generate features for all stocks with price data
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with success and failed stocks
        """
        stocks = db.query(Stock).all()
        
        results = {
            'success': [],
            'failed': []
        }
        
        for stock in stocks:
            success, message = FeatureEngineerService.generate_features_for_stock(db, stock.id)
            
            if success:
                results['success'].append(stock.ticker)
                logger.info(message)
            else:
                results['failed'].append(stock.ticker)
                logger.error(message)
        
        return results
    
    @staticmethod
    def get_latest_features(db: Session, stock_id: int) -> Optional[dict]:
        """
        Get the most recent calculated features for a stock
        
        Args:
            db: Database session
            stock_id: Stock ID
            
        Returns:
            Dictionary with latest features or None
        """
        latest = db.query(StockFeature).filter(
            StockFeature.stock_id == stock_id
        ).order_by(StockFeature.date.desc()).first()
        
        if not latest:
            return None
        
        return {
            'date': latest.date,
            'ma_20': latest.ma_20,
            'ma_50': latest.ma_50,
            'ma_200': latest.ma_200,
            'rsi': latest.rsi,
            'macd': latest.macd,
            'macd_signal': latest.macd_signal,
            'bollinger_high': latest.bollinger_high,
            'bollinger_low': latest.bollinger_low,
            'volatility_20': latest.volatility_20,
            'volatility_50': latest.volatility_50,
            'volume_ma_20': latest.volume_ma_20,
            'volume_ratio': latest.volume_ratio
        }
    
