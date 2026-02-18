"""
Geocoding service for address → BBL conversion and coordinate lookup.
"""

from typing import Dict, Any, Optional, Tuple
import httpx
import asyncio

from sqlalchemy.orm import Session
from geoalchemy2.elements import WKTElement

from ...api.models import Property
from ..base import BaseAgent


class Geocoder(BaseAgent):
    """Address geocoding and BBL lookup service."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    async def run_job(self, job) -> Dict[str, Any]:
        """Execute geocoding job."""
        if job.job_type == "geocode_address":
            address = job.parameters.get("address") if job.parameters else None
            if not address:
                return self.create_result(errors=1, error_detail="No address provided")
            
            result = await self.geocode_address(address)
            if result:
                return self.create_result(records_processed=1, geocoding_result=result)
            else:
                return self.create_result(records_processed=1, errors=1)
        
        elif job.job_type == "update_coordinates":
            return await self.update_missing_coordinates()
        
        else:
            raise ValueError(f"Unknown geocoding job type: {job.job_type}")
    
    async def geocode_address(self, address: str) -> Optional[Dict[str, Any]]:
        """
        Geocode an address to get coordinates and BBL.
        
        Args:
            address: NYC address to geocode
            
        Returns:
            Dictionary with geocoding results or None if failed
        """
        try:
            # Try NYC Planning Geoclient API first (most accurate for NYC)
            result = await self._geocode_with_nyc_planning(address)
            
            if not result:
                # Fallback to other geocoding services
                result = await self._geocode_with_google_maps(address)
            
            return result
            
        except Exception as e:
            self.log_error(f"Geocoding failed for address '{address}': {e}")
            return None
    
    async def _geocode_with_nyc_planning(self, address: str) -> Optional[Dict[str, Any]]:
        """
        Geocode using NYC Planning Geoclient API.
        This is the most accurate for NYC addresses and provides BBL.
        """
        try:
            # NYC Planning Geoclient requires app ID and key
            # For demo purposes, this is a placeholder
            # Real implementation would use actual API credentials
            
            base_url = "https://api.nyc.gov/geo/geoclient/v1/address.json"
            
            # Parse address components
            parts = address.split(",")
            if len(parts) < 2:
                return None
            
            house_number_street = parts[0].strip()
            borough = parts[1].strip() if len(parts) > 1 else "Manhattan"
            
            # Map borough names to codes
            borough_codes = {
                "Manhattan": "1", "Bronx": "2", "Brooklyn": "3", 
                "Queens": "4", "Staten Island": "5"
            }
            
            borough_code = borough_codes.get(borough, "1")
            
            params = {
                "houseNumber": house_number_street.split()[0],
                "street": " ".join(house_number_street.split()[1:]),
                "borough": borough_code,
                "app_id": "placeholder_app_id",
                "app_key": "placeholder_app_key"
            }
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(base_url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    result = data.get("address", {})
                    
                    if result.get("bbl"):
                        return {
                            "bbl": result["bbl"],
                            "latitude": float(result.get("latitude", 0)),
                            "longitude": float(result.get("longitude", 0)),
                            "formatted_address": result.get("assemblyDistrictBoundary", address),
                            "source": "nyc_planning_geoclient"
                        }
        
        except Exception as e:
            self.log_error(f"NYC Planning geocoding failed: {e}")
        
        return None
    
    async def _geocode_with_google_maps(self, address: str) -> Optional[Dict[str, Any]]:
        """
        Geocode using Google Maps API as fallback.
        Provides coordinates but not BBL.
        """
        try:
            # Google Maps Geocoding API
            base_url = "https://maps.googleapis.com/maps/api/geocode/json"
            
            params = {
                "address": f"{address}, New York, NY",
                "key": "placeholder_google_api_key"  # Would use real API key
            }
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(base_url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get("results"):
                        result = data["results"][0]
                        location = result["geometry"]["location"]
                        
                        return {
                            "bbl": None,  # Google doesn't provide BBL
                            "latitude": location["lat"],
                            "longitude": location["lng"],
                            "formatted_address": result["formatted_address"],
                            "source": "google_maps"
                        }
        
        except Exception as e:
            self.log_error(f"Google Maps geocoding failed: {e}")
        
        return None
    
    async def update_missing_coordinates(self) -> Dict[str, Any]:
        """Update properties that are missing coordinates."""
        processed = 0
        updated = 0
        errors = 0
        
        try:
            # Get properties without coordinates
            properties = self.db.query(Property).filter(
                Property.geometry.is_(None)
            ).limit(1000).all()  # Limit to avoid API quota issues
            
            self.log_info(f"Updating coordinates for {len(properties)} properties")
            
            for property in properties:
                try:
                    if property.address:
                        full_address = f"{property.address}, {property.borough}, NY"
                        result = await self.geocode_address(full_address)
                        
                        if result and result.get("latitude") and result.get("longitude"):
                            # Update property with coordinates
                            wkt = f"POINT({result['longitude']} {result['latitude']})"
                            property.geometry = WKTElement(wkt, srid=4326)
                            updated += 1
                            
                            self.log_info(f"Updated coordinates for {property.bbl}")
                    
                    processed += 1
                    
                    # Commit periodically and rate limit
                    if processed % 10 == 0:
                        self.db.commit()
                        await asyncio.sleep(1)  # Rate limiting
                
                except Exception as e:
                    self.log_error(f"Error updating coordinates for {property.bbl}: {e}")
                    errors += 1
            
            self.db.commit()
            
            return self.create_result(
                records_processed=processed,
                records_updated=updated,
                errors=errors
            )
        
        except Exception as e:
            self.log_error(f"Coordinate update job failed: {e}")
            return self.create_result(errors=errors + 1, error_detail=str(e))
    
    def address_to_bbl(self, address: str, borough: str) -> Optional[str]:
        """
        Convert address to BBL using PLUTO lookup.
        Synchronous method for quick lookups.
        """
        try:
            # Search existing properties for address match
            property = self.db.query(Property).filter(
                Property.address.ilike(f"%{address}%"),
                Property.borough == borough
            ).first()
            
            return property.bbl if property else None
            
        except Exception as e:
            self.log_error(f"Address to BBL conversion failed: {e}")
            return None