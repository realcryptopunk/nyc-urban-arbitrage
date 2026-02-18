"""
Properties API router for CRUD operations and property search.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, cast, String

try:
    from geoalchemy2.functions import ST_DWithin, ST_GeogFromText
except ImportError:
    ST_DWithin = ST_GeogFromText = None

try:
    from geojson import Feature, FeatureCollection, Point
except ImportError:
    Feature = FeatureCollection = Point = None

from ..database import get_db
from ..models import Property, Deal, FinancialAnalysis, Violation
from ..schemas import (
    PropertyCreate, PropertyUpdate, PropertyResponse, PropertyListResponse,
    PropertySearch, HeatmapResponse
)


router = APIRouter()


@router.get("/", response_model=PropertyListResponse)
async def list_properties(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(50, ge=1, le=1000, description="Page size"),
    borough: Optional[str] = Query(None, description="Filter by borough"),
    neighborhood: Optional[str] = Query(None, description="Filter by neighborhood"),
    min_units: Optional[int] = Query(None, ge=1, description="Minimum units"),
    max_units: Optional[int] = Query(None, ge=1, description="Maximum units"),
    has_violations: Optional[bool] = Query(None, description="Has active violations"),
    db: Session = Depends(get_db)
):
    """
    List properties with optional filters and pagination.
    """
    query = db.query(Property)
    
    # Apply filters
    if borough:
        query = query.filter(Property.borough == borough)
    
    if neighborhood:
        query = query.filter(Property.neighborhood.ilike(f"%{neighborhood}%"))
    
    if min_units is not None:
        query = query.filter(Property.units >= min_units)
    
    if max_units is not None:
        query = query.filter(Property.units <= max_units)
    
    if has_violations is not None:
        if has_violations:
            query = query.join(Violation).filter(Violation.status != "resolved")
        else:
            # Properties without active violations
            subquery = db.query(Violation.property_id).filter(
                Violation.status != "resolved"
            ).subquery()
            query = query.filter(~Property.id.in_(subquery))
    
    # Get total count for pagination
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * size
    properties = query.offset(offset).limit(size).all()
    
    # Add related data counts
    property_responses = []
    for prop in properties:
        prop_dict = {
            "id": prop.id,
            "bbl": prop.bbl,
            "block": prop.block,
            "lot": prop.lot,
            "address": prop.address,
            "borough": prop.borough,
            "zip_code": prop.zip_code,
            "neighborhood": prop.neighborhood,
            "building_class": prop.building_class,
            "property_class": prop.property_class,
            "units": prop.units,
            "building_area": prop.building_area,
            "lot_area": prop.lot_area,
            "year_built": prop.year_built,
            "stories": prop.stories,
            "zoning": prop.zoning,
            "far": prop.far,
            "built_far": prop.built_far,
            "unused_far": prop.unused_far,
            "assessed_value": prop.assessed_value,
            "market_value": prop.market_value,
            "annual_tax": prop.annual_tax,
            "elevator": prop.elevator,
            "parking_spaces": prop.parking_spaces,
            "rent_stabilized_units": prop.rent_stabilized_units,
            "created_at": prop.created_at,
            "updated_at": prop.updated_at,
            "deals_count": len(prop.deals),
            "violations_count": len(prop.violations),
            "analyses_count": len(prop.analyses)
        }
        property_responses.append(PropertyResponse(**prop_dict))
    
    total_pages = (total + size - 1) // size
    
    return PropertyListResponse(
        properties=property_responses,
        total=total,
        page=page,
        size=size,
        total_pages=total_pages
    )


@router.get("/{bbl}", response_model=PropertyResponse)
async def get_property(bbl: str, db: Session = Depends(get_db)):
    """
    Get property by BBL (Borough-Block-Lot).
    """
    property = db.query(Property).filter(Property.bbl == bbl).first()
    
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    # Build response with related data counts
    prop_dict = {
        "id": property.id,
        "bbl": property.bbl,
        "block": property.block,
        "lot": property.lot,
        "address": property.address,
        "borough": property.borough,
        "zip_code": property.zip_code,
        "neighborhood": property.neighborhood,
        "building_class": property.building_class,
        "property_class": property.property_class,
        "units": property.units,
        "building_area": property.building_area,
        "lot_area": property.lot_area,
        "year_built": property.year_built,
        "stories": property.stories,
        "zoning": property.zoning,
        "far": property.far,
        "built_far": property.built_far,
        "unused_far": property.unused_far,
        "assessed_value": property.assessed_value,
        "market_value": property.market_value,
        "annual_tax": property.annual_tax,
        "elevator": property.elevator,
        "parking_spaces": property.parking_spaces,
        "rent_stabilized_units": property.rent_stabilized_units,
        "created_at": property.created_at,
        "updated_at": property.updated_at,
        "deals_count": len(property.deals),
        "violations_count": len(property.violations),
        "analyses_count": len(property.analyses)
    }
    
    return PropertyResponse(**prop_dict)


@router.post("/", response_model=PropertyResponse, status_code=status.HTTP_201_CREATED)
async def create_property(
    property_data: PropertyCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new property.
    """
    # Check if property with BBL already exists
    existing = db.query(Property).filter(Property.bbl == property_data.bbl).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Property with BBL {property_data.bbl} already exists"
        )
    
    # Parse BBL to get borough, block, lot
    if len(property_data.bbl) != 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="BBL must be exactly 10 digits"
        )
    
    borough_code = int(property_data.bbl[0])
    block = int(property_data.bbl[1:6])
    lot = int(property_data.bbl[6:10])
    
    # Create property instance
    property_dict = property_data.model_dump(exclude={"geometry"})
    property_dict.update({
        "block": block,
        "lot": lot
    })
    
    property = Property(**property_dict)
    
    # Handle geometry if provided
    if property_data.geometry:
        from ..config import IS_SQLITE
        if property_data.geometry.get("type") == "Point":
            coords = property_data.geometry["coordinates"]
            wkt = f"POINT({coords[0]} {coords[1]})"
            if IS_SQLITE:
                property.geometry = wkt
            else:
                from geoalchemy2.elements import WKTElement
                property.geometry = WKTElement(wkt, srid=4326)
    
    db.add(property)
    db.commit()
    db.refresh(property)
    
    # Build response
    prop_dict = {
        "id": property.id,
        "bbl": property.bbl,
        "block": property.block,
        "lot": property.lot,
        "address": property.address,
        "borough": property.borough,
        "zip_code": property.zip_code,
        "neighborhood": property.neighborhood,
        "building_class": property.building_class,
        "property_class": property.property_class,
        "units": property.units,
        "building_area": property.building_area,
        "lot_area": property.lot_area,
        "year_built": property.year_built,
        "stories": property.stories,
        "zoning": property.zoning,
        "far": property.far,
        "built_far": property.built_far,
        "unused_far": property.unused_far,
        "assessed_value": property.assessed_value,
        "market_value": property.market_value,
        "annual_tax": property.annual_tax,
        "elevator": property.elevator,
        "parking_spaces": property.parking_spaces,
        "rent_stabilized_units": property.rent_stabilized_units,
        "created_at": property.created_at,
        "updated_at": property.updated_at,
        "deals_count": 0,
        "violations_count": 0,
        "analyses_count": 0
    }
    
    return PropertyResponse(**prop_dict)


