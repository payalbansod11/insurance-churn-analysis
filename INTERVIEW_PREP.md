# Interview preparation: Insurance Churn project

## 60-second explanation (practise saying this out loud)
"I built an end-to-end churn project for an insurance company. The problem was that customers were not
renewing their policies, and the retention team didn't know whom to call first. I worked with about 13,000
policies across Health, Motor and Term Life. In SQL I cleaned the data and built a policy-level view, and
found that 20.8% of renewals were lost, worth about ₹4.21 crore of premium.
The biggest drivers were rejected claims, where churn was 50.7% against
19.9% for customers with no claim, big price hikes, open complaints and
not having auto-debit. Then in Python I built a logistic regression model, tested it on a later time period,
and got a ROC-AUC of 0.73. If the team calls just the top 20% riskiest customers, they reach
42% of the people who would leave, about twice as good as random calling.
Finally I scored the upcoming renewals and built a Power BI dashboard with a prioritised call list and a
suggested action for each customer."

## Be honest about the data
If asked where the data came from, say:
"Real insurance customer data is confidential, so I generated a realistic synthetic dataset in Python
with business rules based on how renewals work, for example price hikes and rejected claims increasing
churn. I then analysed it as if it were real data. The generator script is in the repository."
Never present this as company data or as work done for an employer.

## Likely questions and answers

**1. How did you define churn?**
A policy that was due for renewal on or before 30 Nov 2026 and was not renewed (status "Lapsed").
Policies due later are "Upcoming"; they have no outcome yet, so the model scores them.

**2. What data cleaning did you do?**
The sales channel had 16 different spellings of 4 values (agent, AGENT, " Agent "), fixed
with TRIM/LOWER in SQL and `str.strip().str.title()` in pandas. The ticket feed had
72 duplicate rows, removed with DISTINCT / `drop_duplicates()`.
151 customers had no age; I filled them with the median age of their city tier.

**3. Why LEFT JOIN for claims and tickets?**
Most policies have no claim and no ticket. An INNER JOIN would drop them and the churn rate would be
wrong. LEFT JOIN keeps every policy, and COALESCE turns the missing counts into 0.

**4. Which window function did you use?**
`RANK() OVER (PARTITION BY city_tier ORDER BY churn_rate_pct DESC)` to rank cities within each tier.
RANK leaves gaps after ties (1, 1, 3), DENSE_RANK doesn't (1, 1, 2), ROW_NUMBER always gives unique numbers.

**5. Why not use accuracy?**
About 79% of policies renew. A model that predicts "everyone renews" is
79% accurate but useless. ROC-AUC measures how well the model ranks churners above
non-churners, and the gains curve shows how many churners the team reaches for a given number of calls.

**6. Why a time-based split instead of a random split?**
The model will be used to predict future renewals. Training on Jan 2025 – May 2026 and testing on
Jun – Nov 2026 copies real use and avoids an optimistic score.

**7. Why logistic regression and not random forest?**
Both were tested. Logistic regression scored ROC-AUC 0.726 and random forest 0.716,
so the simpler model was as good, and its odds ratios are easy to explain to business teams.

**8. What does an odds ratio of 3.9x for a rejected claim mean?**
Holding other factors the same, a customer whose claim was rejected has about 3.9 times the odds of churning
compared with a customer who made no claim. (Odds, not probability.)

**9. ROC-AUC 0.73: is that good?**
For churn, 0.70–0.80 is common and useful. What matters for the business is the lift: calling the top 20%
reaches 42% of churners instead of 20%.

**10. How will the business use this?**
Every month, score the next quarter's renewals, give the retention team the High-risk list with a suggested
action (claims call, close ticket, plan or discount offer, auto-debit setup) and track the churn rate.

**11. Does the premium hike cause churn?**
The data shows a strong association, not proof of cause. To prove it, I would A/B test a discount offer on a
random half of high-hike customers and compare renewal rates.

**12. What would you improve with real data?**
Add customer satisfaction (NPS), competitor quotes, agent performance and digital activity; choose the risk
threshold based on the team's calling capacity; retrain and check the model every quarter.

**13. Key DAX measure?**
`Churn Rate % = DIVIDE([Lapsed Policies], [Renewals Due])`. DIVIDE avoids divide-by-zero errors when a
slicer leaves no rows.

## Resume lines (add these only after you have run the project yourself and pushed it to GitHub)
**Insurance Customer Churn Analysis & Prediction** (personal project, synthetic data) | SQL, Python, Power BI
- Analyzed 13,000+ insurance policies with SQL and Python to identify churn drivers; rejected claims
  (50.7% churn vs 19.9%), premium hikes above 20%
  (36.5% vs 16.5%) and no auto-debit
  (26.5% vs 13.0%) were the strongest risk factors.
- Built a logistic regression churn model (ROC-AUC 0.73 on a time-based test set) that reaches
  42% of churners by contacting the riskiest 20% of customers, about 2x random outreach.
- Scored 1,528 upcoming renewals (₹2.90 crore premium) and designed a Power BI
  dashboard with a prioritized retention call list and next-best actions.
