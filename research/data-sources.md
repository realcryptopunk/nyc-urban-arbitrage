# NYC Public Records Data Sources for Real Estate Investment Platform

**Research Date:** February 16, 2026  
**Status:** Comprehensive analysis of NYC public data sources for real estate investment analysis

---

## Executive Summary

NYC offers extensive public data for real estate analysis, but accessing it requires multiple approaches. Most sources don't offer traditional REST APIs. Instead, data is available through:
- NYC Open Data portal (Socrata/SODA APIs)
- Direct web scraping of government portals
- Bulk downloads from various agencies
- Third-party consolidated databases (NYCDB)

**Key Finding:** The open-source **NYCDB (NYC Database)** project provides the most comprehensive and developer-friendly access to NYC real estate data, consolidating 40+ datasets into a single PostgreSQL database with clean schemas and regular updates.

---

## 1. ACRIS (Automated City Register Information System)

**URL:** https://a836-acris.nyc.gov/

### Data Access Methods
- **Web Interface:** Browser-based search by property address, BBL, document type
- **Bulk Data:** Available through NYC Open Data portal
- **API:** SODA API via NYC Open Data (data.cityofnewyork.us)
- **Consolidated Access:** NYCDB project provides cleaned, normalized ACRIS data

### Available Data
- **Property Records:** Deeds, mortgages, federal tax liens
- **Document Types:** All real property transactions and encumbrances
- **Foreclosure Indicators:** "Referee Deeds" and "Notice of Pendency" (lis pendens)
- **Coverage:** Manhattan, Queens, Bronx, Brooklyn (Staten Island uses separate system)

### Data Format
- **Raw:** Multiple CSV files with relational structure
- **Tables:** Master documents, property legals, parties, references, remarks
- **Key Field:** 16-character Document ID links all related records
- **BBL Integration:** Properties linked via Borough-Block-Lot identifiers

### Rate Limits
- **NYC Open Data:** Standard SODA API limits (1000 requests/hour for anonymous, 10,000/hour with app token)
- **Web Interface:** No documented limits but designed for single-property lookups

### BBL Search Capability
✅ **Yes** - Can search by BBL through both web interface and bulk data  
✅ **Foreclosure Signals** - Referee Deeds indicate completed foreclosures, Notice of Pendency indicates active foreclosure proceedings

### Bulk Download Options
✅ **Available** - Full dataset downloads through NYC Open Data, updated regularly

---

## 2. NYC ZoLa (Zoning & Land Use Application)

**URL:** https://zola.planning.nyc.gov/

### Data Access Methods
- **Web Interface:** Interactive map-based application
- **No Direct API:** ZoLa is a web application, not an API service
- **Data Source:** Underlying data available through NYC Open Data and PLUTO

### Available Data
- **Zoning Districts:** Current zoning classifications
- **Max FAR (Floor Area Ratio):** Development density limits
- **Land Use Categories:** Existing property usage classifications
- **Special Districts:** Overlay zones and special purpose districts

### Data Format
- **Web App Only:** Data presented through interactive interface
- **Underlying Data:** Available in PLUTO dataset (see section 6)

### Rate Limits
- **Web Interface:** Standard web usage limits
- **Scraping:** Not recommended - use PLUTO data instead

### BBL Search Capability
✅ **Yes** - Can search by address or navigate to specific lots
⚠️ **No Direct BBL Input** - Must search by address or map navigation

### API Status
❌ **No API** - ZoLa is a frontend application, not a data service

---

## 3. NYC DOB (Department of Buildings)

**URL:** https://www.nyc.gov/site/buildings/

### Data Access Methods
- **DOB NOW:** Web-based portal for permit applications and searches
- **Bulk Data:** Available through NYC Open Data portal
- **No Direct API:** DOB doesn't offer a standalone API service
- **NYCDB Integration:** Comprehensive DOB datasets in consolidated database

