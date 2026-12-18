# Power BI dashboard: build guide

Build this yourself in Power BI Desktop (about 2–3 hours). Doing it yourself is the point: in the
interview you will be asked how you built it. Save the file as `powerbi/insurance_churn_dashboard.pbix`
and put screenshots of each page in `images/` (then add them to the README).

## 1. Load the data (Home → Get Data → Text/CSV)
Load these 5 files:
- `data/customers.csv`
- `data/policies.csv`
- `data/claims.csv`
- `data/service_tickets.csv`
- `outputs/upcoming_renewals_risk_scores.csv` (rename the query to `risk_scores`)

## 2. Clean in Power Query (Transform Data)
| Table | Step |
|---|---|
| policies | `channel` column → Transform → Format → **Trim**, then **Capitalize Each Word** (16 spellings become 4) |
| service_tickets | Select all columns → Remove Rows → **Remove Duplicates** |
| customers | `age`: Replace null with the median (or leave blank and note it) |
| all | Check data types: dates as Date, amounts as Whole Number |

## 3. Data model (Model view)
| From (one side) | To (many side) | Key |
|---|---|---|
| customers | policies | customer_id |
| policies | claims | policy_id |
| policies | service_tickets | policy_id |
| policies | risk_scores | policy_id (one-to-one) |

Optional: add a Date table (`Date = CALENDAR(DATE(2025,1,1), DATE(2027,2,28))`) and relate it to
`policies[renewal_due_date]` for monthly trends.

## 4. Calculated columns (in `policies`)
```DAX
Premium Change % =
DIVIDE ( policies[renewal_premium] - policies[annual_premium], policies[annual_premium] )

Hike Band =
SWITCH ( TRUE (),
    policies[Premium Change %] <= 0,    "1. No hike or lower",
    policies[Premium Change %] <= 0.10, "2. Up to 10%",
    policies[Premium Change %] <= 0.20, "3. 10-20%",
    "4. Above 20%" )

Tenure Band =
SWITCH ( TRUE (),
    policies[tenure_years] = 1,  "1. First renewal",
    policies[tenure_years] <= 3, "2. 2-3 years",
    policies[tenure_years] <= 5, "3. 4-5 years",
    "4. 6+ years" )

Claim Experience =
VAR r =
    MAXX ( RELATEDTABLE ( claims ),
        SWITCH ( claims[claim_status], "Rejected", 3, "Partially Approved", 2, "Approved", 1, 0 ) )
RETURN
    SWITCH ( r, 3, "Rejected", 2, "Partially Approved", 1, "Approved", "No Claim" )

Open Tickets =
COALESCE (
    COUNTROWS ( FILTER ( RELATEDTABLE ( service_tickets ), service_tickets[ticket_status] = "Open" ) ),
    0 )

City Tier = RELATED ( customers[city_tier] )
```

## 5. Measures (create a blank table called `_Measures` to hold them)
```DAX
Renewals Due = CALCULATE ( COUNTROWS ( policies ), policies[renewal_status] <> "Upcoming" )

Lapsed Policies = CALCULATE ( COUNTROWS ( policies ), policies[renewal_status] = "Lapsed" )

Churn Rate % = DIVIDE ( [Lapsed Policies], [Renewals Due] )

Retention Rate % = 1 - [Churn Rate %]

Premium Lost (INR) =
CALCULATE ( SUM ( policies[annual_premium] ), policies[renewal_status] = "Lapsed" )

Churn Rate (All Selected) = CALCULATE ( [Churn Rate %], ALLSELECTED ( policies ) )

Churn vs Average (pts) = ( [Churn Rate %] - [Churn Rate (All Selected)] ) * 100

Upcoming Renewals = CALCULATE ( COUNTROWS ( policies ), policies[renewal_status] = "Upcoming" )

Premium at Stake (INR) =
CALCULATE ( SUM ( policies[renewal_premium] ), policies[renewal_status] = "Upcoming" )

High Risk Policies = CALCULATE ( COUNTROWS ( risk_scores ), risk_scores[risk_band] = "High" )

High Risk Premium (INR) =
CALCULATE ( SUM ( risk_scores[renewal_premium] ), risk_scores[risk_band] = "High" )
```
Format `Churn Rate %` and `Retention Rate %` as Percentage (1 decimal); premium measures as
Whole Number with thousands separator, or divide by 10,000,000 for crore.

## 6. Pages
**Page 1: Executive Overview**
- Cards: Renewals Due, Churn Rate %, Premium Lost (INR), Upcoming Renewals, Premium at Stake (INR)
- Line chart: Churn Rate % by renewal month
- Bar chart: Churn Rate % by product
- Slicers (one row at the top): product, channel, city tier, renewal period

**Page 2: Churn Drivers**
- Column charts of Churn Rate % by Claim Experience, Hike Band, Tenure Band, auto_debit
- Matrix: channel (rows) × product (columns), value Churn Rate %, background conditional formatting
  (light to dark blue)
- Tooltip on every chart: Renewals Due and Churn vs Average (pts)

**Page 3: Retention Action List**
- Cards: High Risk Policies, High Risk Premium (INR)
- Bar chart: policies by risk_band
- Table from `risk_scores`: policy_id, product, channel, city, renewal_due_date, renewal_premium,
  churn_probability (data bars), risk_band, recommended_action; sorted by churn_probability
- Slicers: risk_band, product, city, renewal month

## 7. Design tips
- One accent colour (blue) for normal bars; use red only to flag High risk.
- Put a short insight title on each chart ("Rejected claims double churn"), not just "Churn by claim".
- Keep slicers in one row at the top, and align every visual to the grid.
