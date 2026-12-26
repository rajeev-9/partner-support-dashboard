-- The largest jump in tickets from one week to the next, and what was behind most of that week.
WITH weekly AS (
    SELECT opened_week, COUNT(*) AS opened FROM ticket_times WHERE :region IN ('All', region) GROUP BY opened_week
),
jump AS (
    SELECT opened_week, opened, LAG(opened) OVER (ORDER BY opened_week) AS week_before FROM weekly
),
biggest AS (
    SELECT * FROM jump WHERE week_before IS NOT NULL ORDER BY opened - week_before DESC, opened_week LIMIT 1
)
SELECT b.opened_week AS week, b.week_before, b.opened, t.partner, t.cause, COUNT(*) AS tickets_from_this
FROM biggest b JOIN ticket_times t ON t.opened_week = b.opened_week
WHERE :region IN ('All', t.region)
GROUP BY t.partner, t.cause
ORDER BY tickets_from_this DESC, t.partner, t.cause LIMIT 1;
