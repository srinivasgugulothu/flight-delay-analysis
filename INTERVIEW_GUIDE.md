# Interview Guide — Flight Delay & OTP Analysis

## Resume entry (copy this)
**Flight Delay & On-Time Performance Analysis** | SQL, Python, Power BI, Scikit-learn
- Analyzed 336K+ flights across 16 airlines using SQL (CTEs, window functions) and Python to find delay drivers by hour, route, season and weather.
- Found delays snowball through the day (0.7 min at 5 AM → 24.8 min at 7 PM) and low-visibility rain/snow raises delays 3.3×; built a Power BI dashboard tracking OTP, cancellations and route KPIs.
- Built a Random Forest model (ROC-AUC 0.75) to flag flights likely to depart 15+ min late; recommended evening turnaround buffers and weather-triggered rescheduling.

---

## 30-second pitch (memorise this)
"On-time performance is one of the most important KPIs for an airline like IndiGo, so I analysed 336,000
flights from New York's airports to find when, where and why delays happen. I used SQL for the KPIs and
trends, Python for EDA and a delay-prediction model, and Power BI for the dashboard. The biggest finding was
delay propagation: flights at 5 AM are almost never late, but by 7 PM the average delay is about 25 minutes,
because every late aircraft makes its next flight late. Bad weather increases delay 3.3 times. So I recommended
schedule buffers in the evening, a spare aircraft mid-day to reset the chain, and proactive rescheduling when
the weather forecast is bad."

---

## Numbers to know by heart
| | |
|---|---|
| Flights | 336,776 (2013, JFK/LGA/EWR, 16 airlines) |
| OTP | 76.0% (on-time = arrival ≤ 15 min late) |
| Cancellation rate | 2.45% |
| Delay at 5 AM vs 7 PM | 0.7 min vs 24.8 min |
| % delayed, morning vs night | 6% vs 37% |
| Bad weather vs clear | 36.5 vs 11.1 min (3.3×) |
| Worst / best month | December 67% / September 86% |
| Worst airline | ExpressJet 68% OTP (regional carrier) |
| Worst airport | Newark (EWR), 15.1 min avg dep delay |
| Model | Random Forest, ROC-AUC 0.75, recall 69% on delayed flights |

---

## Likely questions and answers

**Q: Why did you choose this dataset? Why not Indian data?**
A: India doesn't publish clean flight-level data. DGCA only publishes monthly OTP summaries. nycflights13 is a
complete, flight-level public dataset with weather attached. The method transfers directly to IndiGo's
operations data.

**Q: How did you define "on-time"?**
A: Arrival within 15 minutes of schedule. That's the standard used by the US DOT and by DGCA in India.

**Q: How did you identify cancelled flights?**
A: Flights with no departure time never left, so I flagged them as cancelled (8,255). Flights that departed
but have no arrival delay were diverted (1,175).

**Q: Explain a SQL query you wrote.**
A: For the monthly trend I used a CTE to calculate OTP per month, then the `LAG()` window function to get the
month-over-month change. That showed the biggest drop was in December (−15 points). For the airline ranking I
used `RANK() OVER (ORDER BY otp DESC)`, with `HAVING COUNT(*) >= 1000` so that small carriers don't distort it.
(See `sql/queries.sql`. Be able to write Q2 and Q4 on a whiteboard.)

**Q: How did you join weather data?**
A: Weather is hourly per airport, so I joined on `origin` + `time_hour` (the scheduled departure hour).

**Q: What is delay propagation?**
A: An aircraft flies 5–8 sectors a day. If the first flight is late, the aircraft reaches the next flight late,
and with a short turnaround there's no time to recover, so delay accumulates through the day. This matters a
lot for IndiGo, because its low-cost model depends on high aircraft utilisation and quick turnarounds of about
30–40 minutes.

**Q: Why Random Forest? Why ROC-AUC rather than accuracy?**
A: It handles non-linear effects (hour, weather) and mixed features without scaling, and it gives feature
importance. Only 22% of flights are delayed, so accuracy is misleading: a model that always predicts "on time"
gets 78%. ROC-AUC measures how well the model ranks risky flights. I used `class_weight="balanced"` to catch
more delays, which gave 69% recall.

**Q: Why is precision only 37%?**
A: The trade-off is deliberate. For an early-warning tool, missing a delay costs more than a false alarm,
because ops can simply check a flagged flight. Moving the threshold would trade recall for precision.

**Q: What features did you use? Any leakage?**
A: Only information known before departure: hour, month, weekday, carrier, origin, distance, weather, aircraft
age and seats. I did NOT use the actual departure time or arrival delay, because those would leak the answer.

**Q: Limitations?**
A: The data is from 2013 and only covers US domestic flights from New York. It has no delay-cause codes
(crew, technical, ATC) and no data on the inbound aircraft. With IndiGo's data I would add the inbound flight's
delay as a feature, which should improve the model a lot.

**Q: What would you do with IndiGo's data?**
A: Build a live OTP dashboard by station and hour, a delay-risk score for each flight for ops control, and
analysis of turnaround time by station to find where buffers are needed.

**Q: How did you build this? Did you use AI?**
Answer honestly. For example: "I used AI tools to speed up the coding, then went through every query and
result myself and can explain all of it." Interviewers accept this. Being caught claiming otherwise is what
hurts.

---

## Before the interview: do these yourself
1. Run `python analysis.py` on your own laptop and make sure every number matches.
2. Read every query in `sql/queries.sql`, and rewrite Q2 and Q4 without looking.
3. Build the Power BI dashboard yourself (see POWERBI_GUIDE.md, about 1 hour).
4. Push the project to **your** GitHub and put the link on your resume.
5. Learn the airline terms: OTP, load factor, turnaround time (TAT), block time, RASK/CASK, aircraft utilisation.
