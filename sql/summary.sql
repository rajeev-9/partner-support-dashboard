-- The headline numbers for one region, or for 'All'.
SELECT COUNT(*) AS tickets,
       SUM(closed_at IS NULL) AS still_open,
       ROUND(100.0 * AVG(on_time), 1) AS on_time_pct,
       ROUND(AVG(hours), 1) AS avg_hours
FROM ticket_times
WHERE :region IN ('All', region);
