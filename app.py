import json
import math
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data"
sys.path.insert(0, str(ROOT / "analysis"))

from scenario import ScenarioInputs, calculate_scenario, validate_scenario


st.set_page_config(
    page_title="Metro Mobility RideShare Analytics",
    page_icon="🚕",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem; max-width: 1180px;}
    [data-testid="stMetric"] {background: #f4f9fd; border: 1px solid #d8e9f5; border-radius: 10px; padding: 12px;}
    h1, h2, h3 {color: #17324d;}
    </style>
    """,
    unsafe_allow_html=True,
)

results = json.loads((DATA_PATH / "analysis_results.json").read_text(encoding="utf-8"))
trips = pd.read_csv(DATA_PATH / "cleaned_trips.csv")
trips["requested_at"] = pd.to_datetime(trips["requested_at"])
completed = trips.loc[trips["status"].eq("completed")].copy()
baseline = results["baseline"]
fare = results["fare"]
daily_request_counts = trips.groupby(
    [trips["requested_at"].dt.date, "day_type"]
).size().reset_index(name="requests")
weekday_days = int(daily_request_counts["day_type"].eq("Weekday").sum())
weekend_days = int(daily_request_counts["day_type"].eq("Weekend").sum())

st.title(f"Weekday fares averaged ${fare['difference']:.2f} more")
st.caption(
    f"Across {baseline['completed_rides']:,} completed trips, weekday fares averaged "
    f"${fare['weekday_average']:.2f} versus ${fare['weekend_average']:.2f} on weekends. "
    f"Overall baseline: ${baseline['mean_completed_fare']:.2f} "
    f"(SD ${baseline['completed_fare_sd']:.2f})."
)

st.header("Executive Overview — Actual Data")
kpis = [
    ("Total ride requests", f"{baseline['total_requests']:,}"),
    ("Completed rides", f"{baseline['completed_rides']:,}"),
    ("Cancelled rides", f"{baseline['cancelled_rides']:,}"),
    ("Completion rate", f"{baseline['completed_rides'] / baseline['total_requests']:.2%}"),
    ("Cancellation rate", f"{baseline['cancelled_rides'] / baseline['total_requests']:.2%}"),
    ("Average completed fare", f"${baseline['mean_completed_fare']:.2f}"),
]
for start in range(0, 6, 3):
    cols = st.columns(3)
    for col, (label, value) in zip(cols, kpis[start:start + 3]):
        col.metric(label, value)

tab1, tab2, tab3, tab4, scenario_tab = st.tabs([
    "1. Ride Demand",
    "2. Average Fare",
    "3. Cancellation",
    "4. Fare Prediction",
    "Interactive What-If Scenario",
])

with tab1:
    st.subheader("Do weekday and weekend ride requests differ?")
    demand = results["demand"]
    st.caption(
        f"Daily averages use all {len(trips):,} ride requests across "
        f"{weekday_days + weekend_days:,} observed days "
        f"({weekday_days:,} weekdays, {weekend_days:,} weekend days); no requests dropped."
    )
    demand_df = pd.DataFrame({
        "Day type": ["Weekday", "Weekend"],
        "Average requests per day": [
            demand["weekday_average_per_day"],
            demand["weekend_average_per_day"],
        ],
        "Total requests": [demand["weekday_requests"], demand["weekend_requests"]],
        "Days": [weekday_days, weekend_days],
    })
    chart = alt.Chart(demand_df).mark_bar(color="#5b9bd5").encode(
        x=alt.X("Day type:N"),
        y=alt.Y("Average requests per day:Q"),
        tooltip=["Day type", "Average requests per day", "Total requests", "Days"],
    )
    st.altair_chart(chart, width="stretch")
    c1, c2, c3 = st.columns(3)
    c1.metric("Weekday average/day", f"{demand['weekday_average_per_day']:.2f}")
    c2.metric("Weekend average/day", f"{demand['weekend_average_per_day']:.2f}")
    c3.metric("Welch t-test p-value", f"{demand['p_value']:.3f}")
    st.info("No statistically significant difference: p = 0.367.")

with tab2:
    st.subheader("Do completed-trip fares differ by day type?")
    st.caption(
        f"Completed-trip filter: n = {len(completed):,}; "
        f"{len(trips) - len(completed):,} of {len(trips):,} requests excluded."
    )
    fare_df = pd.DataFrame({
        "Day type": ["Weekday", "Weekend"],
        "Average fare": [fare["weekday_average"], fare["weekend_average"]],
        "Completed trips": [fare["weekday_completed"], fare["weekend_completed"]],
    })
    chart = alt.Chart(fare_df).mark_bar().encode(
        x=alt.X("Day type:N"),
        y=alt.Y("Average fare:Q"),
        color=alt.Color("Day type:N", legend=None),
        tooltip=["Day type", "Average fare", "Completed trips"],
    )
    st.altair_chart(chart, width="stretch")
    c1, c2, c3 = st.columns(3)
    c1.metric("Weekday average fare", f"${fare['weekday_average']:.2f}")
    c2.metric("Weekend average fare", f"${fare['weekend_average']:.2f}")
    c3.metric("Difference", f"${fare['difference']:.2f}")
    st.success("The weekday average is significantly higher (p ≈ 1.985 × 10⁻⁴³).")
    st.caption(f"{fare['above_40']:,} completed trips ({fare['above_40_rate']:.2%}) had fares above $40.")

with tab3:
    st.subheader("Are cancellation patterns associated with day type or time window?")
    cancellation_table = results["cancellation"]["table"]
    chi_square_n = sum(
        sum(day_counts.values()) for day_counts in cancellation_table.values()
    )
    st.caption(
        "Both chi-square tests compare completed and cancelled rides: "
        f"n = {chi_square_n:,}; {len(trips) - chi_square_n:,} in-progress requests excluded."
    )
    cancel_df = pd.DataFrame([
        {"Day type": day_type, "Status": status, "Trips": count}
        for status, days in cancellation_table.items()
        for day_type, count in days.items()
    ])
    chart = alt.Chart(cancel_df).mark_bar().encode(
        x=alt.X("Day type:N"),
        y=alt.Y("Trips:Q"),
        color=alt.Color("Status:N"),
        tooltip=["Day type", "Status", "Trips"],
    )
    st.altair_chart(chart, width="stretch")
    c1, c2 = st.columns(2)
    c1.metric("Day type × status p-value", f"{results['cancellation']['p_value']:.6f}")
    c2.metric("Time window × status p-value", f"{results['status_by_time']['p_value']:.6f}")
    st.info("Neither cancellation test is statistically significant at the 0.05 level.")

with tab4:
    st.subheader("How accurately can completed-trip fares be predicted?")
    regression = results["regression"]
    model = regression["model"]
    regression_rows = completed.dropna(
        subset=regression["predictors"] + [regression["target"]]
    )
    test_size = math.ceil(len(regression_rows) * 0.20)
    st.caption(
        f"Completed-trip filter: n = {len(completed):,}; "
        f"{len(trips) - len(completed):,} requests excluded. "
        f"Complete-case regression filter: n = {len(regression_rows):,}; "
        f"{len(completed) - len(regression_rows):,} rows dropped; "
        f"held-out test set n = {test_size:,}."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Regression R²", f"{model['r2']:.3f}")
    c2.metric("Regression MAE", f"${model['mae']:.2f}")
    c3.metric("Regression RMSE", f"${model['rmse']:.2f}")
    c4, c5, c6 = st.columns(3)
    c4.metric("Mean-only R²", f"{regression['baseline']['r2']:.3f}")
    c5.metric("Mean-only MAE", f"${regression['baseline']['mae']:.2f}")
    c6.metric("Mean-only RMSE", f"${regression['baseline']['rmse']:.2f}")
    st.warning(
        "This is retrospective fare prediction. Distance and surge may reflect trip outcomes "
        "rather than values available before a ride. No causal claims."
    )

with scenario_tab:
    st.subheader("Interactive What-If Scenario Model")
    st.caption(
        "Hypothetical estimate: completion, cancellation, and average-fare assumptions remain "
        "constant unless changed."
    )
    reset = st.button("Reset to Actual Data")

    defaults = {
        "weekday_requests": 14329,
        "weekday_completion": 84.18,
        "weekday_cancellation": 14.84,
        "weekday_fare": 37.52,
        "weekend_requests": 5671,
        "weekend_completion": 84.02,
        "weekend_cancellation": 14.79,
        "weekend_fare": 31.91,
    }
    if reset:
        for key, value in defaults.items():
            st.session_state[key] = value

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Weekday")
        weekday_requests = st.number_input("Weekday ride requests", 0, 1000000, int(st.session_state.get("weekday_requests", defaults["weekday_requests"])), 1, key="weekday_requests")
        weekday_completion = st.number_input("Weekday completion rate (%)", 0.0, 100.0, float(st.session_state.get("weekday_completion", defaults["weekday_completion"])), 0.01, key="weekday_completion")
        weekday_cancellation = st.number_input("Weekday cancellation rate (%)", 0.0, 100.0, float(st.session_state.get("weekday_cancellation", defaults["weekday_cancellation"])), 0.01, key="weekday_cancellation")
        weekday_fare = st.number_input("Weekday average fare ($)", 0.0, 100000.0, float(st.session_state.get("weekday_fare", defaults["weekday_fare"])), 0.01, key="weekday_fare")
    with c2:
        st.markdown("### Weekend")
        weekend_requests = st.number_input("Weekend ride requests", 0, 1000000, int(st.session_state.get("weekend_requests", defaults["weekend_requests"])), 1, key="weekend_requests")
        weekend_completion = st.number_input("Weekend completion rate (%)", 0.0, 100.0, float(st.session_state.get("weekend_completion", defaults["weekend_completion"])), 0.01, key="weekend_completion")
        weekend_cancellation = st.number_input("Weekend cancellation rate (%)", 0.0, 100.0, float(st.session_state.get("weekend_cancellation", defaults["weekend_cancellation"])), 0.01, key="weekend_cancellation")
        weekend_fare = st.number_input("Weekend average fare ($)", 0.0, 100000.0, float(st.session_state.get("weekend_fare", defaults["weekend_fare"])), 0.01, key="weekend_fare")

    inputs = ScenarioInputs(
        weekday_requests=float(weekday_requests),
        weekday_completion_rate=weekday_completion / 100,
        weekday_cancellation_rate=weekday_cancellation / 100,
        weekday_average_fare=weekday_fare,
        weekend_requests=float(weekend_requests),
        weekend_completion_rate=weekend_completion / 100,
        weekend_cancellation_rate=weekend_cancellation / 100,
        weekend_average_fare=weekend_fare,
    )
    errors = validate_scenario(inputs)
    if errors:
        st.error("Invalid scenario: " + " ".join(errors))
    else:
        scenario = calculate_scenario(inputs)
        st.markdown("### Hypothetical Scenario — KPI Cards")
        scenario_kpis = [
            ("Total requests", f"{scenario['total_requests']:,.0f}"),
            ("Completed rides", f"{scenario['total_completed']:,.0f}"),
            ("Cancellations", f"{scenario['total_cancelled']:,.0f}"),
            ("Revenue", f"${scenario['total_revenue']:,.2f}"),
            ("Average fare", f"${scenario['overall_average_fare']:.2f}"),
            ("Cancellation rate", f"{scenario['overall_cancellation_rate']:.2%}"),
        ]
        for start in range(0, 6, 3):
            cols = st.columns(3)
            for col, (label, value) in zip(cols, scenario_kpis[start:start + 3]):
                col.metric(label, value)

        status_df = pd.DataFrame([
            {"Day type": "Weekday", "Status": "Completed", "Rides": scenario["weekday"]["completed"]},
            {"Day type": "Weekday", "Status": "Cancelled", "Rides": scenario["weekday"]["cancelled"]},
            {"Day type": "Weekday", "Status": "In progress", "Rides": scenario["weekday"]["in_progress"]},
            {"Day type": "Weekend", "Status": "Completed", "Rides": scenario["weekend"]["completed"]},
            {"Day type": "Weekend", "Status": "Cancelled", "Rides": scenario["weekend"]["cancelled"]},
            {"Day type": "Weekend", "Status": "In progress", "Rides": scenario["weekend"]["in_progress"]},
        ])
        requests_df = pd.DataFrame({
            "Day type": ["Weekday", "Weekend"],
            "Ride requests": [scenario["weekday"]["requests"], scenario["weekend"]["requests"]],
        })
        revenue_df = pd.DataFrame({
            "Day type": ["Weekday", "Weekend"],
            "Fare revenue": [scenario["weekday"]["fare_revenue"], scenario["weekend"]["fare_revenue"]],
        })
        chart_col1, chart_col2 = st.columns(2)
        chart_col1.altair_chart(
            alt.Chart(status_df).mark_bar().encode(
                x="Day type:N", y="Rides:Q", color="Status:N",
                tooltip=["Day type", "Status", "Rides"],
            ),
            width="stretch",
        )
        chart_col2.altair_chart(
            alt.Chart(revenue_df).mark_bar(color="#5b9bd5").encode(
                x="Day type:N", y="Fare revenue:Q",
                tooltip=["Day type", "Fare revenue"],
            ),
            width="stretch",
        )
        st.altair_chart(
            alt.Chart(requests_df).mark_bar(color="#82b1d6").encode(
                x="Day type:N", y="Ride requests:Q",
                tooltip=["Day type", "Ride requests"],
            ),
            width="stretch",
        )