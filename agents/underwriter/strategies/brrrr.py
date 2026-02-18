"""
BRRRR Strategy Analysis: Buy, Rehab, Rent, Refinance, Repeat.

NYC-specific implementation with rehab cost tiers, ARV calculation,
and refinance feasibility analysis.

Key Rule: Total Basis ≤ 75% ARV for the deal to work.
"""

from typing import Any, Dict, Optional


class BRRRRStrategy:
    """
    BRRRR (Buy, Rehab, Rent, Refinance, Repeat) strategy analyzer.
    
    Evaluates whether a property can be acquired below market, renovated,
    rented at market rates, and refinanced to recover most/all capital.
    
    NYC Considerations:
    - Rent stabilization limits rent increases on regulated units
    - DOB permits add 2-4 months to rehab timelines
    - Seasoning period for refi: 6-12 months minimum
    - DSCR requirements: 1.20-1.25 minimum
    """

    # Rehab cost per sqft by scope (NYC 2026 estimates)
    REHAB_COSTS_PSF: Dict[str, int] = {
        "cosmetic": 65,    # Paint, flooring, fixtures
        "moderate": 125,   # Kitchen/bath upgrades, partial systems
        "gut": 225,        # Full gut renovation
    }

    # Contingency rates by scope
    CONTINGENCY: Dict[str, float] = {
        "cosmetic": 0.10,
        "moderate": 0.15,
        "gut": 0.20,
    }

    # Closing cost assumptions
    CLOSING_COST_PCT: float = 0.03          # 3% of purchase price
    CARRY_MONTHS: int = 12                   # Months of carry during rehab + seasoning
    REFI_LTV: float = 0.75                   # 75% LTV on cash-out refi
    REFI_RATE: float = 0.065                 # 6.5% conventional rate
    REFI_TERM_YEARS: int = 30
    BRIDGE_RATE: float = 0.085               # 8.5% bridge loan during rehab
    TARGET_BASIS_TO_ARV: float = 0.75        # Must be ≤ 75%

    def analyze(
        self,
        property: Any,
        noi: float,
        valuation: Dict[str, Any],
        rehab_scope: str = "moderate",
        purchase_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Run BRRRR feasibility analysis.

        Args:
            property: Property ORM object with borough, units, building_area, etc.
            noi: Stabilized Net Operating Income (annual, post-rehab).
            valuation: Dict containing at least ``estimated_value`` (used as ARV).
            rehab_scope: One of 'cosmetic', 'moderate', 'gut'.
            purchase_price: Override purchase price; defaults to back-solving from 75% rule.

        Returns:
            Dict with full BRRRR breakdown and go/no-go recommendation.
        """
        arv: float = valuation.get("estimated_value", 0)
        units: int = getattr(property, "units", 1) or 1
        building_area: int = getattr(property, "building_area", 0) or (units * 750)

        # --- Rehab costs ---
        cost_psf = self.REHAB_COSTS_PSF.get(rehab_scope, self.REHAB_COSTS_PSF["moderate"])
        contingency = self.CONTINGENCY.get(rehab_scope, 0.15)
        rehab_hard = building_area * cost_psf
        rehab_total = rehab_hard * (1 + contingency)

        # --- Purchase price ---
        if purchase_price is None:
            # Back-solve: max purchase so total basis = 75% ARV
            max_basis = arv * self.TARGET_BASIS_TO_ARV
            # total_basis = purchase + rehab + closing(purchase) + carry
            # closing = purchase * 0.03
            # carry ≈ bridge interest on (purchase + rehab) for CARRY_MONTHS
            # Simplify: purchase * 1.03 + rehab + carry ≈ max_basis
            # carry = (purchase + rehab) * bridge_rate * (months/12)
            carry_factor = self.BRIDGE_RATE * (self.CARRY_MONTHS / 12)
            # purchase*(1.03 + carry_factor) + rehab*(1 + carry_factor) = max_basis
            denom = 1 + self.CLOSING_COST_PCT + carry_factor
            purchase_price = (max_basis - rehab_total * (1 + carry_factor)) / denom
            purchase_price = max(purchase_price, 0)

        # --- Cost components ---
        closing_costs = purchase_price * self.CLOSING_COST_PCT
        carry_costs = (purchase_price + rehab_total) * self.BRIDGE_RATE * (self.CARRY_MONTHS / 12)
        total_basis = purchase_price + rehab_total + closing_costs + carry_costs

        # --- Refinance ---
        refi_proceeds = arv * self.REFI_LTV
        cash_left_in_deal = max(total_basis - refi_proceeds, 0)
        cash_recovered_pct = refi_proceeds / total_basis if total_basis > 0 else 0

        # --- Debt service on refi loan ---
        monthly_payment = self._monthly_payment(refi_proceeds, self.REFI_RATE, self.REFI_TERM_YEARS)
        annual_debt_service = monthly_payment * 12

        # --- Returns ---
        annual_cash_flow = noi - annual_debt_service
        dscr = noi / annual_debt_service if annual_debt_service > 0 else float("inf")
        cash_on_cash = annual_cash_flow / cash_left_in_deal if cash_left_in_deal > 0 else float("inf")

        basis_to_arv = total_basis / arv if arv > 0 else float("inf")
        deal_works = basis_to_arv <= self.TARGET_BASIS_TO_ARV and dscr >= 1.20

        return {
            "strategy": "brrrr",
            "arv": int(arv),
            "purchase_price": int(purchase_price),
            "rehab_scope": rehab_scope,
            "rehab_cost_psf": cost_psf,
            "rehab_hard_cost": int(rehab_hard),
            "rehab_contingency_pct": contingency,
            "rehab_total": int(rehab_total),
            "closing_costs": int(closing_costs),
            "carry_months": self.CARRY_MONTHS,
            "carry_costs": int(carry_costs),
            "total_basis": int(total_basis),
            "refi_ltv": self.REFI_LTV,
            "refi_proceeds": int(refi_proceeds),
            "cash_left_in_deal": int(cash_left_in_deal),
            "cash_recovered_pct": round(cash_recovered_pct, 4),
            "annual_debt_service": int(annual_debt_service),
            "annual_cash_flow": int(annual_cash_flow),
            "dscr": round(dscr, 2),
            "cash_on_cash_return": round(cash_on_cash, 4) if cash_on_cash != float("inf") else None,
            "basis_to_arv": round(basis_to_arv, 4),
            "deal_works": deal_works,
            "recommendation": "GO" if deal_works else "NO-GO",
        }

    @staticmethod
    def _monthly_payment(principal: float, annual_rate: float, years: int) -> float:
        if annual_rate == 0:
            return principal / (years * 12)
        r = annual_rate / 12
        n = years * 12
        return principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)
