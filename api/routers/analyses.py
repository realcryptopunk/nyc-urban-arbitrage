"""
Financial analyses API router for underwriting and valuation.
"""

from typing import List, Optional
from uuid import UUID
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import FinancialAnalysis, Property
from ..schemas import (
    AnalysisCreate, AnalysisResponse, ProFormaResponse, StrategyList
)


router = APIRouter()


# Available investment strategies
STRATEGIES = [
    "brrrr",
    "development", 
    "distressed",
    "value_add",
    "wholesale"
]


@router.get("/strategies", response_model=StrategyList)
async def get_strategies():
    """
    Get list of available investment strategies.
    """
    return StrategyList(strategies=STRATEGIES)


@router.post("/{bbl}", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_property(
    bbl: str,
    background_tasks: BackgroundTasks,
    strategy: Optional[str] = Query(None, description="Specific strategy to analyze"),
    analyst: Optional[str] = Query("system", description="Analyst name"),
    db: Session = Depends(get_db)
):
    """
    Trigger full underwriting analysis for a property.
    """
    # Get property
    property = db.query(Property).filter(Property.bbl == bbl).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    # Add background task for analysis
    background_tasks.add_task(
        run_property_analysis,
        property.id,
        strategy,
        analyst,
        db
    )
    
    # Return placeholder response
    analysis = AnalysisResponse(
        id=UUID('00000000-0000-0000-0000-000000000000'),
        property_id=property.id,
        analyst=analyst,
        strategy_type=strategy,
        analysis_date=date.today(),
        version=1,
        created_at=datetime.utcnow()
    )
    
    return analysis


async def run_property_analysis(
    property_id: UUID,
    strategy: Optional[str],
    analyst: str,
    db: Session
):
    """
    Background task to run property analysis.
    """
    from ..agents.underwriter.engine import UnderwritingEngine
    
    try:
        # Initialize underwriting engine
        engine = UnderwritingEngine(db)
        
        # Run analysis
        result = await engine.analyze_property(property_id, strategy)
        
        # Save results to database
        analysis_data = {
            "property_id": property_id,
            "analyst": analyst,
            "strategy_type": strategy,
            **result
        }
        
        analysis = FinancialAnalysis(**analysis_data)
        db.add(analysis)
        db.commit()
        
    except Exception as e:
        # Log error
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Analysis failed for property {property_id}: {e}")


@router.get("/{bbl}", response_model=List[AnalysisResponse])
async def get_property_analyses(
    bbl: str,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get analysis results for a property.
    """
    property = db.query(Property).filter(Property.bbl == bbl).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    analyses = db.query(FinancialAnalysis).filter(
        FinancialAnalysis.property_id == property.id
    ).order_by(FinancialAnalysis.created_at.desc()).limit(limit).all()
    
    return analyses


@router.get("/{bbl}/proforma", response_model=ProFormaResponse)
async def get_property_proforma(
    bbl: str,
    version: Optional[int] = Query(None, description="Analysis version"),
    db: Session = Depends(get_db)
):
    """
    Get detailed pro forma for a property analysis.
    """
    property = db.query(Property).filter(Property.bbl == bbl).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    # Get analysis
    query = db.query(FinancialAnalysis).filter(
        FinancialAnalysis.property_id == property.id
    )
    
    if version:
        query = query.filter(FinancialAnalysis.version == version)
    else:
        query = query.order_by(FinancialAnalysis.created_at.desc())
    
    analysis = query.first()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No analysis found for this property"
        )
    
    return ProFormaResponse(
        property_id=analysis.property_id,
        pro_forma=analysis.pro_forma or {},
        assumptions=analysis.assumptions or {},
        analysis_date=analysis.analysis_date,
        version=analysis.version
    )


@router.post("/{bbl}/strategy/{strategy}", response_model=AnalysisResponse)
async def analyze_property_strategy(
    bbl: str,
    strategy: str,
    background_tasks: BackgroundTasks,
    analyst: Optional[str] = Query("system"),
    db: Session = Depends(get_db)
):
    """
    Run analysis for a specific investment strategy.
    """
    if strategy not in STRATEGIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid strategy. Must be one of: {', '.join(STRATEGIES)}"
        )
    
    # Get property
    property = db.query(Property).filter(Property.bbl == bbl).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    # Add background task
    background_tasks.add_task(
        run_strategy_analysis,
        property.id,
        strategy,
        analyst,
        db
    )
    
    from datetime import date, datetime
    # Return placeholder
    analysis = AnalysisResponse(
        id=UUID('00000000-0000-0000-0000-000000000000'),
        property_id=property.id,
        analyst=analyst,
        strategy_type=strategy,
        analysis_date=date.today(),
        version=1,
        created_at=datetime.utcnow()
    )
    
    return analysis


async def run_strategy_analysis(
    property_id: UUID,
    strategy: str,
    analyst: str,
    db: Session
):
    """
    Background task for strategy-specific analysis.
    """
    from ..agents.underwriter.engine import UnderwritingEngine
    
    try:
        engine = UnderwritingEngine(db)
        result = await engine.analyze_strategy(property_id, strategy)
        
        analysis_data = {
            "property_id": property_id,
            "analyst": analyst,
            "strategy_type": strategy,
            **result
        }
        
        analysis = FinancialAnalysis(**analysis_data)
        db.add(analysis)
        db.commit()
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Strategy analysis failed: {e}")