import json
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data"


def evaluate(model, X, y) -> dict:
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("categorical", OneHotEncoder(handle_unknown="ignore"), ["day_type", "pickup_zone"]),
            ("numeric", "passthrough", ["distance_km", "surge_multiplier"]),
        ]
    )
    pipeline = Pipeline(
        [
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)
    return {
        "r2": float(r2_score(y_test, predictions)),
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
    }


def main() -> None:
    completed = pd.read_csv(DATA_PATH / "completed_trips.csv")
    before = len(completed)
    completed = completed.dropna(
        subset=["distance_km", "surge_multiplier", "pickup_zone", "total_fare"]
    )
    print(f"Regression filter: n={len(completed)}, dropped={before-len(completed)}")

    X = completed[["distance_km", "surge_multiplier", "day_type", "pickup_zone"]]
    y = completed["total_fare"]

    mean_prediction = y.mean()
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
    )
    mean_predictions = [mean_prediction] * len(y_test)
    baseline = {
        "r2": float(r2_score(y_test, mean_predictions)),
        "mae": float(mean_absolute_error(y_test, mean_predictions)),
        "rmse": float(mean_squared_error(y_test, mean_predictions) ** 0.5),
    }

    candidates = [
        ("linear", LinearRegression()),
    ]
    evaluations = {
        name: evaluate(model, X, y)
        for name, model in candidates
    }
    print(json.dumps({"baseline": baseline, "models": evaluations}, indent=2))

    results_path = DATA_PATH / "analysis_results.json"
    results = json.loads(results_path.read_text(encoding="utf-8"))
    results["regression"] = {
        "baseline": baseline,
        "model": evaluations["linear"],
        "model_name": "Linear regression",
        "target": "total_fare",
        "predictors": ["distance_km", "surge_multiplier", "day_type", "pickup_zone"],
        "train_test_split": "80/20",
        "random_state": 42,
        "limitations": "Retrospective fare prediction; predictors may be measured or realized after the trip.",
    }
    results_path.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
