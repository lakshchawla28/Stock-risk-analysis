"""
Portfolio risk calculation service using Modern Portfolio Theory
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.db_models.tables import Portfolio, PortfolioHolding, Stock, StockPrice, RiskPrediction
from app.ml.predictor import RiskPredictor
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class RiskCalculatorService:
    """Calculate portfolio and individual stock risk metrics"""
    
    def __init__(self, db: Session):
        self.db = db
        self.predictor = RiskPredictor(db)
    
    def calculate_portfolio_weights(self, portfolio_id: int) -> Dict[int, float]:
        """
        Calculate portfolio weights based on current market values
        
        Args:
            portfolio_id: Portfolio ID
            
        Returns:
            Dictionary mapping stock_id to weight (as decimal, not percentage)
        """
        holdings = self.db.query(PortfolioHolding).filter(
            PortfolioHolding.portfolio_id == portfolio_id
        ).all()
        
        if not holdings:
            return {}
        
        # Get latest prices
        stock_ids = [h.stock_id for h in holdings]
        latest_prices = {}
        
        for stock_id in stock_ids:
            latest_price = self.db.query(StockPrice).filter(
                StockPrice.stock_id == stock_id
            ).order_by(StockPrice.date.desc()).first()
            
            if latest_price:
                latest_prices[stock_id] = latest_price.close
        
        # Calculate values
        values = {}
        total_value = 0
        
        for holding in holdings:
            if holding.stock_id in latest_prices:
                value = holding.quantity * latest_prices[holding.stock_id]
                values[holding.stock_id] = value
                total_value += value
        
        # Calculate weights
        weights = {}
        for stock_id, value in values.items():
            if total_value > 0:
                weights[stock_id] = value / total_value
        
        # Update weights in database
        for holding in holdings:
            if holding.stock_id in weights:
                holding.weight = weights[holding.stock_id]
        
        self.db.commit()
        
        return weights
    
    def get_returns_dataframe(self, stock_ids: List[int], days: int = 365) -> pd.DataFrame:
        """
        Get returns data for multiple stocks as DataFrame
        
        Args:
            stock_ids: List of stock IDs
            days: Number of days of historical data
            
        Returns:
            DataFrame with returns (stocks as columns, dates as index)
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        returns_data = {}
        
        for stock_id in stock_ids:
            stock = self.db.query(Stock).filter(Stock.id == stock_id).first()
            if not stock:
                continue
            
            prices = self.db.query(StockPrice).filter(
                and_(
                    StockPrice.stock_id == stock_id,
                    StockPrice.date >= cutoff_date,
                    StockPrice.daily_return.isnot(None)
                )
            ).order_by(StockPrice.date).all()
            
            if prices:
                dates = [p.date for p in prices]
                returns = [p.daily_return for p in prices]
                
                returns_data[stock.ticker] = pd.Series(returns, index=dates)
        
        if not returns_data:
            return pd.DataFrame()
        
        df = pd.DataFrame(returns_data)
        df = df.dropna()  # Remove rows with any NaN values
        
        return df
    
    def calculate_correlation_matrix(self, stock_ids: List[int]) -> pd.DataFrame:
        """
        Calculate correlation matrix for portfolio stocks
        
        Args:
            stock_ids: List of stock IDs
            
        Returns:
            Correlation matrix DataFrame
        """
        returns_df = self.get_returns_dataframe(stock_ids, days=180)
        
        if returns_df.empty:
            return pd.DataFrame()
        
        correlation_matrix = returns_df.corr()
        return correlation_matrix
    
    def calculate_portfolio_volatility(
        self,
        stock_ids: List[int],
        weights: Dict[int, float]
    ) -> float:
        """
        Calculate portfolio volatility using Modern Portfolio Theory
        
        Portfolio Variance = w^T * Σ * w
        where w is weights vector and Σ is covariance matrix
        
        Args:
            stock_ids: List of stock IDs
            weights: Dictionary of stock weights
            
        Returns:
            Portfolio volatility (annualized standard deviation)
        """
        # Get returns
        returns_df = self.get_returns_dataframe(stock_ids, days=180)
        
        if returns_df.empty or len(returns_df) < 30:
            logger.warning("Insufficient data for portfolio volatility calculation")
            return 0.0
        
        # Calculate covariance matrix
        cov_matrix = returns_df.cov()
        
        # Create weights vector in same order as covariance matrix
        weight_vector = []
        stock_ticker_map = {}
        
        for stock_id in stock_ids:
            stock = self.db.query(Stock).filter(Stock.id == stock_id).first()
            if stock:
                stock_ticker_map[stock.ticker] = stock_id
        
        for ticker in cov_matrix.columns:
            stock_id = stock_ticker_map.get(ticker)
            if stock_id:
                weight_vector.append(weights.get(stock_id, 0))
            else:
                weight_vector.append(0)
        
        weight_array = np.array(weight_vector)
        
        # Calculate portfolio variance: w^T * Σ * w
        portfolio_variance = np.dot(weight_array.T, np.dot(cov_matrix.values, weight_array))
        
        # Convert to annualized volatility (assuming 252 trading days)
        portfolio_volatility = np.sqrt(portfolio_variance * 252)
        
        return float(portfolio_volatility)
    
    def calculate_var(
        self,
        portfolio_value: float,
        portfolio_volatility: float,
        confidence_level: float = 0.95,
        time_horizon: int = 1
    ) -> float:
        """
        Calculate Value at Risk (VaR) using parametric method
        
        VaR = Portfolio Value * Z-score * Volatility * sqrt(time)
        
        Args:
            portfolio_value: Total portfolio value
            portfolio_volatility: Portfolio volatility (annual)
            confidence_level: Confidence level (0.95 = 95%)
            time_horizon: Time horizon in days
            
        Returns:
            VaR (absolute value)
        """
        # Z-scores for common confidence levels
        z_scores = {
            0.90: 1.28,
            0.95: 1.65,
            0.99: 2.33
        }
        
        z_score = z_scores.get(confidence_level, 1.65)
        
        # Adjust volatility for time horizon
        adjusted_volatility = portfolio_volatility * np.sqrt(time_horizon / 252)
        
        var = portfolio_value * z_score * adjusted_volatility
        
        return float(var)
    
    def calculate_diversification_score(self, correlation_matrix: pd.DataFrame) -> float:
        """
        Calculate diversification score (0-100)
        
        Lower average correlation = better diversification
        
        Args:
            correlation_matrix: Correlation matrix of returns
            
        Returns:
            Diversification score (0-100)
        """
        if correlation_matrix.empty:
            return 0.0
        
        # Get upper triangle (excluding diagonal) of correlation matrix
        n = len(correlation_matrix)
        if n < 2:
            return 0.0
        
        correlations = []
        for i in range(n):
            for j in range(i + 1, n):
                correlations.append(correlation_matrix.iloc[i, j])
        
        if not correlations:
            return 0.0
        
        # Calculate average correlation
        avg_correlation = np.mean(np.abs(correlations))
        
        # Convert to diversification score (inverse relationship)
        # Perfect diversification (correlation = 0) → score = 100
        # Perfect correlation (correlation = 1) → score = 0
        diversification_score = (1 - avg_correlation) * 100
        
        return float(max(0, min(100, diversification_score)))
    
    def analyze_portfolio_risk(self, portfolio_id: int = 1) -> Dict:
        """
        Complete portfolio risk analysis
        
        Args:
            portfolio_id: Portfolio ID
            
        Returns:
            Dictionary with comprehensive risk analysis
        """
        try:
            # Get portfolio
            portfolio = self.db.query(Portfolio).filter(
                Portfolio.id == portfolio_id
            ).first()
            
            if not portfolio:
                return {'error': 'Portfolio not found'}
            
            # Get holdings
            holdings = self.db.query(PortfolioHolding).filter(
                PortfolioHolding.portfolio_id == portfolio_id
            ).all()
            
            if not holdings:
                return {'error': 'No holdings in portfolio'}
            
            # Calculate weights
            weights = self.calculate_portfolio_weights(portfolio_id)
            stock_ids = list(weights.keys())
            
            # Get ML predictions for each stock
            self.predictor.predict_all_portfolio_stocks(portfolio_id)
            predictions = self.predictor.get_latest_predictions(stock_ids)
            
            # Calculate portfolio volatility
            portfolio_volatility = self.calculate_portfolio_volatility(stock_ids, weights)
            
            # Calculate total portfolio value
            total_value = 0
            latest_prices = {}
            
            for stock_id in stock_ids:
                latest_price = self.db.query(StockPrice).filter(
                    StockPrice.stock_id == stock_id
                ).order_by(StockPrice.date.desc()).first()
                
                if latest_price:
                    latest_prices[stock_id] = latest_price.close
            
            for holding in holdings:
                if holding.stock_id in latest_prices:
                    value = holding.quantity * latest_prices[holding.stock_id]
                    total_value += value
            
            # Calculate VaR
            var = self.calculate_var(total_value, portfolio_volatility, settings.CONFIDENCE_LEVEL)
            
            # Calculate diversification
            correlation_matrix = self.calculate_correlation_matrix(stock_ids)
            diversification_score = self.calculate_diversification_score(correlation_matrix)
            
            # Calculate overall risk score (weighted average of individual stocks)
            individual_risks = []
            weighted_risk_sum = 0
            
            for stock_id, weight in weights.items():
                if stock_id in predictions:
                    pred = predictions[stock_id]
                    risk_score = pred['risk_score']
                    weighted_risk_sum += risk_score * weight
                    
                    stock = self.db.query(Stock).filter(Stock.id == stock_id).first()
                    individual_risks.append({
                        'stock_id': stock_id,
                        'ticker': stock.ticker if stock else 'Unknown',
                        'risk_score': risk_score,
                        'risk_category': pred['risk_category'],
                        'predicted_volatility': pred['predicted_volatility'],
                        'confidence_score': pred['confidence_score'],
                        'weight': weight,
                        'contribution_to_portfolio_risk': risk_score * weight
                    })
            
            overall_risk_score = weighted_risk_sum
            
            # Determine overall risk category
            if overall_risk_score <= 3:
                overall_risk_category = "Low"
            elif overall_risk_score <= 7:
                overall_risk_category = "Medium"
            else:
                overall_risk_category = "High"
            
            # Sort stocks by contribution to risk
            individual_risks.sort(key=lambda x: x['contribution_to_portfolio_risk'], reverse=True)
            top_risky = individual_risks[:3]
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                overall_risk_score,
                diversification_score,
                individual_risks
            )
            
            return {
                'portfolio_id': portfolio_id,
                'analysis_date': datetime.now(),
                'overall_risk_score': round(overall_risk_score, 2),
                'overall_risk_category': overall_risk_category,
                'portfolio_volatility': round(portfolio_volatility, 4),
                'portfolio_var': round(var, 2),
                'portfolio_value': round(total_value, 2),
                'diversification_score': round(diversification_score, 2),
                'stock_risks': individual_risks,
                'top_risky_stocks': top_risky,
                'recommendations': recommendations
            }
            
        except Exception as e:
            logger.error(f"Error analyzing portfolio risk: {str(e)}")
            return {'error': str(e)}
    
    def _generate_recommendations(
        self,
        overall_risk: float,
        diversification: float,
        individual_risks: List[Dict]
    ) -> List[str]:
        """Generate risk management recommendations"""
        recommendations = []
        
        if overall_risk > 7:
            recommendations.append(
                "Your portfolio has high risk. Consider reducing exposure to volatile stocks."
            )
        
        if diversification < 50:
            recommendations.append(
                "Your portfolio lacks diversification. Consider adding stocks from different sectors."
            )
        
        if len(individual_risks) > 0:
            highest_risk_stock = individual_risks[0]
            if highest_risk_stock['risk_score'] > 8:
                recommendations.append(
                    f"Stock {highest_risk_stock['ticker']} has very high risk (score: {highest_risk_stock['risk_score']:.1f}). "
                    "Consider reducing your position."
                )
        
        # Check for concentration risk
        if len(individual_risks) > 0 and individual_risks[0]['weight'] > 0.3:
            recommendations.append(
                f"You have high concentration in {individual_risks[0]['ticker']} "
                f"({individual_risks[0]['weight']*100:.1f}% of portfolio). Consider rebalancing."
            )
        
        if not recommendations:
            recommendations.append("Your portfolio risk levels appear balanced. Continue monitoring regularly.")
        
        return recommendations