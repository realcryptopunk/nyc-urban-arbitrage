"""
PLUTO data loader for NYC property database.
Downloads and processes PLUTO CSV data from NYC Open Data.
"""

import asyncio
from typing import Dict, Any, Optional
import httpx
import pandas as pd
from io import StringIO
from decimal import Decimal
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from geoalchemy2.elements import WKTElement

from ...api.models import Property, Borough, PropertyClass
from ..base import BaseAgent


class PlutoLoader(BaseAgent):
    """
    PLUTO data loader for comprehensive NYC property information.
    PLUTO is NYC's primary property database with tax lot information.
    """
    
    # NYC Open Data PLUTO endpoints
    PLUTO_DATASETS = {
        "manhattan": "https://data.cityofnewyork.us/api/views/regye-skib/rows.csv",
        "brooklyn": "https://data.cityofnewyork.us/api/views/d2tw-tbw2/rows.csv", 
        "queens": "https://data.cityofnewyork.us/api/views/67gi-69m4/rows.csv",
        "bronx": "https://data.cityofnewyork.us/api/views/3xbs-s2ku/rows.csv",
        "staten_island": "https://data.cityofnewyork.us/api/views/83uu-5fks/rows.csv"
    }
    
    # Alternative: Combined PLUTO dataset
    COMBINED_PLUTO_URL = "https://data.cityofnewyork.us/api/views/64uk-42ks/rows.csv"
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    async def run_job(self, job) -> Dict[str, Any]:
        """Execute PLUTO loading job."""
        borough = job.parameters.get("borough") if job.parameters else None
        incremental = job.parameters.get("incremental", False) if job.parameters else False
        
        if borough:
            return await self.load_borough_data(borough, incremental)
        else:
            return await self.load_pluto_data(incremental)
    
    async def load_pluto_data(self, incremental: bool = False) -> Dict[str, Any]:
        """
        Load complete PLUTO dataset from NYC Open Data.
        
        Args:
            incremental: If True, only update changed records
        """
        self.log_info("Starting PLUTO data load...")
        
        total_processed = 0
        total_created = 0
        total_updated = 0
        errors = 0
        
        try:
            # Use combined dataset for efficiency
            async with httpx.AsyncClient(timeout=300) as client:
                self.log_info("Downloading PLUTO data...")
                response = await client.get(self.COMBINED_PLUTO_URL)
                response.raise_for_status()
                
                # Parse CSV data
                self.log_info("Parsing PLUTO CSV data...")
                df = pd.read_csv(StringIO(response.text))
                
                self.log_info(f"Loaded {len(df)} PLUTO records")
                
                # Process records in batches
                batch_size = 1000
                
                for i in range(0, len(df), batch_size):
                    batch = df.iloc[i:i + batch_size]
                    
                    batch_result = await self._process_pluto_batch(batch, incremental)
                    
                    total_processed += batch_result["processed"]
                    total_created += batch_result["created"] 
                    total_updated += batch_result["updated"]
                    errors += batch_result["errors"]
                    
                    # Commit batch
                    self.db.commit()
                    
                    self.log_info(f"Processed batch {i//batch_size + 1}: {batch_result['processed']} records")
                    
                    # Brief pause to avoid overwhelming database
                    await asyncio.sleep(0.1)
            
            self.log_info(f"PLUTO load completed: {total_processed} processed, {total_created} created, {total_updated} updated, {errors} errors")
            
            return self.create_result(
                records_processed=total_processed,
                records_created=total_created,
                records_updated=total_updated,
                errors=errors
            )
            
        except Exception as e:
            self.log_error(f"PLUTO load failed: {e}", exc_info=True)
            self.db.rollback()
            
            return self.create_result(
                records_processed=total_processed,
                errors=errors + 1,
                error_detail=str(e)
            )
    
    async def load_borough_data(self, borough: str, incremental: bool = False) -> Dict[str, Any]:
        """Load data for a specific borough."""
        borough_key = borough.lower().replace(" ", "_")
        
        if borough_key not in self.PLUTO_DATASETS:
            raise ValueError(f"Invalid borough: {borough}")
        
        url = self.PLUTO_DATASETS[borough_key]
        
        try:
            async with httpx.AsyncClient(timeout=300) as client:
                self.log_info(f"Downloading PLUTO data for {borough}...")
                response = await client.get(url)
                response.raise_for_status()
                
                df = pd.read_csv(StringIO(response.text))
                
                result = await self._process_pluto_batch(df, incremental)
                self.db.commit()
                
                return self.create_result(
                    records_processed=result["processed"],
                    records_created=result["created"],
                    records_updated=result["updated"],
                    errors=result["errors"]
                )
                
        except Exception as e:
            self.log_error(f"Borough load failed: {e}", exc_info=True)
            self.db.rollback()
            
            return self.create_result(errors=1, error_detail=str(e))
    
    async def _process_pluto_batch(self, df: pd.DataFrame, incremental: bool) -> Dict[str, int]:
        """
        Process a batch of PLUTO records.
        
        Args:
            df: DataFrame with PLUTO records
            incremental: Whether to do incremental updates
            
        Returns:
            Dictionary with processing statistics
        """
        processed = 0
        created = 0
        updated = 0
        errors = 0
        
        for _, row in df.iterrows():
            try:
                property_data = self._parse_pluto_row(row)
                
                if not property_data:
                    errors += 1
                    continue
                
                # Check if property exists
                existing = self.db.query(Property).filter(
                    Property.bbl == property_data["bbl"]
                ).first()
                
                if existing:
                    if incremental:
                        # Update existing record
                        for key, value in property_data.items():
                            if key != "bbl":  # Don't update primary key
                                setattr(existing, key, value)
                        updated += 1
                    # Skip if not incremental
                else:
                    # Create new property
                    property = Property(**property_data)
                    self.db.add(property)
                    created += 1
                
                processed += 1
                
            except Exception as e:
                self.log_error(f"Error processing row: {e}")
                errors += 1
                continue
        
        return {
            "processed": processed,
            "created": created,
            "updated": updated,
            "errors": errors
        }
    
    def _parse_pluto_row(self, row: pd.Series) -> Optional[Dict[str, Any]]:
        """
        Parse a single PLUTO row into property data.
        
        Args:
            row: Pandas Series with PLUTO data
            
        Returns:
            Dictionary with property attributes or None if invalid
        """
        try:
            # Required fields
            bbl = str(row.get("BBL", "")).zfill(10)
            if not bbl or len(bbl) != 10:
                return None
            
            # Parse borough from BBL
            borough_code = int(bbl[0])
            borough_map = {
                1: "Manhattan",
                2: "Bronx", 
                3: "Brooklyn",
                4: "Queens",
                5: "Staten Island"
            }
            
            borough = borough_map.get(borough_code)
            if not borough:
                return None
            
            # Parse block and lot
            block = int(bbl[1:6])
            lot = int(bbl[6:10])
            
            # Build property data
            property_data = {
                "bbl": bbl,
                "block": block,
                "lot": lot,
                "borough": borough,
                "address": self._clean_address(row.get("Address")),
                "zip_code": self._clean_string(row.get("ZipCode")),
                "neighborhood": self._clean_string(row.get("NTA2020") or row.get("NTAName")),
                
                # Building characteristics
                "building_class": self._clean_string(row.get("BldgClass")),
                "property_class": self._parse_property_class(row.get("OwnerType")),
                "units": self._safe_int(row.get("UnitsRes")),
                "building_area": self._safe_int(row.get("BldgArea")),
                "lot_area": self._safe_int(row.get("LotArea")),
                "year_built": self._safe_int(row.get("YearBuilt")),
                "stories": self._safe_int(row.get("NumBldgs")),
                
                # Zoning and FAR
                "zoning": self._clean_string(row.get("ZoneDist1")),
                "far": self._safe_decimal(row.get("FAR")),
                "built_far": self._safe_decimal(row.get("BuiltFAR")),
                
                # Assessment data
                "assessed_value": self._safe_int(row.get("AssessTot")),
                "market_value": self._safe_int(row.get("MarketValue")),
                
                # Features
                "elevator": self._parse_boolean(row.get("Elevator")),
                "parking_spaces": self._safe_int(row.get("GarageSpace"))
            }
            
            # Calculate unused FAR
            if property_data["far"] and property_data["built_far"]:
                unused_far = max(0, property_data["far"] - property_data["built_far"])
                property_data["unused_far"] = unused_far
            
            # Add geometry if coordinates available
            if row.get("Longitude") and row.get("Latitude"):
                lon = float(row.get("Longitude"))
                lat = float(row.get("Latitude"))
                
                if lon != 0 and lat != 0:  # Valid coordinates
                    wkt = f"POINT({lon} {lat})"
                    property_data["geometry"] = WKTElement(wkt, srid=4326)
            
            # Calculate annual tax estimate
            if property_data["assessed_value"]:
                # Rough tax calculation (would use actual tax rates)
                tax_rate = 0.13  # Approximate NYC rate
                property_data["annual_tax"] = property_data["assessed_value"] * tax_rate
            
            return property_data
            
        except Exception as e:
            self.log_error(f"Error parsing PLUTO row: {e}")
            return None
    
    def _clean_address(self, address) -> Optional[str]:
        """Clean and validate address."""
        if pd.isna(address) or not address:
            return None
        
        addr = str(address).strip()
        if addr == "0" or addr == "":
            return None
            
        return addr
    
    def _clean_string(self, value) -> Optional[str]:
        """Clean string value."""
        if pd.isna(value) or not value:
            return None
        
        cleaned = str(value).strip()
        return cleaned if cleaned else None
    
    def _safe_int(self, value) -> Optional[int]:
        """Safely convert to integer."""
        if pd.isna(value) or value == "" or value == 0:
            return None
        
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return None
    
    def _safe_decimal(self, value) -> Optional[Decimal]:
        """Safely convert to decimal."""
        if pd.isna(value) or value == "" or value == 0:
            return None
        
        try:
            return Decimal(str(float(value))).quantize(Decimal('0.01'))
        except (ValueError, TypeError, decimal.InvalidOperation):
            return None
    
    def _parse_boolean(self, value) -> Optional[bool]:
        """Parse boolean from various formats."""
        if pd.isna(value):
            return None
        
        str_val = str(value).lower().strip()
        
        if str_val in ["y", "yes", "true", "1"]:
            return True
        elif str_val in ["n", "no", "false", "0"]:
            return False
        else:
            return None
    
    def _parse_property_class(self, owner_type) -> Optional[PropertyClass]:
        """Parse NYC property class from owner type."""
        if pd.isna(owner_type):
            return None
        
        # This would be more sophisticated based on actual PLUTO data
        # For now, assume multifamily based on units
        return PropertyClass.CLASS_2