# Partner support dashboard

**[Open the live dashboard](https://rajeev-9.github.io/partner-support-dashboard/)** · [Download the Excel report](https://rajeev-9.github.io/partner-support-dashboard/support_report.xlsx)

A report on 1,183 support tickets from six factory partners. It shows how many tickets come in, why, and whether they are solved on time. SQL does the calculations. Python writes a web dashboard and an Excel report from them.

**The data is synthetic.** `make_data.py` creates it and plants one problem on purpose, so the report can be checked against a known answer. It does not come from any real company.

## What it shows

- Tickets jumped from 46 to 71 in the week of 31 August 2026.
- 28 of those 71 were "Expired certificate" tickets from one partner, Echo.
- Only 50.6% of expired certificate tickets were solved on time, against 78.3% of all tickets.

**What I would do next:** record when each partner's certificate expires and warn them 30 days before.

## How it works

| Part | What it does |
| --- | --- |
| `data/tickets.csv` | The ticket list |
| `sql/` | One query per part of the page: joins, CTEs, a recursive calendar, `LAG` and running totals |
| `build.py` | Runs the queries and writes both reports |
| `template.html` | The page: region filter, chart and tables, with no outside libraries |
| `docs/` | The finished dashboard and Excel report |

In the Excel report, the Summary sheet uses `COUNTIFS`, `AVERAGEIFS` and `VLOOKUP` on the ticket rows, so it updates when they change. The Weekly sheet holds fixed values from SQL.

## Run it

Needs Python 3.10 or newer.

```
pip install -r requirements.txt
python build.py
python -m unittest
```

Then open `docs/index.html`. The tests compare the SQL with separate Python calculations.

## Limits

- The page is a snapshot. Run `build.py` again after the data changes.
- "Solved on time" leaves out tickets that are still open.
- The time targets are examples, not a real agreement.
