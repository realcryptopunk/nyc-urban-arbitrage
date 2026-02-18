"""
HPD (Housing Preservation & Development) violations scraper.
"""

import asyncio
from typing import Dict, Any, Optional
import httpx
from datetime import datetime, date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy import and_

from ...api.models import Property, Violation, ViolationType
from ..base import BaseAgent


class HpdScraper(BaseAgent):
    """HPD violations scraper."""
    
    BASE_URL = "https://data.cityofnewyork.us/resource"
    VIOLATIONS_ENDPOINT = "wvxf-dwi5.json"
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    async def run_job(self, job) -> Dict[str, Any]:
        """Execute HPD scraping job."""
        days_back = job.parameters.get("days_back", 90) if job.parameters else 90
        return await self.scrape_violations(days_back)
    
    async def scrape_violations(self, days_back: int = 90) -> Dict[str, Any]:
        """Scrape HPD violations."""
        cutoff_date = date.today() - timedelta(days=days_back)
        
        processed = 0
        created = 0
        errors = 0
        
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                url = f"{self.BASE_URL}/{self.VIOLATIONS_ENDPOINT}"
                params = {
                    "$where": f"inspectiondate >= '{cutoff_date.isoformat()}'",
                    "$limit": 10000,
                    "$order": "inspectiondate DESC"
                }
                
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                violations_data = response.json()
                
                for record in violations_data:
                    try:
                        violation_data = self._parse_violation_record(record)
                        if violation_data:
                            property = self.db.query(Property).filter(
                                Property.bbl == violation_data["bbl"]
                            ).first()
                            
                            if property:
                                existing = self.db.query(Violation).filter(
                                    and_(
                                        Violation.property_id == property.id,
                                        Violation.violation_id == violation_data["violation_id"]
                                    )
                                ).first()
                                
                                if not existing:
                                    violation = Violation(
                                        property_id=property.id,
                                        violation_type=ViolationType.HPD,
                                        violation_id=violation_data["violation_id"],
                                        description=violation_data.get("description"),
                                        severity=violation_data.get("severity"),
                                        status=violation_data.get("status"),
                                        issue_date=violation_data.get("issue_date"),
                                        violation_data=record
                                    )
                                    self.db.add(violation)
                                    created += 1
                        
                        processed += 1
                        
                        if processed % 100 == 0:
                            self.db.commit()
                    
                    except Exception as e:
                        self.log_error(f"Error processing HPD violation: {e}")
                        errors += 1
                
                self.db.commit()
        
        except Exception as e:
            self.log_error(f"HPD scraping failed: {e}")
            errors += 1
        
        return {"processed": processed, "created": created, "errors": errors}
    
    def _parse_violation_record(self, record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse HPD violation record."""
        try:
            bbl = record.get("bbl")
            violation_id = record.get("violationid")
            
            if not bbl or not violation_id:
                return None
            
            issue_date = None
            if record.get("inspectiondate"):
                try:
                    issue_date = datetime.strptime(record["inspectiondate"][:10], "%Y-%m-%d").date()
                except ValueError:
                    pass
            
            return {
                "bbl": str(bbl).zfill(10),
                "violation_id": str(violation_id),
                "description": record.get("violationdescription"),
                "severity": record.get("class"),
                "status": record.get("currentstatus"),
                "issue_date": issue_date
            }
        
        except Exception:
            return None