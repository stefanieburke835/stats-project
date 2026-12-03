SELECT
    t.trip_id,
    t.distance_km,
    t.surge_multiplier,
    CASE
        WHEN CAST(strftime('%w', t.requested_at) AS INTEGER) IN (0, 6) THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_type,
    p.zone_name AS pickup_zone,
    t.total_fare
FROM trips AS t
JOIN locations AS p
  ON t.pickup_location_id = p.location_id
WHERE t.status = 'completed';
