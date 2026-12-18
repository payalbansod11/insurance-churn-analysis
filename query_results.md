# SQL query results

Produced by `python sql/run_sql.py` on the synthetic dataset in `data/`.


## Q0: Data quality check - raw channel values (shows inconsistent text that must be cleaned)

| raw_channel   |   policies |
|:--------------|-----------:|
| Agent         |       4880 |
| Online        |       3710 |
| Bancassurance |       2492 |
| Broker        |       1257 |
| agent         |        122 |
| AGENT         |        120 |
| Agent         |         94 |
| online        |         83 |
| ONLINE        |         74 |
| bancassurance |         58 |
| Online        |         55 |
| BANCASSURANCE |         47 |
| Bancassurance |         44 |
| Broker        |         29 |
| BROKER        |         26 |
| broker        |         25 |


## Q0b: Data quality check - duplicate ticket rows and missing ages

|   ticket_rows |   unique_tickets |   duplicate_rows |   customers_missing_age |
|--------------:|-----------------:|-----------------:|------------------------:|
|          7288 |             7216 |               72 |                     151 |


## Q1: Headline KPIs (renewals already due)

|   renewals_due |   lapsed |   churn_rate_pct |   premium_lost_inr |
|---------------:|---------:|-----------------:|-------------------:|
|          11588 |     2413 |             20.8 |        4.20766e+07 |


## Q2: Churn by product

| product   |   renewals_due |   churn_rate_pct |   premium_lost_inr |
|:----------|---------------:|-----------------:|-------------------:|
| Motor     |           4581 |             24.6 |           15764920 |
| Health    |           4924 |             21.8 |           22477390 |
| Term Life |           2083 |             10.3 |            3834320 |


## Q3: Churn by sales channel (after cleaning the channel text)

| channel       |   renewals_due |   churn_rate_pct |
|:--------------|---------------:|-----------------:|
| Broker        |           1181 |             24.6 |
| Online        |           3466 |             23.9 |
| Agent         |           4595 |             19.3 |
| Bancassurance |           2346 |             17.3 |


## Q4: Churn by renewal premium change

| premium_change_band   |   renewals_due |   churn_rate_pct |
|:----------------------|---------------:|-----------------:|
| 1. No hike or lower   |           2971 |             16.5 |
| 2. Up to 10%          |           5067 |             18.6 |
| 3. 10-20%             |           2989 |             26   |
| 4. Above 20%          |            561 |             36.5 |


## Q5: Churn by claim experience in the year before renewal

| claim_experience   |   renewals_due |   churn_rate_pct |
|:-------------------|---------------:|-----------------:|
| Approved           |           1193 |             19.9 |
| No Claim           |           9836 |             19.9 |
| Partially Approved |            348 |             32.2 |
| Rejected           |            211 |             50.7 |


## Q6: Churn by number of open (unresolved) service tickets

| open_tickets   |   renewals_due |   churn_rate_pct |
|:---------------|---------------:|-----------------:|
| 0              |          10723 |             19.8 |
| 1              |            825 |             32.8 |
| 2+             |             40 |             45   |


## Q7: Churn by auto-debit (e-mandate) and payment frequency

| auto_debit   | payment_frequency   |   renewals_due |   churn_rate_pct |
|:-------------|:--------------------|---------------:|-----------------:|
| No           | Annual              |           5580 |             26.9 |
| No           | Monthly             |           1170 |             24.2 |
| Yes          | Monthly             |            804 |             14.3 |
| Yes          | Annual              |           4034 |             12.7 |


## Q8: Churn by tenure (completed policy years)

| tenure_band      |   renewals_due |   churn_rate_pct |
|:-----------------|---------------:|-----------------:|
| 1. First renewal |           3240 |             27.1 |
| 2. 2-3 years     |           4066 |             22.7 |
| 3. 4-5 years     |           2067 |             18.3 |
| 4. 6+ years      |           2215 |             10.7 |


## Q9: Single-policy vs multi-policy customers

| customer_type   |   renewals_due |   churn_rate_pct |
|:----------------|---------------:|-----------------:|
| Multi-policy    |           5041 |             15.7 |
| Single policy   |           6547 |             24.8 |


