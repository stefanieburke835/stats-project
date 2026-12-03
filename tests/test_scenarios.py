import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))

from scenario import ScenarioInputs, calculate_scenario, validate_scenario


ACTUAL = ScenarioInputs(
    weekday_requests=14329,
    weekday_completion_rate=0.8418,
    weekday_cancellation_rate=0.1484,
    weekday_average_fare=37.52,
    weekend_requests=5671,
    weekend_completion_rate=0.8402,
    weekend_cancellation_rate=0.1479,
    weekend_average_fare=31.91,
)


class ScenarioTests(unittest.TestCase):
    def test_actual_baseline(self):
        result = calculate_scenario(ACTUAL)
        self.assertEqual(result["total_requests"], 20000)
        self.assertAlmostEqual(result["weekday"]["requests_per_day"], 14329 / 650)
        self.assertGreater(result["total_revenue"], 0)

    def test_weekday_requests_16000(self):
        inputs = ScenarioInputs(**{**ACTUAL.__dict__, "weekday_requests": 16000})
        result = calculate_scenario(inputs)
        self.assertEqual(result["total_requests"], 21671)
        self.assertAlmostEqual(result["weekday"]["requests_per_day"], 16000 / 650)

    def test_negative_and_overlapping_rates_are_invalid(self):
        negative = ScenarioInputs(**{**ACTUAL.__dict__, "weekday_requests": -1})
        self.assertTrue(validate_scenario(negative))
        overlap = ScenarioInputs(
            **{
                **ACTUAL.__dict__,
                "weekday_completion_rate": 0.8,
                "weekday_cancellation_rate": 0.3,
            }
        )
        self.assertTrue(validate_scenario(overlap))


if __name__ == "__main__":
    unittest.main()
