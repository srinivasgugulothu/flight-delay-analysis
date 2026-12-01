"""
Flight Delay & On-Time Performance Analysis
-------------------------------------------
Dataset : nycflights13 — every domestic flight departing New York (JFK, LGA, EWR) in 2013
          (336,776 flights) + hourly weather, aircraft and airline tables.
Steps   : 1) clean + merge  2) load to SQLite and run sql/queries.sql
          3) Python EDA charts  4) delay-prediction model  5) export Power BI files
Run     : pip install nycflights13 pandas numpy matplotlib seaborn scikit-learn
          python analysis.py
"""
import os
import re
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import nycflights13 as nyc
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split

OUT, CHARTS, PBI = "outputs", "charts", "powerbi_data"
for d in (OUT, CHARTS, PBI):
    os.makedirs(d, exist_ok=True)
sns.set_theme(style="whitegrid")

# ---------------------------------------------------------------- 1. CLEAN + MERGE
flights = nyc.flights.copy()
weather = nyc.weather.copy()
planes = nyc.planes[["tailnum", "year", "seats"]].rename(columns={"year": "plane_year"})
airlines = nyc.airlines.copy()

flights["cancelled"] = flights["dep_time"].isna().astype(int)          # never departed
flights["diverted"] = ((flights["cancelled"] == 0) & flights["arr_delay"].isna()).astype(int)
flights["date"] = pd.to_datetime(flights[["year", "month", "day"]])
flights["weekday"] = flights["date"].dt.day_name()
flights["route"] = flights["origin"] + "-" + flights["dest"]
flights["on_time"] = np.where(flights["arr_delay"] <= 15, 1, 0)           # industry 15-min rule

weather["time_hour"] = pd.to_datetime(weather["time_hour"])
flights["time_hour"] = pd.to_datetime(flights["time_hour"])
df = (flights
      .merge(weather[["origin", "time_hour", "visib", "precip", "wind_speed", "temp"]],
             on=["origin", "time_hour"], how="left")
      .merge(planes, on="tailnum", how="left")
      .merge(airlines.rename(columns={"name": "airline"}), on="carrier", how="left"))
df["plane_age"] = 2013 - df["plane_year"]

print(f"Rows: {len(df):,} | cancelled: {df.cancelled.sum():,} | diverted: {df.diverted.sum():,}")

# ---------------------------------------------------------------- 2. SQL
con = sqlite3.connect(":memory:")
sql_cols = ["month", "day", "hour", "carrier", "origin", "dest", "dep_delay", "arr_delay",
            "cancelled", "visib", "precip", "distance"]
df[sql_cols].to_sql("flights_clean", con, index=False)
airlines.to_sql("airlines", con, index=False)

with open("sql/queries.sql") as f:
    sql_text = f.read()
blocks = re.split(r"\n(?=-- Q\d+\.)", sql_text)
sql_results = {}
for block in blocks:
    m = re.match(r"-- (Q\d+)\. (.+)", block.strip())
    if not m:
        continue
    qid, title = m.groups()
    res = pd.read_sql_query(block, con)
    sql_results[qid] = res
    res.to_csv(f"{OUT}/{qid}_{re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_')[:40]}.csv",
               index=False)
    print(f"\n=== {qid}. {title}\n{res.to_string(index=False)}")

# ---------------------------------------------------------------- 3. CHARTS
op = df[df.cancelled == 0]

# 3a. delay by hour (delay propagation)
h = sql_results["Q3"]
fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(h.sched_dep_hour, h.avg_dep_delay_min, color="#1f4e79")
ax.set(title="Average departure delay builds up through the day",
       xlabel="Scheduled departure hour", ylabel="Avg departure delay (min)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/01_delay_by_hour.png", dpi=150); plt.close(fig)

# 3b. carrier OTP
c = sql_results["Q2"].sort_values("otp_pct")
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(c.airline, c.otp_pct, color="#2e86ab")
ax.axvline(c.otp_pct.mean(), ls="--", color="grey", label="Carrier average")
ax.set(title="On-time performance by airline (arrival within 15 min)", xlabel="OTP %")
ax.set_xlim(50, 90); ax.legend(loc="lower right"); fig.tight_layout(); fig.savefig(f"{CHARTS}/02_otp_by_airline.png", dpi=150); plt.close(fig)

# 3c. monthly trend
mth = sql_results["Q4"]
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(mth.month, mth.otp_pct, marker="o", color="#1f4e79")
ax.set(title="Monthly on-time performance — summer and December dips",
       xlabel="Month", ylabel="OTP %", xticks=range(1, 13))