## Q10: Monthly churn trend by renewal month

| renewal_month   |   renewals_due |   churn_rate_pct |
|:----------------|---------------:|-----------------:|
| 2025-01         |            542 |             24.7 |
| 2025-02         |            471 |             19.7 |
| 2025-03         |            541 |             20   |
| 2025-04         |            472 |             23.1 |
| 2025-05         |            458 |             20.7 |
| 2025-06         |            504 |             21.2 |
| 2025-07         |            518 |             21.2 |
| 2025-08         |            500 |             22   |
| 2025-09         |            524 |             20.8 |
| 2025-10         |            538 |             18.6 |
| 2025-11         |            487 |             19.1 |
| 2025-12         |            510 |             20   |
| 2026-01         |            508 |             19.3 |
| 2026-02         |            449 |             21.6 |
| 2026-03         |            522 |             20.9 |
| 2026-04         |            515 |             21.7 |
| 2026-05         |            511 |             19.8 |
| 2026-06         |            487 |             22.6 |
| 2026-07         |            509 |             20.2 |
| 2026-08         |            526 |             19.6 |
| 2026-09         |            462 |             22.7 |
| 2026-10         |            506 |             21.9 |
| 2026-11         |            528 |             17.8 |


## Q11: Cities ranked by churn within each city tier (window function)

| city_tier   | city        |   renewals_due |   churn_rate_pct |   premium_lost_inr |   rank_in_tier |
|:------------|:------------|---------------:|-----------------:|-------------------:|---------------:|
| Tier 1      | Chennai     |            710 |             21.4 |            2630440 |              1 |
| Tier 1      | Hyderabad   |            650 |             21.2 |            2427760 |              2 |
| Tier 1      | Mumbai      |           1059 |             20.8 |            4006020 |              3 |
| Tier 1      | Kolkata     |            598 |             20.7 |            2119940 |              4 |
| Tier 1      | Bengaluru   |            991 |             20.3 |            3370450 |              5 |
| Tier 1      | Delhi       |           1045 |             19.7 |            3654540 |              6 |
| Tier 1      | Ahmedabad   |            586 |             19.1 |            1787380 |              7 |
| Tier 1      | Pune        |            757 |             17.8 |            2309520 |              8 |
| Tier 2      | Lucknow     |            377 |             27.3 |            1874940 |              1 |
| Tier 2      | Nagpur      |            419 |             25.1 |            1924360 |              2 |
| Tier 2      | Gwalior     |            425 |             23.3 |            1764470 |              3 |
| Tier 2      | Indore      |            390 |             21   |            1468860 |              4 |
| Tier 2      | Chandigarh  |            425 |             20.5 |            1457050 |              5 |
| Tier 2      | Kochi       |            480 |             20   |            1646320 |              6 |
| Tier 2      | Jaipur      |            405 |             19.8 |            1396550 |              7 |
| Tier 2      | Patna       |            388 |             19.6 |            1268030 |              8 |
| Tier 2      | Surat       |            477 |             19.5 |            1800780 |              9 |
| Tier 2      | Bhopal      |            440 |             18.6 |            1367130 |             10 |
| Tier 3      | Muzaffarpur |            198 |             25.3 |             886260 |              1 |
| Tier 3      | Bhilwara    |            203 |             23.6 |             832780 |              2 |
| Tier 3      | Sagar       |            191 |             22.5 |             698340 |              3 |
| Tier 3      | Satara      |            192 |             21.9 |             750880 |              4 |
| Tier 3      | Rewa        |            182 |             21.4 |             633830 |              5 |


## Q12: Upcoming renewals - premium at stake by product

| product   |   upcoming_renewals |   renewal_premium_at_stake_inr |   without_auto_debit |   hike_above_20pct |
|:----------|--------------------:|-------------------------------:|---------------------:|-------------------:|
| Health    |                 677 |                       16216920 |                  395 |                 69 |
| Motor     |                 579 |                        8094930 |                  358 |                  7 |
| Term Life |                 272 |                        4705670 |                  159 |                  0 |