### Available Data
- **Building Violations:** Notice of Violations (NOVs) by property
- **Permits & Jobs:** Construction permits, job filings, certificates
- **Complaints:** Public complaints about building conditions
- **Vacate Orders:** Emergency orders to vacate dangerous buildings
- **Safety Violations:** Immediate safety hazards

### Data Format
- **CSV Downloads:** Multiple datasets available
- **Relational:** Linked by BBL and permit/complaint numbers
- **Updates:** Regular refreshes (daily to weekly depending on dataset)

### Rate Limits
- **NYC Open Data:** Standard SODA API limits
- **Web Portal:** Designed for individual property searches

### BBL Search Capability
✅ **Yes** - Can search violations and permits by BBL
✅ **Distress Indicators** - Emergency violations, vacate orders signal property distress

### API Status
❌ **No Direct API** - Data accessible through NYC Open Data portal APIs

---

## 4. NYC HPD (Housing Preservation & Development)

**URL:** https://www.nyc.gov/site/hpd/

### Data Access Methods
- **Web Portal:** HPD Connect for searching violations and complaints
- **Bulk Data:** Extensive datasets through NYC Open Data
- **No Direct API:** HPD doesn't offer standalone API service
- **NYCDB Integration:** Comprehensive HPD data cleaning and consolidation

### Available Data
- **Housing Violations:** Code violations for residential properties
- **Emergency Violations:** Hazardous conditions requiring immediate attention
- **Complaints:** Tenant and public complaints about housing conditions
- **Litigations:** Legal actions against property owners
- **Registrations:** Required annual registration of rental properties
- **Affordable Housing:** HPD-supported housing developments and programs

### Data Format
- **Multiple CSV files:** Violations, complaints, registrations, etc.
- **BBL-linked:** All records tied to property identifiers
- **Historical:** Data going back multiple years

### Rate Limits
- **NYC Open Data:** Standard SODA API limits
- **Web Interface:** Individual property search focus

### BBL Search Capability
✅ **Yes** - All HPD data searchable by BBL
✅ **Emergency Violations** - Class A (hazardous) violations indicate property distress
✅ **Pattern Analysis** - Multiple violations/complaints suggest problematic properties

### Distress Indicators
- **Class A Violations:** Immediately hazardous conditions
- **Emergency Repairs:** HPD-performed repairs billed to owner
- **Alternative Enforcement Program (AEP):** Properties with persistent violations

---

## 5. NYC Open Data Portal

**URL:** https://opendata.cityofnewyork.us/ | **Data Catalog:** https://data.cityofnewyork.us/

### Platform Details
- **Technology:** Socrata platform (now Tyler Technologies Data & Insights)
- **API:** SODA (Socrata Open Data API) for programmatic access
- **Coverage:** 3000+ datasets across all NYC agencies

### Real Estate Datasets Available
- **ACRIS:** Complete property records dataset
- **DOB:** Building permits, violations, complaints, jobs
- **HPD:** Housing violations, complaints, registrations
- **DOF:** Property sales, tax assessments, exemptions
- **DCP:** PLUTO tax lot data, zoning information
- **Evictions:** Marshal and executed evictions
- **Property Sales:** Rolling sales data, annualized sales

### API Access
- **Endpoint Format:** `https://data.cityofnewyork.us/resource/{dataset_id}.json`
- **Authentication:** App tokens recommended for higher rate limits
- **Query Language:** SoQL (Socrata Query Language) for filtering/sorting

### Rate Limits
- **Anonymous:** 1,000 requests per hour
- **With App Token:** 10,000 requests per hour
- **Premium:** Higher limits available for registered developers

### Data Format
- **JSON, CSV, XML:** Multiple export formats
- **Real-time:** Many datasets update daily or weekly
- **Historical:** Archives of past versions maintained

### Property Valuations & Sales Data
✅ **DOF Rolling Sales:** Recent property sales with prices  
✅ **Property Tax Assessments:** Annual assessed values  
✅ **Tax Exemptions:** Properties with assessment reductions  
✅ **Market Value:** Department of Finance market valuations

