"""
Violations API router for building code violations and compliance.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Violation, Property, ViolationType
from ..schemas import ViolationCreate, ViolationResponse


router = APIRouter()


@router.get("/", response_model=List[ViolationResponse])
async def list_violations(
    limit: int = Query(100, ge=1, le=1000),
    violation_type: Optional[ViolationType] = Query(None),
    borough: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    active_only: bool = Query(True, description="Show only active violations"),
    db: Session = Depends(get_db)
):
    """
    List building violations with filters.
    """
    query = db.query(Violation).options(joinedload(Violation.property))
    
    # Apply filters
    if violation_type:
        query = query.filter(Violation.violation_type == violation_type)
    
    if borough:
        query = query.join(Property).filter(Property.borough == borough)
    
    if status:
        query = query.filter(Violation.status == status)
    
    if active_only:
        query = query.filter(Violation.status.notin_(["resolved", "dismissed"]))
    
    violations = query.order_by(Violation.issue_date.desc()).limit(limit).all()
    
    return violations


@router.get("/property/{bbl}", response_model=List[ViolationResponse])
async def get_property_violations(
    bbl: str,
    active_only: bool = Query(True),
    db: Session = Depends(get_db)
):
    """
    Get all violations for a specific property.
    """
    property = db.query(Property).filter(Property.bbl == bbl).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    query = db.query(Violation).filter(Violation.property_id == property.id)
    
    if active_only:
        query = query.filter(Violation.status.notin_(["resolved", "dismissed"]))
    
    violations = query.order_by(Violation.issue_date.desc()).all()
    
    return violations


@router.post("/", response_model=ViolationResponse, status_code=status.HTTP_201_CREATED)
async def create_violation(
    violation_data: ViolationCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new violation record.
    """
    # Verify property exists
    property = db.query(Property).filter(Property.id == violation_data.property_id).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    violation_dict = violation_data.model_dump()
    violation = Violation(**violation_dict)
    
    db.add(violation)
    db.commit()
    db.refresh(violation)
    
    return violation


@router.get("/{violation_id}", response_model=ViolationResponse)
async def get_violation(violation_id: UUID, db: Session = Depends(get_db)):
    """
    Get violation by ID.
    """
    violation = db.query(Violation).options(joinedload(Violation.property)).filter(
        Violation.id == violation_id
    ).first()
    
    if not violation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Violation not found"
        )
    
    return violation


@router.get("/stats/summary", response_model=dict)
async def get_violation_summary(db: Session = Depends(get_db)):
    """
    Get violation statistics summary.
    """
    from sqlalchemy import func
    
    # Count by type
    type_counts = db.query(
        Violation.violation_type,
        func.count(Violation.id).label('count')
    ).group_by(Violation.violation_type).all()
    
    # Count by status
    status_counts = db.query(
        Violation.status,
        func.count(Violation.id).label('count')
    ).group_by(Violation.status).all()
    
    # Count by borough
    borough_counts = db.query(
        Property.borough,
        func.count(Violation.id).label('count')
    ).join(Property).group_by(Property.borough).all()
    
    return {
        "by_type": {item.violation_type: item.count for item in type_counts},
        "by_status": {item.status: item.count for item in status_counts},
        "by_borough": {item.borough: item.count for item in borough_counts}
    }