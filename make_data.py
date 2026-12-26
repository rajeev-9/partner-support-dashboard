"""Write data/tickets.csv: synthetic (made-up) support tickets from factory partners.

One problem is planted on purpose: Echo's security certificate expires, so its
uploads fail for four weeks. The random seed is fixed, so the file never changes.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

START = datetime(2026, 6, 1)            # a Monday
WEEKS = 26
REPORT_DATE = START + timedelta(weeks=WEEKS)
PARTNERS = {"Atlas": "APAC", "Birch": "APAC", "Cedar": "APAC",
            "Delta": "EMEA", "Echo": "EMEA", "Fjord": "AMER"}
CAUSES = {"Late data file": 30, "Wrong file format": 24, "Access request": 20,
          "Missing serial numbers": 16, "Expired certificate": 4, "Report question": 14}
TYPICAL_HOURS = {"High": 4.5, "Medium": 15, "Low": 45}
PROBLEM_WEEKS = range(13, 17)


def main():
    rng = random.Random(7)
    rows = []

    def add(week, partner, cause, priority, slow=1.0):
        opened = START + timedelta(weeks=week, days=rng.randrange(5), minutes=rng.randrange(8 * 60, 18 * 60))
        closed = opened + timedelta(hours=TYPICAL_HOURS[priority] * slow * rng.lognormvariate(0, 0.55))
        closed = closed.replace(second=0, microsecond=0)
        rows.append([opened, closed if closed < REPORT_DATE else None, partner, PARTNERS[partner], priority, cause])

    for week in range(WEEKS):
        for _ in range(rng.randint(36, 46)):
            add(week, rng.choice(list(PARTNERS)), rng.choices(list(CAUSES), CAUSES.values())[0],
                rng.choices(["High", "Medium", "Low"], [2, 5, 3])[0])
        if week in PROBLEM_WEEKS:
            for _ in range(rng.randint(24, 30)):
                add(week, "Echo", "Expired certificate", "High", slow=2.2)

    rows.sort(key=lambda r: r[0])
    path = Path(__file__).parent / "data" / "tickets.csv"
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["ticket_id", "opened_at", "closed_at", "partner", "region", "priority", "cause"])
        for number, (opened, closed, *rest) in enumerate(rows, start=1):
            out.writerow([number, f"{opened:%Y-%m-%d %H:%M}", f"{closed:%Y-%m-%d %H:%M}" if closed else "", *rest])


if __name__ == "__main__":
    main()
