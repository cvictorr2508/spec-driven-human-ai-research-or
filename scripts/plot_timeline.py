"""Draw a dated overview of the audited episodes from the published register."""

import csv
import subprocess
from calendar import monthrange
from datetime import date
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "documentary-timeline"
PROJECTS = {"AGRO": "Agrologistic", "CFL": "CFL-GNN", "PASCAL": "PaScal"}
OUTCOMES = {
    "ACCEPTED": ("#10664A", "square"),
    "CORRECTED": ("#254887", "diamond"),
    "REJECTED": ("#993614", "triangle"),
    "INCONCLUSIVE": ("#4F5B69", "circle"),
    "UNVERIFIABLE": ("#4F5B69", "cross"),
}
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def draw_symbol(canvas, x, y, outcome, closed):
    color, shape = OUTCOMES[outcome]
    canvas.setStrokeColor(HexColor(color))
    canvas.setFillColor(HexColor(color if closed else "#FFFFFF"))
    canvas.setLineWidth(0.95)
    size = 3.25
    if shape == "square":
        canvas.rect(x - size, y - size, 2 * size, 2 * size, fill=1)
    elif shape == "circle":
        canvas.circle(x, y, size, fill=1)
    elif shape == "cross":
        canvas.line(x - size, y - size, x + size, y + size)
        canvas.line(x - size, y + size, x + size, y - size)
    else:
        points = ([(x, y + 4.2), (x + 4, y), (x, y - 4.2), (x - 4, y)] if shape == "diamond"
                  else [(x, y + 4), (x + 4, y - 3.2), (x - 4, y - 3.2)])
        path = canvas.beginPath()
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        path.close()
        canvas.drawPath(path, fill=1)


def render(rows):
    width = 468
    left = 111
    right = width - 12
    row_height = 17
    group_gap = 11
    bottom = 48
    top = bottom + len(rows) * row_height + (len(PROJECTS) - 1) * group_gap
    height = top + 12
    earliest = min(date.fromisoformat(row["start_date"]) for row in rows)
    latest = max(date.fromisoformat(row["end_date"] or row["start_date"]) for row in rows)
    axis_start = earliest.replace(day=1)
    axis_end = (latest.replace(day=1) - axis_start).days + monthrange(latest.year, latest.month)[1]
    chart = Canvas(str(OUT.with_suffix(".pdf")), pagesize=(width, height), invariant=True)
    chart.setTitle("Documentary chronology of the audited episodes")

    def position(stamp):
        return left + (right - left) * (stamp - axis_start).days / axis_end

    chart.setLineWidth(0.45)
    chart.setFont("Helvetica", 8.5)
    for year in range(earliest.year, latest.year + 1):
        for month in range(1, 13):
            stamp = date(year, month, 1)
            if axis_start <= stamp <= latest:
                x = position(stamp)
                chart.setStrokeColor(HexColor("#D7DDE3"))
                chart.line(x, bottom - 1, x, top + 5)
                chart.setFillColor(HexColor("#374151"))
                chart.drawString(x + 2, bottom - 14, MONTHS[month - 1])

    y = top - 4
    for code, name in PROJECTS.items():
        group = sorted((row for row in rows if row["project"] == code), key=lambda row: row["start_date"])
        chart.setFont("Helvetica-Bold", 8.8)
        chart.setFillColor(HexColor("#1B2634"))
        chart.drawString(1, y + 2, name)
        chart.setFont("Helvetica", 8.7)
        for row in group:
            chart.setFillColor(HexColor("#374151"))
            chart.drawRightString(left - 8, y + 2, row["episode_id"].split("-")[-1])
            start = position(date.fromisoformat(row["start_date"]))
            end = row["end_date"]
            if end:
                chart.setStrokeColor(HexColor(OUTCOMES[row["outcome"]][0]))
                chart.setLineWidth(1.2)
                chart.line(start, y + 5, position(date.fromisoformat(end)), y + 5)
            draw_symbol(chart, start, y + 5, row["outcome"], bool(end))
            y -= row_height
        y -= group_gap

    legend = [(k.title(), k, True) for k in OUTCOMES if any(row["outcome"] == k for row in rows)]
    if any(not row["end_date"] for row in rows):
        legend.append(("No dated end", "INCONCLUSIVE", False))
    x = 4
    chart.setFont("Helvetica", 8.4)
    for label, outcome, closed in legend:
        draw_symbol(chart, x + 4, 13, outcome, closed)
        chart.setFillColor(HexColor("#1B2634"))
        chart.drawString(x + 12, 10, label)
        x += chart.stringWidth(label, "Helvetica", 8.4) + 24
    chart.save()


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with (ROOT / "appendix" / "data" / "episodes.csv").open(encoding="utf-8", newline="") as stream:
        render(list(csv.DictReader(stream)))
    subprocess.run(["pdftoppm", "-r", "600", "-singlefile", "-png",
                    str(OUT.with_suffix(".pdf")), str(OUT)], check=True)
