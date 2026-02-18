"""
Seed the database with ~20 realistic NYC properties and related data.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import date, datetime
from decimal import Decimal
from api.database import SessionLocal, create_tables
from api.models import Property, Deal, FinancialAnalysis, Violation


PROPERTIES = [
    # 1 - Bed-Stuy brownstone (BRRRR)
    dict(bbl="3016120045", block=1612, lot=45, address="123 Hancock St", borough="Brooklyn",
         zip_code="11216", neighborhood="Bedford-Stuyvesant", building_class="C0",
         property_class="1", units=4, building_area=4800, lot_area=2000, year_built=1910,
         stories=3, zoning="R6B", far=Decimal("2.00"), built_far=Decimal("2.40"),
         unused_far=Decimal("0.00"), assessed_value=450000, market_value=1800000,
         annual_tax=Decimal("18500"), elevator=False, parking_spaces=0, rent_stabilized_units=2),
    # 2 - South Bronx 20-unit (Value-Add)
    dict(bbl="2023400012", block=2340, lot=12, address="890 Southern Blvd", borough="Bronx",
         zip_code="10459", neighborhood="Longwood", building_class="D1",
         property_class="2", units=20, building_area=18000, lot_area=5000, year_built=1928,
         stories=5, zoning="R7-1", far=Decimal("3.44"), built_far=Decimal("3.60"),
         unused_far=Decimal("0.00"), assessed_value=1200000, market_value=4800000,
         annual_tax=Decimal("62000"), elevator=False, parking_spaces=0, rent_stabilized_units=18),
    # 3 - LIC vacant lot (Development)
    dict(bbl="4004830022", block=483, lot=22, address="45-10 Davis St", borough="Queens",
         zip_code="11101", neighborhood="Long Island City", building_class="V0",
         property_class="4", units=0, building_area=0, lot_area=12000, year_built=None,
         stories=0, zoning="M1-4/R7A", far=Decimal("4.60"), built_far=Decimal("0.00"),
         unused_far=Decimal("4.60"), assessed_value=2400000, market_value=6000000,
         annual_tax=Decimal("95000"), elevator=False, parking_spaces=0, rent_stabilized_units=0),
    # 4 - East New York foreclosure (Distressed)
    dict(bbl="3041520033", block=4152, lot=33, address="654 New Lots Ave", borough="Brooklyn",
         zip_code="11207", neighborhood="East New York", building_class="S1",
         property_class="2a", units=6, building_area=5400, lot_area=2500, year_built=1940,
         stories=3, zoning="R6", far=Decimal("2.43"), built_far=Decimal("2.16"),
         unused_far=Decimal("0.27"), assessed_value=280000, market_value=1100000,
         annual_tax=Decimal("14200"), elevator=False, parking_spaces=0, rent_stabilized_units=6),
    # 5 - Bushwick 6-unit (Wholesale)
    dict(bbl="3032710055", block=3271, lot=55, address="312 Knickerbocker Ave", borough="Brooklyn",
         zip_code="11237", neighborhood="Bushwick", building_class="C0",
         property_class="2a", units=6, building_area=6000, lot_area=2200, year_built=1925,
         stories=3, zoning="R6", far=Decimal("2.43"), built_far=Decimal("2.73"),
         unused_far=Decimal("0.00"), assessed_value=340000, market_value=1350000,
         annual_tax=Decimal("16800"), elevator=False, parking_spaces=0, rent_stabilized_units=4),
    # 6 - Astoria 50-unit (Value-Add)
    dict(bbl="4005670018", block=567, lot=18, address="25-15 Astoria Blvd", borough="Queens",
         zip_code="11102", neighborhood="Astoria", building_class="D7",
         property_class="2c", units=50, building_area=45000, lot_area=10000, year_built=1962,
         stories=6, zoning="R6", far=Decimal("2.43"), built_far=Decimal("4.50"),
         unused_far=Decimal("0.00"), assessed_value=4500000, market_value=18000000,
         annual_tax=Decimal("185000"), elevator=True, parking_spaces=20, rent_stabilized_units=45),
    # 7 - Crown Heights 12-unit (BRRRR)
    dict(bbl="3012340067", block=1234, lot=67, address="789 St Marks Ave", borough="Brooklyn",
         zip_code="11213", neighborhood="Crown Heights", building_class="C7",
         property_class="2b", units=12, building_area=10800, lot_area=3200, year_built=1915,
         stories=4, zoning="R6B", far=Decimal("2.00"), built_far=Decimal("3.38"),
         unused_far=Decimal("0.00"), assessed_value=780000, market_value=3100000,
         annual_tax=Decimal("38000"), elevator=False, parking_spaces=0, rent_stabilized_units=10),
    # 8 - Harlem 8-unit (Value-Add)
    dict(bbl="1019450028", block=1945, lot=28, address="215 W 134th St", borough="Manhattan",
         zip_code="10030", neighborhood="Harlem", building_class="C0",
         property_class="2b", units=8, building_area=7200, lot_area=2000, year_built=1920,
         stories=4, zoning="R7-2", far=Decimal("3.44"), built_far=Decimal("3.60"),
         unused_far=Decimal("0.00"), assessed_value=900000, market_value=3600000,
         annual_tax=Decimal("42000"), elevator=False, parking_spaces=0, rent_stabilized_units=6),
    # 9 - Mott Haven mixed-use (Development)
    dict(bbl="2022800044", block=2280, lot=44, address="330 E 138th St", borough="Bronx",
         zip_code="10454", neighborhood="Mott Haven", building_class="K4",
         property_class="4", units=4, building_area=6000, lot_area=5000, year_built=1935,
         stories=2, zoning="M1-2/R7X", far=Decimal("5.00"), built_far=Decimal("1.20"),
         unused_far=Decimal("3.80"), assessed_value=500000, market_value=2000000,
         annual_tax=Decimal("48000"), elevator=False, parking_spaces=3, rent_stabilized_units=0),
    # 10 - Flatbush 3-family (BRRRR)
    dict(bbl="3050120011", block=5012, lot=11, address="456 Flatbush Ave", borough="Brooklyn",
         zip_code="11225", neighborhood="Flatbush", building_class="A5",
         property_class="1", units=3, building_area=3600, lot_area=1800, year_built=1930,
         stories=2, zoning="R6", far=Decimal("2.43"), built_far=Decimal("2.00"),
         unused_far=Decimal("0.43"), assessed_value=250000, market_value=1000000,
         annual_tax=Decimal("11500"), elevator=False, parking_spaces=1, rent_stabilized_units=0),
    # 11 - Jamaica Queens strip (Wholesale)
    dict(bbl="4098760033", block=9876, lot=33, address="160-10 Jamaica Ave", borough="Queens",
         zip_code="11432", neighborhood="Jamaica", building_class="K1",
         property_class="4", units=2, building_area=8000, lot_area=4000, year_built=1955,
         stories=2, zoning="C4-3A", far=Decimal("4.00"), built_far=Decimal("2.00"),
         unused_far=Decimal("2.00"), assessed_value=600000, market_value=2400000,
         annual_tax=Decimal("72000"), elevator=False, parking_spaces=5, rent_stabilized_units=0),
    # 12 - Washington Heights 15-unit (Value-Add)
    dict(bbl="1021580019", block=2158, lot=19, address="600 W 181st St", borough="Manhattan",
         zip_code="10033", neighborhood="Washington Heights", building_class="D1",
         property_class="2c", units=15, building_area=13500, lot_area=2500, year_built=1924,
         stories=6, zoning="R7-2", far=Decimal("3.44"), built_far=Decimal("5.40"),
         unused_far=Decimal("0.00"), assessed_value=1100000, market_value=4400000,
         annual_tax=Decimal("52000"), elevator=True, parking_spaces=0, rent_stabilized_units=14),
    # 13 - Sunset Park warehouse (Development)
    dict(bbl="3008540077", block=854, lot=77, address="220 36th St", borough="Brooklyn",
         zip_code="11232", neighborhood="Sunset Park", building_class="F1",
         property_class="4", units=0, building_area=20000, lot_area=8000, year_built=1945,
         stories=2, zoning="M1-2D", far=Decimal("2.00"), built_far=Decimal("2.50"),
         unused_far=Decimal("0.00"), assessed_value=1800000, market_value=7200000,
         annual_tax=Decimal("110000"), elevator=False, parking_spaces=10, rent_stabilized_units=0),
    # 14 - Fordham Bronx 10-unit (Distressed)
    dict(bbl="2032110056", block=3211, lot=56, address="2475 Grand Concourse", borough="Bronx",
         zip_code="10468", neighborhood="Fordham", building_class="D1",
         property_class="2b", units=10, building_area=9000, lot_area=3000, year_built=1938,
         stories=5, zoning="R7-1", far=Decimal("3.44"), built_far=Decimal("3.00"),
         unused_far=Decimal("0.44"), assessed_value=520000, market_value=2100000,
         annual_tax=Decimal("28000"), elevator=False, parking_spaces=0, rent_stabilized_units=10),
    # 15 - Bed-Stuy mixed-use (Wholesale)
    dict(bbl="3017890023", block=1789, lot=23, address="987 Fulton St", borough="Brooklyn",
         zip_code="11238", neighborhood="Bedford-Stuyvesant", building_class="K2",
         property_class="2a", units=4, building_area=5200, lot_area=2000, year_built=1922,
         stories=3, zoning="R6A", far=Decimal("3.00"), built_far=Decimal("2.60"),
         unused_far=Decimal("0.40"), assessed_value=420000, market_value=1680000,
         annual_tax=Decimal("20500"), elevator=False, parking_spaces=0, rent_stabilized_units=2),
    # 16 - Staten Island 2-family (BRRRR)
    dict(bbl="5012340015", block=1234, lot=15, address="145 Victory Blvd", borough="Staten Island",
         zip_code="10301", neighborhood="St. George", building_class="B1",
         property_class="1", units=2, building_area=2400, lot_area=3000, year_built=1950,
         stories=2, zoning="R3-2", far=Decimal("0.50"), built_far=Decimal("0.80"),
         unused_far=Decimal("0.00"), assessed_value=180000, market_value=720000,
         annual_tax=Decimal("8500"), elevator=False, parking_spaces=2, rent_stabilized_units=0),
    # 17 - Inwood 24-unit (Value-Add)
    dict(bbl="1022340041", block=2234, lot=41, address="50 Vermilyea Ave", borough="Manhattan",
         zip_code="10034", neighborhood="Inwood", building_class="D3",
         property_class="2c", units=24, building_area=21600, lot_area=4000, year_built=1930,
         stories=6, zoning="R7A", far=Decimal("4.00"), built_far=Decimal("5.40"),
         unused_far=Decimal("0.00"), assessed_value=1600000, market_value=6400000,
         annual_tax=Decimal("75000"), elevator=True, parking_spaces=0, rent_stabilized_units=22),
    # 18 - Ridgewood Queens 8-unit (BRRRR)
    dict(bbl="4035670088", block=3567, lot=88, address="60-25 Myrtle Ave", borough="Queens",
         zip_code="11385", neighborhood="Ridgewood", building_class="C0",
         property_class="2b", units=8, building_area=7200, lot_area=2500, year_built=1918,
         stories=3, zoning="R5B", far=Decimal("1.35"), built_far=Decimal("2.88"),
         unused_far=Decimal("0.00"), assessed_value=480000, market_value=1900000,
         annual_tax=Decimal("24000"), elevator=False, parking_spaces=0, rent_stabilized_units=6),
    # 19 - Brownsville tax lien (Distressed)
    dict(bbl="3036450029", block=3645, lot=29, address="1820 Pitkin Ave", borough="Brooklyn",
         zip_code="11212", neighborhood="Brownsville", building_class="C0",
         property_class="2a", units=6, building_area=4800, lot_area=2000, year_built=1935,
         stories=3, zoning="R6", far=Decimal("2.43"), built_far=Decimal("2.40"),
         unused_far=Decimal("0.03"), assessed_value=220000, market_value=880000,
         annual_tax=Decimal("12000"), elevator=False, parking_spaces=0, rent_stabilized_units=6),
    # 20 - Flushing mixed-use (Development)
    dict(bbl="4050120066", block=5012, lot=66, address="136-20 Roosevelt Ave", borough="Queens",
         zip_code="11354", neighborhood="Flushing", building_class="K1",
         property_class="4", units=3, building_area=6000, lot_area=4000, year_built=1960,
         stories=2, zoning="C4-3A", far=Decimal("4.00"), built_far=Decimal("1.50"),
         unused_far=Decimal("2.50"), assessed_value=1400000, market_value=5600000,
         annual_tax=Decimal("88000"), elevator=False, parking_spaces=4, rent_stabilized_units=0),
]

# strategy/score per property index
ANALYSES = [
    (0,  "brrrr",       85, 25, Decimal("0.0720"), 192000, 540000, Decimal("6.80"), Decimal("2500.00")),
    (1,  "value_add",   78, 35, Decimal("0.0650"), 312000, 5200000, Decimal("7.20"), Decimal("1800.00")),
    (2,  "development", 92, 40, Decimal("0.0000"), 0,      12000000, Decimal("0.00"), Decimal("8000.00")),
    (3,  "distressed",  71, 55, Decimal("0.0810"), 96000,  1200000, Decimal("5.50"), Decimal("3200.00")),
    (4,  "wholesale",   65, 30, Decimal("0.0690"), 144000, 1500000, Decimal("6.90"), Decimal("1500.00")),
    (5,  "value_add",   80, 30, Decimal("0.0580"), 780000, 20000000, Decimal("7.80"), Decimal("4000.00")),
    (6,  "brrrr",       88, 22, Decimal("0.0740"), 336000, 4800000, Decimal("6.50"), Decimal("3500.00")),
    (7,  "value_add",   74, 32, Decimal("0.0620"), 216000, 3800000, Decimal("7.10"), Decimal("2200.00")),
    (8,  "development", 86, 38, Decimal("0.0000"), 0,      8000000, Decimal("0.00"), Decimal("6000.00")),
    (9,  "brrrr",       72, 28, Decimal("0.0680"), 108000, 1100000, Decimal("7.00"), Decimal("2000.00")),
    (10, "wholesale",   68, 35, Decimal("0.0550"), 120000, 2600000, Decimal("8.00"), Decimal("1200.00")),
    (11, "value_add",   76, 30, Decimal("0.0630"), 360000, 5000000, Decimal("7.30"), Decimal("2800.00")),
    (12, "development", 83, 42, Decimal("0.0000"), 0,      10000000, Decimal("0.00"), Decimal("5000.00")),
    (13, "distressed",  69, 50, Decimal("0.0780"), 180000, 2300000, Decimal("5.80"), Decimal("2800.00")),
    (14, "wholesale",   62, 33, Decimal("0.0660"), 168000, 1800000, Decimal("6.50"), Decimal("1600.00")),
    (15, "brrrr",       70, 25, Decimal("0.0750"), 72000,  800000, Decimal("6.20"), Decimal("1800.00")),
    (16, "value_add",   77, 28, Decimal("0.0610"), 504000, 7000000, Decimal("7.40"), Decimal("3200.00")),
    (17, "brrrr",       82, 24, Decimal("0.0700"), 192000, 2100000, Decimal("6.60"), Decimal("2400.00")),
    (18, "distressed",  67, 52, Decimal("0.0820"), 84000,  950000, Decimal("5.40"), Decimal("3000.00")),
    (19, "development", 89, 36, Decimal("0.0000"), 0,      9500000, Decimal("0.00"), Decimal("7000.00")),
]

DEALS_DATA = [
    (0,  "sale",        1650000, date(2025, 11, 15), "ACRIS", "NYC Capital LLC", "BK Homes Inc"),
    (1,  "sale",        4200000, date(2025, 9, 3),   "ACRIS", "Bronx Holdings", "Southern Blvd Partners"),
    (2,  "listing",     5800000, date(2026, 1, 10),  "StreetEasy", None, None),
    (3,  "foreclosure", 780000,  date(2025, 12, 1),  "ACRIS", "Deutsche Bank", None),
    (4,  "sale",        1250000, date(2025, 10, 20), "ACRIS", "Maria Santos", "Quick Flip LLC"),
    (5,  "sale",        16500000, date(2025, 8, 5),  "ACRIS", "Astoria Realty Corp", "Metro Equity Group"),
    (6,  "sale",        2850000, date(2025, 7, 22),  "ACRIS", "Crown Holdings LLC", "Heights Capital"),
    (8,  "listing",     1900000, date(2026, 2, 1),   "LoopNet", None, None),
    (13, "foreclosure", 1500000, date(2025, 11, 8),  "ACRIS", "Wells Fargo", None),
    (18, "foreclosure", 620000,  date(2025, 12, 15), "ACRIS", "JPMorgan Chase", None),
    (19, "listing",     5200000, date(2026, 1, 25),  "StreetEasy", None, None),
]

VIOLATIONS_DATA = [
    (1,  "hpd", "HPD-2025-45678", "Failure to maintain — peeling paint in common areas", "class_b", "open", date(2025, 6, 15), Decimal("1500"), Decimal("8000")),
    (1,  "hpd", "HPD-2025-45679", "Inadequate heat — boiler malfunction", "class_c", "open", date(2025, 12, 1), Decimal("5000"), Decimal("25000")),
    (3,  "dob", "DOB-2025-12345", "Work without permit — illegal conversion", "major", "open", date(2025, 3, 20), Decimal("10000"), Decimal("45000")),
    (4,  "hpd", "HPD-2025-56789", "Vermin infestation — rats in basement", "class_b", "open", date(2025, 8, 10), Decimal("2500"), Decimal("5000")),
    (7,  "hpd", "HPD-2025-67890", "Broken windows — 3rd floor rear", "class_b", "open", date(2025, 9, 5), Decimal("1000"), Decimal("3000")),
    (13, "dob", "DOB-2025-23456", "Unsafe building — partial collapse risk", "major", "open", date(2025, 5, 18), Decimal("15000"), Decimal("120000")),
    (13, "hpd", "HPD-2025-78901", "No hot water — entire building", "class_c", "open", date(2025, 10, 22), Decimal("5000"), Decimal("15000")),
    (18, "hpd", "HPD-2025-89012", "Lead paint — units 1 and 3", "class_c", "open", date(2025, 7, 30), Decimal("3000"), Decimal("20000")),
]


def seed():
    create_tables()
    session = SessionLocal()
    try:
        # Properties
        props = []
        for p in PROPERTIES:
            prop = Property(**p)
            session.add(prop)
            props.append(prop)
        session.flush()  # get IDs

        # Analyses
        for idx, strategy, score, risk, cap, noi, est_val, grm, spread in ANALYSES:
            a = FinancialAnalysis(
                property_id=props[idx].id,
                strategy_type=strategy,
                deal_score=score,
                risk_score=risk,
                cap_rate=cap,
                net_operating_income=noi,
                estimated_value=est_val,
                grm=grm,
                spread=spread,
                analyst="seed",
                analysis_date=date(2026, 2, 1),
                version=1,
            )
            session.add(a)

        # Deals
        for idx, dtype, price, ddate, source, seller, buyer in DEALS_DATA:
            units = PROPERTIES[idx].get("units") or 1
            d = Deal(
                property_id=props[idx].id,
                deal_type=dtype,
                price=price,
                price_per_unit=Decimal(str(price // max(units, 1))),
                deal_date=ddate,
                source=source,
                seller=seller,
                buyer=buyer,
            )
            session.add(d)

        # Violations
        for idx, vtype, vid, desc, sev, stat, idate, penalty, cure_cost in VIOLATIONS_DATA:
            v = Violation(
                property_id=props[idx].id,
                violation_type=vtype,
                violation_id=vid,
                description=desc,
                severity=sev,
                status=stat,
                issue_date=idate,
                penalty=penalty,
                estimated_cure_cost=cure_cost,
            )
            session.add(v)

        session.commit()
        print(f"Seeded {len(props)} properties, {len(ANALYSES)} analyses, {len(DEALS_DATA)} deals, {len(VIOLATIONS_DATA)} violations")
    except Exception as e:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed()
