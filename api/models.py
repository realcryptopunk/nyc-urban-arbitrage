"""
SQLAlchemy models for NYC Urban Arbitrage platform.
Supports both PostGIS (production) and SQLite (development).
"""

from datetime import datetime, date
from decimal import Decimal
from enum import Enum
from typing import Optional

from sqlalchemy import (
    BigInteger, Boolean, Column, Date, DateTime,
    ForeignKey, Integer, Numeric, String, Text, JSON
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
import uuid

from .config import IS_SQLITE
from .database import Base

# Conditional PostGIS support
if not IS_SQLITE:
    from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
    from geoalchemy2 import Geography, Geometry
else:
    PG_UUID = None
    JSONB = None


# ---------- helpers ----------

def _uuid_column(**kwargs):
    """UUID primary key that works on both SQLite and PostgreSQL."""
    if IS_SQLITE:
        return mapped_column(String(36), primary_key=kwargs.get("primary_key", False),
                             default=lambda: str(uuid.uuid4()))
    else:
        return mapped_column(PG_UUID(as_uuid=True), primary_key=kwargs.get("primary_key", False),
                             default=uuid.uuid4)


def _uuid_fk(fk, **kwargs):
    if IS_SQLITE:
        return mapped_column(String(36), ForeignKey(fk), **kwargs)
    else:
        return mapped_column(ForeignKey(fk), **kwargs)


def _json_column(**kwargs):
    """JSONB on Postgres, JSON on SQLite."""
    if IS_SQLITE:
        return mapped_column(JSON, **kwargs)
    else:
        return mapped_column(JSONB, **kwargs)


def _geo_column(geometry_type="POINT", srid=4326):
    """Geography column on Postgres, nullable String (WKT) on SQLite."""
    if IS_SQLITE:
        return mapped_column(String(500), nullable=True)
    else:
        return mapped_column(Geography(geometry_type=geometry_type, srid=srid), nullable=True)


# ---------- enums ----------

class Borough(str, Enum):
    MANHATTAN = "Manhattan"
    BROOKLYN = "Brooklyn"
    QUEENS = "Queens"
    BRONX = "Bronx"
    STATEN_ISLAND = "Staten Island"


class DealType(str, Enum):
    SALE = "sale"
    LISTING = "listing"
    FILING = "filing"
    FORECLOSURE = "foreclosure"
    AUCTION = "auction"


class PropertyClass(str, Enum):
    CLASS_1 = "1"
    CLASS_2 = "2"
    CLASS_2A = "2a"
    CLASS_2B = "2b"
    CLASS_2C = "2c"
    CLASS_4 = "4"


class ViolationType(str, Enum):
    HPD = "hpd"
    DOB = "dob"
    ECB = "ecb"


class AgentStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# ---------- models ----------

class Property(Base):
    __tablename__ = "properties"

    id = _uuid_column(primary_key=True)

    bbl: Mapped[str] = mapped_column(String(10), unique=True, index=True, nullable=False)
    block: Mapped[int] = mapped_column(Integer, nullable=False)
    lot: Mapped[int] = mapped_column(Integer, nullable=False)

    address: Mapped[str] = mapped_column(String(255), nullable=False)
    borough: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    zip_code: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    neighborhood: Mapped[Optional[str]] = mapped_column(String(100), index=True, nullable=True)

    geometry = _geo_column("POINT", 4326)

    building_class: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    property_class: Mapped[Optional[str]] = mapped_column(String(2), nullable=True)
    units: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    building_area: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    lot_area: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    year_built: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    stories: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    zoning: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    far = mapped_column(Numeric(5, 2), nullable=True)
    built_far = mapped_column(Numeric(5, 2), nullable=True)
    unused_far = mapped_column(Numeric(5, 2), nullable=True)

    assessed_value: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    market_value: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    annual_tax = mapped_column(Numeric(10, 2), nullable=True)

    elevator: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    parking_spaces: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rent_stabilized_units: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    deals = relationship("Deal", back_populates="property")
    analyses = relationship("FinancialAnalysis", back_populates="property")
    violations = relationship("Violation", back_populates="property")
    vision_analyses = relationship("VisionAnalysis", back_populates="property")


class Deal(Base):
    __tablename__ = "deals"

    id = _uuid_column(primary_key=True)
    property_id = _uuid_fk("properties.id", nullable=False, index=True)

    deal_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    price: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    price_per_unit = mapped_column(Numeric(12, 2), nullable=True)
    price_per_sqft = mapped_column(Numeric(8, 2), nullable=True)

    deal_date: Mapped[Optional[date]] = mapped_column(Date, index=True, nullable=True)
    recording_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    document_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    seller: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    buyer: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    source: Mapped[str] = mapped_column(String(50), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    deal_data = _json_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    property = relationship("Property", back_populates="deals")


class FinancialAnalysis(Base):
    __tablename__ = "financial_analyses"

    id = _uuid_column(primary_key=True)
    property_id = _uuid_fk("properties.id", nullable=False, index=True)

    gross_rent: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    effective_gross_income: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    net_operating_income: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    cap_rate = mapped_column(Numeric(5, 4), nullable=True)
    estimated_value: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    grm = mapped_column(Numeric(6, 2), nullable=True)

    cash_on_cash = mapped_column(Numeric(5, 4), nullable=True)
    irr = mapped_column(Numeric(5, 4), nullable=True)
    equity_multiple = mapped_column(Numeric(4, 2), nullable=True)

    deal_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    risk_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    spread = mapped_column(Numeric(8, 2), nullable=True)
    upside_potential = mapped_column(Numeric(5, 4), nullable=True)

    strategy_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    hold_period: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    pro_forma = _json_column(nullable=True)
    assumptions = _json_column(nullable=True)

    analyst: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    analysis_date: Mapped[date] = mapped_column(Date, default=date.today)
    version: Mapped[int] = mapped_column(Integer, default=1)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    property = relationship("Property", back_populates="analyses")


class Violation(Base):
    __tablename__ = "violations"

    id = _uuid_column(primary_key=True)
    property_id = _uuid_fk("properties.id", nullable=False, index=True)

    violation_type: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    violation_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    severity: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    issue_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    cure_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    penalty = mapped_column(Numeric(10, 2), nullable=True)
    estimated_cure_cost = mapped_column(Numeric(10, 2), nullable=True)

    violation_data = _json_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    property = relationship("Property", back_populates="violations")


class VisionAnalysis(Base):
    __tablename__ = "vision_analyses"

    id = _uuid_column(primary_key=True)
    property_id = _uuid_fk("properties.id", nullable=False, index=True)

    condition_grade: Mapped[Optional[str]] = mapped_column(String(1), nullable=True)
    condition_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    renovation_cost_low: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    renovation_cost_high: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    renovation_cost_estimate: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    facade_condition: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    windows_condition: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    entrance_condition: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    street_view_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    analysis_data = _json_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    property = relationship("Property", back_populates="vision_analyses")


class AgentJob(Base):
    __tablename__ = "agent_jobs"

    id = _uuid_column(primary_key=True)

    agent_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    job_type: Mapped[str] = mapped_column(String(50), nullable=False)

    target_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    parameters = _json_column(nullable=True)

    status: Mapped[str] = mapped_column(String(20), nullable=False, default=AgentStatus.PENDING, index=True)

    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    records_processed: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    records_created: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    records_updated: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    errors: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    result = _json_column(nullable=True)
    error_log = _json_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Neighborhood(Base):
    __tablename__ = "neighborhoods"

    id = _uuid_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    borough: Mapped[str] = mapped_column(String(20), nullable=False, index=True)

    geometry = _geo_column("MULTIPOLYGON", 4326)

    median_rent_1br: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    median_rent_2br: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    median_sale_price_per_sqft = mapped_column(Numeric(8, 2), nullable=True)

    typical_cap_rate = mapped_column(Numeric(5, 4), nullable=True)
    vacancy_rate = mapped_column(Numeric(5, 4), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
