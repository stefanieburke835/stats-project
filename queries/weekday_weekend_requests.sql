SELECT
    CASE
        WHEN CAST(strftime('%w', requested_at) AS INTEGER) IN (0, 6) THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_type,
    COUNT(*) AS total_requests,
    COUNT(DISTINCT DATE(requested_at)) AS number_of_days
FROM trips
GROUP BY day_type
ORDER BY day_type;
