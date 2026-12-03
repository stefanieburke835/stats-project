SELECT
    CASE
        WHEN CAST(strftime('%w', requested_at) AS INTEGER) IN (0, 6) THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_type,
    COUNT(*) AS completed_trips,
    AVG(total_fare) AS average_fare
FROM trips
WHERE status = 'completed'
GROUP BY day_type
ORDER BY day_type;
