"""
Deals API router for real estate transactions and opportunities.
"""

from typing import List, Optional
from uuid import UUID
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, and_, or_

from ..database import get_db
from ..models import Deal, Property, FinancialAnalysis, DealType
from ..schemas import DealCreate, DealResponse


router = APIRouter()


@router.get("/", response_model=List[DealResponse])
async def list_deals(
    limit: int = Query(100, ge=1, le=1000, description="Number of deals to return"),
    deal_type: Optional[DealType] = Query(None, description="Filter by deal type"),
    borough: Optional[str] = Query(None, description="Filter by borough"),
    min_price: Optional[int] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[int] = Query(None, ge=0, description="Maximum price"),
    days_back: int = Query(30, ge=1, le=365, description="Days to look back"),
    db: Session = Depends(get_db)
):
    """
    List recent deals with optional filters.
    """
    # Calculate date filter
    cutoff_date = date.today() - timedelta(days=days_back)
    
    # Build query
    query = db.query(Deal).options(joinedload(Deal.property))
    query = query.filter(Deal.deal_date >= cutoff_date)
    
    # Apply filters
    if deal_type:
        query = query.filter(Deal.deal_type == deal_type)
    
    if borough:
        query = query.join(Property).filter(Property.borough == borough)
    
    if min_price is not None:
        query = query.filter(Deal.price >= min_price)
    
    if max_price is not None:
        query = query.filter(Deal.price <= max_price)
    
    # Order by date descending and limit
    deals = query.order_by(desc(Deal.deal_date)).limit(limit).all()
    
    return deals


@router.get("/foreclosures", response_model=List[DealResponse])
async def get_foreclosures(
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Get active foreclosure opportunities.
    """
    deals = db.query(Deal).options(joinedload(Deal.property)).filter(
        Deal.deal_type == DealType.FORECLOSURE
    ).order_by(desc(Deal.deal_date)).limit(limit).all()
    
    return deals


@router.get("/opportunities", response_model=List[dict])
async def get_opportunities(
    limit: int = Query(50, ge=1, le=500),
    min_score: int = Query(70, ge=0, le=100, description="Minimum deal score"),
    strategy: Optional[str] = Query(None, description="Filter by strategy type"),
    db: Session = Depends(get_db)
):
    """
    Get scored and ranked investment opportunities.
    """
    # Query deals with analysis data
    query = db.query(Deal, Property, FinancialAnalysis).join(
        Property, Deal.property_id == Property.id
    ).join(
        FinancialAnalysis, Property.id == FinancialAnalysis.property_id
    )
    
    # Apply filters
    query = query.filter(FinancialAnalysis.deal_score >= min_score)
    
    if strategy:
        query = query.filter(FinancialAnalysis.strategy_type == strategy)
    
    # Order by score descending
    results = query.order_by(desc(FinancialAnalysis.deal_score)).limit(limit).all()
    
    # Build response
    opportunities = []
    for deal, property, analysis in results:
        opportunity = {
            "deal_id": deal.id,
            "property": {
                "bbl": property.bbl,
                "address": property.address,
                "borough": property.borough,
                "neighborhood": property.neighborhood,
                "units": property.units
            },
            "deal": {
                "type": deal.deal_type,
                "price": deal.price,
                "price_per_unit": deal.price_per_unit,
                "date": deal.deal_date
            },
            "analysis": {
                "score": analysis.deal_score,
                "cap_rate": analysis.cap_rate,
                "noi": analysis.net_operating_income,
                "strategy": analysis.strategy_type,
                "spread": analysis.spread
            }
        }
        opportunities.append(opportunity)
    
    return opportunities


@router.post("/", response_model=DealResponse, status_code=status.HTTP_201_CREATED)
async def create_deal(
    deal_data: DealCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new deal record.
    """
    # Verify property exists
    property = db.query(Property).filter(Property.id == deal_data.property_id).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    # Create deal
    deal_dict = deal_data.model_dump()
    deal = Deal(**deal_dict)
    
    db.add(deal)
    db.commit()
    db.refresh(deal)
    
    return deal


@router.get("/{deal_id}", response_model=DealResponse)
async def get_deal(deal_id: UUID, db: Session = Depends(get_db)):
    """
    Get deal by ID.
    """
    deal = db.query(Deal).options(joinedload(Deal.property)).filter(
        Deal.id == deal_id
    ).first()
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deal not found"
        )
    
    return deal