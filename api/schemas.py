"""
Pydantic schemas for request/response validation and serialization.
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Optional, Dict, Any, List
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict
# from geojson import Point  # Not needed for schemas

from .models import Borough, DealType, PropertyClass, ViolationType
from .models import AgentStatus as AgentStatusEnum


class PropertyBase(BaseModel):
    """Base property schema."""
    bbl: str = Field(..., description="NYC Borough-Block-Lot identifier")
    address: str = Field(..., description="Property address")
    borough: Borough = Field(..., description="NYC borough")
    zip_code: Optional[str] = Field(None, description="ZIP code")
    neighborhood: Optional[str] = Field(None, description="Neighborhood name")
    
    # Building characteristics
    building_class: Optional[str] = Field(None, description="NYC building class")
    property_class: Optional[PropertyClass] = Field(None, description="NYC tax class")
    units: Optional[int] = Field(None, ge=0, description="Number of units")
    building_area: Optional[int] = Field(None, ge=0, description="Building area (sqft)")
    lot_area: Optional[int] = Field(None, ge=0, description="Lot area (sqft)")
    year_built: Optional[int] = Field(None, ge=1800, le=2030, description="Year built")
    stories: Optional[int] = Field(None, ge=0, description="Number of stories")
    
    # Zoning
    zoning: Optional[str] = Field(None, description="Zoning district")
    far: Optional[Decimal] = Field(None, ge=0, description="Floor Area Ratio")
    built_far: Optional[Decimal] = Field(None, ge=0, description="Built FAR")
    unused_far: Optional[Decimal] = Field(None, ge=0, description="Unused FAR")
    
    # Assessment
    assessed_value: Optional[int] = Field(None, ge=0, description="Assessed value")
    market_value: Optional[int] = Field(None, ge=0, description="Market value")
    annual_tax: Optional[Decimal] = Field(None, ge=0, description="Annual tax")
    
    # Features
    elevator: Optional[bool] = Field(None, description="Has elevator")
    parking_spaces: Optional[int] = Field(None, ge=0, description="Parking spaces")
    rent_stabilized_units: Optional[int] = Field(None, ge=0, description="Rent stabilized units")


class PropertyCreate(PropertyBase):
    """Schema for creating properties."""
    geometry: Optional[Dict[str, Any]] = Field(None, description="GeoJSON point geometry")


class PropertyUpdate(BaseModel):
    """Schema for updating properties."""
    address: Optional[str] = None
    neighborhood: Optional[str] = None
    zip_code: Optional[str] = None
    units: Optional[int] = Field(None, ge=0)
    building_area: Optional[int] = Field(None, ge=0)
    year_built: Optional[int] = Field(None, ge=1800, le=2030)
    stories: Optional[int] = Field(None, ge=0)
    zoning: Optional[str] = None
    elevator: Optional[bool] = None
    parking_spaces: Optional[int] = Field(None, ge=0)


class PropertyResponse(PropertyBase):
    """Schema for property responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    block: int
    lot: int
    geometry: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    
    # Related data counts
    deals_count: Optional[int] = Field(None, description="Number of deals")
    violations_count: Optional[int] = Field(None, description="Number of violations")
    analyses_count: Optional[int] = Field(None, description="Number of analyses")


class PropertyListResponse(BaseModel):
    """Schema for property list responses."""
    properties: List[PropertyResponse]
    total: int
    page: int
    size: int
    total_pages: int


class PropertySearch(BaseModel):
    """Schema for property search parameters."""
    borough: Optional[Borough] = None
    neighborhood: Optional[str] = None
    zoning: Optional[str] = None
    min_units: Optional[int] = Field(None, ge=1)
    max_units: Optional[int] = Field(None, ge=1)
    min_price: Optional[int] = Field(None, ge=0)
    max_price: Optional[int] = Field(None, ge=0)
    min_year_built: Optional[int] = Field(None, ge=1800)
    max_year_built: Optional[int] = Field(None, le=2030)
    has_elevator: Optional[bool] = None
    has_parking: Optional[bool] = None
    min_cap_rate: Optional[Decimal] = Field(None, ge=0, le=1)
    max_cap_rate: Optional[Decimal] = Field(None, ge=0, le=1)


class DealBase(BaseModel):
    """Base deal schema."""
    deal_type: DealType = Field(..., description="Type of deal")
    price: Optional[int] = Field(None, ge=0, description="Deal price")
    price_per_unit: Optional[Decimal] = Field(None, ge=0, description="Price per unit")
    price_per_sqft: Optional[Decimal] = Field(None, ge=0, description="Price per sqft")
    deal_date: Optional[date] = Field(None, description="Deal date")
    recording_date: Optional[date] = Field(None, description="Recording date")
    seller: Optional[str] = Field(None, description="Seller name")
    buyer: Optional[str] = Field(None, description="Buyer name")
    source: str = Field(..., description="Data source")
    source_url: Optional[str] = Field(None, description="Source URL")


class DealCreate(DealBase):
    """Schema for creating deals."""
    property_id: UUID = Field(..., description="Property ID")
    document_id: Optional[str] = Field(None, description="Document ID")
    deal_data: Optional[Dict[str, Any]] = Field(None, description="Additional deal data")


