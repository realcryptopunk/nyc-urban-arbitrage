"""
Distressed / Foreclosure / Tax Lien Strategy Analysis.

Models acquisition of properties through foreclosure auctions, pre-foreclosure
negotiations, REO purchases, or tax lien sales with NYC judicial process timelines.

Includes DCF with 2-year hold, carry cost modeling, and multi-exit analysis.
"""

from typing import Any, Dict, List


class DistressedStrategy:
    """
    Distressed property acquisition analyzer.

    Evaluates discount-to-market, carry costs during acquisition, and
    exit returns under flip, hold, and wholesale scenarios.

    NYC Considerations:
    - Judicial foreclosure: 2-4 year timeline typical
    - Tax lien interest: 18% per year
    - Tenant protections: cannot easily vacate occupied units
    - Title insurance challenges on distressed properties
    """

    # Discount assumptions by acquisition channel
    DISCOUNT_RATES: Dict[str, float] = {
        "pre_foreclosure": 0.15,   # 10-20% discount
        "auction": 0.30,           # 20-40% discount
        "reo": 0.10,               # 5-15% discount
        "tax_lien": 0.40,          # 30-50% discount
    }

    # Annual carry costs as % of market value
    CARRY_COST_ITEMS: Dict[str, float] = {
        "property_tax_pct": 0.015,     # ~1.5% of market value
        "insurance_pct": 0.005,        # Vacant building premium
        "legal_annual": 15000,         # Foreclosure attorney fees
        "maintenance_annual": 12000,   # Basic maintenance/security
    }

    HOLD_YEARS: int = 2
    DISCOUNT_RATE_DCF: float = 0.10    # 10% discount rate for DCF
    CLOSING_COST_PCT: float = 0.03
    DISPOSITION_COST_PCT: float = 0.04  # Broker + transfer taxes on sale

    # Risk factors (scored 1-10, 10 = highest risk)
    RISK_WEIGHTS: Dict[str, int] = {
        "title_issues": 8,
        "condition_unknown": 7,
        "legal_timeline": 6,
        "occupancy_risk": 9,
        "environmental": 5,
    }

    def analyze(
        self,
        property: Any,
        noi: float,
        valuation: Dict[str, Any],
        acquisition_channel: str = "auction",
    ) -> Dict[str, Any]:
        """
        Run distressed acquisition analysis.

        Args:
            property: Property ORM object.
            noi: Stabilized NOI once property is performing.
            valuation: Dict with ``estimated_value`` and ``cap_rate``.
            acquisition_channel: One of 'pre_foreclosure', 'auction', 'reo', 'tax_lien'.

        Returns:
            Dict with DCF, exit analysis, and risk assessment.
        """
        market_value: float = valuation.get("estimated_value", 0)
        cap_rate: float = valuation.get("cap_rate", 0.06)
        borough: str = getattr(property, "borough", "Brooklyn") or "Brooklyn"

        # --- Purchase price ---
        discount = self.DISCOUNT_RATES.get(acquisition_channel, 0.25)
        purchase_price = market_value * (1 - discount)
        closing_costs = purchase_price * self.CLOSING_COST_PCT

        # --- Carry costs ---
        annual_carry = (
            market_value * self.CARRY_COST_ITEMS["property_tax_pct"]
            + market_value * self.CARRY_COST_ITEMS["insurance_pct"]
            + self.CARRY_COST_ITEMS["legal_annual"]
            + self.CARRY_COST_ITEMS["maintenance_annual"]
        )
        total_carry = annual_carry * self.HOLD_YEARS

        # --- Total acquisition cost ---
        total_acquisition = purchase_price + closing_costs + total_carry

        # --- DCF analysis (2-year hold) ---
        # Year 1: no income (stabilization), Year 2: partial income
        year1_cf = -annual_carry
        year2_cf = noi * 0.5 - annual_carry  # 50% occupancy in year 2
        stabilized_value = noi / cap_rate if cap_rate > 0 else market_value
        disposition_costs = stabilized_value * self.DISPOSITION_COST_PCT
        terminal_value = stabilized_value - disposition_costs

        # NPV of cash flows
        pv_year1 = year1_cf / (1 + self.DISCOUNT_RATE_DCF)
        pv_year2 = year2_cf / (1 + self.DISCOUNT_RATE_DCF) ** 2
        pv_terminal = terminal_value / (1 + self.DISCOUNT_RATE_DCF) ** 2
        npv = -total_acquisition + pv_year1 + pv_year2 + pv_terminal

        # --- Exit strategies ---
        exits = self._evaluate_exits(
            purchase_price, total_acquisition, market_value, stabilized_value, noi, cap_rate
        )

        # --- Risk assessment ---
        risk = self._assess_risk(property, acquisition_channel)

        # --- Simple IRR approximation ---
        total_cash_out = total_acquisition
        total_cash_in = terminal_value + year2_cf
        if total_cash_out > 0:
            equity_multiple = total_cash_in / total_cash_out
            irr_approx = (equity_multiple ** (1 / self.HOLD_YEARS)) - 1
        else:
            equity_multiple = 0.0
            irr_approx = 0.0

        return {
            "strategy": "distressed",
            "acquisition_channel": acquisition_channel,
            "market_value": int(market_value),
            "discount_pct": discount,
            "purchase_price": int(purchase_price),
            "closing_costs": int(closing_costs),
            "annual_carry_cost": int(annual_carry),
            "total_carry_cost": int(total_carry),
            "total_acquisition": int(total_acquisition),
            "stabilized_noi": int(noi),
            "stabilized_value": int(stabilized_value),
            "dcf_npv": int(npv),
            "equity_multiple": round(equity_multiple, 2),
            "projected_irr": round(irr_approx, 4),
            "exit_strategies": exits,
            "risk_assessment": risk,
            "recommendation": "GO" if npv > 0 and risk["overall_score"] <= 6 else "NO-GO",
        }

    def _evaluate_exits(
        self,
        purchase_price: float,
        total_acquisition: float,
        market_value: float,
        stabilized_value: float,
        noi: float,
        cap_rate: float,
    ) -> Dict[str, Dict[str, Any]]:
        """Evaluate flip, hold, and wholesale exit strategies."""
        disposition_cost_pct = self.DISPOSITION_COST_PCT

        # Flip (sell at market after stabilization)
        flip_sale = stabilized_value
        flip_costs = flip_sale * disposition_cost_pct
        flip_profit = flip_sale - flip_costs - total_acquisition
        flip_roi = flip_profit / total_acquisition if total_acquisition > 0 else 0

        # Hold (long-term rental)
        # Annual cash flow after refi at 75% LTV
        refi_amount = stabilized_value * 0.75
        annual_ds = self._annual_debt_service(refi_amount, 0.065, 30)
        hold_cash_flow = noi - annual_ds
        cash_left = max(total_acquisition - refi_amount, 0)
        hold_coc = hold_cash_flow / cash_left if cash_left > 0 else float("inf")

        # Wholesale (assign contract before closing)
        wholesale_fee = max(purchase_price * 0.05, 5000)
        wholesale_fee = min(wholesale_fee, 25000)

        return {
            "flip": {
                "sale_price": int(flip_sale),
                "disposition_costs": int(flip_costs),
                "profit": int(flip_profit),
                "roi": round(flip_roi, 4),
            },
            "hold": {
                "annual_cash_flow": int(hold_cash_flow),
                "cash_left_in_deal": int(cash_left),
                "cash_on_cash": round(hold_coc, 4) if hold_coc != float("inf") else None,
            },
            "wholesale": {
                "assignment_fee": int(wholesale_fee),
            },
        }

    def _assess_risk(self, property: Any, channel: str) -> Dict[str, Any]:
        """Score risk factors for distressed acquisitions."""
        scores: Dict[str, int] = {}

        # Title risk higher for auction/tax lien
        scores["title_issues"] = 8 if channel in ("auction", "tax_lien") else 4
        # Condition unknown at auction
        scores["condition_unknown"] = 9 if channel == "auction" else 5
        # Legal timeline
        scores["legal_timeline"] = 7 if channel == "tax_lien" else 5
        # Occupancy risk
        scores["occupancy_risk"] = 8 if channel in ("auction", "pre_foreclosure") else 4
        # Environmental
        borough = getattr(property, "borough", "")
        scores["environmental"] = 6 if borough == "Bronx" else 4

        overall = sum(scores.values()) / len(scores) if scores else 5
        return {"factors": scores, "overall_score": round(overall, 1)}

    @staticmethod
    def _annual_debt_service(principal: float, rate: float, years: int) -> float:
        if rate == 0:
            return principal / years
        r = rate / 12
        n = years * 12
        monthly = principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)
        return monthly * 12
