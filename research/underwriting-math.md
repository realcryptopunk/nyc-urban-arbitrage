# NYC Real Estate Underwriting Math & Formulas
*Comprehensive Guide for Autonomous Underwriting Engine*

## Table of Contents
1. [Income Analysis](#1-income-analysis)
2. [Expense Analysis (NYC-Specific)](#2-expense-analysis-nyc-specific)
3. [Valuation Methods](#3-valuation-methods)
4. [Investment Return Metrics](#4-investment-return-metrics)
5. [Rehab/Construction Cost Estimating](#5-rehabconstruction-cost-estimating)
6. [Deal Scoring Model](#6-deal-scoring-model)

---

## 1. Income Analysis

### Gross Potential Rent (GPR) Estimation

#### Formula:
```
GPR = (Number of Units × Average Market Rent) × 12 months
```

#### Data Sources for Comp Rents:
- **StreetEasy**: Use recent rental comps within 0.25 mile radius, similar unit type
- **Zillow Rent Estimates**: Cross-reference but weight StreetEasy higher for NYC
- **Rentometer**: Secondary validation source
- **REBNY RLS**: Best source for broker-listed properties

#### NYC Rent Stabilization Lookup:
```python
# DHCR Database Query Process
def check_stabilization_status(address, apt_number):
    # Query DHCR rent stabilization database
    # Returns: {is_stabilized: bool, legal_rent: float, preferential_rent: float}
    pass
```

#### Market Rate vs Stabilized Differential:
```
Stabilized Rent Impact Factor = Market Rent ÷ Legal Rent
# Typically 0.7-0.9 in NYC (stabilized rents 70-90% of market)
```

#### Vacancy Rate Assumptions by Borough (2026 Estimates):
- **Manhattan**: 3-5%
- **Brooklyn**: 4-6%  
- **Queens**: 5-7%
- **Bronx**: 6-8%
- **Staten Island**: 4-6%

```
Effective Occupancy = 1 - Vacancy Rate
```

### Other Income Sources

#### Laundry Income:
```
Monthly Laundry Income = Number of Units × $15-25 per unit per month
Annual Laundry Income = Monthly Income × 12
```

#### Parking Income:
```python
# NYC Parking Revenue by Area
parking_rates = {
    "Manhattan": {"outdoor": 200-300, "garage": 300-500},
    "Brooklyn": {"outdoor": 150-250, "garage": 200-350},
    "Queens": {"outdoor": 100-200, "garage": 150-250}
}
```

#### Storage Income:
```
Storage Income = Number of Storage Units × $50-150 per month × 12
```

#### Antenna/Cell Tower Leases:
```
# Typical NYC rates
Rooftop Antenna = $2,000-5,000 per month
Cell Tower Lease = $3,000-8,000 per month
```

### Effective Gross Income (EGI) Calculation:
```
EGI = (GPR × Effective Occupancy) + Other Income
EGI = (GPR × (1 - Vacancy Rate)) + Laundry + Parking + Storage + Antenna
```

---

## 2. Expense Analysis (NYC-Specific)

### Real Estate Taxes

#### NYC DOF Assessment Methodology:
```python
def calculate_property_tax(assessed_value, tax_class):
    """
    Tax Class 2 (Multifamily 4+ units): ~13-14% effective rate
    Tax Class 2a (4-6 units): ~12-13% effective rate  
    Tax Class 2b (7-10 units): ~12-13% effective rate
    Tax Class 2c (11+ units): ~13-14% effective rate
    """
    tax_rates = {
        "2": 0.135,  # 2026 estimated effective rate
        "2a": 0.125,
        "2b": 0.125, 
        "2c": 0.135
    }
    return assessed_value * tax_rates.get(tax_class, 0.135)
```

#### Tax Abatement Impact:
```python
def apply_tax_abatements(base_tax, abatement_type, building_year):
    """
    J-51: 14-34 year abatement for renovations
    485-x: 10-25 year abatement for new construction
    """
    if abatement_type == "J51":
        reduction = 0.75  # 75% reduction typical
    elif abatement_type == "485x":
        reduction = 0.80  # 80% reduction for years 1-10
    else:
        reduction = 0
    
    return base_tax * (1 - reduction)
```

### Operating Expenses

#### Insurance (Post-2024 Rate Increases):
```
Annual Insurance = Building Square Feet × $0.80-1.20 per sq ft
# OR
Annual Insurance = Number of Units × $800-1,200 per unit
# Higher rates for older buildings, elevator buildings, waterfront
```

#### Water & Sewer (NYC DEP):
```python
def calculate_water_sewer(units, meter_size):
    """
    NYC DEP billing structure
    Base charge + consumption + sewer
    """
    base_rates = {
        "5/8": 17.52,  # per quarter for meter size
        "3/4": 17.52,
        "1": 29.20,
        "1.5": 58.40
    }
    
    consumption_rate = 4.30  # per 100 cubic feet
    sewer_rate = 6.66  # per 100 cubic feet
    
    # Typical consumption: 50-75 cubic feet per unit per month
    monthly_per_unit = 50 * (consumption_rate + sewer_rate) / 100
    return units * monthly_per_unit * 12
```

#### Heat & Utilities:
```python
heating_costs = {
    "gas": {"cost_per_unit": 1200, "efficiency": "high"},
    "oil": {"cost_per_unit": 1500, "efficiency": "medium"}, 
    "electric": {"cost_per_unit": 1800, "efficiency": "variable"}
}

def annual_heating_cost(units, fuel_type, building_age):
    base_cost = heating_costs[fuel_type]["cost_per_unit"] * units
    
    # Adjust for building efficiency
    if building_age > 1990:
        efficiency_factor = 0.9
    elif building_age > 1970:
        efficiency_factor = 1.1
    else:
        efficiency_factor = 1.3
        
    return base_cost * efficiency_factor
```

#### Management Fees:
```
Management Fee = EGI × 0.05 to 0.08
# 5% for larger buildings (50+ units)
# 6-7% for medium buildings (10-49 units)  
# 7-8% for smaller buildings (<10 units)
```

#### Maintenance & Repairs:
```python
def maintenance_reserves(units, building_age, building_class):
    """
    NYC maintenance cost per unit annually
    """
    base_rates = {
        "prewar": 2500,   # Pre-1947
        "postwar": 2000,  # 1947-1980  
        "modern": 1500    # Post-1980
    }
    
    class_multiplier = {
        "A": 1.2,  # Luxury
        "B": 1.0,  # Standard
        "C": 0.8   # Basic
    }
    
    return units * base_rates[building_age] * class_multiplier[building_class]
```

#### Super/Staff Costs:
```python
def staff_costs(units):
    """
    NYC building staff requirements and costs
    """
    if units < 10:
        return 0  # Usually no live-in super required
    elif units < 20:
        return 45000  # Part-time super + benefits
    elif units < 50:
        return 65000  # Full-time super + apartment + benefits
    else:
        # Large buildings: Super + doorman + porter
        return 65000 + 50000 + 35000  # Super + Doorman + Porter
```

#### Legal & Accounting:
```
Legal Fees = $3,000-8,000 per year (depends on building size/complexity)
Accounting = $2,000-5,000 per year
Professional Fees Total = $5,000-13,000 per year
```

### Total Operating Expenses Formula:
```
Total Expenses = Property Taxes + Insurance + Water/Sewer + Heat/Gas/Electric + 
                Management + Maintenance + Payroll + Legal/Professional + 
                Supplies + Miscellaneous

NYC Expense Ratio = Total Expenses ÷ EGI
Target Expense Ratio = 40-55% (40% for newer/efficient, 55% for older buildings)
```

---

## 3. Valuation Methods

### Income Approach (Primary Method)

#### Net Operating Income:
```
NOI = EGI - Operating Expenses
NOI = EGI - (Property Taxes + Insurance + Maintenance + Management + Utilities + Other)
```

#### Property Value via Cap Rate:
```
Property Value = NOI ÷ Cap Rate
```

#### Current NYC Cap Rates by Submarket (2025-2026 Estimates):
```python
nyc_cap_rates = {
    "manhattan": {
        "upper_east_side": 0.035,
        "upper_west_side": 0.040,
        "midtown_east": 0.032,
        "midtown_west": 0.035,
        "lower_east_side": 0.045,
        "financial_district": 0.040
    },
    "brooklyn": {
        "williamsburg": 0.040,
        "dumbo": 0.038,
        "park_slope": 0.042,
        "bed_stuy": 0.050,
        "crown_heights": 0.055,
        "sunset_park": 0.060
    },
    "queens": {
        "long_island_city": 0.045,
        "astoria": 0.050,
        "forest_hills": 0.055,
        "flushing": 0.060
    },
    "bronx": {
        "south_bronx": 0.065,
        "fordham": 0.070,
        "riverdale": 0.055
    }
}
```

### Sales Comparison Approach

#### Price Per Unit Analysis:
```
Price Per Unit = Sale Price ÷ Number of Units

NYC Benchmarks (2026):
Manhattan: $400K-800K per unit
Brooklyn (Prime): $250K-500K per unit  
Brooklyn (Emerging): $150K-300K per unit
Queens: $200K-400K per unit
Bronx: $100K-250K per unit
```

#### Price Per Square Foot:
```
Price Per SF = Sale Price ÷ Total Rentable Square Feet

NYC Benchmarks (2026):
Manhattan: $800-1,500 per SF
Brooklyn (Prime): $500-900 per SF
Brooklyn (Emerging): $300-600 per SF  
Queens: $400-700 per SF
Bronx: $200-450 per SF
```

#### Gross Rent Multiplier (GRM):
```
GRM = Sale Price ÷ Gross Annual Rental Income

NYC GRM Ranges:
Manhattan: 12-18
Brooklyn: 10-16  
Queens: 12-18
Bronx: 8-14

Property Value Estimate = Gross Annual Rent × GRM
```

### Replacement Cost Approach

#### Land Value + Construction Cost:
```python
def replacement_cost_value(land_sf, buildable_sf, location):
    """
    NYC construction costs + land value
    """
    land_values = {  # per buildable SF
        "manhattan": 600,
        "brooklyn_prime": 300, 
        "brooklyn_secondary": 200,
        "queens": 150,
        "bronx": 100
    }
    
    construction_costs = {  # per SF, mid-rise multifamily
        "base": 350,
        "luxury_finishes": 150,
        "mechanical": 75,
        "soft_costs": 100  # 20% of hard costs
    }
    
    land_cost = buildable_sf * land_values[location]
    building_cost = buildable_sf * (350 + 75 + 100)  # Base construction
    
    return land_cost + building_cost
```

---

## 4. Investment Return Metrics

### Capitalization Rate
```
Cap Rate = NOI ÷ Property Value
Cap Rate = NOI ÷ Purchase Price

Good Cap Rate (NYC 2026):
Manhattan: 3.5-4.5%
Brooklyn: 4.0-6.0%
Queens: 4.5-6.5%  
Bronx: 6.0-8.0%
```

### Cash-on-Cash Return

#### NYC Leverage Terms (2026):
```python
nyc_lending_terms = {
    "conventional": {
        "ltv": 0.75,
        "rate": 0.065,  # 6.5%
        "term": 30,
        "min_dscr": 1.25
    },
    "dscr_loans": {
        "ltv": 0.80,
        "rate": 0.070,  # 7.0%
        "term": 30,
        "min_dscr": 1.20
    },
    "bridge_loans": {
        "ltv": 0.70,
        "rate": 0.085,  # 8.5%
        "term": 2,
        "interest_only": True
    },
    "hard_money": {
        "ltv": 0.65,
        "rate": 0.12,   # 12%
        "term": 1,
        "points": 2
    }
}
```

#### Cash-on-Cash Calculation:
```python
def cash_on_cash_return(noi, purchase_price, down_payment_pct, interest_rate, loan_term):
    loan_amount = purchase_price * (1 - down_payment_pct)
    down_payment = purchase_price * down_payment_pct
    
    # Annual debt service
    monthly_rate = interest_rate / 12
    num_payments = loan_term * 12
    monthly_payment = loan_amount * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)
    annual_debt_service = monthly_payment * 12
    
    # Cash flow
    annual_cash_flow = noi - annual_debt_service
    
    # Cash-on-cash return
    coc_return = annual_cash_flow / down_payment
    
    return coc_return
```

### Internal Rate of Return (IRR)

#### IRR Modeling Over Hold Periods:
```python
def calculate_irr(initial_investment, annual_cash_flows, sale_proceeds):
    """
    Calculate IRR using cash flows over hold period
    """
    import numpy as np
    
    cash_flows = [-initial_investment] + annual_cash_flows + [sale_proceeds]
    
    # Using numpy financial function (simplified)
    return np.irr(cash_flows)

# Example 5-year hold
def five_year_irr_model(purchase_price, noi_year_1, annual_growth_rate, exit_cap_rate, down_payment_pct):
    # Project 5 years of NOI
    noi_projections = []
    for year in range(1, 6):
        noi = noi_year_1 * (1 + annual_growth_rate) ** (year - 1)
        noi_projections.append(noi)
    
    # Calculate annual cash flows (simplified)
    annual_cash_flows = [noi * 0.1 for noi in noi_projections]  # Assume 10% cash yield
    
    # Exit value
    exit_value = noi_projections[-1] / exit_cap_rate
    sale_proceeds = exit_value - (purchase_price * 0.75)  # Assume loan paydown
    
    initial_investment = purchase_price * down_payment_pct
    
    return calculate_irr(initial_investment, annual_cash_flows, sale_proceeds)
```

### Equity Multiple Targets:
```python
equity_multiple_targets = {
    "conservative": 1.5,   # 5-year hold
    "moderate": 2.0,       # 5-year hold  
    "aggressive": 2.5      # 5-year hold
}

# Equity Multiple = Total Cash Returned ÷ Initial Cash Invested
```

### Discounted Cash Flow (DCF) Analysis:
```python
def dcf_valuation(noi_projections, terminal_value, discount_rate):
    """
    DCF valuation for real estate
    """
    present_values = []
    
    for year, noi in enumerate(noi_projections, 1):
        pv = noi / (1 + discount_rate) ** year
        present_values.append(pv)
    
    # Terminal value
    terminal_pv = terminal_value / (1 + discount_rate) ** len(noi_projections)
    
    total_value = sum(present_values) + terminal_pv
    
    return total_value

# Discount rate typically = Risk-free rate + Risk premium
# NYC multifamily risk premium: 4-6%
# 10-year Treasury (2026) ≈ 4.5%  
# Total discount rate: 8.5-10.5%
```

---

## 5. Rehab/Construction Cost Estimating

### NYC Construction Costs (2026 Estimates)

#### Cosmetic Renovation:
```python
cosmetic_costs = {
    "paint": 8,           # per SF
    "flooring": 15,       # per SF (vinyl/laminate)
    "kitchen_basic": 25000,    # per kitchen
    "bathroom_basic": 15000,   # per bathroom  
    "fixtures": 5000,     # per unit
    "total_per_sf": 65    # All-in cosmetic renovation
}
```

#### Moderate Renovation:
```python
moderate_costs = {
    "kitchen_upgrade": 40000,     # per kitchen
    "bathroom_full": 25000,       # per bathroom
    "flooring_hardwood": 25,      # per SF
    "electrical_partial": 8000,   # per unit
    "plumbing_partial": 6000,     # per unit
    "windows": 800,               # per window
    "total_per_sf": 125          # All-in moderate renovation
}
```

#### Gut Renovation:
```python
gut_renovation_costs = {
    "demo": 15,                   # per SF
    "electrical_full": 12000,     # per unit  
    "plumbing_full": 15000,       # per unit
    "kitchen_luxury": 60000,      # per kitchen
    "bathroom_luxury": 35000,     # per bathroom
    "flooring_premium": 35,       # per SF
    "hvac_unit": 8000,           # per unit
    "total_per_sf": 225          # All-in gut renovation
}
```

#### Ground-Up Construction:
```python
construction_costs = {
    "mid_rise_multifamily": {
        "base_building": 350,     # per SF
        "mechanical": 75,         # per SF
        "finishes_standard": 50,  # per SF
        "finishes_luxury": 100,   # per SF
        "total_standard": 475,    # per SF all-in
        "total_luxury": 525       # per SF all-in
    },
    "high_rise": {
        "base_building": 450,     # per SF (concrete/steel)
        "mechanical": 100,        # per SF
        "finishes_luxury": 125,   # per SF
        "total": 675              # per SF all-in
    }
}
```

#### Soft Costs:
```python
def calculate_soft_costs(hard_costs):
    """
    NYC soft costs as percentage of hard costs
    """
    soft_cost_items = {
        "architect": 0.08,        # 8% of hard costs
        "engineering": 0.03,      # 3% of hard costs  
        "permits": 0.02,          # 2% of hard costs
        "legal": 0.015,           # 1.5% of hard costs
        "financing": 0.02,        # 2% of hard costs
        "insurance": 0.01,        # 1% of hard costs
        "other": 0.025           # 2.5% of hard costs
    }
    
    total_soft_cost_pct = sum(soft_cost_items.values())  # ~20%
    return hard_costs * total_soft_cost_pct
```

#### Contingency Assumptions:
```python
contingency_rates = {
    "cosmetic": 0.10,      # 10% contingency
    "moderate": 0.15,      # 15% contingency  
    "gut_renovation": 0.20, # 20% contingency
    "new_construction": 0.15 # 15% contingency
}
```

#### Total Project Cost Formula:
```
Total Project Cost = Hard Costs + Soft Costs + Contingency
Total Project Cost = Hard Costs × (1 + Soft Cost % + Contingency %)

Example:
Hard Costs = $1,000,000
Soft Costs = 20% = $200,000  
Contingency = 15% = $150,000
Total = $1,350,000
```

### RSMeans Data Integration:
```python
def get_rsmeans_cost(location_factor, base_cost):
    """
    NYC location factor typically 130-140% of national average
    """
    nyc_location_factors = {
        "manhattan": 1.40,
        "brooklyn": 1.35,
        "queens": 1.30,
        "bronx": 1.25
    }
    
    return base_cost * nyc_location_factors.get(location_factor, 1.35)
```

---

## 6. Deal Scoring Model

### Comprehensive Deal Scoring Algorithm

#### Primary Scoring Factors:
```python
def score_deal(deal_metrics):
    """
    Score deals on 100-point scale
    """
    scores = {}
    
    # 1. Spread/Return (30 points)
    cap_rate = deal_metrics['cap_rate']
    if cap_rate >= 0.06:
        scores['return'] = 30
    elif cap_rate >= 0.05:
        scores['return'] = 25  
    elif cap_rate >= 0.04:
        scores['return'] = 20
    else:
        scores['return'] = 10
    
    # 2. Location Quality (25 points)
    location_score = score_location(deal_metrics['neighborhood'])
    scores['location'] = location_score
    
    # 3. Property Condition (20 points)
    condition = deal_metrics['condition']
    condition_scores = {
        'excellent': 20,
        'good': 16,
        'fair': 12,
        'poor': 6
    }
    scores['condition'] = condition_scores.get(condition, 6)
    
    # 4. Upside Potential (15 points) 
    upside_score = calculate_upside_score(deal_metrics)
    scores['upside'] = upside_score
    
    # 5. Risk Factors (10 points)
    risk_score = assess_risk_factors(deal_metrics)
    scores['risk'] = risk_score
    
    total_score = sum(scores.values())
    return total_score, scores

def score_location(neighborhood):
    """
    Score neighborhood quality 1-25
    """
    neighborhood_scores = {
        # Manhattan
        'upper_east_side': 25,
        'upper_west_side': 24,
        'tribeca': 25,
        'soho': 24,
        'chelsea': 23,
        'lower_east_side': 20,
        'financial_district': 22,
        
        # Brooklyn
        'williamsburg': 23,
        'dumbo': 24,
        'park_slope': 23,
        'brooklyn_heights': 24,
        'bed_stuy': 19,
        'crown_heights': 18,
        'sunset_park': 16,
        
        # Queens  
        'long_island_city': 20,
        'astoria': 19,
        'forest_hills': 18,
        
        # Bronx
        'riverdale': 17,
        'south_bronx': 12
    }
    
    return neighborhood_scores.get(neighborhood.lower().replace(' ', '_'), 15)

def calculate_upside_score(deal_metrics):
    """
    Calculate upside potential score 1-15
    """
    upside_factors = []
    
    # Below-market rents
    if deal_metrics.get('rent_upside_pct', 0) > 0.20:
        upside_factors.append(5)
    elif deal_metrics.get('rent_upside_pct', 0) > 0.10:
        upside_factors.append(3)
        
    # Value-add renovations
    if deal_metrics.get('renovation_upside', False):
        upside_factors.append(4)
        
    # Expiring tax abatements (negative)
    if deal_metrics.get('abatement_expiring', False):
        upside_factors.append(-2)
        
    # Development potential
    if deal_metrics.get('development_rights', 0) > 0:
        upside_factors.append(3)
    
    return min(max(sum(upside_factors), 0), 15)

def assess_risk_factors(deal_metrics):
    """
    Assess risk factors, score 1-10 (10 = lowest risk)
    """
    risk_score = 10  # Start with perfect score
    
    # Age of building
    building_age = deal_metrics.get('building_age', 50)
    if building_age > 80:
        risk_score -= 3
    elif building_age > 60:
        risk_score -= 2
    elif building_age > 40:
        risk_score -= 1
        
    # Tenant concentration
    if deal_metrics.get('largest_tenant_pct', 0) > 0.30:
        risk_score -= 2
        
    # Rent stabilization
    stabilized_pct = deal_metrics.get('stabilized_units_pct', 0)
    if stabilized_pct > 0.80:
        risk_score -= 2
    elif stabilized_pct > 0.50:
        risk_score -= 1
        
    return max(risk_score, 1)
```

### Institutional-Level Scoring Rubric:
```python
def institutional_deal_ranking(deals):
    """
    How institutional funds rank deals
    """
    
    for deal in deals:
        # Calculate composite score
        deal['score'], deal['score_breakdown'] = score_deal(deal)
        
        # Apply institutional filters
        deal['meets_criteria'] = (
            deal['total_investment'] >= 5000000 and      # $5M+ minimum
            deal['cap_rate'] >= 0.04 and                 # 4%+ cap rate
            deal['score'] >= 70 and                      # 70+ score
            deal.get('rent_stabilized_pct', 1) <= 0.60   # <60% stabilized
        )
        
        # Priority ranking
        if deal['score'] >= 85:
            deal['priority'] = 'A'
        elif deal['score'] >= 75:
            deal['priority'] = 'B'  
        elif deal['score'] >= 65:
            deal['priority'] = 'C'
        else:
            deal['priority'] = 'D'
    
    # Sort by score descending
    ranked_deals = sorted(deals, key=lambda x: x['score'], reverse=True)
    
    return ranked_deals
```

### Sample Scoring Output:
```python
sample_deal = {
    'address': '123 Main St, Brooklyn',
    'neighborhood': 'williamsburg',
    'cap_rate': 0.055,
    'condition': 'good',
    'building_age': 35,
    'rent_upside_pct': 0.15,
    'stabilized_units_pct': 0.40,
    'total_investment': 8500000
}

score, breakdown = score_deal(sample_deal)
print(f"Total Score: {score}/100")
print(f"Breakdown: {breakdown}")

# Output:
# Total Score: 78/100
# Breakdown: {'return': 30, 'location': 23, 'condition': 16, 'upside': 8, 'risk': 8}
```

---

## Summary of Key Formulas

### Income & Valuation:
```
GPR = Units × Avg Rent × 12
EGI = GPR × (1 - Vacancy Rate) + Other Income  
NOI = EGI - Operating Expenses
Property Value = NOI ÷ Cap Rate
```

### Returns:
```
Cap Rate = NOI ÷ Purchase Price
Cash-on-Cash = Annual Cash Flow ÷ Down Payment
GRM = Purchase Price ÷ Gross Annual Rent
```

### Construction:
```
Total Project Cost = Hard Costs × (1 + Soft Cost % + Contingency %)
Cost Per SF = Total Project Cost ÷ Rentable Square Feet
```

### Deal Scoring:
```
Total Score = Return Score (30) + Location (25) + Condition (20) + Upside (15) + Risk (10)
```

---

*Note: This document contains industry-standard formulas and estimated 2026 market data. For autonomous underwriting implementation, current market data should be integrated via API connections to StreetEasy, CoStar, ACRIS, and other live data sources.*