"""
Development / FAR Arbitrage Strategy Analysis.

Evaluates ground-up construction or vertical expansion potential
by calculating unused FAR, buildable square footage, and project economics.

NYC-specific: construction at $475/sqft, 25% soft costs, borough-level
revenue assumptions, inclusionary housing bonuses, 485-x tax incentives.
"""

from typing import Any, Dict, Optional


class DevelopmentStrategy:
    """
    FAR arbitrage and new construction strategy analyzer.

    Calculates whether the unused development rights on a property
    justify acquisition for ground-up or addition construction.

    NYC Considerations:
    - Mandatory Inclusionary Housing (MIH) in designated areas
    - 485-x tax incentive (10-25 year abatement)
    - ULURP process can add 12-24 months
    - Union labor requirements in most boroughs
    """

    # Construction cost per sqft (mid-rise multifamily, NYC 2026)
    CONSTRUCTION_COST_PSF: float = 475
    SOFT_COST_PCT: float = 0.25          # 25% of hard costs
    CONTINGENCY_PCT: float = 0.15        # 15% of hard costs

    # Revenue per buildable sqft by borough (rental capitalized value)
    REVENUE_PSF: Dict[str, float] = {
        "Manhattan": 1200,
        "Brooklyn": 750,
        "Queens": 550,
        "Bronx": 400,
        "Staten Island": 450,
    }

    # Inclusionary housing bonus FAR (approximate)
    INCLUSIONARY_BONUS_FAR: float = 0.20  # 20% extra FAR if affordable units included
    AFFORDABLE_UNIT_PCT: float = 0.25     # 25% at 60% AMI for MIH Option 1

    # Timeline assumptions (months)
    PREDEVELOPMENT_MONTHS: int = 18
    CONSTRUCTION_MONTHS: int = 24
    LEASE_UP_MONTHS: int = 6

    MIN_PROFIT_MARGIN: float = 0.15       # 15% minimum to proceed

    def analyze(
        self,
        property: Any,
        noi: float,
        valuation: Dict[str, Any],
        include_inclusionary_bonus: bool = False,
    ) -> Dict[str, Any]:
        """
        Run development feasibility analysis.

        Args:
            property: Property ORM object with unused_far, lot_area, borough.
            noi: Current NOI (used for existing-use value as land basis).
            valuation: Dict with ``estimated_value`` for land basis.
            include_inclusionary_bonus: Apply MIH bonus FAR.

        Returns:
            Dict with development pro-forma and feasibility flag.
        """
        unused_far: float = float(getattr(property, "unused_far", 0) or 0)
        max_far: float = float(getattr(property, "max_far", 0) or 0)
        built_far: float = float(getattr(property, "built_far", 0) or 0)
        lot_sqft: int = getattr(property, "lot_area", 0) or 5000
        borough: str = getattr(property, "borough", "Brooklyn") or "Brooklyn"

        if unused_far <= 0:
            return {
                "strategy": "development",
                "feasible": False,
                "reason": "No unused FAR available",
            }

        # Buildable sqft
        base_buildable = unused_far * lot_sqft
        bonus_sqft = 0.0
        if include_inclusionary_bonus:
            bonus_sqft = base_buildable * self.INCLUSIONARY_BONUS_FAR
        total_buildable = base_buildable + bonus_sqft

        # --- Revenue ---
        revenue_psf = self.REVENUE_PSF.get(borough, 550)
        gross_revenue = total_buildable * revenue_psf

        # Affordable unit revenue discount
        affordable_revenue_loss = 0.0
        if include_inclusionary_bonus:
            # Affordable units generate ~40% of market revenue
            affordable_revenue_loss = gross_revenue * self.AFFORDABLE_UNIT_PCT * 0.60
        net_revenue = gross_revenue - affordable_revenue_loss

        # --- Costs ---
        hard_costs = total_buildable * self.CONSTRUCTION_COST_PSF
        soft_costs = hard_costs * self.SOFT_COST_PCT
        contingency = hard_costs * self.CONTINGENCY_PCT
        construction_total = hard_costs + soft_costs + contingency

        # Land basis = current property value
        land_basis = valuation.get("estimated_value", 0)
        total_development_cost = land_basis + construction_total

        # --- Returns ---
        profit = net_revenue - total_development_cost
        profit_margin = profit / total_development_cost if total_development_cost > 0 else 0
        roi = profit / land_basis if land_basis > 0 else 0

        # Timeline
        total_months = self.PREDEVELOPMENT_MONTHS + self.CONSTRUCTION_MONTHS + self.LEASE_UP_MONTHS
        annualized_roi = roi * (12 / total_months) if total_months > 0 else 0

        feasible = profit_margin >= self.MIN_PROFIT_MARGIN and total_buildable >= 2000

        return {
            "strategy": "development",
            "max_far": max_far,
            "built_far": built_far,
            "unused_far": unused_far,
            "lot_sqft": lot_sqft,
            "base_buildable_sqft": int(base_buildable),
            "inclusionary_bonus_sqft": int(bonus_sqft),
            "total_buildable_sqft": int(total_buildable),
            "revenue_per_sqft": revenue_psf,
            "gross_revenue": int(gross_revenue),
            "affordable_revenue_loss": int(affordable_revenue_loss),
            "net_revenue": int(net_revenue),
            "hard_costs": int(hard_costs),
            "soft_costs": int(soft_costs),
            "contingency": int(contingency),
            "construction_total": int(construction_total),
            "land_basis": int(land_basis),
            "total_development_cost": int(total_development_cost),
            "profit": int(profit),
            "profit_margin": round(profit_margin, 4),
            "roi": round(roi, 4),
            "timeline_months": total_months,
            "annualized_roi": round(annualized_roi, 4),
            "includes_inclusionary": include_inclusionary_bonus,
            "feasible": feasible,
            "recommendation": "GO" if feasible else "NO-GO",
        }
