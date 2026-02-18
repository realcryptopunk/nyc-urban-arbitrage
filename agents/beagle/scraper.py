"""
Beagle data scraper orchestrator.
Coordinates all NYC Open Data collection agents.
"""

from typing import Dict, Any, Optional
import asyncio
from sqlalchemy.orm import Session

from ..base import BaseAgent
from .pluto import PlutoLoader
from .acris import AcrisScraper
from .dob import DobScraper
from .hpd import HpdScraper
from .geocoder import Geocoder


class BeagleScraper(BaseAgent):
    """
    Main scraper orchestrator that coordinates all data collection agents.
    """
    
    def __init__(self, db: Session):
        super().__init__(db)
        
        # Initialize sub-agents
        self.pluto_loader = PlutoLoader(db)
        self.acris_scraper = AcrisScraper(db)
        self.dob_scraper = DobScraper(db)
        self.hpd_scraper = HpdScraper(db)
        self.geocoder = Geocoder(db)
    
    async def run_job(self, job) -> Dict[str, Any]:
        """Execute scraping job based on job type."""
        
        if job.job_type == "pluto_load":
            return await self.pluto_loader.run_job(job)
        
        elif job.job_type == "acris_scrape":
            return await self.acris_scraper.run_job(job)
        
        elif job.job_type == "dob_violations":
            return await self.dob_scraper.run_job(job)
        
        elif job.job_type == "hpd_violations":
            return await self.hpd_scraper.run_job(job)
        
        elif job.job_type == "geocode":
            return await self.geocoder.run_job(job)
        
        elif job.job_type == "full_refresh":
            return await self.full_data_refresh(job)
        
        else:
            raise ValueError(f"Unknown job type: {job.job_type}")
    
    async def full_data_refresh(self, job) -> Dict[str, Any]:
        """
        Run a full data refresh across all sources.
        Orchestrates multiple scraping jobs in sequence.
        """
        total_processed = 0
        total_created = 0
        total_updated = 0
        total_errors = 0
        
        results = {}
        
        try:
            # 1. Load PLUTO data (foundation)
            self.log_info("Starting PLUTO data load...")
            pluto_result = await self.pluto_loader.load_pluto_data()
            results["pluto"] = pluto_result
            total_processed += pluto_result.get("records_processed", 0)
            total_created += pluto_result.get("records_created", 0)
            total_updated += pluto_result.get("records_updated", 0)
            total_errors += pluto_result.get("errors", 0)
            
            # 2. Scrape ACRIS recent filings
            self.log_info("Starting ACRIS scraping...")
            acris_result = await self.acris_scraper.scrape_recent_filings()
            results["acris"] = acris_result
            total_processed += acris_result.get("records_processed", 0)
            total_created += acris_result.get("records_created", 0)
            total_updated += acris_result.get("records_updated", 0)
            total_errors += acris_result.get("errors", 0)
            
            # 3. Scrape DOB violations
            self.log_info("Starting DOB violations scraping...")
            dob_result = await self.dob_scraper.scrape_violations()
            results["dob"] = dob_result
            total_processed += dob_result.get("records_processed", 0)
            total_created += dob_result.get("records_created", 0)
            total_updated += dob_result.get("records_updated", 0)
            total_errors += dob_result.get("errors", 0)
            
            # 4. Scrape HPD violations
            self.log_info("Starting HPD violations scraping...")
            hpd_result = await self.hpd_scraper.scrape_violations()
            results["hpd"] = hpd_result
            total_processed += hpd_result.get("records_processed", 0)
            total_created += hpd_result.get("records_created", 0)
            total_updated += hpd_result.get("records_updated", 0)
            total_errors += hpd_result.get("errors", 0)
            
            self.log_info(f"Full refresh completed: {total_processed} processed, {total_created} created, {total_errors} errors")
            
            return self.create_result(
                records_processed=total_processed,
                records_created=total_created,
                records_updated=total_updated,
                errors=total_errors,
                details=results
            )
            
        except Exception as e:
            self.log_error(f"Full refresh failed: {e}", exc_info=True)
            return self.create_result(
                errors=total_errors + 1,
                error_detail=str(e),
                partial_results=results
            )