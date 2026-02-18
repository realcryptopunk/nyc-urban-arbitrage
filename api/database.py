"""
Database configuration and session management.
Supports SQLite (dev) and PostgreSQL+PostGIS (production).
"""

from sqlalchemy import create_engine, MetaData, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import logging

from .config import settings, IS_SQLITE

logger = logging.getLogger(__name__)

# Build engine kwargs based on backend
if IS_SQLITE:
    engine_kwargs = {
        "connect_args": {"check_same_thread": False},
        "poolclass": StaticPool,
        "echo": settings.debug,
    }
else:
    engine_kwargs = {
        "pool_pre_ping": True,
        "pool_recycle": 3600,
        "echo": settings.debug,
        "connect_args": {
            "connect_timeout": 10,
            "application_name": "nyc_urban_arbitrage"
        },
    }

engine = create_engine(settings.database_url, **engine_kwargs)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Metadata with naming conventions for constraints
metadata = MetaData(naming_convention={
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
})

# Base model class
Base = declarative_base(metadata=metadata)


def get_db():
    """Dependency function to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all tables in the database."""
    try:
        if not IS_SQLITE:
            # Enable PostGIS extension (PostgreSQL only)
            with engine.connect() as conn:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
                conn.commit()
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise


def drop_tables():
    """Drop all tables in the database (use with caution)."""
    Base.metadata.drop_all(bind=engine)
    logger.warning("All database tables dropped")


def get_engine():
    """Get the SQLAlchemy engine instance."""
    return engine


def get_session():
    """Get a new database session (for non-FastAPI usage)."""
    return SessionLocal()


def health_check() -> bool:
    """Check if database connection is healthy."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False


# Redis connection (optional)
redis_client = None
try:
    import redis
    redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    # Test connection eagerly but don't crash
    redis_client.ping()
except Exception:
    logger.warning("Redis not available - some features may be disabled")
    redis_client = None


def get_redis():
    """Get Redis client instance."""
    return redis_client


def redis_health_check() -> bool:
    """Check if Redis connection is healthy."""
    if not redis_client:
        return False
    try:
        redis_client.ping()
        return True
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        return False
