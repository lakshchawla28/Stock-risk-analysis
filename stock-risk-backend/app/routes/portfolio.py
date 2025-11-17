"""
API routes for portfolio management
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.db_models.tables import Portfolio, PortfolioHolding, Stock, StockPrice
from app.models.schemas import (
    PortfolioCreate, PortfolioResponse, PortfolioSummary,
    PortfolioHoldingCreate, PortfolioHoldingUpdate,
    PortfolioHoldingDetail, SuccessResponse
)
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/portfolio", tags=["Portfolio"])


@router.post("/create", response_model=PortfolioResponse)
async def create_portfolio(
    portfolio: PortfolioCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new portfolio
    """
    new_portfolio = Portfolio(
        name=portfolio.name,
        description=portfolio.description,
        is_active=True
    )
    
    db.add(new_portfolio)
    db.commit()
    db.refresh(new_portfolio)
    
    return new_portfolio


@router.get("/list", response_model=List[PortfolioResponse])
async def list_portfolios(db: Session = Depends(get_db)):
    """
    List all portfolios
    """
    portfolios = db.query(Portfolio).all()
    return portfolios


@router.get("/{portfolio_id}", response_model=PortfolioSummary)
async def get_portfolio_summary(
    portfolio_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed portfolio summary with all holdings
    """
    portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Get all holdings
    holdings = db.query(PortfolioHolding).filter(
        PortfolioHolding.portfolio_id == portfolio_id
    ).all()
    
    total_value = 0
    total_cost = 0
    holdings_details = []
    
    for holding in holdings:
        # Get stock details
        stock = db.query(Stock).filter(Stock.id == holding.stock_id).first()
        
        if not stock:
            continue
        
        # Get current price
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
        
        current_price = latest_price.close if latest_price else 0
        price_change = None
        price_change_percent = None
        
        if current_price and prev_price:
            price_change = current_price - prev_price
            price_change_percent = (price_change / prev_price) * 100
        
        # Calculate values
        current_value = holding.quantity * current_price
        cost_basis = holding.quantity * (holding.purchase_price or current_price)
        profit_loss = current_value - cost_basis
        profit_loss_percent = (profit_loss / cost_basis * 100) if cost_basis > 0 else 0
        
        total_value += current_value
        total_cost += cost_basis
        
        stock_with_price = {
            **stock.__dict__,
            'current_price': current_price,
            'price_change': price_change,
            'price_change_percent': price_change_percent
        }
        
        holdings_details.append({
            **holding.__dict__,
            'stock': stock_with_price,
            'current_value': current_value,
            'profit_loss': profit_loss,
            'profit_loss_percent': profit_loss_percent
        })
    
    total_profit_loss = total_value - total_cost
    total_profit_loss_percent = (total_profit_loss / total_cost * 100) if total_cost > 0 else 0
    
    return PortfolioSummary(
        **portfolio.__dict__,
        total_value=total_value,
        total_cost=total_cost,
        total_profit_loss=total_profit_loss,
        total_profit_loss_percent=total_profit_loss_percent,
        number_of_stocks=len(holdings),
        holdings=holdings_details
    )


@router.post("/{portfolio_id}/holdings/add", response_model=PortfolioHoldingDetail)
async def add_holding(
    portfolio_id: int,
    holding: PortfolioHoldingCreate,
    db: Session = Depends(get_db)
):
    """
    Add a stock to portfolio
    """
    # Verify portfolio exists
    portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Verify stock exists
    stock = db.query(Stock).filter(Stock.id == holding.stock_id).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Check if holding already exists
    existing = db.query(PortfolioHolding).filter(
        PortfolioHolding.portfolio_id == portfolio_id,
        PortfolioHolding.stock_id == holding.stock_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Stock already exists in portfolio. Use update endpoint to modify."
        )
    
    # Create new holding
    new_holding = PortfolioHolding(
        portfolio_id=portfolio_id,
        stock_id=holding.stock_id,
        quantity=holding.quantity,
        purchase_price=holding.purchase_price,
        purchase_date=holding.purchase_date or datetime.now()
    )
    
    db.add(new_holding)
    db.commit()
    db.refresh(new_holding)
    
    # Get current price for response
    latest_price = db.query(StockPrice).filter(
        StockPrice.stock_id == stock.id
    ).order_by(StockPrice.date.desc()).first()
    
    current_price = latest_price.close if latest_price else 0
    current_value = new_holding.quantity * current_price
    cost_basis = new_holding.quantity * (new_holding.purchase_price or current_price)
    profit_loss = current_value - cost_basis
    profit_loss_percent = (profit_loss / cost_basis * 100) if cost_basis > 0 else 0
    
    stock_with_price = {
        **stock.__dict__,
        'current_price': current_price,
        'price_change': None,
        'price_change_percent': None
    }
    
    return PortfolioHoldingDetail(
        **new_holding.__dict__,
        stock=stock_with_price,
        current_value=current_value,
        profit_loss=profit_loss,
        profit_loss_percent=profit_loss_percent
    )


@router.put("/{portfolio_id}/holdings/{holding_id}", response_model=PortfolioHoldingDetail)
async def update_holding(
    portfolio_id: int,
    holding_id: int,
    update_data: PortfolioHoldingUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a portfolio holding
    """
    holding = db.query(PortfolioHolding).filter(
        PortfolioHolding.id == holding_id,
        PortfolioHolding.portfolio_id == portfolio_id
    ).first()
    
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    
    # Update fields
    if update_data.quantity is not None:
        holding.quantity = update_data.quantity
    if update_data.purchase_price is not None:
        holding.purchase_price = update_data.purchase_price
    if update_data.purchase_date is not None:
        holding.purchase_date = update_data.purchase_date
    
    db.commit()
    db.refresh(holding)
    
    # Get stock and current price
    stock = db.query(Stock).filter(Stock.id == holding.stock_id).first()
    latest_price = db.query(StockPrice).filter(
        StockPrice.stock_id == stock.id
    ).order_by(StockPrice.date.desc()).first()
    
    current_price = latest_price.close if latest_price else 0
    current_value = holding.quantity * current_price
    cost_basis = holding.quantity * (holding.purchase_price or current_price)
    profit_loss = current_value - cost_basis
    profit_loss_percent = (profit_loss / cost_basis * 100) if cost_basis > 0 else 0
    
    stock_with_price = {
        **stock.__dict__,
        'current_price': current_price,
        'price_change': None,
        'price_change_percent': None
    }
    
    return PortfolioHoldingDetail(
        **holding.__dict__,
        stock=stock_with_price,
        current_value=current_value,
        profit_loss=profit_loss,
        profit_loss_percent=profit_loss_percent
    )


@router.delete("/{portfolio_id}/holdings/{holding_id}", response_model=SuccessResponse)
async def remove_holding(
    portfolio_id: int,
    holding_id: int,
    db: Session = Depends(get_db)
):
    """
    Remove a stock from portfolio
    """
    holding = db.query(PortfolioHolding).filter(
        PortfolioHolding.id == holding_id,
        PortfolioHolding.portfolio_id == portfolio_id
    ).first()
    
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    
    stock = db.query(Stock).filter(Stock.id == holding.stock_id).first()
    ticker = stock.ticker if stock else "Unknown"
    
    db.delete(holding)
    db.commit()
    
    return SuccessResponse(
        success=True,
        message=f"Removed {ticker} from portfolio"
    )


@router.delete("/{portfolio_id}", response_model=SuccessResponse)
async def delete_portfolio(
    portfolio_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a portfolio and all its holdings
    """
    portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Delete all holdings first
    db.query(PortfolioHolding).filter(
        PortfolioHolding.portfolio_id == portfolio_id
    ).delete()
    
    # Delete portfolio
    db.delete(portfolio)
    db.commit()
    
    return SuccessResponse(
        success=True,
        message=f"Portfolio {portfolio.name} deleted successfully"
    )


from datetime import timedelta