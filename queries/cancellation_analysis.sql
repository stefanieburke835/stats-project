SELECT
    CASE
        WHEN CAST(strftime('%w', requested_at) AS INTEGER) IN (0, 6) THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_type,
    status,
    COUNT(*) AS trip_count
FROM trips
GROUP BY day_type, status;