@router.put("/{bbl}", response_model=PropertyResponse)
async def update_property(
    bbl: str,
    property_update: PropertyUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a property by BBL.
    """
    property = db.query(Property).filter(Property.bbl == bbl).first()
    
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    # Update fields
    update_data = property_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(property, field, value)
    
    db.commit()
    db.refresh(property)
    
    # Build response
    prop_dict = {
        "id": property.id,
        "bbl": property.bbl,
        "block": property.block,
        "lot": property.lot,
        "address": property.address,
        "borough": property.borough,
        "zip_code": property.zip_code,
        "neighborhood": property.neighborhood,
        "building_class": property.building_class,
        "property_class": property.property_class,
        "units": property.units,
        "building_area": property.building_area,
        "lot_area": property.lot_area,
        "year_built": property.year_built,
        "stories": property.stories,
        "zoning": property.zoning,
        "far": property.far,
        "built_far": property.built_far,
        "unused_far": property.unused_far,
        "assessed_value": property.assessed_value,
        "market_value": property.market_value,
        "annual_tax": property.annual_tax,
        "elevator": property.elevator,
        "parking_spaces": property.parking_spaces,
        "rent_stabilized_units": property.rent_stabilized_units,
        "created_at": property.created_at,
        "updated_at": property.updated_at,
        "deals_count": len(property.deals),
        "violations_count": len(property.violations),
        "analyses_count": len(property.analyses)
    }
    
    return PropertyResponse(**prop_dict)


@router.delete("/{bbl}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_property(bbl: str, db: Session = Depends(get_db)):
    """
    Delete a property by BBL.
    """
    property = db.query(Property).filter(Property.bbl == bbl).first()
    
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with BBL {bbl} not found"
        )
    
    db.delete(property)
    db.commit()


@router.post("/search", response_model=PropertyListResponse)
async def search_properties(
    search_params: PropertySearch,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Advanced property search with multiple filters.
    """
    query = db.query(Property)
    
    # Apply search filters
    if search_params.borough:
        query = query.filter(Property.borough == search_params.borough)
    
    if search_params.neighborhood:
        query = query.filter(Property.neighborhood.ilike(f"%{search_params.neighborhood}%"))
    
    if search_params.zoning:
        query = query.filter(Property.zoning.ilike(f"%{search_params.zoning}%"))
    
    if search_params.min_units:
        query = query.filter(Property.units >= search_params.min_units)
    
    if search_params.max_units:
        query = query.filter(Property.units <= search_params.max_units)
    
    if search_params.min_year_built:
        query = query.filter(Property.year_built >= search_params.min_year_built)
    
    if search_params.max_year_built:
        query = query.filter(Property.year_built <= search_params.max_year_built)
    
    if search_params.has_elevator is not None:
        query = query.filter(Property.elevator == search_params.has_elevator)
    
    if search_params.has_parking is not None:
        if search_params.has_parking:
            query = query.filter(Property.parking_spaces > 0)
        else:
            query = query.filter(
                or_(Property.parking_spaces == 0, Property.parking_spaces.is_(None))
            )
    
    # Cap rate filters (join with analyses)
    if search_params.min_cap_rate or search_params.max_cap_rate:
        query = query.join(FinancialAnalysis)
        if search_params.min_cap_rate:
            query = query.filter(FinancialAnalysis.cap_rate >= search_params.min_cap_rate)
        if search_params.max_cap_rate:
            query = query.filter(FinancialAnalysis.cap_rate <= search_params.max_cap_rate)
    
    # Get total and apply pagination
    total = query.count()
    offset = (page - 1) * size
    properties = query.offset(offset).limit(size).all()
    
    # Build response
    property_responses = []
    for prop in properties:
        prop_dict = {
            "id": prop.id,
            "bbl": prop.bbl,
            "block": prop.block,
            "lot": prop.lot,
            "address": prop.address,
            "borough": prop.borough,
            "zip_code": prop.zip_code,
            "neighborhood": prop.neighborhood,
            "building_class": prop.building_class,
            "property_class": prop.property_class,
            "units": prop.units,
            "building_area": prop.building_area,
            "lot_area": prop.lot_area,
            "year_built": prop.year_built,
            "stories": prop.stories,
            "zoning": prop.zoning,
            "far": prop.far,
            "built_far": prop.built_far,
            "unused_far": prop.unused_far,
            "assessed_value": prop.assessed_value,
            "market_value": prop.market_value,
            "annual_tax": prop.annual_tax,
            "elevator": prop.elevator,
            "parking_spaces": prop.parking_spaces,
            "rent_stabilized_units": prop.rent_stabilized_units,
            "created_at": prop.created_at,
            "updated_at": prop.updated_at,
            "deals_count": len(prop.deals),
            "violations_count": len(prop.violations),
            "analyses_count": len(prop.analyses)
        }
        property_responses.append(PropertyResponse(**prop_dict))
    
    total_pages = (total + size - 1) // size
    
    return PropertyListResponse(
        properties=property_responses,
        total=total,
        page=page,
        size=size,
        total_pages=total_pages
    )


@router.get("/heatmap", response_model=dict)
async def get_property_heatmap(
    bbox: Optional[str] = Query(None, description="Bounding box: minLon,minLat,maxLon,maxLat"),
    min_score: Optional[int] = Query(None, ge=0, le=100, description="Minimum deal score"),
    db: Session = Depends(get_db)
):
    """
    Get property heatmap data as GeoJSON.
    Returns properties with scores and geographic coordinates.
    """
    # Base query with spatial and analysis data
    query = db.query(Property).join(FinancialAnalysis, isouter=True)
    
    # Apply bounding box filter if provided
    if bbox:
        try:
            min_lon, min_lat, max_lon, max_lat = map(float, bbox.split(','))
            # Use PostGIS ST_MakeEnvelope for spatial filtering
            # This is a simplified version - would need proper PostGIS integration
            pass  # Implement spatial filtering here
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid bounding box format. Use: minLon,minLat,maxLon,maxLat"
            )
    
    # Filter by minimum score
    if min_score is not None:
        query = query.filter(FinancialAnalysis.deal_score >= min_score)
    
    # Only include properties with geometry
    query = query.filter(Property.geometry.isnot(None))
    
    properties = query.limit(1000).all()  # Limit for performance
    
    # Build GeoJSON features
    features = []
    for prop in properties:
        if not prop.geometry:
            continue
            
        # Get latest analysis
        latest_analysis = None
        if prop.analyses:
            latest_analysis = max(prop.analyses, key=lambda a: a.created_at)
        
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [0, 0]  # Would extract from PostGIS geometry
            },
            "properties": {
                "bbl": prop.bbl,
                "address": prop.address,
                "borough": prop.borough,
                "neighborhood": prop.neighborhood,
                "units": prop.units,
                "score": latest_analysis.deal_score if latest_analysis else None,
                "cap_rate": float(latest_analysis.cap_rate) if latest_analysis and latest_analysis.cap_rate else None,
                "estimated_value": latest_analysis.estimated_value if latest_analysis else None,
                "spread": float(latest_analysis.spread) if latest_analysis and latest_analysis.spread else None
            }
        }
        features.append(feature)
    
    return {
        "type": "FeatureCollection",
        "features": features
    }