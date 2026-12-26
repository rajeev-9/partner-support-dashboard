CREATE TABLE tickets (
    ticket_id INTEGER PRIMARY KEY, opened_at TEXT NOT NULL, closed_at TEXT,
    partner TEXT NOT NULL, region TEXT NOT NULL, priority TEXT NOT NULL, cause TEXT NOT NULL
);
CREATE TABLE targets (priority TEXT PRIMARY KEY, target_hours REAL NOT NULL);
INSERT INTO targets VALUES ('High', 8), ('Medium', 24), ('Low', 72);

-- One row per ticket, with the hours it took and whether that met the target.
-- Open tickets have no hours yet, so both values are NULL and averages skip them.
CREATE VIEW ticket_times AS
WITH timed AS (
    SELECT t.*, g.target_hours,
           DATE(t.opened_at, 'weekday 0', '-6 days') AS opened_week,
           DATE(t.closed_at, 'weekday 0', '-6 days') AS closed_week,
           ROUND((JULIANDAY(t.closed_at) - JULIANDAY(t.opened_at)) * 24, 4) AS hours
    FROM tickets t JOIN targets g ON g.priority = t.priority
)
SELECT *, hours <= target_hours AS on_time FROM timed;
