# Power BI Dashboard — Build Steps (about 1 hour)

## 1. Load the data
Home → Get Data → Text/CSV → load all 3 files from `powerbi_data/`:
- `flights_fact.csv` (main table)
- `dim_airlines.csv`
- `dim_airports.csv`

In Model view, create these relationships:
- `flights_fact[carrier]` → `dim_airlines[carrier]`
- `flights_fact[dest]` → `dim_airports[faa]`

## 2. DAX measures (Modeling → New measure)
```DAX
Total Flights = COUNTROWS(flights_fact)

Cancelled Flights = SUM(flights_fact[cancelled])

Cancellation Rate % = DIVIDE([Cancelled Flights], [Total Flights]) * 100

Operated Flights = CALCULATE([Total Flights], flights_fact[cancelled] = 0)

OTP % =
DIVIDE(
    CALCULATE([Total Flights], flights_fact[cancelled] = 0, flights_fact[on_time] = 1),
    [Operated Flights]
) * 100

Avg Dep Delay = CALCULATE(AVERAGE(flights_fact[dep_delay]), flights_fact[cancelled] = 0)

Avg Arr Delay = CALCULATE(AVERAGE(flights_fact[arr_delay]), flights_fact[cancelled] = 0)

Delayed % (>15 min dep) =
DIVIDE(
    CALCULATE([Total Flights], flights_fact[dep_delay] > 15),
    [Operated Flights]
) * 100
```
Check that the results match: Total 336,776 · OTP 76.0% · Cancellation 2.45% · Avg Dep Delay 12.6.

## 3. Page layout: "Flight On-Time Performance Dashboard"
| Position | Visual | Fields |
|---|---|---|
| Top row | 5 **Cards** | Total Flights, OTP %, Cancellation Rate %, Avg Dep Delay, Avg Arr Delay |
| Left middle | **Clustered column chart** | X: hour, Y: Avg Dep Delay (shows delay snowballing) |
| Right middle | **Bar chart** | Y: airline, X: OTP %, sorted descending |
| Left bottom | **Line chart** | X: month, Y: OTP % |
| Middle bottom | **Matrix heatmap** | Rows: weekday, Columns: hour, Values: Avg Dep Delay, with conditional formatting set to background colour (yellow to red) |
| Right bottom | **Table** | route, Total Flights, OTP %, Avg Arr Delay, sorted by Avg Arr Delay, with a Top N filter of 10 |
| Left side panel | **Slicers** | origin, airline, month |

Optional: a **Map** visual using `dim_airports[lat]`/`[lon]`, sized by Total Flights.

## 4. Finish
- Theme: View → Themes → pick a blue theme. Add a title text box.
- Sort weekday correctly: in Data view, add a column `weekday_num = WEEKDAY(flights_fact[date], 2)`, then use
  Sort by column on weekday.
- Save the file as `Flight_OTP_Dashboard.pbix`, take a screenshot, and add it to the README and GitHub.
