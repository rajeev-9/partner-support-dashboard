-- How often each partner's tickets were solved within the target time, worst first.
SELECT partner, COUNT(*) AS tickets,
       ROUND(100.0 * AVG(on_time), 1) AS on_time_pct,
       ROUND(AVG(hours), 1) AS avg_hours
FROM ticket_times
WHERE :region IN ('All', region)
GROUP BY partner ORDER BY on_time_pct, partner;
