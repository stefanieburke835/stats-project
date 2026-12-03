from dataclasses import dataclass


WEEKDAY_DAYS = 650
WEEKEND_DAYS = 261


@dataclass(frozen=True)
class ScenarioInputs:
    weekday_requests: float
    weekday_completion_rate: float
    weekday_cancellation_rate: float
    weekday_average_fare: float
    weekend_requests: float
    weekend_completion_rate: float
    weekend_cancellation_rate: float
    weekend_average_fare: float


def validate_scenario(inputs: ScenarioInputs) -> list[str]:
    errors = []
    for name in (
        "weekday_requests",
        "weekend_requests",
        "weekday_average_fare",
        "weekend_average_fare",
    ):
        if getattr(inputs, name) < 0:
            errors.append(f"{name.replace('_', ' ').title()} must be zero or greater.")

    for name in (
        "weekday_completion_rate",
        "weekday_cancellation_rate",
        "weekend_completion_rate",
        "weekend_cancellation_rate",
    ):
        value = getattr(inputs, name)
        if value < 0 or value > 1:
            errors.append(f"{name.replace('_', ' ').title()} must be between 0% and 100%.")

    if inputs.weekday_completion_rate + inputs.weekday_cancellation_rate > 1:
        errors.append("Weekday completion and cancellation rates cannot exceed 100%.")
    if inputs.weekend_completion_rate + inputs.weekend_cancellation_rate > 1:
        errors.append("Weekend completion and cancellation rates cannot exceed 100%.")
    return errors


def calculate_scenario(inputs: ScenarioInputs) -> dict:
    errors = validate_scenario(inputs)
    if errors:
        raise ValueError("; ".join(errors))

    weekday_completed = inputs.weekday_requests * inputs.weekday_completion_rate
    weekday_cancelled = inputs.weekday_requests * inputs.weekday_cancellation_rate
    weekday_in_progress = (
        inputs.weekday_requests - weekday_completed - weekday_cancelled
    )
    weekend_completed = inputs.weekend_requests * inputs.weekend_completion_rate
    weekend_cancelled = inputs.weekend_requests * inputs.weekend_cancellation_rate
    weekend_in_progress = (
        inputs.weekend_requests - weekend_completed - weekend_cancelled
    )

    weekday_revenue = weekday_completed * inputs.weekday_average_fare
    weekend_revenue = weekend_completed * inputs.weekend_average_fare
    total_requests = inputs.weekday_requests + inputs.weekend_requests
    total_completed = weekday_completed + weekend_completed
    total_cancelled = weekday_cancelled + weekend_cancelled
    total_in_progress = weekday_in_progress + weekend_in_progress
    total_revenue = weekday_revenue + weekend_revenue

    return {
        "weekday": {
            "requests": inputs.weekday_requests,
            "completed": weekday_completed,
            "cancelled": weekday_cancelled,
            "in_progress": weekday_in_progress,
            "fare_revenue": weekday_revenue,
            "requests_per_day": inputs.weekday_requests / WEEKDAY_DAYS,
        },
        "weekend": {
            "requests": inputs.weekend_requests,
            "completed": weekend_completed,
            "cancelled": weekend_cancelled,
            "in_progress": weekend_in_progress,
            "fare_revenue": weekend_revenue,
            "requests_per_day": inputs.weekend_requests / WEEKEND_DAYS,
        },
        "total_requests": total_requests,
        "total_completed": total_completed,
        "total_cancelled": total_cancelled,
        "total_in_progress": total_in_progress,
        "total_revenue": total_revenue,
        "overall_average_fare": total_revenue / total_completed if total_completed else 0,
        "overall_cancellation_rate": total_cancelled / total_requests if total_requests else 0,
    }
