"""
Value-Add Multifamily Strategy Analysis.

Models rent gap capture through MCIs (Major Capital Improvements),
IAIs (Individual Apartment Improvements), and operational efficiencies
for NYC rent-stabilized and market-rate multifamily buildings.
"""

from typing import Any, Dict


class ValueAddStrategy:
    """
    Value-add multifamily strategy analyzer.

    Projects NOI growth over 3-5 years through capital improvements
    and operational optimization, then calculates the spread between
    stabilized value and current value.

    NYC Considerations:
    - MCI rent increases filed with DHCR (12-24 month approval)
    - IAI limited to vacant units; cost ÷ 60 months = monthly increase
    - HSTPA 2019 caps on rent increases for stabilized units
    - 421-a / J-51 abatement impact on tax basis
    """

    # MCI typical project costs (building-wide)
    MCI_PROJECTS: Dict[str, int] = {
        "roof": 50000,
        "boiler": 75000,
        "windows_per_unit": 800,
        "elevator": 120000,
        "facade": 60000,
        "plumbing": 90000,
    }

    # MCI rent increase: amortized over 12 years (144 months) per HSTPA
    MCI_AMORTIZATION_MONTHS: int = 144

    # IAI assumptions
    IAI_COST_PER_UNIT: int = 25000           # Kitchen + bath renovation
    IAI_AMORTIZATION_MONTHS: int = 60        # Cost / 60 = monthly increase
    IAI_ANNUAL_TURNOVER_PCT: float = 0.10    # 10% of units turn over per year

    # Operational improvement assumptions
    MANAGEMENT_SAVINGS_PCT: float = 0.02     # 2% EGI savings with better management
    ENERGY_SAVINGS_PCT: float = 0.05         # 5% utility savings with upgrades
    OTHER_INCOME_PER_UNIT: int = 600         # Annual: laundry, storage, amenities

    # Projection
    PROJECTION_YEARS: int = 5
    ANNUAL_EXPENSE_GROWTH: float = 0.03      # 3% annual expense inflation
    ANNUAL_MARKET_RENT_GROWTH: float = 0.02  # 2% annual rent growth

    def analyze(
        self,
        property: Any,
        noi: float,
        valuation: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Run value-add analysis.

        Args:
            property: Property ORM object.
            noi: Current Net Operating Income.
            valuation: Dict with ``estimated_value``, ``cap_rate``.

        Returns:
            Dict with rent gap, improvement plan, NOI projection, and value creation.
        """
        units: int = getattr(property, "units", 1) or 1
        cap_rate: float = valuation.get("cap_rate", 0.06)
        current_value: float = valuation.get("estimated_value", 0)
        borough: str = getattr(property, "borough", "Brooklyn") or "Brooklyn"
        stabilized_units: int = getattr(property, "rent_stabilized_units", 0) or 0
        stabilized_pct: float = stabilized_units / units if units > 0 else 0

        # --- Current rent analysis ---
        # Back-calculate current gross rent from NOI (assume 45% expense ratio)
        expense_ratio = 0.45
        current_egi = noi / (1 - expense_ratio) if expense_ratio < 1 else noi * 2
        current_rent_per_unit = current_egi / units / 12 if units > 0 else 0

        # Market rent estimate by borough
        market_rents = {
            "Manhattan": 4500, "Brooklyn": 3200, "Queens": 2800,
            "Bronx": 2200, "Staten Island": 2400,
        }
        market_rent_per_unit = market_rents.get(borough, 2800)
        rent_gap = max(market_rent_per_unit - current_rent_per_unit, 0)
        rent_gap_pct = rent_gap / current_rent_per_unit if current_rent_per_unit > 0 else 0

        # --- MCI plan ---
        mci_cost = self._plan_mci(units)
        mci_monthly_increase = mci_cost / self.MCI_AMORTIZATION_MONTHS / units

        # --- IAI plan (over projection period) ---
        iai_result = self._plan_iai(units, stabilized_pct)

        # --- NOI projection ---
        projection = self._project_noi(
            noi, units, rent_gap, stabilized_pct,
            mci_monthly_increase, iai_result["monthly_increase_per_unit"],
        )

        # --- Value creation ---
        stabilized_noi = projection["year_5_noi"]
        stabilized_value = stabilized_noi / cap_rate if cap_rate > 0 else 0
        value_spread = stabilized_value - current_value

        # --- Capital required ---
        total_capex = mci_cost + iai_result["total_cost"]
        net_value_creation = value_spread - total_capex
        return_multiple = value_spread / total_capex if total_capex > 0 else 0

        return {
            "strategy": "value_add",
            "units": units,
            "stabilized_units": stabilized_units,
            "stabilized_pct": round(stabilized_pct, 2),
            "current_rent_per_unit": int(current_rent_per_unit),
            "market_rent_per_unit": market_rent_per_unit,
            "rent_gap_monthly": int(rent_gap),
            "rent_gap_pct": round(rent_gap_pct, 4),
            "mci_cost": int(mci_cost),
            "mci_monthly_increase_per_unit": int(mci_monthly_increase),
            "iai_total_cost": int(iai_result["total_cost"]),
            "iai_units_improved": iai_result["units_improved"],
            "iai_monthly_increase_per_unit": int(iai_result["monthly_increase_per_unit"]),
            "current_noi": int(noi),
            "year_3_noi": int(projection["year_3_noi"]),
            "year_5_noi": int(projection["year_5_noi"]),
            "noi_growth_pct": round(projection["noi_growth_pct"], 4),
            "current_value": int(current_value),
            "stabilized_value": int(stabilized_value),
            "value_spread": int(value_spread),
            "total_capex": int(total_capex),
            "net_value_creation": int(net_value_creation),
            "return_multiple": round(return_multiple, 2),
            "recommendation": "GO" if return_multiple >= 2.0 and rent_gap_pct >= 0.10 else "NO-GO",
        }

    def _plan_mci(self, units: int) -> float:
        """Estimate MCI costs: roof + boiler + windows."""
        return (
            self.MCI_PROJECTS["roof"]
            + self.MCI_PROJECTS["boiler"]
            + units * self.MCI_PROJECTS["windows_per_unit"]
        )

    def _plan_iai(self, units: int, stabilized_pct: float) -> Dict[str, Any]:
        """Plan IAI improvements over projection period."""
        # Only apply IAI to stabilized units that turn over
        stabilized = int(units * stabilized_pct)
        annual_turnover = max(int(stabilized * self.IAI_ANNUAL_TURNOVER_PCT), 1) if stabilized > 0 else 0
        units_improved = annual_turnover * self.PROJECTION_YEARS
        units_improved = min(units_improved, stabilized)  # Can't exceed stabilized count
        total_cost = units_improved * self.IAI_COST_PER_UNIT
        monthly_increase = self.IAI_COST_PER_UNIT / self.IAI_AMORTIZATION_MONTHS

        return {
            "units_improved": units_improved,
            "total_cost": total_cost,
            "monthly_increase_per_unit": monthly_increase,
        }

    def _project_noi(
        self,
        current_noi: float,
        units: int,
        rent_gap: float,
        stabilized_pct: float,
        mci_increase: float,
        iai_increase: float,
    ) -> Dict[str, Any]:
        """Project NOI over 5 years with improvements phased in."""
        noi = current_noi

        # Market-rate units can close gap faster
        market_units = int(units * (1 - stabilized_pct))
        stabilized = units - market_units

        year_nois = []
        for year in range(1, self.PROJECTION_YEARS + 1):
            # Market rate units: close 20% of remaining gap per year
            market_increase = market_units * rent_gap * 0.20 * 12 * max(1 - (year - 1) * 0.20, 0)

            # Stabilized units: MCI + IAI increases phase in after year 1
            stab_increase = 0
            if year >= 2:
                stab_increase = stabilized * (mci_increase + iai_increase * min(year - 1, 3) / 3) * 12

            # Other income improvements
            other_income = units * self.OTHER_INCOME_PER_UNIT * min(year, 3) / 3

            # Expense growth
            expense_growth_drag = current_noi * self.ANNUAL_EXPENSE_GROWTH * year * 0.45

            noi = current_noi + market_increase + stab_increase + other_income - expense_growth_drag
            year_nois.append(noi)

        return {
            "year_3_noi": year_nois[2] if len(year_nois) >= 3 else current_noi,
            "year_5_noi": year_nois[4] if len(year_nois) >= 5 else current_noi,
            "noi_growth_pct": (year_nois[-1] - current_noi) / current_noi if current_noi > 0 else 0,
        }
