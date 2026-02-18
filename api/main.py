"""
FastAPI application for NYC Urban Arbitrage platform.
Real estate investment analysis and deal finding system.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import sys
from datetime import datetime

from .config import settings
from .database import create_tables, health_check, redis_health_check
from .schemas import ErrorResponse
from .routers import properties, deals, analyses, violations, agents


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("nyc_urban_arbitrage.log")
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting NYC Urban Arbitrage API...")
    
    try:
        # Create database tables if they don't exist
        create_tables()
        logger.info("Database tables initialized")
        
        # Auto-seed if DB is empty (dev mode)
        try:
            from .database import get_session
            from .models import Property
            _sess = get_session()
            if _sess.query(Property).count() == 0:
                logger.info("Empty database detected — running seed_data...")
                _sess.close()
                import importlib, sys as _sys
                # Allow seed_data.py at project root
                import os
                _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                if _root not in _sys.path:
                    _sys.path.insert(0, _root)
                import seed_data
                seed_data.seed()
                logger.info("Seed data loaded")
            else:
                _sess.close()
        except Exception as _e:
            logger.warning(f"Auto-seed skipped: {_e}")
        
        # Verify database connection
        if not health_check():
            logger.error("Database health check failed")
            raise RuntimeError("Database connection failed")
        
        # Verify Redis connection (optional)
        if redis_health_check():
            logger.info("Redis connection established")
        else:
            logger.warning("Redis connection not available - some features may be disabled")
        
        logger.info("NYC Urban Arbitrage API started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down NYC Urban Arbitrage API...")


# Create FastAPI app
app = FastAPI(
    title="NYC Urban Arbitrage API",
    description="""
    Real Estate Investment Analysis Platform for New York City.
    
    This API provides comprehensive property data, financial analysis, 
    and investment opportunity identification for NYC real estate.
    
    ## Features
    
    * **Property Data**: PLUTO-based property database with spatial queries
    * **Deal Tracking**: ACRIS filings, sales, foreclosures, and listings
    * **Financial Analysis**: Automated underwriting with multiple strategies
    * **Violation Data**: DOB and HPD violation tracking with cost estimates
    * **Agent System**: Automated data collection and analysis agents
    * **Market Intelligence**: Neighborhood analysis and trend identification
    
    ## Investment Strategies
    
    * **BRRRR**: Buy, Rehab, Rent, Refinance, Repeat
    * **Development**: FAR arbitrage and new construction
    * **Distressed**: Foreclosures and tax liens
    * **Value-Add**: Multifamily improvements and optimization
    * **Wholesale**: Assignment and quick flips
    """,
    version="1.0.0",
    contact={
        "name": "NYC Urban Arbitrage",
        "email": "admin@nycurbanarbitrage.com"
    },
    license_info={
        "name": "Proprietary",
    },
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)


# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if not settings.debug:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "*.nycurbanarbitrage.com"]
    )


# Global exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Custom HTTP exception handler."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "timestamp": datetime.utcnow().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Global exception handler for unhandled exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error" if not settings.debug else str(exc),
            "timestamp": datetime.utcnow().isoformat()
        }
    )


# Health check endpoints
@app.get("/health", tags=["Health"])
async def health_endpoint():
    """Health check endpoint."""
    db_healthy = health_check()
    redis_healthy = redis_health_check()
    
    if not db_healthy:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed"
        )
    
    return {
        "status": "healthy",
        "database": "connected" if db_healthy else "disconnected",
        "redis": "connected" if redis_healthy else "disconnected",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/", tags=["Root"])
async def root():
    """API root endpoint."""
    return {
        "name": "NYC Urban Arbitrage API",
        "version": "1.0.0",
        "description": "Real Estate Investment Analysis Platform",
        "docs_url": "/docs" if settings.debug else "Contact admin for documentation",
        "timestamp": datetime.utcnow().isoformat()
    }


# API version endpoint
@app.get("/api/version", tags=["Info"])
async def version():
    """Get API version information."""
    return {
        "version": "1.0.0",
        "build_date": "2026-02-16",
        "python_version": sys.version,
        "debug_mode": settings.debug
    }


# Include routers
app.include_router(
    properties.router,
    prefix="/api/properties",
    tags=["Properties"]
)

app.include_router(
    deals.router,
    prefix="/api/deals",
    tags=["Deals"]
)

app.include_router(
    analyses.router,
    prefix="/api/analyses",
    tags=["Analyses"]
)

app.include_router(
    violations.router,
    prefix="/api/violations",
    tags=["Violations"]
)

app.include_router(
    agents.router,
    prefix="/api/agents",
    tags=["Agents"]
)


# Add stats router
@app.get("/api/stats/overview", tags=["Stats"])
async def get_overview_stats():
    """Get overview statistics."""
    from .database import get_db
    from .models import Property, Deal, FinancialAnalysis, Violation, AgentJob
    from sqlalchemy import func
    
    db = next(get_db())
    
    try:
        # Get counts
        properties_count = db.query(Property).count()
        deals_count = db.query(Deal).count()
        analyses_count = db.query(FinancialAnalysis).count()
        violations_count = db.query(Violation).count()
        active_jobs = db.query(AgentJob).filter(
            AgentJob.status.in_(["pending", "running"])
        ).count()
        
        return {
            "properties": properties_count,
            "deals": deals_count,
            "analyses": analyses_count,
            "violations": violations_count,
            "active_jobs": active_jobs,
            "last_updated": datetime.utcnow()
        }
        
    finally:
        db.close()


@app.get("/api/stats/market", tags=["Stats"])
async def get_market_stats():
    """Get market-level statistics."""
    from .database import get_db
    from .models import Property, Deal, FinancialAnalysis
    from sqlalchemy import func
    import datetime as dt
    
    db = next(get_db())
    
    try:
        # Get basic counts
        total_properties = db.query(Property).count()
        total_deals = db.query(Deal).count()
        total_analyses = db.query(FinancialAnalysis).count()
        
        # Get average cap rate
        avg_cap_rate = db.query(func.avg(FinancialAnalysis.cap_rate)).scalar()
        
        # Get median price per unit from recent deals
        recent_deals = db.query(Deal.price_per_unit).filter(
            Deal.price_per_unit.isnot(None),
            Deal.deal_date >= dt.date.today() - dt.timedelta(days=365)
        ).all()
        
        median_price_per_unit = None
        if recent_deals:
            prices = sorted([d.price_per_unit for d in recent_deals if d.price_per_unit])
            if prices:
                median_price_per_unit = int(prices[len(prices) // 2])
        
        # Get recent deal volume
        deal_volume_30d = db.query(Deal).filter(
            Deal.deal_date >= dt.date.today() - dt.timedelta(days=30)
        ).count()
        
        return {
            "total_properties": total_properties,
            "total_deals": total_deals,
            "total_analyses": total_analyses,
            "avg_cap_rate": avg_cap_rate,
            "median_price_per_unit": median_price_per_unit,
            "median_price_per_sqft": None,  # Could calculate similarly
            "deal_volume_30d": deal_volume_30d,
            "updated_at": datetime.utcnow()
        }
        
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )