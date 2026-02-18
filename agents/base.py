"""
Base agent class for data collection and analysis agents.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from uuid import UUID
import logging
from datetime import datetime

from sqlalchemy.orm import Session


class BaseAgent(ABC):
    """Base class for all agents in the system."""
    
    def __init__(self, db: Session):
        """Initialize agent with database session."""
        self.db = db
        self.logger = logging.getLogger(f"agents.{self.__class__.__name__.lower()}")
    
    @abstractmethod
    async def run_job(self, job) -> Dict[str, Any]:
        """
        Execute a job and return results.
        
        Args:
            job: AgentJob instance with job parameters
            
        Returns:
            Dictionary with job results including:
            - records_processed: int
            - records_created: int 
            - records_updated: int
            - errors: int
            - data: Any additional result data
        """
        pass
    
    def log_info(self, message: str):
        """Log info message."""
        self.logger.info(message)
    
    def log_error(self, message: str, exc_info: bool = False):
        """Log error message."""
        self.logger.error(message, exc_info=exc_info)
    
    def log_warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    async def validate_job_parameters(self, job) -> bool:
        """
        Validate job parameters before execution.
        
        Args:
            job: AgentJob instance
            
        Returns:
            True if parameters are valid, False otherwise
        """
        return True
    
    def create_result(
        self,
        records_processed: int = 0,
        records_created: int = 0,
        records_updated: int = 0,
        errors: int = 0,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create standardized result dictionary.
        
        Args:
            records_processed: Number of records processed
            records_created: Number of records created
            records_updated: Number of records updated
            errors: Number of errors encountered
            **kwargs: Additional result data
            
        Returns:
            Result dictionary
        """
        result = {
            "records_processed": records_processed,
            "records_created": records_created,
            "records_updated": records_updated,
            "errors": errors,
            "completed_at": datetime.utcnow().isoformat()
        }
        
        # Add any additional data
        result.update(kwargs)
        
        return result