---

## 6. NYC PLUTO (Primary Land Use Tax Lot Output)

**Original URL:** https://www1.nyc.gov/site/planning/data-maps/open-data/dwn-pluto-mappluto.page  
**NYC Open Data:** https://data.cityofnewyork.us/City-Government/Primary-Land-Use-Tax-Lot-Output-PLUTO-/64uk-42ks

### Data Access Methods
- **Bulk Download:** Shapefile and CSV formats
- **API Access:** Through NYC Open Data SODA API
- **NYCDB:** Normalized and regularly updated version

### Available Data
- **Tax Lot Characteristics:** Lot area, frontage, depth, irregularity
- **Building Characteristics:** Square footage, stories, year built
- **Zoning Information:** Zoning districts, FAR maximums
- **Geographic Data:** Coordinates, census tracts, community districts
- **Land Use:** Current usage categories (residential, commercial, etc.)

### Data Format
- **70+ Fields:** Comprehensive property characteristics
- **CSV/Shapefile:** Geographic and tabular formats
- **Monthly Updates:** Regular refresh cycle
- **Historical Versions:** Multiple years of PLUTO data available

### FAR and Zoning Data
✅ **Maximum FAR:** Development potential for each lot  
✅ **Current FAR:** Existing building density  
✅ **Zoning Districts:** R1-R10, C1-C8, M1-M3 classifications  
✅ **Land Use Categories:** 11 primary categories with subcategories

### Rate Limits
- **Download:** No restrictions on bulk downloads
- **API:** Standard NYC Open Data limits

---

## 7. NYC Property Tax Data (DOF)

**Department:** NYC Department of Finance  
**Web Portal:** https://www1.nyc.gov/site/finance/taxes/property.page

### Data Access Methods
- **Property Tax Database:** Web search by address or BBL
- **NYC Open Data:** Multiple DOF datasets available
- **Bulk Downloads:** Annual assessment rolls
- **NYCDB Integration:** Cleaned and integrated tax data

### Available Data
- **Assessed Values:** Annual property assessments
- **Tax Bills:** Amount owed and payment status
- **Exemptions:** Tax reduction programs (STAR, Senior, etc.)
- **Market Values:** DOF estimate of market value
- **Property Class:** Tax classification system

### BBL Search Capability
✅ **Yes** - Primary search method is BBL
✅ **Historical Data** - Multi-year assessment history
✅ **Tax Burden Analysis** - Effective tax rates calculable

### Data Format
- **Web Interface:** Individual property lookups
- **Bulk Files:** Annual assessment rolls in various formats
- **API:** Through NYC Open Data portal

---

## Address to BBL Conversion

### NYC Geoclient API
- **Status:** Available but requires registration
- **Function:** Converts addresses to BBL identifiers
- **Accuracy:** High accuracy for valid NYC addresses
- **Rate Limits:** Varies by access level

### Alternative Methods
1. **PLUTO Dataset:** Contains address-to-BBL mappings
2. **Property Address Directory (PAD):** Comprehensive address database
3. **NYCDB:** Integrated address normalization and BBL lookup

### BBL Format
- **Structure:** Borough (1 digit) + Block (5 digits) + Lot (4 digits)
- **Example:** 1001234567 = Manhattan, Block 123, Lot 4567
- **Boroughs:** 1=Manhattan, 2=Bronx, 3=Brooklyn, 4=Queens, 5=Staten Island

---

## Python Libraries & Tools

### NYCDB - Primary Recommendation
**GitHub:** https://github.com/nycdb/nycdb  
**License:** AGPLv3

#### Capabilities
- **40+ Datasets:** Comprehensive NYC housing and property data
- **PostgreSQL Database:** Normalized schemas, proper relationships
- **Regular Updates:** Automated data refresh processes
- **Data Cleaning:** Handles inconsistencies and formatting issues

