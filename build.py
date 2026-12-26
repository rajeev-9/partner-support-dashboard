"""Load the tickets, run the SQL, and write the web dashboard and the Excel report."""
import csv
import json
import sqlite3
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
REGIONS = ["All", "APAC", "EMEA", "AMER"]
QUERIES = ["summary", "weekly", "causes", "partners", "finding"]


def read_tickets():
    with open(HERE / "data" / "tickets.csv", newline="") as f:
        return list(csv.DictReader(f))


def load(tickets):
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.executescript((HERE / "sql" / "schema.sql").read_text())
    con.executemany(
        "INSERT INTO tickets VALUES (:ticket_id, :opened_at, NULLIF(:closed_at, ''), :partner, :region, :priority, :cause)",
        tickets)
    return con


def run_queries(con, region):
    return {name: [dict(row) for row in con.execute((HERE / "sql" / f"{name}.sql").read_text(), {"region": region})]
            for name in QUERIES}


def write_dashboard(results):
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = page.replace("/*DATA*/null", json.dumps(results, separators=(",", ":")))
    (HERE / "docs" / "index.html").write_text(page, encoding="utf-8", newline="\n")


def write_excel(tickets, results, path):
    """The Summary sheet uses formulas, so it updates when the ticket rows change."""
    book = Workbook()
    summary, weekly, data, targets = (book.active, *(book.create_sheet(n) for n in ("Weekly", "Tickets", "Targets")))
    summary.title = "Summary"
    bold, head = Font(bold=True), PatternFill("solid", fgColor="CCE3FD")

    def header(sheet, row, names):
        for col, name in enumerate(names, start=1):
            cell = sheet.cell(row, col, name)
            cell.font, cell.fill = bold, head

    header(targets, 1, ["Priority", "Target hours"])
    for row in (["High", 8], ["Medium", 24], ["Low", 72]):
        targets.append(row)

    header(data, 1, ["Ticket", "Opened", "Closed", "Partner", "Region", "Priority", "Cause", "Hours", "On time"])
    for r, t in enumerate(tickets, start=2):
        opened = datetime.fromisoformat(t["opened_at"])
        closed = datetime.fromisoformat(t["closed_at"]) if t["closed_at"] else None
        data.append([int(t["ticket_id"]), opened, closed, t["partner"], t["region"], t["priority"], t["cause"],
                     f'=IF(C{r}="","",ROUND((C{r}-B{r})*24,4))',
                     f'=IF(C{r}="","",IF(H{r}<=VLOOKUP(F{r},Targets!$A$2:$B$4,2,FALSE),1,0))'])
        data.cell(r, 2).number_format = data.cell(r, 3).number_format = "yyyy-mm-dd hh:mm"
        data.cell(r, 8).number_format = "0.0"
    last = len(tickets) + 1
    data.auto_filter.ref = f"A1:I{last}"
    data.freeze_panes = "A2"

    def column(letter):
        return f"Tickets!${letter}$2:${letter}${last}"

    summary["A1"] = "Partner support report"
    summary["A1"].font = Font(bold=True, size=14)
    summary["A2"] = "Synthetic data. Every number below is a formula on the Tickets sheet."
    row = 4
    for title, letter, names in (
            ("Partner", "D", sorted({t["partner"] for t in tickets})),
            ("Priority", "F", ["High", "Medium", "Low"]),
            ("Cause", "G", [c["cause"] for c in results["All"]["causes"]])):
        header(summary, row, [title, "Tickets", "Still open", "On time", "Average hours"])
        for name in names:
            row += 1
            match = f"{column(letter)},$A{row}"
            summary.append([name, f"=COUNTIFS({match})", f'=COUNTIFS({match},{column("C")},"")',
                            f'=AVERAGEIFS({column("I")},{match})', f'=AVERAGEIFS({column("H")},{match})'])
        row += 1
        first = row - len(names)
        summary.append(["Total", f"=SUM(B{first}:B{row - 1})", f"=SUM(C{first}:C{row - 1})",
                        f'=AVERAGE({column("I")})', f'=AVERAGE({column("H")})'])
        for cell in summary[row]:
            cell.font = bold
        row += 2
    for r in range(4, row):
        summary.cell(r, 4).number_format, summary.cell(r, 5).number_format = "0.0%", "0.0"

    header(weekly, 1, ["Week starting", "Opened", "Closed", "Waiting"])
    for w in results["All"]["weekly"]:
        weekly.append([datetime.fromisoformat(w["week"]), w["opened"], w["closed"], w["waiting"]])
        weekly.cell(weekly.max_row, 1).number_format = "d mmm yyyy"
    chart = LineChart()
    chart.title, chart.height, chart.width = "Tickets opened each week", 8, 18
    chart.add_data(Reference(weekly, min_col=2, min_row=1, max_row=weekly.max_row), titles_from_data=True)
    chart.set_categories(Reference(weekly, min_col=1, min_row=2, max_row=weekly.max_row))
    chart.legend, chart.x_axis.number_format = None, "d mmm"
    chart.x_axis.delete = chart.y_axis.delete = False
    chart.series[0].graphicalProperties.line.solidFill = "257DE0"
    chart.series[0].smooth = False
    weekly.add_chart(chart, "F2")

    for sheet, widths in ((summary, [26, 10, 11, 10, 14]), (weekly, [15, 10, 10, 10]),
                          (data, [8, 17, 17, 10, 9, 10, 24, 9, 9]), (targets, [12, 13])):
        for i, width in enumerate(widths, start=1):
            sheet.column_dimensions[get_column_letter(i)].width = width
    book.save(path)


def main():
    tickets = read_tickets()
    con = load(tickets)
    results = {region: run_queries(con, region) for region in REGIONS}
    (HERE / "docs").mkdir(exist_ok=True)
    write_dashboard(results)
    write_excel(tickets, results, HERE / "docs" / "support_report.xlsx")
    print(json.dumps({r: [v["summary"][0], v["finding"][0]] for r, v in results.items()}, indent=1))


if __name__ == "__main__":
    main()
