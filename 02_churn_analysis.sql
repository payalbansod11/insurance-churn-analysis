-- =====================================================================
-- Insurance Customer Churn Analysis : analysis queries
-- "Churn" = a policy that was due for renewal and was NOT renewed (Lapsed).
-- Written for SQLite. Notes for MySQL / PostgreSQL are next to the lines that differ.
-- Each query starts with a line "-- Q<number>: <title>" so the runner can split them.
-- =====================================================================


-- Q0: Data quality check - raw channel values (shows inconsistent text that must be cleaned)
SELECT channel AS raw_channel, COUNT(*) AS policies
FROM policies
GROUP BY channel
ORDER BY policies DESC;


-- Q0b: Data quality check - duplicate ticket rows and missing ages
SELECT
    (SELECT COUNT(*) FROM service_tickets)                                   AS ticket_rows,
    (SELECT COUNT(DISTINCT ticket_id) FROM service_tickets)                  AS unique_tickets,
    (SELECT COUNT(*) FROM service_tickets) -
    (SELECT COUNT(DISTINCT ticket_id) FROM service_tickets)                  AS duplicate_rows,
    (SELECT COUNT(*) FROM customers WHERE age IS NULL)                       AS customers_missing_age;


-- Q00: Build one clean, policy-level view used by every query below
DROP VIEW IF EXISTS v_policy_features;
CREATE VIEW v_policy_features AS
WITH clean_policies AS (
    SELECT
        p.*,
        CASE LOWER(TRIM(p.channel))
            WHEN 'agent'         THEN 'Agent'
            WHEN 'online'        THEN 'Online'
            WHEN 'bancassurance' THEN 'Bancassurance'
            WHEN 'broker'        THEN 'Broker'
        END                                                                 AS channel_clean,
        ROUND(100.0 * (p.renewal_premium - p.annual_premium) / p.annual_premium, 1)
                                                                            AS premium_change_pct
    FROM policies p
),
tickets_dedup AS (                       -- remove duplicate rows from the raw ticket feed
    SELECT DISTINCT * FROM service_tickets
),
ticket_summary AS (
    SELECT
        policy_id,
        COUNT(*)                                                            AS total_tickets,
        SUM(CASE WHEN ticket_type = 'Complaint' THEN 1 ELSE 0 END)          AS complaints,
        SUM(CASE WHEN ticket_status = 'Open'    THEN 1 ELSE 0 END)          AS open_tickets
    FROM tickets_dedup
    GROUP BY policy_id
),
claim_summary AS (
    SELECT
        policy_id,
        COUNT(*)                                                            AS claims,
        MAX(CASE claim_status WHEN 'Rejected' THEN 3
                              WHEN 'Partially Approved' THEN 2
                              WHEN 'Approved' THEN 1 END)                   AS worst_claim_rank,
        MAX(julianday(decision_date) - julianday(claim_date))               AS max_decision_days
        -- MySQL: DATEDIFF(decision_date, claim_date)   PostgreSQL: decision_date - claim_date
    FROM claims
    GROUP BY policy_id
)
SELECT
    cp.policy_id, cp.customer_id, cp.product, cp.plan_type,
    cp.channel_clean                                                        AS channel,
    cp.renewal_due_date, cp.tenure_years, cp.annual_premium, cp.renewal_premium,
    cp.premium_change_pct, cp.payment_frequency, cp.auto_debit, cp.renewal_status,
    c.age, c.gender, c.city, c.state, c.city_tier, c.num_policies,
    COALESCE(ts.total_tickets, 0)                                           AS total_tickets,
    COALESCE(ts.complaints, 0)                                              AS complaints,
    COALESCE(ts.open_tickets, 0)                                            AS open_tickets,
    CASE cs.worst_claim_rank WHEN 3 THEN 'Rejected'
                             WHEN 2 THEN 'Partially Approved'
                             WHEN 1 THEN 'Approved'
                             ELSE 'No Claim' END                            AS claim_experience,
    cs.max_decision_days                                                    AS claim_decision_days,
    CASE WHEN cp.renewal_status = 'Lapsed' THEN 1 ELSE 0 END               AS churned
FROM clean_policies cp
JOIN customers c          ON c.customer_id = cp.customer_id
LEFT JOIN ticket_summary ts ON ts.policy_id = cp.policy_id
LEFT JOIN claim_summary  cs ON cs.policy_id = cp.policy_id;


-- Q1: Headline KPIs (renewals already due)
SELECT
    COUNT(*)                                                    AS renewals_due,
    SUM(churned)                                                AS lapsed,
    ROUND(100.0 * SUM(churned) / COUNT(*), 1)                   AS churn_rate_pct,
    SUM(CASE WHEN churned = 1 THEN annual_premium ELSE 0 END)   AS premium_lost_inr
FROM v_policy_features
WHERE renewal_status <> 'Upcoming';


-- Q2: Churn by product
SELECT product,
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct,
       SUM(CASE WHEN churned = 1 THEN annual_premium ELSE 0 END) AS premium_lost_inr
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY product
ORDER BY churn_rate_pct DESC;


-- Q3: Churn by sales channel (after cleaning the channel text)
SELECT channel,
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY channel
ORDER BY churn_rate_pct DESC;


-- Q4: Churn by renewal premium change
SELECT
    CASE WHEN premium_change_pct <= 0  THEN '1. No hike or lower'
         WHEN premium_change_pct <= 10 THEN '2. Up to 10%'
         WHEN premium_change_pct <= 20 THEN '3. 10-20%'
         ELSE                               '4. Above 20%' END   AS premium_change_band,
    COUNT(*)                                                       AS renewals_due,
    ROUND(100.0 * SUM(churned) / COUNT(*), 1)                      AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY premium_change_band
ORDER BY premium_change_band;


-- Q5: Churn by claim experience in the year before renewal
SELECT claim_experience,
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY claim_experience
ORDER BY churn_rate_pct;


-- Q6: Churn by number of open (unresolved) service tickets
SELECT CASE WHEN open_tickets = 0 THEN '0'
            WHEN open_tickets = 1 THEN '1'
            ELSE '2+' END                         AS open_tickets,
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY 1
ORDER BY 1;


-- Q7: Churn by auto-debit (e-mandate) and payment frequency
SELECT auto_debit, payment_frequency,
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY auto_debit, payment_frequency
ORDER BY churn_rate_pct DESC;


-- Q8: Churn by tenure (completed policy years)
SELECT CASE WHEN tenure_years = 1 THEN '1. First renewal'
            WHEN tenure_years <= 3 THEN '2. 2-3 years'
            WHEN tenure_years <= 5 THEN '3. 4-5 years'
            ELSE '4. 6+ years' END                AS tenure_band,
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY tenure_band
ORDER BY tenure_band;


-- Q9: Single-policy vs multi-policy customers
SELECT CASE WHEN num_policies = 1 THEN 'Single policy' ELSE 'Multi-policy' END AS customer_type,
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY customer_type;


-- Q10: Monthly churn trend by renewal month
SELECT strftime('%Y-%m', renewal_due_date)        AS renewal_month,
       -- MySQL: DATE_FORMAT(renewal_due_date, '%Y-%m')   PostgreSQL: TO_CHAR(renewal_due_date, 'YYYY-MM')
       COUNT(*)                                   AS renewals_due,
       ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct
FROM v_policy_features
WHERE renewal_status <> 'Upcoming'
GROUP BY renewal_month
ORDER BY renewal_month;


-- Q11: Cities ranked by churn within each city tier (window function)
WITH city_churn AS (
    SELECT city_tier, city,
           COUNT(*)                                   AS renewals_due,
           ROUND(100.0 * SUM(churned) / COUNT(*), 1)  AS churn_rate_pct,
           SUM(CASE WHEN churned = 1 THEN annual_premium ELSE 0 END) AS premium_lost_inr
    FROM v_policy_features
    WHERE renewal_status <> 'Upcoming'
    GROUP BY city_tier, city
)
SELECT city_tier, city, renewals_due, churn_rate_pct, premium_lost_inr,
       RANK() OVER (PARTITION BY city_tier ORDER BY churn_rate_pct DESC) AS rank_in_tier
FROM city_churn
ORDER BY city_tier, rank_in_tier;


-- Q12: Upcoming renewals - premium at stake by product
SELECT product,
       COUNT(*)              AS upcoming_renewals,
       SUM(renewal_premium)  AS renewal_premium_at_stake_inr,
       SUM(CASE WHEN auto_debit = 'No' THEN 1 ELSE 0 END) AS without_auto_debit,
       SUM(CASE WHEN premium_change_pct > 20 THEN 1 ELSE 0 END) AS hike_above_20pct
FROM v_policy_features
WHERE renewal_status = 'Upcoming'
GROUP BY product
ORDER BY renewal_premium_at_stake_inr DESC;
