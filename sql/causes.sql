-- Why tickets are opened, largest cause first.
SELECT cause, COUNT(*) AS tickets,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM ticket_times
WHERE :region IN ('All', region)
GROUP BY cause ORDER BY tickets DESC, cause;
