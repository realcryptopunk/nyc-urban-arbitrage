"""
Application configuration settings using Pydantic Settings.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database Configuration
    database_url: str = Field(
        default="sqlite:///./nyc_urban_arbitrage.db",
        description="Database URL (SQLite for dev, PostgreSQL+PostGIS for production)"
    )
    
    # Redis Configuration
    redis_url: str = Field(
        default="redis://localhost:6379",
        description="Redis URL for caching and task queues"
    )
    
    # NYC Open Data API
    nyc_open_data_app_token: Optional[str] = Field(
        default=None,
        description="NYC Open Data API app token for rate limit increases"
    )
    
    # External API Keys
    streeteasy_api_key: Optional[str] = Field(
        default=None,
        description="StreetEasy API key for rental comp data"
    )
    
    google_maps_api_key: Optional[str] = Field(
        default=None,
        description="Google Maps API key for geocoding and Street View"
    )
    
    # Application Settings
    secret_key: str = Field(
        default="development_secret_key_change_in_production",
        description="Secret key for session management"
    )
    
    debug: bool = Field(
        default=True,
        description="Enable debug mode"
    )
    
    log_level: str = Field(
        default="info",
        description="Logging level (debug, info, warning, error)"
    )
    
    # CORS Settings
    allowed_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        description="Allowed CORS origins"
    )
    
    # Agent Configuration
    scraper_delay_ms: int = Field(
        default=1000,
        description="Delay between scraper requests in milliseconds"
    )
    
    max_concurrent_requests: int = Field(
        default=10,
        description="Maximum concurrent HTTP requests for scrapers"
    )
    
    # NYC-Specific Settings
    nyc_boroughs: list[str] = Field(
        default=["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"],
        description="NYC borough names for data validation"
    )
    
    # Market Data Settings
    default_vacancy_rate: float = Field(
        default=0.05,
        description="Default vacancy rate assumption for underwriting"
    )
    
    default_expense_ratio: float = Field(
        default=0.45,
        description="Default expense ratio assumption for NYC properties"
    )
    
    # Email Settings (Optional)
    smtp_server: Optional[str] = Field(
        default=None,
        description="SMTP server for email notifications"
    )
    
    smtp_port: int = Field(
        default=587,
        description="SMTP server port"
    )
    
    smtp_user: Optional[str] = Field(
        default=None,
        description="SMTP username"
    )
    
    smtp_password: Optional[str] = Field(
        default=None,
        description="SMTP password"
    )
    
    @property
    def is_sqlite(self) -> bool:
        return "sqlite" in self.database_url
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()

# Convenience flag
IS_SQLITE = settings.is_sqlite