class DealResponse(DealBase):
    """Schema for deal responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    property_id: UUID
    document_id: Optional[str] = None
    deal_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    # Property summary
    property: Optional[PropertyResponse] = None


class AnalysisBase(BaseModel):
    """Base financial analysis schema."""
    gross_rent: Optional[int] = Field(None, ge=0, description="Gross rent")
    effective_gross_income: Optional[int] = Field(None, ge=0, description="EGI")
    net_operating_income: Optional[int] = Field(None, description="NOI")
    cap_rate: Optional[Decimal] = Field(None, ge=0, le=1, description="Cap rate")
    estimated_value: Optional[int] = Field(None, ge=0, description="Estimated value")
    grm: Optional[Decimal] = Field(None, ge=0, description="Gross rent multiplier")
    deal_score: Optional[int] = Field(None, ge=0, le=100, description="Deal score")
    risk_score: Optional[int] = Field(None, ge=0, le=100, description="Risk score")
    strategy_type: Optional[str] = Field(None, description="Investment strategy")
    hold_period: Optional[int] = Field(None, ge=1, description="Hold period in years")


class AnalysisCreate(AnalysisBase):
    """Schema for creating analyses."""
    property_id: UUID = Field(..., description="Property ID")
    analyst: Optional[str] = Field(None, description="Analyst name")
    pro_forma: Optional[Dict[str, Any]] = Field(None, description="Pro forma details")
    assumptions: Optional[Dict[str, Any]] = Field(None, description="Analysis assumptions")


class AnalysisResponse(AnalysisBase):
    """Schema for analysis responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    property_id: UUID
    cash_on_cash: Optional[Decimal] = None
    irr: Optional[Decimal] = None
    equity_multiple: Optional[Decimal] = None
    spread: Optional[Decimal] = None
    upside_potential: Optional[Decimal] = None
    analyst: Optional[str] = None
    analysis_date: date
    version: int
    created_at: datetime
    
    property: Optional[PropertyResponse] = None


class ProFormaResponse(BaseModel):
    """Schema for detailed pro forma response."""
    property_id: UUID
    pro_forma: Dict[str, Any] = Field(..., description="Detailed pro forma")
    assumptions: Dict[str, Any] = Field(..., description="Analysis assumptions")
    analysis_date: date
    version: int


class ViolationBase(BaseModel):
    """Base violation schema."""
    violation_type: ViolationType = Field(..., description="Violation type")
    violation_id: str = Field(..., description="Violation ID")
    description: Optional[str] = Field(None, description="Violation description")
    severity: Optional[str] = Field(None, description="Severity level")
    status: Optional[str] = Field(None, description="Current status")
    issue_date: Optional[date] = Field(None, description="Issue date")
    cure_date: Optional[date] = Field(None, description="Cure date")
    penalty: Optional[Decimal] = Field(None, ge=0, description="Penalty amount")
    estimated_cure_cost: Optional[Decimal] = Field(None, ge=0, description="Cure cost")


class ViolationCreate(ViolationBase):
    """Schema for creating violations."""
    property_id: UUID = Field(..., description="Property ID")
    violation_data: Optional[Dict[str, Any]] = Field(None, description="Additional data")


class ViolationResponse(ViolationBase):
    """Schema for violation responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    property_id: UUID
    violation_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    property: Optional[PropertyResponse] = None


class AgentJobBase(BaseModel):
    """Base agent job schema."""
    agent_name: str = Field(..., description="Agent name")
    job_type: str = Field(..., description="Job type")
    target_id: Optional[str] = Field(None, description="Target ID")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Job parameters")


class AgentJobCreate(AgentJobBase):
    """Schema for creating agent jobs."""
    pass


class AgentJobResponse(AgentJobBase):
    """Schema for agent job responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    status: AgentStatusEnum
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    records_processed: Optional[int] = None
    records_created: Optional[int] = None
    records_updated: Optional[int] = None
    errors: Optional[int] = None
    result: Optional[Dict[str, Any]] = None
    error_log: Optional[Dict[str, Any]] = None
    created_at: datetime


class AgentStatus(BaseModel):
    """Schema for agent status responses."""
    agent_name: str
    status: str
    active_jobs: int
    completed_jobs_24h: int
    last_activity: Optional[datetime] = None


class StrategyList(BaseModel):
    """Schema for listing available strategies."""
    strategies: List[str] = Field(..., description="Available investment strategies")


class MarketStats(BaseModel):
    """Schema for market statistics."""
    total_properties: int
    total_deals: int
    total_analyses: int
    avg_cap_rate: Optional[Decimal] = None
    median_price_per_unit: Optional[int] = None
    median_price_per_sqft: Optional[Decimal] = None
    deal_volume_30d: int
    updated_at: datetime


class OverviewStats(BaseModel):
    """Schema for overview statistics."""
    properties: int
    deals: int
    analyses: int
    violations: int
    active_jobs: int
    last_updated: datetime


class HeatmapProperty(BaseModel):
    """Schema for heatmap property data."""
    bbl: str
    geometry: Dict[str, Any]  # GeoJSON geometry
    score: Optional[int] = None
    spread: Optional[Decimal] = None
    cap_rate: Optional[Decimal] = None
    estimated_value: Optional[int] = None
    deal_type: Optional[str] = None


class HeatmapResponse(BaseModel):
    """Schema for heatmap GeoJSON response."""
    type: str = "FeatureCollection"
    features: List[Dict[str, Any]]  # GeoJSON features


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow)