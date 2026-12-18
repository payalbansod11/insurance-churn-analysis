-- =====================================================================
-- Insurance Customer Churn Analysis : table definitions
-- Written for SQLite; runs on MySQL / PostgreSQL with minor type changes.
-- =====================================================================

DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
    customer_id    VARCHAR(10) PRIMARY KEY,
    age            INTEGER,              -- about 1.5% missing on purpose
    gender         VARCHAR(10),
    city           VARCHAR(40),
    state          VARCHAR(40),
    city_tier      VARCHAR(10),
    num_policies   INTEGER
);

DROP TABLE IF EXISTS policies;
CREATE TABLE policies (
    policy_id          VARCHAR(10) PRIMARY KEY,
    customer_id        VARCHAR(10) REFERENCES customers(customer_id),
    product            VARCHAR(20),      -- Health / Motor / Term Life
    plan_type          VARCHAR(10),      -- Basic / Silver / Gold
    channel            VARCHAR(20),      -- inconsistent text on purpose (cleaned in views)
    policy_start_date  DATE,
    renewal_due_date   DATE,
    tenure_years       INTEGER,
    sum_insured        INTEGER,
    annual_premium     INTEGER,          -- current year premium (INR)
    renewal_premium    INTEGER,          -- quoted premium for next year (INR)
    payment_frequency  VARCHAR(10),      -- Annual / Monthly
    auto_debit         VARCHAR(3),       -- Yes / No
    renewal_status     VARCHAR(10)       -- Renewed / Lapsed / Upcoming
);

DROP TABLE IF EXISTS claims;
CREATE TABLE claims (
    claim_id         VARCHAR(10) PRIMARY KEY,
    policy_id        VARCHAR(10) REFERENCES policies(policy_id),
    claim_date       DATE,
    claim_amount     INTEGER,
    approved_amount  INTEGER,
    claim_status     VARCHAR(20),        -- Approved / Partially Approved / Rejected
    decision_date    DATE
);

DROP TABLE IF EXISTS service_tickets;
CREATE TABLE service_tickets (
    ticket_id        VARCHAR(10),        -- not a primary key: the raw feed has duplicate rows
    policy_id        VARCHAR(10) REFERENCES policies(policy_id),
    ticket_date      DATE,
    ticket_type      VARCHAR(20),        -- Complaint / Query / Service Request
    ticket_status    VARCHAR(10),        -- Resolved / Open
    resolution_days  INTEGER
);