fig.tight_layout(); fig.savefig(f"{CHARTS}/03_monthly_otp.png", dpi=150); plt.close(fig)

# 3d. heatmap weekday x hour
pivot = (op.pivot_table(index="weekday", columns="hour", values="dep_delay", aggfunc="mean")
           .reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]))
pivot = pivot.loc[:, [x for x in pivot.columns if 5 <= x <= 23]]
fig, ax = plt.subplots(figsize=(13, 5))
sns.heatmap(pivot, cmap="YlOrRd", ax=ax, cbar_kws={"label": "Avg dep delay (min)"})
ax.set(title="Departure delay heatmap — weekday x hour", xlabel="Scheduled hour", ylabel="")
fig.tight_layout(); fig.savefig(f"{CHARTS}/04_heatmap_weekday_hour.png", dpi=150); plt.close(fig)

# 3e. weather impact
w = sql_results["Q7"]
w["band"] = w.visibility_band + " / " + w.precip_band
w = w.sort_values("avg_dep_delay_min")
fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(w.band, w.avg_dep_delay_min, color="#a23b72")
ax.set(title="Bad weather sharply increases departure delay", xlabel="Avg departure delay (min)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/05_weather_impact.png", dpi=150); plt.close(fig)

# 3f. worst routes
r = sql_results["Q5"].sort_values("avg_arr_delay_min")
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(r.route, r.avg_arr_delay_min, color="#f18f01")
ax.set(title="10 worst routes by average arrival delay (>=500 flights)", xlabel="Avg arrival delay (min)")
fig.tight_layout(); fig.savefig(f"{CHARTS}/06_worst_routes.png", dpi=150); plt.close(fig)

# ---------------------------------------------------------------- 4. MODEL
# Predict whether a flight will depart 15+ min late, using only info known BEFORE departure.
mdf = op.dropna(subset=["dep_delay"]).copy()
mdf["late"] = (mdf["dep_delay"] > 15).astype(int)
features = ["month", "hour", "distance", "visib", "precip", "wind_speed", "temp", "plane_age", "seats"]
X = pd.get_dummies(mdf[features + ["carrier", "origin", "weekday"]],
                   columns=["carrier", "origin", "weekday"], drop_first=True)
X = X.fillna(X.median(numeric_only=True))
y = mdf["late"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
model = RandomForestClassifier(n_estimators=150, max_depth=14, min_samples_leaf=50,
                               class_weight="balanced", n_jobs=-1, random_state=42)
model.fit(X_tr, y_tr)
proba = model.predict_proba(X_te)[:, 1]
auc = roc_auc_score(y_te, proba)
report = classification_report(y_te, (proba >= 0.5).astype(int), digits=3)
print(f"\n=== Delay model  ROC-AUC = {auc:.3f}\n{report}")

imp = (pd.Series(model.feature_importances_, index=X.columns)
         .sort_values(ascending=False).head(10))
fig, ax = plt.subplots(figsize=(9, 5))
imp.sort_values().plot.barh(ax=ax, color="#1f4e79")
ax.set(title=f"Top drivers of departure delay (Random Forest, ROC-AUC {auc:.2f})", xlabel="Importance")
fig.tight_layout(); fig.savefig(f"{CHARTS}/07_feature_importance.png", dpi=150); plt.close(fig)

with open(f"{OUT}/model_results.txt", "w") as f:
    f.write(f"Target: departure delay > 15 min\nTrain/test: 75/25 stratified\n"
            f"Positive rate: {y.mean():.3f}\nROC-AUC: {auc:.3f}\n\n{report}\n"
            f"Top features:\n{imp.to_string()}\n")

# ---------------------------------------------------------------- 5. POWER BI EXPORT
pbi_cols = ["date", "month", "weekday", "hour", "carrier", "airline", "origin", "dest", "route",
            "distance", "dep_delay", "arr_delay", "cancelled", "diverted", "on_time",
            "visib", "precip", "wind_speed", "plane_age"]
df[pbi_cols].to_csv(f"{PBI}/flights_fact.csv", index=False)
airlines.to_csv(f"{PBI}/dim_airlines.csv", index=False)
nyc.airports[["faa", "name", "lat", "lon"]].to_csv(f"{PBI}/dim_airports.csv", index=False)
print("\nDone. See outputs/, charts/, powerbi_data/")
