import json
import sqlite3
from pathlib import Path

import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data"
DB_PATH = ROOT / "rideshare.db"


def chi_squared_status_by_day(trips: pd.DataFrame) -> dict:
    analysis_trips = trips.loc[trips["status"].isin(["completed", "cancelled"])].copy()
    print(
        f"Day-type chi-square filter: n={len(analysis_trips)}, "
        f"dropped={len(trips) - len(analysis_trips)}"
    )
    table = pd.crosstab(analysis_trips["day_type"], analysis_trips["status"])
    chi2, p_value, dof, expected = stats.chi2_contingency(table)
    return {
        "test": "day_type vs status",
        "chi2": float(chi2),
        "p_value": float(p_value),
        "degrees_of_freedom": int(dof),
        "table": table.to_dict(),
    }


def chi_squared_status_by_time(trips: pd.DataFrame) -> dict:
    analysis_trips = trips.loc[trips["status"].isin(["completed", "cancelled"])].copy()
    print(
        f"Time-window chi-square filter: n={len(analysis_trips)}, "
        f"dropped={len(trips) - len(analysis_trips)}"
    )
    table = pd.crosstab(
        analysis_trips["time_window"].astype("string"),
        analysis_trips["status"],
    )
    chi2, p_value, dof, expected = stats.chi2_contingency(table)
    return {
        "test": "time_window vs status",
        "chi2": float(chi2),
        "p_value": float(p_value),
        "degrees_of_freedom": int(dof),
        "table": table.to_dict(),
    }


def main() -> None:
    trips = pd.read_csv(DATA_PATH / "cleaned_trips.csv")
    trips["requested_at"] = pd.to_datetime(trips["requested_at"])

    total_requests = len(trips)
    assert total_requests == 20_000, f"Expected 20,000 requests, found {total_requests}"

    status_counts = trips["status"].value_counts()
    assert status_counts["completed"] == 16_827
    assert status_counts["cancelled"] == 2_966
    assert status_counts["in_progress"] == 207

    completed = trips.loc[trips["status"].eq("completed")].copy()
    mean_fare = completed["total_fare"].mean()
    std_fare = completed["total_fare"].std(ddof=1)
    print(
        f"Baseline completed trips: n={len(completed)}, "
        f"dropped={total_requests - len(completed)}"
    )
    print(f"Baseline mean fare: ${mean_fare:.2f}")
    print(f"Baseline fare sample SD: ${std_fare:.2f}")
    assert abs(mean_fare - 35.93) < 0.01
    assert abs(std_fare - 26.44) < 0.01

    daily = trips.groupby([trips["requested_at"].dt.date, "day_type"]).size().reset_index()
    daily.columns = ["date", "day_type", "requests"]
    weekday_daily = daily.loc[daily["day_type"].eq("Weekday"), "requests"]
    weekend_daily = daily.loc[daily["day_type"].eq("Weekend"), "requests"]
    demand_test = stats.ttest_ind(
        weekday_daily,
        weekend_daily,
        equal_var=False,
    )

    weekday_fares = completed.loc[completed["day_type"].eq("Weekday"), "total_fare"]
    weekend_fares = completed.loc[completed["day_type"].eq("Weekend"), "total_fare"]
    fare_test = stats.ttest_ind(
        weekday_fares,
        weekend_fares,
        equal_var=False,
    )

    status_by_day = chi_squared_status_by_day(trips)
    status_by_time = chi_squared_status_by_time(trips)

    above_40 = int(completed["total_fare"].gt(40).sum())
    results = {
        "baseline": {
            "total_requests": int(total_requests),
            "completed_rides": int(status_counts["completed"]),
            "cancelled_rides": int(status_counts["cancelled"]),
            "in_progress_rides": int(status_counts["in_progress"]),
            "mean_completed_fare": float(mean_fare),
            "completed_fare_sd": float(std_fare),
        },
        "demand": {
            "weekday_requests": int(trips["day_type"].eq("Weekday").sum()),
            "weekend_requests": int(trips["day_type"].eq("Weekend").sum()),
            "weekday_average_per_day": float(weekday_daily.mean()),
            "weekend_average_per_day": float(weekend_daily.mean()),
            "t_statistic": float(demand_test.statistic),
            "p_value": float(demand_test.pvalue),
        },
        "fare": {
            "weekday_completed": int(len(weekday_fares)),
            "weekend_completed": int(len(weekend_fares)),
            "weekday_average": float(weekday_fares.mean()),
            "weekend_average": float(weekend_fares.mean()),
            "difference": float(weekday_fares.mean() - weekend_fares.mean()),
            "t_statistic": float(fare_test.statistic),
            "p_value": float(fare_test.pvalue),
            "above_40": above_40,
            "above_40_rate": float(above_40 / len(completed)),
        },
        "cancellation": status_by_day,
        "status_by_time": status_by_time,
    }

    (DATA_PATH / "analysis_results.json").write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
