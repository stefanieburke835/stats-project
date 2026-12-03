SELECT
    COUNT(*) AS total_requests,
    SUM(status = 'completed') AS completed_rides,
    SUM(status = 'cancelled') AS cancelled_rides,
    SUM(status = 'in_progress') AS in_progress_rides,
    COUNT(DISTINCT pickup_location_id) AS pickup_locations,
    MIN(requested_at) AS earliest_request,
    MAX(requested_at) AS latest_request
FROM trips;
