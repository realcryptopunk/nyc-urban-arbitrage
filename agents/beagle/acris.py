"""
ACRIS scraper for NYC property transactions and filings.
Automated City Register Information System data collection.
"""

import asyncio
from typing import Dict, Any, Optional, List
import httpx
import pandas as pd
from datetime import datetime, date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from ...api.models import Property, Deal, DealType
from ..base import BaseAgent


class AcrisScraper(BaseAgent):
    """
    ACRIS data scraper for property transactions, foreclosures, and filings.
    """
    
    # NYC Open Data ACRIS endpoints
    BASE_URL = "https://data.cityofnewyork.us/resource"
    ENDPOINTS = {
        "real_property_master": "bnx9-e6tj.json",  # Master property records
        "real_property_legals": "8h5j-fqxa.json",  # Legal documents
        "property_sales": "usep-8jbt.json",        # Sales data
        "foreclosures": "yz6x-cz5y.json"          # Foreclosure actions
    }
    
    def __init__(self, db: Session):
        super().__init__(db)
        
        # Document type mappings for deal classification
        self.document_type_mapping = {
            "DEED": DealType.SALE,
            "DEED, BARGAIN AND SALE": DealType.SALE, 
            "DEED, EXECUTOR": DealType.SALE,
            "DEED, QUITCLAIM": DealType.SALE,
            "MORTGAGE": DealType.FILING,
            "ASSIGNMENT OF MORTGAGE": DealType.FILING,
            "SATISFACTION OF MORTGAGE": DealType.FILING,
            "FORECLOSURE": DealType.FORECLOSURE,
            "LIS PENDENS": DealType.FORECLOSURE,
            "FORECLOSURE DEED": DealType.FORECLOSURE
        }
    
    async def run_job(self, job) -> Dict[str, Any]:
        """Execute ACRIS scraping job."""
        days_back = job.parameters.get("days_back", 30) if job.parameters else 30
        document_types = job.parameters.get("document_types") if job.parameters else None
        
        return await self.scrape_recent_filings(days_back, document_types)
    
    async def scrape_recent_filings(
        self, 
        days_back: int = 30,
        document_types: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Scrape recent ACRIS filings.
        
        Args:
            days_back: Number of days to look back
            document_types: Specific document types to scrape
        """
        self.log_info(f"Scraping ACRIS filings from last {days_back} days...")
        
        cutoff_date = date.today() - timedelta(days=days_back)
        
        total_processed = 0
        total_created = 0
        total_updated = 0
        errors = 0
        
        results = {}
        
        try:
            # 1. Scrape sales data
            sales_result = await self._scrape_sales(cutoff_date)
            results["sales"] = sales_result
            total_processed += sales_result["processed"]
            total_created += sales_result["created"]
            errors += sales_result["errors"]
            
            # 2. Scrape foreclosure filings
            foreclosure_result = await self._scrape_foreclosures(cutoff_date)
            results["foreclosures"] = foreclosure_result
            total_processed += foreclosure_result["processed"]
            total_created += foreclosure_result["created"]
            errors += foreclosure_result["errors"]
            
            # 3. Scrape other legal documents
            legal_result = await self._scrape_legal_documents(cutoff_date, document_types)
            results["legal"] = legal_result
            total_processed += legal_result["processed"]
            total_created += legal_result["created"]
            errors += legal_result["errors"]
            
            self.log_info(f"ACRIS scraping completed: {total_processed} processed, {total_created} created, {errors} errors")
            
            return self.create_result(
                records_processed=total_processed,
                records_created=total_created,
                records_updated=total_updated,
                errors=errors,
                details=results
            )
            
        except Exception as e:
            self.log_error(f"ACRIS scraping failed: {e}", exc_info=True)
            return self.create_result(errors=errors + 1, error_detail=str(e))
    
    async def _scrape_sales(self, cutoff_date: date) -> Dict[str, int]:
        """Scrape property sales data."""
        processed = 0
        created = 0
        errors = 0
        
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                # Build query for recent sales
                url = f"{self.BASE_URL}/{self.ENDPOINTS['property_sales']}"
                params = {
                    "$where": f"sale_date >= '{cutoff_date.isoformat()}'",
                    "$limit": 10000,
                    "$order": "sale_date DESC"
                }
                
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                sales_data = response.json()
                self.log_info(f"Retrieved {len(sales_data)} sales records")
                
                for record in sales_data:
                    try:
                        deal_data = self._parse_sales_record(record)
                        if deal_data:
                            # Check if property exists
                            property = self.db.query(Property).filter(
                                Property.bbl == deal_data["bbl"]
                            ).first()
                            
                            if property:
                                # Check for existing deal
                                existing_deal = self.db.query(Deal).filter(
                                    and_(
                                        Deal.property_id == property.id,
                                        Deal.document_id == deal_data.get("document_id"),
                                        Deal.deal_type == DealType.SALE
                                    )
                                ).first()
                                
                                if not existing_deal:
                                    deal = Deal(
                                        property_id=property.id,
                                        deal_type=DealType.SALE,
                                        price=deal_data.get("price"),
                                        deal_date=deal_data.get("deal_date"),
                                        seller=deal_data.get("seller"),
                                        buyer=deal_data.get("buyer"),
                                        document_id=deal_data.get("document_id"),
                                        source="acris_sales",
                                        deal_data=record
                                    )
                                    self.db.add(deal)
                                    created += 1
                            else:
                                self.log_warning(f"Property not found for BBL: {deal_data['bbl']}")
                        
                        processed += 1
                        
                        # Commit periodically
                        if processed % 100 == 0:
                            self.db.commit()
                        
                    except Exception as e:
                        self.log_error(f"Error processing sales record: {e}")
                        errors += 1
                
                self.db.commit()
                
        except Exception as e:
            self.log_error(f"Sales scraping failed: {e}")
            errors += 1
        
        return {"processed": processed, "created": created, "errors": errors}
    
    async def _scrape_foreclosures(self, cutoff_date: date) -> Dict[str, int]:
        """Scrape foreclosure filings."""
        processed = 0
        created = 0
        errors = 0
        
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                # Query for recent foreclosure filings
                url = f"{self.BASE_URL}/{self.ENDPOINTS['real_property_legals']}"
                params = {
                    "$where": f"recorded_datetime >= '{cutoff_date.isoformat()}' AND "
                             f"doc_type LIKE '%FORECLOSURE%' OR doc_type LIKE '%LIS PENDENS%'",
                    "$limit": 5000,
                    "$order": "recorded_datetime DESC"
                }
                
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                foreclosure_data = response.json()
                self.log_info(f"Retrieved {len(foreclosure_data)} foreclosure records")
                
                for record in foreclosure_data:
                    try:
                        deal_data = self._parse_foreclosure_record(record)
                        if deal_data:
                            # Find property by BBL
                            property = self.db.query(Property).filter(
                                Property.bbl == deal_data["bbl"]
                            ).first()
                            
                            if property:
                                # Check for existing foreclosure
                                existing_deal = self.db.query(Deal).filter(
                                    and_(
                                        Deal.property_id == property.id,
                                        Deal.document_id == deal_data.get("document_id"),
                                        Deal.deal_type == DealType.FORECLOSURE
                                    )
                                ).first()
                                
                                if not existing_deal:
                                    deal = Deal(
                                        property_id=property.id,
                                        deal_type=DealType.FORECLOSURE,
                                        price=deal_data.get("price"),
                                        deal_date=deal_data.get("deal_date"),
                                        recording_date=deal_data.get("recording_date"),
                                        seller=deal_data.get("seller"),
                                        buyer=deal_data.get("buyer"),
                                        document_id=deal_data.get("document_id"),
                                        source="acris_foreclosure",
                                        deal_data=record
                                    )
                                    self.db.add(deal)
                                    created += 1
                        
                        processed += 1
                        
                        if processed % 100 == 0:
                            self.db.commit()
                            
                    except Exception as e:
                        self.log_error(f"Error processing foreclosure record: {e}")
                        errors += 1
                
                self.db.commit()
                
        except Exception as e:
            self.log_error(f"Foreclosure scraping failed: {e}")
            errors += 1
        
        return {"processed": processed, "created": created, "errors": errors}
    
    async def _scrape_legal_documents(
        self, 
        cutoff_date: date, 
        document_types: Optional[List[str]] = None
    ) -> Dict[str, int]:
        """Scrape other legal documents (mortgages, assignments, etc.)."""
        processed = 0
        created = 0
        errors = 0
        
        # For brevity, implementing a simplified version
        # Full implementation would process various document types
        
        return {"processed": processed, "created": created, "errors": errors}
    
    def _parse_sales_record(self, record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse a sales record into deal data."""
        try:
            # Extract BBL
            bbl = record.get("bbl")
            if not bbl:
                return None
            
            # Parse sale price
            price = None
            sale_price = record.get("sale_price")
            if sale_price and sale_price != "0":
                try:
                    price = int(float(sale_price))
                    if price <= 100:  # Filter out nominal sales
                        price = None
                except ValueError:
                    pass
            
            # Parse dates
            deal_date = None
            if record.get("sale_date"):
                try:
                    deal_date = datetime.strptime(record["sale_date"][:10], "%Y-%m-%d").date()
                except ValueError:
                    pass
            
            return {
                "bbl": str(bbl).zfill(10),
                "price": price,
                "deal_date": deal_date,
                "seller": record.get("seller"),
                "buyer": record.get("buyer"),
                "document_id": record.get("document_id"),
                "building_class": record.get("building_class_at_sale"),
                "units": self._safe_int(record.get("residential_units")),
                "commercial_units": self._safe_int(record.get("commercial_units"))
            }
            
        except Exception as e:
            self.log_error(f"Error parsing sales record: {e}")
            return None
    
    def _parse_foreclosure_record(self, record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse a foreclosure record into deal data."""
        try:
            # Extract BBL from property information
            bbl = record.get("bbl")
            if not bbl:
                return None
            
            # Parse dates
            deal_date = None
            recording_date = None
            
            if record.get("recorded_datetime"):
                try:
                    dt = datetime.fromisoformat(record["recorded_datetime"].replace('T', ' '))
                    recording_date = dt.date()
                    deal_date = recording_date
                except ValueError:
                    pass
            
            # Extract parties
            parties = record.get("parties", [])
            seller = None
            buyer = None
            
            if isinstance(parties, list) and parties:
                # Simplified party extraction
                for party in parties:
                    if party.get("party_type") == "1":  # Grantor/Seller
                        seller = party.get("name")
                    elif party.get("party_type") == "2":  # Grantee/Buyer
                        buyer = party.get("name")
            
            return {
                "bbl": str(bbl).zfill(10),
                "deal_date": deal_date,
                "recording_date": recording_date,
                "seller": seller,
                "buyer": buyer,
                "document_id": record.get("document_id"),
                "document_type": record.get("doc_type")
            }
            
        except Exception as e:
            self.log_error(f"Error parsing foreclosure record: {e}")
            return None
    
    def _safe_int(self, value) -> Optional[int]:
        """Safely convert to integer."""
        if not value or value == "0" or value == "":
            return None
        
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return None