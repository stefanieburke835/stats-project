SELECT
    COUNT(*) AS completed_trips,
    AVG(total_fare) AS mean_fare,
    SQRT(
        (
            SUM(total_fare * total_fare)
            - SUM(total_fare) * SUM(total_fare) / COUNT(*)
        ) / (COUNT(*) - 1)
    ) AS sample_fare_standard_deviation
FROM trips
WHERE status = 'completed';
