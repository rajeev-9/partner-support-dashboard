-- Tickets opened and closed each week, and how many were waiting at the end of it.
WITH RECURSIVE weeks (week) AS (
    SELECT MIN(opened_week) FROM ticket_times
    UNION ALL
    SELECT DATE(week, '+7 days') FROM weeks WHERE week < (SELECT MAX(opened_week) FROM ticket_times)
),
opened AS (
    SELECT opened_week AS week, COUNT(*) AS n FROM ticket_times WHERE :region IN ('All', region) GROUP BY opened_week
),
closed AS (
    SELECT closed_week AS week, COUNT(*) AS n FROM ticket_times
    WHERE closed_at IS NOT NULL AND :region IN ('All', region) GROUP BY closed_week
)
SELECT w.week, COALESCE(o.n, 0) AS opened, COALESCE(c.n, 0) AS closed,
       SUM(COALESCE(o.n, 0) - COALESCE(c.n, 0)) OVER (ORDER BY w.week) AS waiting
FROM weeks w LEFT JOIN opened o ON o.week = w.week LEFT JOIN closed c ON c.week = w.week
ORDER BY w.week;
