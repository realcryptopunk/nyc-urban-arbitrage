"""
NYC Real Estate Underwriting Engine.
Comprehensive financial analysis based on NYC-specific market data and formulas.
"""

from typing import Dict, Any, Optional, Tuple
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID
import math

from sqlalchemy.orm import Session

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from api.models import Property, FinancialAnalysis
from agents.base import BaseAgent


class UnderwritingEngine(BaseAgent):
    """
    Main underwriting engine implementing NYC real estate financial analysis.
    Based on research from underwriting-math.md, underwriting-guide.md, and acquisition-strategies.md.
    """
    
    # NYC-specific market data (2026 estimates from research)
    BOROUGH_CAP_RATES = {
        "Manhattan": {"min": 0.040, "max": 0.055, "typical": 0.0475},
        "Brooklyn": {"min": 0.045, "max": 0.065, "typical": 0.055},
        "Queens": {"min": 0.050, "max": 0.070, "typical": 0.060},
        "Bronx": {"min": 0.060, "max": 0.085, "typical": 0.0725},
        "Staten Island": {"min": 0.055, "max": 0.075, "typical": 0.065}
    }
    
    BOROUGH_VACANCY_RATES = {
        "Manhattan": 0.04,  # 3-5%
        "Brooklyn": 0.05,   # 4-6%
        "Queens": 0.06,     # 5-7%
        "Bronx": 0.07,      # 6-8%
        "Staten Island": 0.05  # 4-6%
    }
    
    EXPENSE_RATIOS = {
        "class_a": 0.40,    # Luxury/doorman buildings
        "class_b": 0.45,    # Standard buildings
        "class_c": 0.50     # Basic buildings
    }
    
    # Construction and renovation costs per sqft (from research)
    RENOVATION_COSTS = {
        "cosmetic": 65,      # Paint, flooring, fixtures
        "moderate": 125,     # Kitchen/bath upgrades, systems
        "gut": 225,          # Full gut renovation
        "new_construction": 475  # Ground-up construction
    }
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    async def run_job(self, job) -> Dict[str, Any]:
        """Execute underwriting job."""
        if job.job_type == "analyze_property":
            return await self.analyze_property_job(job)
        elif job.job_type == "analyze_strategy":
            return await self.analyze_strategy_job(job)
        elif job.job_type == "bulk_analysis":
            return await self.bulk_analysis_job(job)
        else:
            raise ValueError(f"Unknown job type: {job.job_type}")
    
    async def analyze_property(
        self, 
        property_id: UUID, 
        strategy: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive property analysis.
        
        Args:
            property_id: Property UUID
            strategy: Optional specific strategy to analyze
            
        Returns:
            Complete analysis results
        """
        # Get property
        property = self.db.query(Property).filter(Property.id == property_id).first()
        if not property:
            raise ValueError(f"Property {property_id} not found")
        
        self.log_info(f"Analyzing property {property.bbl} - {property.address}")
        
        # 1. Income Analysis
        income_analysis = self._analyze_income(property)
        
        # 2. Expense Analysis
        expense_analysis = self._analyze_expenses(property)
        
        # 3. Net Operating Income
        noi = income_analysis["effective_gross_income"] - expense_analysis["total_expenses"]
        
        # 4. Valuation Analysis
        valuation = self._analyze_valuation(property, noi)
        
        # 5. Deal Scoring
        deal_score = self._score_deal(property, income_analysis, expense_analysis, valuation)
        
        # 6. Strategy-specific analysis
        strategy_analysis = {}
        if strategy:
            strategy_analysis = await self._analyze_strategy(property, strategy, noi, valuation)
        
        # 7. Build comprehensive result
        result = {
            "gross_rent": income_analysis["gross_potential_rent"],
            "effective_gross_income": income_analysis["effective_gross_income"],
            "net_operating_income": int(noi),
            "cap_rate": valuation["cap_rate"],
            "estimated_value": valuation["estimated_value"],
            "grm": valuation["grm"],
            "deal_score": deal_score["total_score"],
            "risk_score": deal_score["risk_score"],
            "strategy_type": strategy,
            "pro_forma": {
                "income": income_analysis,
                "expenses": expense_analysis,
                "valuation": valuation,
                "strategy": strategy_analysis
            },
            "assumptions": self._get_assumptions(property)
        }
        
        self.log_info(f"Analysis complete: NOI=${noi:,.0f}, Cap Rate={valuation['cap_rate']:.2%}, Score={deal_score['total_score']}")
        
        return result
    
    def _analyze_income(self, property: Property) -> Dict[str, Any]:
        """
        Analyze rental income potential using NYC market data.
        Implements formulas from underwriting-math.md.
        """
        # Estimate market rents by borough and unit count
        rent_per_unit = self._estimate_rent_per_unit(property)
        
        # Calculate Gross Potential Rent
        units = property.units or 1
        gross_potential_rent = rent_per_unit * units * 12
        
        # Apply vacancy rate
        vacancy_rate = self.BOROUGH_VACANCY_RATES.get(property.borough, 0.05)
        effective_occupancy = 1 - vacancy_rate
        
        # Other income sources
        other_income = self._calculate_other_income(property)
        
        # Effective Gross Income
        effective_gross_income = (gross_potential_rent * effective_occupancy) + other_income
        
        return {
            "rent_per_unit_monthly": rent_per_unit,
            "gross_potential_rent": int(gross_potential_rent),
            "vacancy_rate": vacancy_rate,
            "effective_occupancy": effective_occupancy,
            "other_income": other_income,
            "effective_gross_income": int(effective_gross_income)
        }
    
    def _estimate_rent_per_unit(self, property: Property) -> int:
        """
        Estimate monthly rent per unit based on borough, neighborhood, and building characteristics.
        Uses data from underwriting-guide.md.
        """
        # Base rent by borough (1BR equivalents from research)
        base_rents = {
            "Manhattan": 4500,
            "Brooklyn": 3200,
            "Queens": 2800,
            "Bronx": 2200,
            "Staten Island": 2400
        }
        
        base_rent = base_rents.get(property.borough, 2500)
        
        # Adjust for building characteristics
        multiplier = 1.0
        
        # Age adjustment
        if property.year_built:
            age = 2026 - property.year_built
            if age < 10:
                multiplier *= 1.1  # New construction premium
            elif age > 80:
                multiplier *= 0.85  # Pre-war discount for condition
        
        # Elevator premium
        if property.elevator:
            multiplier *= 1.05
        
        # Size adjustment (larger buildings typically higher quality)
        if property.units and property.units > 50:
            multiplier *= 1.08
        elif property.units and property.units > 20:
            multiplier *= 1.04
        
        # Neighborhood adjustments (simplified - would use real market data)
        neighborhood_adjustments = {
            "williamsburg": 1.15,
            "park slope": 1.12,
            "astoria": 1.05,
            "long island city": 1.10,
            "crown heights": 0.95,
            "bed-stuy": 0.98
        }
        
        if property.neighborhood:
            neighborhood_key = property.neighborhood.lower().replace(" ", "").replace("-", "")
            multiplier *= neighborhood_adjustments.get(neighborhood_key, 1.0)
        
        return int(base_rent * multiplier)
    
    def _calculate_other_income(self, property: Property) -> int:
        """Calculate other income sources (laundry, parking, storage, etc.)."""
        units = property.units or 1
        other_income = 0
        
        # Laundry income: $15-25 per unit per month
        other_income += units * 20 * 12
        
        # Parking income
        if property.parking_spaces:
            parking_rate = 200 if property.borough == "Manhattan" else 150
            other_income += property.parking_spaces * parking_rate * 12
        
        # Storage income (assume 50% of units have storage)
        storage_units = int(units * 0.5)
        other_income += storage_units * 75 * 12
        
        return int(other_income)
    
    def _analyze_expenses(self, property: Property) -> Dict[str, Any]:
        """
        Comprehensive NYC expense analysis.
        Implements NYC-specific costs from underwriting-math.md.
        """
        units = property.units or 1
        
        # 1. Real Estate Taxes
        property_tax = self._calculate_property_tax(property)
        
        # 2. Insurance (post-2024 rate increases)
        insurance = self._calculate_insurance(property)
        
        # 3. Water & Sewer (NYC DEP rates)
        water_sewer = self._calculate_water_sewer(property)
        
        # 4. Heat & Utilities
        utilities = self._calculate_utilities(property)
        
        # 5. Management (5-8% of EGI)
        management_rate = 0.06 if units < 20 else 0.05
        # Note: This creates circular dependency - would need EGI first
        # Using estimated management cost per unit
        management = units * 2400  # $200/unit/month average
        
        # 6. Maintenance & Repairs
        maintenance = self._calculate_maintenance(property)
        
        # 7. Staff costs (supers, doormen)
        staff_costs = self._calculate_staff_costs(property)
        
        # 8. Legal & Professional
        legal_professional = min(units * 200, 8000)  # $200/unit, max $8k
        
        # 9. Miscellaneous (supplies, licenses, etc.)
        miscellaneous = units * 300  # $25/unit/month
        
        # Total expenses
        total_expenses = (
            property_tax + insurance + water_sewer + utilities + 
            management + maintenance + staff_costs + 
            legal_professional + miscellaneous
        )
        
        return {
            "property_tax": int(property_tax),
            "insurance": int(insurance),
            "water_sewer": int(water_sewer),
            "utilities": int(utilities),
            "management": int(management),
            "maintenance": int(maintenance),
            "staff_costs": int(staff_costs),
            "legal_professional": int(legal_professional),
            "miscellaneous": int(miscellaneous),
            "total_expenses": int(total_expenses),
            "expense_per_unit": int(total_expenses / units)
        }
    
    def _calculate_property_tax(self, property: Property) -> float:
        """Calculate NYC property taxes by borough and property class."""
        if property.assessed_value:
            assessed_value = property.assessed_value
        else:
            # Estimate based on market value or building characteristics
            assessed_value = self._estimate_assessed_value(property)
        
        # NYC effective tax rates by borough (from research)
        tax_rates = {
            "Manhattan": 0.1285,
            "Brooklyn": 0.1327,
            "Queens": 0.1327,
            "Bronx": 0.1327,
            "Staten Island": 0.1327
        }
        
        # Class 2 properties (4+ units)
        if property.property_class and property.property_class.startswith("2"):
            rate = tax_rates.get(property.borough, 0.1327)
        else:
            rate = 0.1327  # Default Class 2 rate
        
        return assessed_value * rate
    
    def _calculate_insurance(self, property: Property) -> float:
        """Calculate property insurance costs."""
        units = property.units or 1
        
        # Base rate: $800-1200 per unit annually (higher post-2024)
        base_rate = 1000
        
        # Adjustments
        if property.year_built and property.year_built < 1950:
            base_rate *= 1.2  # Older building surcharge
        
        if property.elevator:
            base_rate *= 1.1  # Elevator premium
        
        # Waterfront/flood zone premium (simplified)
        if property.neighborhood and any(x in property.neighborhood.lower() for x in ["financial", "battery", "red hook"]):
            base_rate *= 1.3
        
        return units * base_rate
    
    def _calculate_water_sewer(self, property: Property) -> float:
        """Calculate NYC DEP water and sewer charges."""
        units = property.units or 1
        
        # NYC rate: $900-1500 per unit annually
        # Varies by building size and efficiency
        if units > 50:
            per_unit_cost = 900  # Economies of scale
        elif units > 20:
            per_unit_cost = 1100
        else:
            per_unit_cost = 1300
        
        return units * per_unit_cost
    
    def _calculate_utilities(self, property: Property) -> float:
        """Calculate heating and common area utilities."""
        units = property.units or 1
        building_area = property.building_area or (units * 750)  # Assume 750 sqft/unit
        
        # Heat cost by fuel type (from research)
        heat_per_unit = 1200  # Gas heating average
        
        # Common area electric
        common_electric = building_area * 1.5  # $1.50/sqft annually
        
        return (units * heat_per_unit) + common_electric
    
    def _calculate_maintenance(self, property: Property) -> float:
        """Calculate maintenance reserves and repairs."""
        units = property.units or 1
        
        # Base maintenance cost by building age and class
        if property.year_built:
            age = 2026 - property.year_built
            if age < 20:
                base_cost = 1500  # Modern building
            elif age < 50:
                base_cost = 2000  # Mature building
            else:
                base_cost = 2500  # Pre-war building
        else:
            base_cost = 2000  # Default
        
        # Elevator maintenance
        if property.elevator:
            elevator_cost = min(units // 15, 1) * 6000  # $6k per elevator
        else:
            elevator_cost = 0
        
        return (units * base_cost) + elevator_cost
    
    def _calculate_staff_costs(self, property: Property) -> float:
        """Calculate superintendent and staff costs."""
        units = property.units or 1
        
        if units < 10:
            return 0  # No full-time staff required
        elif units < 20:
            return 45000  # Part-time super
        elif units < 50:
            return 65000  # Full-time super + apartment
        else:
            # Large building: super + doorman + porter
            return 65000 + 50000 + 35000
    
    def _analyze_valuation(self, property: Property, noi: float) -> Dict[str, Any]:
        """
        Property valuation using multiple approaches.
        Implements cap rate, GRM, and replacement cost methods.
        """
        # 1. Income Approach (Primary)
        cap_rate = self._determine_cap_rate(property)
        estimated_value = int(noi / cap_rate) if noi > 0 else 0
        
        # 2. Gross Rent Multiplier
        gross_rent = self._estimate_gross_annual_rent(property)
        grm = self._determine_grm(property)
        grm_value = int(gross_rent * grm)
        
        # 3. Price per unit comparison
        price_per_unit = self._estimate_price_per_unit(property)
        units = property.units or 1
        unit_value = int(price_per_unit * units)
        
        # 4. Replacement cost (for development analysis)
        replacement_cost = self._calculate_replacement_cost(property)
        
        # Use income approach as primary, validate with others
        final_value = estimated_value
        
        # Sanity check against other methods
        values = [estimated_value, grm_value, unit_value]
        values = [v for v in values if v > 0]
        
        if values:
            avg_value = sum(values) / len(values)
            # If income approach is way off, use average
            if abs(estimated_value - avg_value) / avg_value > 0.3:
                final_value = int(avg_value)
        
        return {
            "cap_rate": cap_rate,
            "estimated_value": final_value,
            "income_approach_value": estimated_value,
            "grm": grm,
            "grm_value": grm_value,
            "price_per_unit": price_per_unit,
            "unit_value": unit_value,
            "replacement_cost": replacement_cost
        }
    
    def _determine_cap_rate(self, property: Property) -> float:
        """Determine appropriate cap rate based on property characteristics."""
        borough_rates = self.BOROUGH_CAP_RATES.get(property.borough, {"typical": 0.06})
        base_rate = borough_rates["typical"]
        
        # Adjustments for property characteristics
        adjustments = 0.0
        
        # Age adjustment
        if property.year_built:
            age = 2026 - property.year_built
            if age < 10:
                adjustments -= 0.002  # New construction premium
            elif age > 80:
                adjustments += 0.005  # Pre-war risk premium
        
        # Size adjustment
        if property.units and property.units > 50:
            adjustments -= 0.0025  # Institutional quality
        elif property.units and property.units < 5:
            adjustments += 0.005  # Small building risk
        
        # Quality indicators
        if property.elevator:
            adjustments -= 0.001
        
        return max(base_rate + adjustments, 0.02)  # Floor at 2%
    
    def _determine_grm(self, property: Property) -> float:
        """Determine appropriate Gross Rent Multiplier."""
        # Base GRM by borough (from research)
        base_grm = {
            "Manhattan": 15,
            "Brooklyn": 13,
            "Queens": 15,
            "Bronx": 11,
            "Staten Island": 12
        }.get(property.borough, 13)
        
        # Adjustments
        if property.units and property.units > 20:
            base_grm += 1  # Larger buildings trade at premium
        
        return base_grm
    
    def _estimate_price_per_unit(self, property: Property) -> int:
        """Estimate price per unit based on market comps."""
        # Base prices from research (2026 estimates)
        base_prices = {
            "Manhattan": 600000,
            "Brooklyn": 350000,
            "Queens": 300000,
            "Bronx": 175000,
            "Staten Island": 250000
        }
        
        base_price = base_prices.get(property.borough, 300000)
        
        # Adjustments for neighborhood and quality
        multiplier = 1.0
        
        if property.elevator:
            multiplier *= 1.1
        
        if property.year_built and property.year_built > 2000:
            multiplier *= 1.15
        
        return int(base_price * multiplier)
    
    def _calculate_replacement_cost(self, property: Property) -> int:
        """Calculate replacement cost for development analysis."""
        if not property.building_area:
            # Estimate building area
            units = property.units or 1
            building_area = units * 750  # Assume 750 sqft per unit
        else:
            building_area = property.building_area
        
        # Construction cost per sqft (from research)
        construction_cost_psf = 475  # Mid-rise multifamily
        
        # Land value (simplified)
        lot_area = property.lot_area or 5000  # Default lot size
        land_value_psf = {
            "Manhattan": 600,
            "Brooklyn": 250,
            "Queens": 150,
            "Bronx": 100,
            "Staten Island": 120
        }.get(property.borough, 200)
        
        building_cost = building_area * construction_cost_psf
        land_cost = lot_area * land_value_psf
        soft_costs = building_cost * 0.25  # 25% soft costs
        
        return int(building_cost + land_cost + soft_costs)
    
    def _score_deal(
        self, 
        property: Property, 
        income_analysis: Dict, 
        expense_analysis: Dict, 
        valuation: Dict
    ) -> Dict[str, int]:
        """
        Score deal using 100-point system from research.
        30 pts return, 25 pts location, 20 pts condition, 15 pts upside, 10 pts risk.
        """
        scores = {}
        
        # 1. Return Potential (30 points)
        cap_rate = valuation["cap_rate"]
        if cap_rate >= 0.06:
            scores["return"] = 30
        elif cap_rate >= 0.05:
            scores["return"] = 25
        elif cap_rate >= 0.04:
            scores["return"] = 20
        else:
            scores["return"] = 10
        
        # 2. Location Quality (25 points)
        scores["location"] = self._score_location(property)
        
        # 3. Building Condition (20 points)
        scores["condition"] = self._score_condition(property)
        
        # 4. Upside Potential (15 points)
        scores["upside"] = self._score_upside(property)
        
        # 5. Risk Factors (10 points)
        scores["risk"] = self._score_risk(property)
        
        total_score = sum(scores.values())
        
        return {
            "total_score": total_score,
            "return_score": scores["return"],
            "location_score": scores["location"],
            "condition_score": scores["condition"],
            "upside_score": scores["upside"],
            "risk_score": scores["risk"]
        }
    
    def _score_location(self, property: Property) -> int:
        """Score neighborhood quality (1-25 points)."""
        # Neighborhood scoring from research
        neighborhood_scores = {
            # Manhattan
            "upper east side": 25,
            "upper west side": 24,
            "tribeca": 25,
            "soho": 24,
            "chelsea": 23,
            "lower east side": 20,
            "financial district": 22,
            
            # Brooklyn
            "williamsburg": 23,
            "dumbo": 24,
            "park slope": 23,
            "brooklyn heights": 24,
            "bed stuy": 19,
            "crown heights": 18,
            "sunset park": 16,
            
            # Queens
            "long island city": 20,
            "astoria": 19,
            "forest hills": 18,
            
            # Bronx
            "riverdale": 17,
            "south bronx": 12
        }
        
        if property.neighborhood:
            key = property.neighborhood.lower().replace("-", " ")
            return neighborhood_scores.get(key, 15)
        
        # Default by borough
        borough_defaults = {
            "Manhattan": 22,
            "Brooklyn": 18,
            "Queens": 16,
            "Bronx": 14,
            "Staten Island": 15
        }
        
        return borough_defaults.get(property.borough, 15)
    
    def _score_condition(self, property: Property) -> int:
        """Score building condition (1-20 points)."""
        if property.year_built:
            age = 2026 - property.year_built
            if age < 10:
                base_score = 20  # Excellent
            elif age < 30:
                base_score = 16  # Good
            elif age < 60:
                base_score = 12  # Fair
            else:
                base_score = 8   # Needs work
        else:
            base_score = 12  # Unknown age
        
        # Adjustments
        if property.elevator:
            base_score += 1
        
        return min(base_score, 20)
    
    def _score_upside(self, property: Property) -> int:
        """Score upside potential (1-15 points)."""
        upside_score = 5  # Base score
        
        # Development rights
        if property.unused_far and property.unused_far > 0:
            upside_score += 5
        
        # Rent stabilization impact (negative for investment)
        if property.rent_stabilized_units:
            stabilized_pct = property.rent_stabilized_units / (property.units or 1)
            if stabilized_pct > 0.8:
                upside_score -= 3
            elif stabilized_pct > 0.5:
                upside_score -= 2
        
        # Building age (renovation potential)
        if property.year_built and 2026 - property.year_built > 40:
            upside_score += 2  # Renovation upside
        
        return max(min(upside_score, 15), 0)
    
    def _score_risk(self, property: Property) -> int:
        """Score risk factors (1-10 points, 10 = low risk)."""
        risk_score = 8  # Start with good score
        
        # Age risk
        if property.year_built:
            age = 2026 - property.year_built
            if age > 80:
                risk_score -= 2
            elif age > 60:
                risk_score -= 1
        
        # Size risk
        if property.units and property.units < 5:
            risk_score -= 1  # Small building risk
        
        # Rent stabilization regulatory risk
        if property.rent_stabilized_units:
            stabilized_pct = property.rent_stabilized_units / (property.units or 1)
            if stabilized_pct > 0.8:
                risk_score -= 2
            elif stabilized_pct > 0.5:
                risk_score -= 1
        
        return max(risk_score, 1)
    
    async def _analyze_strategy(
        self, 
        property: Property, 
        strategy: str, 
        noi: float, 
        valuation: Dict
    ) -> Dict[str, Any]:
        """Run strategy-specific analysis using dedicated strategy classes."""
        from agents.underwriter.strategies import (
            BRRRRStrategy, DevelopmentStrategy, DistressedStrategy,
            ValueAddStrategy, WholesaleStrategy,
        )

        strategy_map = {
            "brrrr": BRRRRStrategy,
            "development": DevelopmentStrategy,
            "distressed": DistressedStrategy,
            "value_add": ValueAddStrategy,
            "wholesale": WholesaleStrategy,
        }

        strategy_cls = strategy_map.get(strategy)
        if strategy_cls is None:
            return {}

        return strategy_cls().analyze(property, noi, valuation)
    
    def _analyze_brrrr(
        self, 
        property: Property, 
        noi: float, 
        valuation: Dict
    ) -> Dict[str, Any]:
        """
        BRRRR strategy analysis: Buy, Rehab, Rent, Refinance, Repeat.
        Target: Total basis ≤ 75% of ARV.
        """
        arv = valuation["estimated_value"]
        
        # Estimate rehab costs
        building_area = property.building_area or ((property.units or 1) * 750)
        rehab_cost_psf = self.RENOVATION_COSTS["moderate"]  # $125/sqft
        rehab_cost = building_area * rehab_cost_psf
        
        # Maximum purchase price for BRRRR
        max_purchase_price = (arv * 0.75) - rehab_cost
        
        # Refinance analysis (75% LTV of ARV after 12 months seasoning)
        refinance_proceeds = arv * 0.75
        
        # Annual debt service (assume 6.5% rate, 30 year)
        monthly_payment = self._calculate_monthly_payment(refinance_proceeds, 0.065, 30)
        annual_debt_service = monthly_payment * 12
        
        # Cash flow after refinance
        cash_flow = noi - annual_debt_service
        
        # Cash-on-cash return (on remaining cash after refinance)
        initial_cash = max_purchase_price + rehab_cost
        cash_remaining = initial_cash - refinance_proceeds
        
        if cash_remaining > 0:
            cash_on_cash = cash_flow / cash_remaining
        else:
            cash_on_cash = float('inf')  # No cash left in deal
        
        return {
            "strategy": "brrrr",
            "arv": arv,
            "max_purchase_price": int(max_purchase_price),
            "rehab_cost": int(rehab_cost),
            "total_basis": int(max_purchase_price + rehab_cost),
            "refinance_proceeds": int(refinance_proceeds),
            "annual_debt_service": int(annual_debt_service),
            "annual_cash_flow": int(cash_flow),
            "cash_remaining": int(max(cash_remaining, 0)),
            "cash_on_cash_return": cash_on_cash,
            "basis_to_arv_ratio": (max_purchase_price + rehab_cost) / arv if arv > 0 else 0
        }
    
    def _analyze_development(
        self, 
        property: Property, 
        valuation: Dict
    ) -> Dict[str, Any]:
        """
        Development strategy: FAR arbitrage and new construction.
        Revenue = Unused FAR × buildable sqft × revenue/sqft - construction costs.
        """
        if not property.unused_far or property.unused_far <= 0:
            return {"strategy": "development", "feasible": False, "reason": "No unused FAR"}
        
        lot_area = property.lot_area or 5000  # Default lot size
        buildable_sqft = float(property.unused_far) * lot_area
        
        # Revenue per sqft (rental or condo sales)
        revenue_psf = self._estimate_development_revenue_psf(property)
        total_revenue = buildable_sqft * revenue_psf
        
        # Construction costs
        construction_cost_psf = self.RENOVATION_COSTS["new_construction"]
        hard_costs = buildable_sqft * construction_cost_psf
        soft_costs = hard_costs * 0.25  # 25% soft costs
        total_costs = hard_costs + soft_costs
        
        # Land basis (current property value)
        land_basis = valuation["estimated_value"]
        
        # Total development cost
        total_development_cost = land_basis + total_costs
        
        # Development profit
        development_profit = total_revenue - total_development_cost
        profit_margin = development_profit / total_development_cost if total_development_cost > 0 else 0
        
        return {
            "strategy": "development",
            "unused_far": float(property.unused_far),
            "buildable_sqft": int(buildable_sqft),
            "revenue_per_sqft": revenue_psf,
            "total_revenue": int(total_revenue),
            "hard_costs": int(hard_costs),
            "soft_costs": int(soft_costs),
            "land_basis": land_basis,
            "total_development_cost": int(total_development_cost),
            "development_profit": int(development_profit),
            "profit_margin": profit_margin,
            "feasible": profit_margin > 0.15  # 15% minimum profit margin
        }
    
    def _analyze_distressed(
        self, 
        property: Property, 
        noi: float, 
        valuation: Dict
    ) -> Dict[str, Any]:
        """
        Distressed/foreclosure strategy: DCF with carry costs and discounts.
        """
        market_value = valuation["estimated_value"]
        
        # Assume 2-year acquisition timeline with carry costs
        annual_carry_cost = self._calculate_carry_costs(property)
        total_carry_cost = annual_carry_cost * 2
        
        # Discount from market for distressed sale
        discount_rate = 0.25  # 25% discount typical
        purchase_price = market_value * (1 - discount_rate)
        
        # Total acquisition cost
        total_acquisition = purchase_price + total_carry_cost
        
        # Value creation through stabilization
        stabilized_value = market_value  # Assume get to market value
        
        # Return calculation
        total_return = stabilized_value - total_acquisition
        return_multiple = stabilized_value / total_acquisition if total_acquisition > 0 else 0
        
        # IRR calculation (simplified)
        years = 2
        irr = (return_multiple ** (1/years)) - 1 if return_multiple > 1 else 0
        
        return {
            "strategy": "distressed",
            "market_value": market_value,
            "discount_rate": discount_rate,
            "purchase_price": int(purchase_price),
            "annual_carry_cost": int(annual_carry_cost),
            "total_carry_cost": int(total_carry_cost),
            "total_acquisition": int(total_acquisition),
            "stabilized_value": int(stabilized_value),
            "total_return": int(total_return),
            "return_multiple": return_multiple,
            "projected_irr": irr
        }
    
    def _analyze_value_add(
        self, 
        property: Property, 
        noi: float, 
        valuation: Dict
    ) -> Dict[str, Any]:
        """
        Value-add strategy: MCIs, IAIs, and operational improvements.
        """
        current_value = valuation["estimated_value"]
        units = property.units or 1
        
        # Estimate rent upside potential
        current_rent = noi * 1.67  # Rough back-calculation (60% NOI margin)
        market_rent = self._estimate_rent_per_unit(property) * units * 12
        
        # Rent gap analysis
        rent_upside = max(market_rent - current_rent, 0)
        rent_upside_pct = rent_upside / current_rent if current_rent > 0 else 0
        
        # Value-add improvements
        mci_cost = self._estimate_mci_cost(property)
        iai_cost = self._estimate_iai_cost(property)
        total_improvement_cost = mci_cost + iai_cost
        
        # NOI improvement
        noi_improvement = rent_upside * 0.6  # Assume 60% NOI margin
        
        # Value creation
        cap_rate = valuation["cap_rate"]
        value_creation = noi_improvement / cap_rate if cap_rate > 0 else 0
        
        # Return calculation
        total_investment = total_improvement_cost
        net_value_creation = value_creation - total_investment
        return_multiple = value_creation / total_investment if total_investment > 0 else 0
        
        return {
            "strategy": "value_add",
            "current_rent": int(current_rent),
            "market_rent": int(market_rent),
            "rent_upside": int(rent_upside),
            "rent_upside_pct": rent_upside_pct,
            "mci_cost": int(mci_cost),
            "iai_cost": int(iai_cost),
            "total_improvement_cost": int(total_improvement_cost),
            "noi_improvement": int(noi_improvement),
            "value_creation": int(value_creation),
            "net_value_creation": int(net_value_creation),
            "return_multiple": return_multiple
        }
    
    def _analyze_wholesale(
        self, 
        property: Property, 
        valuation: Dict
    ) -> Dict[str, Any]:
        """
        Wholesale strategy: ARV × 0.70 - repair costs = max offer.
        """
        arv = valuation["estimated_value"]
        
        # Estimate repair costs
        building_area = property.building_area or ((property.units or 1) * 750)
        repair_cost_psf = self.RENOVATION_COSTS["cosmetic"]  # $65/sqft
        repair_cost = building_area * repair_cost_psf
        
        # Wholesale formula: 70% ARV - repairs
        max_offer = (arv * 0.70) - repair_cost
        
        # Assignment fee (typical wholesale profit)
        assignment_fee_rate = 0.05  # 5% of purchase price
        assignment_fee = max_offer * assignment_fee_rate
        
        # Cash required (earnest money and marketing)
        cash_required = max_offer * 0.01 + 5000  # 1% earnest + $5k marketing
        
        # Return calculation
        if cash_required > 0:
            return_on_cash = assignment_fee / cash_required
        else:
            return_on_cash = 0
        
        return {
            "strategy": "wholesale",
            "arv": arv,
            "repair_cost": int(repair_cost),
            "max_offer": int(max(max_offer, 0)),
            "assignment_fee": int(assignment_fee),
            "cash_required": int(cash_required),
            "return_on_cash": return_on_cash,
            "deal_margin": (arv - max_offer - repair_cost) / arv if arv > 0 else 0
        }
    
    # Helper methods
    
    def _estimate_assessed_value(self, property: Property) -> int:
        """Estimate assessed value if not available."""
        if property.market_value:
            # NYC assessments typically 45-60% of market value
            return int(property.market_value * 0.52)
        else:
            # Estimate based on units and area
            units = property.units or 1
            estimate_per_unit = 200000  # Conservative estimate
            return units * estimate_per_unit
    
    def _estimate_gross_annual_rent(self, property: Property) -> int:
        """Estimate gross annual rent."""
        rent_per_unit = self._estimate_rent_per_unit(property)
        units = property.units or 1
        return rent_per_unit * units * 12
    
    def _calculate_monthly_payment(self, loan_amount: float, rate: float, years: int) -> float:
        """Calculate monthly loan payment."""
        if rate == 0:
            return loan_amount / (years * 12)
        
        monthly_rate = rate / 12
        num_payments = years * 12
        
        return loan_amount * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)
    
    def _estimate_development_revenue_psf(self, property: Property) -> float:
        """Estimate development revenue per square foot."""
        # Rental development revenue (based on rent × GIM)
        rent_psf_annual = self._estimate_rent_per_unit(property) * 12 / 750  # Assume 750 sqft units
        gim = 15  # Gross income multiplier for development
        
        return rent_psf_annual * gim
    
    def _calculate_carry_costs(self, property: Property) -> float:
        """Calculate annual carrying costs for distressed properties."""
        # Property taxes, insurance, basic maintenance, security
        property_tax = self._calculate_property_tax(property)
        insurance = self._calculate_insurance(property) * 1.5  # Vacant building premium
        maintenance = (property.units or 1) * 1000  # Basic maintenance
        security = 24000  # Security service
        
        return property_tax + insurance + maintenance + security
    
    def _estimate_mci_cost(self, property: Property) -> float:
        """Estimate Major Capital Improvement costs."""
        units = property.units or 1
        
        # Typical MCI projects
        roof_cost = 50000  # Building-wide roof
        boiler_cost = 75000  # Heating system
        window_cost = units * 800  # $800 per unit for windows
        
        return roof_cost + boiler_cost + window_cost
    
    def _estimate_iai_cost(self, property: Property) -> float:
        """Estimate Individual Apartment Improvement costs."""
        units = property.units or 1
        
        # Assume 25% of units get improvements
        units_to_improve = int(units * 0.25)
        cost_per_unit = 25000  # Kitchen/bath renovation
        
        return units_to_improve * cost_per_unit
    
    def _get_assumptions(self, property: Property) -> Dict[str, Any]:
        """Get analysis assumptions for transparency."""
        return {
            "vacancy_rate": self.BOROUGH_VACANCY_RATES.get(property.borough, 0.05),
            "cap_rate_range": self.BOROUGH_CAP_RATES.get(property.borough, {"min": 0.05, "max": 0.07}),
            "expense_ratio_assumption": 0.45,
            "rent_escalation": 0.02,  # 2% annual rent growth
            "expense_escalation": 0.03,  # 3% annual expense growth
            "analysis_date": "2026-02-16",
            "data_sources": ["PLUTO", "NYC DOF", "Market Research"]
        }
    
    async def analyze_property_job(self, job) -> Dict[str, Any]:
        """Job wrapper for property analysis."""
        property_id = UUID(job.target_id)
        strategy = job.parameters.get("strategy") if job.parameters else None
        
        try:
            result = await self.analyze_property(property_id, strategy)
            return self.create_result(
                records_processed=1,
                records_created=1,
                analysis_result=result
            )
        except Exception as e:
            self.log_error(f"Property analysis failed: {e}")
            return self.create_result(errors=1, error_detail=str(e))
    
    async def analyze_strategy_job(self, job) -> Dict[str, Any]:
        """Job wrapper for strategy analysis."""
        property_id = UUID(job.target_id)
        strategy = job.parameters.get("strategy") if job.parameters else "brrrr"
        
        try:
            result = await self.analyze_property(property_id, strategy)
            return self.create_result(
                records_processed=1,
                records_created=1,
                analysis_result=result
            )
        except Exception as e:
            self.log_error(f"Strategy analysis failed: {e}")
            return self.create_result(errors=1, error_detail=str(e))
    
    async def bulk_analysis_job(self, job) -> Dict[str, Any]:
        """Bulk analysis job for multiple properties."""
        # Implementation for bulk processing would go here
        return self.create_result(
            records_processed=0,
            message="Bulk analysis not implemented yet"
        )