#### Key Datasets Included
- **ACRIS:** Complete property records
- **PLUTO:** Tax lot characteristics  
- **DOB:** Violations, permits, complaints
- **HPD:** Housing violations and registrations
- **DOF:** Sales data and tax information
- **Evictions:** Court and marshal records
- **Boundaries:** Political and administrative districts

#### Usage
```bash
# Install
pip install nycdb

# Download and load ACRIS data
nycdb --download acris
nycdb --load acris

# Download and load PLUTO
nycdb --download pluto_latest  
nycdb --load pluto_latest
```

### Other Python Tools
- **nyc-geoclient:** Wrapper for NYC Geoclient API
- **sodapy:** Generic Socrata API client for NYC Open Data
- **geopandas:** For working with PLUTO spatial data

---

## Legal Considerations for Web Scraping

### NYC Government Sites
- **Terms of Service:** Most NYC sites prohibit automated scraping
- **Rate Limiting:** Aggressive scraping may trigger IP blocks
- **Alternative Access:** Use official APIs and bulk downloads when available

### Recommendations
1. **Use Official APIs First:** NYC Open Data portal provides most data
2. **Bulk Downloads:** Preferred over real-time scraping
3. **Respect Rate Limits:** Follow documented API limitations
4. **Cache Locally:** Avoid repeated requests for static data
5. **Attribution Required:** Credit data sources appropriately

### Best Practices
- **robots.txt Compliance:** Check robots.txt before scraping
- **User-Agent Headers:** Identify your application clearly
- **Request Spacing:** Limit request frequency
- **Error Handling:** Implement graceful failure handling

---

## Implementation Recommendations

### For Real Estate Investment Platform

1. **Primary Data Source:** Implement NYCDB as core data infrastructure
2. **Real-Time Updates:** Use NYC Open Data APIs for recent activity
3. **Address Normalization:** Implement BBL conversion for all addresses  
4. **Foreclosure Tracking:** Monitor ACRIS for referee deeds and lis pendens
5. **Distress Indicators:** Combine HPD violations, DOB violations, and tax liens
6. **Market Analysis:** Use DOF sales data and PLUTO for comparables

### Technical Architecture
```
NYC Open Data APIs → Data Pipeline → PostgreSQL (NYCDB Schema)
                                        ↓
Address/BBL Normalization → Property Intelligence Engine
                                        ↓  
Real Estate Investment Platform APIs
```

### Update Frequency
- **ACRIS:** Weekly updates recommended
- **Violations:** Daily updates for active monitoring
- **Sales Data:** Monthly updates sufficient
- **PLUTO:** Quarterly updates (published monthly)

---

## Rate Limits Summary

| Source | Anonymous | With Token | Notes |
|--------|-----------|------------|-------|
| NYC Open Data | 1,000/hour | 10,000/hour | App token free |
| ACRIS Web | Unlimited* | N/A | *For reasonable use |
| ZoLa | Unlimited* | N/A | *Web interface only |
| DOB NOW | Unlimited* | N/A | *Individual searches |
| HPD Connect | Unlimited* | N/A | *Individual searches |

**Note:** "Unlimited" web interfaces are designed for human use and may block aggressive automated access.

---

## Data Quality & Limitations

### Common Issues
- **Address Standardization:** Inconsistent formatting across datasets
- **BBL Changes:** Lot splits and mergers create historical discontinuities  
- **Update Delays:** Some datasets lag real-world events by weeks/months
- **Missing Records:** Not all transactions/violations captured systematically

### Data Validation
- **Cross-Reference:** Verify critical data across multiple sources
- **Temporal Consistency:** Check for logical date sequences
- **Completeness Checks:** Monitor for systematic gaps in coverage

---

**Research completed.** This analysis provides comprehensive coverage of NYC public records sources for real estate investment analysis, with emphasis on programmatic access methods and data integration strategies.