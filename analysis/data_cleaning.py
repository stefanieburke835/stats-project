import sqlite3
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "rideshare.db"
DATA_PATH = ROOT / "data"


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    with sqlite3.connect(DB_PATH) as connection:
        trips = pd.read_sql_query(
            "SELECT * FROM trips",
            connection,
        )
        locations = pd.read_sql_query(
            "SELECT location_id, zone_name FROM locations",
            connection,
        )
    return trips, locations


def clean_trips(trips: pd.DataFrame, locations: pd.DataFrame) -> pd.DataFrame:
    trips = trips.copy()
    trips["requested_at"] = pd.to_datetime(trips["requested_at"], errors="coerce")
    trips["day_type"] = trips["requested_at"].dt.day_of_week.map(
        lambda value: "Weekend" if value >= 5 else "Weekday"
    )
    hour = trips["requested_at"].dt.hour
    trips["time_window"] = pd.cut(
        hour,
        bins=[-1, 5, 11, 16, 20, 23],
        labels=[
            "Night",
            "Morning",
            "Afternoon",
            "Evening",
            "Late evening",
        ],
    )
    trips = trips.merge(
        locations,
        left_on="pickup_location_id",
        right_on="location_id",
        how="left",
        validate="many_to_one",
    ).rename(columns={"zone_name": "pickup_zone"})

    print(f"Loaded ride requests: n={len(trips)}, dropped=0")
    return trips


def main() -> None:
    DATA_PATH.mkdir(exist_ok=True)
    trips, locations = load_data()
    trips = clean_trips(trips, locations)
    trips.to_csv(DATA_PATH / "cleaned_trips.csv", index=False)

    completed = trips.loc[trips["status"].eq("completed")].copy()
    print(
        f"Completed trip filter: n={len(completed)}, "
        f"dropped={len(trips) - len(completed)}"
    )
    completed.to_csv(DATA_PATH / "completed_trips.csv", index=False)


if __name__ == "__main__":
    main()
