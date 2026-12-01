# ✈️ Flight Delay & On-Time Performance Analysis

**Tools:** SQL (SQLite — CTEs, window functions, joins) · Python (Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn) · Power BI

## Business problem
On-time performance (OTP) is one of an airline's most important KPIs. Delays cost money (crew overtime,
compensation, missed connections) and hurt customer satisfaction. The questions this project answers:
**When, where and why do flights get delayed, and what can an airline do about it?**

## Dataset
`nycflights13` is a public dataset of **every domestic flight departing New York's three airports
(JFK, LGA, EWR) in 2013**. It covers **336,776 flights**, 16 airlines, 105 destinations, joined with hourly
weather and aircraft details.

- On-time = arrives within **15 minutes** of schedule (standard DOT/DGCA definition)
- Cancelled = no departure time recorded (8,255 flights)

## Headline KPIs
| Metric | Value |
|---|---|
| Flights scheduled | 336,776 |
| On-time performance (OTP) | **76.0%** |
| Cancellation rate | 2.45% |
| Avg departure delay | 12.6 min |
| Avg arrival delay | 6.9 min |

## Key insights
1. **Delays snowball through the day.** The average departure delay is **0.7 min at 5 AM** and **24.8 min at 7 PM**.
   The share of flights delayed by more than 15 min rises from **6% to 37%** (9 PM). Each late inbound aircraft
   makes the next flight late (delay propagation). Thursday and Friday evenings are the worst slots.
2. **Weather is a major driver.** In low visibility (<2 mi) with rain or snow, the average departure delay is
   **36.5 min**, compared with **11.1 min** in clear, dry weather (**3.3× higher**).
3. **Strong seasonality.** OTP falls to **67–69% in June, July and December** (summer storms, holiday peaks)
   and reaches **86% in September**.
4. **Regional carriers perform worst.** ExpressJet (68.3% OTP), Envoy and Endeavor have the lowest OTP and the
   highest cancellation rates (4.7–5.7%). Delta, American and US Airways are above 80% OTP.
5. **Newark (EWR) is the most delay-prone origin** (15.1 min avg departure delay vs 10.4 at LGA). 7 of the 10
   worst routes start at EWR. EWR→Richmond is the worst, with only 60% OTP.
6. **Recovery in the air differs by airline.** After a late departure, Virgin America makes up about 9 min in
   flight, while Envoy and AirTran lose time.

## Predictive model
A Random Forest classifier predicts whether a flight will **depart 15+ min late**, using only information
known before departure (hour, month, weather, carrier, origin, aircraft age and seats, distance).
- **ROC-AUC: 0.75**, recall on delayed flights: **69%** (class-balanced; 22% of flights are delayed)
- The top driver is **scheduled hour** (importance 0.44), followed by month, temperature, precipitation and
  visibility. The model confirms the delay-propagation finding.

## Recommendations
| # | Recommendation | Based on |
|---|---|---|
| 1 | Add **schedule buffer / longer turnaround** to afternoon and evening flights, and keep a **spare aircraft and crew** mid-day to reset the chain | Insight 1, model |
| 2 | Use **weather-triggered proactive rescheduling** (forecast low visibility or precipitation → re-plan early, inform passengers) | Insight 2 |
| 3 | Plan **extra standby crew and aircraft for June, July and December** | Insight 3 |
| 4 | Track **route-level OTP**, and fix the worst routes first (slot timing, block time) | Insight 5 |
| 5 | Use the model as an **early-warning score** so ops control can prioritise high-risk flights | Model |

## Repository structure
```
analysis.py          # full pipeline: clean → SQL → charts → model → Power BI export
sql/queries.sql      # 8 SQL queries (KPIs, carrier ranking, CTE + LAG trend, routes, weather)
outputs/             # CSV result of every query + model_results.txt
charts/              # 7 PNG charts
powerbi_data/        # flights_fact.csv + dimension tables for the dashboard
```

## How to run
```bash
pip install -r requirements.txt
python analysis.py
```

## Charts
| | |
|---|---|
| ![](charts/01_delay_by_hour.png) | ![](charts/04_heatmap_weekday_hour.png) |
| ![](charts/02_otp_by_airline.png) | ![](charts/05_weather_impact.png) |
| ![](charts/03_monthly_otp.png) | ![](charts/07_feature_importance.png) |
