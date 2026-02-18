"""
Wholesale / Assignment Strategy Analysis.

Calculates Maximum Allowable Offer (MAO), assignment fee potential,
speed score, and buyer pool match for contract assignment deals.

Formula: MAO = ARV × 0.70 − Repair Costs
"""

from typing import Any, Dict, List


class WholesaleStrategy:
    """
    Wholesale / assignment strategy analyzer.

    Determines whether a property can be put under contract and assigned
    to an end buyer (cash buyer, fix-n-flip, landlord) for a fee.

    NYC Considerations:
    - Real estate license may be required for frequent wholesaling
    - Assignment clause must be in original purchase contract
    - NYC transfer taxes apply on assignment in some structures
    - Earnest money typically 1-3% in NYC
    """

    ARV_MULTIPLIER: float = 0.70         # 70% rule
    MIN_ASSIGNMENT_FEE: int = 5000
    MAX_ASSIGNMENT_FEE: int = 25000
    TYPICAL_ASSIGNMENT_PCT: float = 0.05  # 5% of MAO

    # Repair cost per sqft by condition
    REPAIR_COSTS_PSF: Dict[str, int] = {
        "cosmetic": 65,
        "moderate": 125,
        "gut": 225,
    }

    # Earnest money + marketing budget
    EARNEST_MONEY_PCT: float = 0.01       # 1% of offer
    MARKETING_BUDGET: int = 5000

    # Speed factors (days to close)
    BASE_CLOSE_DAYS: int = 30
    SPEED_FACTORS: Dict[str, int] = {
        "vacant": -10,           # Faster if vacant
        "clear_title": -5,       # No title issues
        "cash_buyer_market": -5, # Strong buyer pool
        "occupied": 15,          # Slower with tenants
        "title_issues": 20,      # Title work needed
        "estate_sale": 10,       # Probate delays
    }

    # Buyer pool types
    BUYER_TYPES: List[str] = ["cash_buyer", "fix_and_flip", "landlord", "developer"]

    def analyze(
        self,
        property: Any,
        noi: float,
        valuation: Dict[str, Any],
        condition: str = "cosmetic",
    ) -> Dict[str, Any]:
        """
        Run wholesale feasibility analysis.

        Args:
            property: Property ORM object.
            noi: Stabilized NOI (used for hold-buyer attractiveness).
            valuation: Dict with ``estimated_value`` (used as ARV).
            condition: Property condition affecting repair estimate.

        Returns:
            Dict with MAO, assignment fee, speed score, and buyer pool match.
        """
        arv: float = valuation.get("estimated_value", 0)
        cap_rate: float = valuation.get("cap_rate", 0.06)
        units: int = getattr(property, "units", 1) or 1
        building_area: int = getattr(property, "building_area", 0) or (units * 750)
        borough: str = getattr(property, "borough", "Brooklyn") or "Brooklyn"

        # --- Repair costs ---
        repair_psf = self.REPAIR_COSTS_PSF.get(condition, 65)
        repair_costs = building_area * repair_psf

        # --- MAO (Maximum Allowable Offer) ---
        mao = (arv * self.ARV_MULTIPLIER) - repair_costs
        mao = max(mao, 0)

        # --- Assignment fee ---
        assignment_fee = mao * self.TYPICAL_ASSIGNMENT_PCT
        assignment_fee = max(self.MIN_ASSIGNMENT_FEE, min(assignment_fee, self.MAX_ASSIGNMENT_FEE))

        # End buyer purchase price
        end_buyer_price = mao + assignment_fee

        # --- Cash required ---
        earnest_money = mao * self.EARNEST_MONEY_PCT
        cash_required = earnest_money + self.MARKETING_BUDGET
        return_on_cash = assignment_fee / cash_required if cash_required > 0 else 0

        # --- Speed score (1-10, 10 = fastest) ---
        speed = self._calculate_speed_score(property)

        # --- Buyer pool match ---
        buyer_pool = self._match_buyer_pool(property, arv, noi, cap_rate, condition)

        # --- Deal margin sanity check ---
        deal_margin = (arv - end_buyer_price - repair_costs) / arv if arv > 0 else 0

        feasible = mao > 0 and assignment_fee >= self.MIN_ASSIGNMENT_FEE and speed["score"] >= 4

        return {
            "strategy": "wholesale",
            "arv": int(arv),
            "repair_condition": condition,
            "repair_costs": int(repair_costs),
            "mao": int(mao),
            "assignment_fee": int(assignment_fee),
            "end_buyer_price": int(end_buyer_price),
            "earnest_money": int(earnest_money),
            "marketing_budget": self.MARKETING_BUDGET,
            "cash_required": int(cash_required),
            "return_on_cash": round(return_on_cash, 2),
            "deal_margin": round(deal_margin, 4),
            "speed_score": speed,
            "buyer_pool": buyer_pool,
            "feasible": feasible,
            "recommendation": "GO" if feasible else "NO-GO",
        }

    def _calculate_speed_score(self, property: Any) -> Dict[str, Any]:
        """Calculate speed-to-close score (1-10)."""
        days = self.BASE_CLOSE_DAYS
        factors_applied: List[str] = []

        # Check property attributes for speed factors
        units = getattr(property, "units", 1) or 1

        # Small properties close faster
        if units <= 4:
            days -= 5
            factors_applied.append("small_property")

        # Borough affects speed (Manhattan = slower due to complexity)
        borough = getattr(property, "borough", "")
        if borough == "Manhattan":
            days += 10
            factors_applied.append("manhattan_complexity")
        elif borough in ("Bronx", "Staten Island"):
            days -= 5
            factors_applied.append("outer_borough_speed")

        days = max(days, 14)  # Minimum 2 weeks
        days = min(days, 90)  # Cap at 90 days

        # Convert to 1-10 score (14 days = 10, 90 days = 1)
        score = max(1, min(10, int(10 - (days - 14) / 8.5)))

        return {
            "estimated_days": days,
            "score": score,
            "factors": factors_applied,
        }

    def _match_buyer_pool(
        self,
        property: Any,
        arv: float,
        noi: float,
        cap_rate: float,
        condition: str,
    ) -> Dict[str, Any]:
        """Identify best-fit buyer types for this deal."""
        matches: List[Dict[str, Any]] = []
        units = getattr(property, "units", 1) or 1

        # Cash buyers: prefer smaller, lower-priced deals
        if arv < 2_000_000:
            matches.append({"type": "cash_buyer", "fit": "strong", "reason": "Price point accessible"})
        elif arv < 5_000_000:
            matches.append({"type": "cash_buyer", "fit": "moderate", "reason": "Mid-range price"})

        # Fix-and-flip: prefer properties needing work
        if condition in ("moderate", "gut"):
            matches.append({"type": "fix_and_flip", "fit": "strong", "reason": f"{condition} rehab opportunity"})

        # Landlords: prefer cash-flowing properties
        if noi > 0 and cap_rate >= 0.05:
            matches.append({"type": "landlord", "fit": "strong", "reason": f"{cap_rate:.1%} cap rate"})

        # Developers: prefer properties with unused FAR
        unused_far = getattr(property, "unused_far", 0) or 0
        if unused_far > 0:
            matches.append({"type": "developer", "fit": "strong", "reason": f"Unused FAR: {unused_far}"})

        if not matches:
            matches.append({"type": "cash_buyer", "fit": "weak", "reason": "Limited buyer pool"})

        primary_buyer = matches[0]["type"] if matches else "unknown"
        pool_depth = len(matches)

        return {
            "primary_buyer": primary_buyer,
            "pool_depth": pool_depth,
            "matches": matches,
        }
