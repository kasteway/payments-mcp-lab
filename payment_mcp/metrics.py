"""Ordinary Python calculations; MCP is only the interface to these functions."""

import csv
import json
from collections import defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def rows():
    with (DATA_DIR / "monthly_issues.csv").open(newline="", encoding="utf-8") as handle:
        return [dict(row, complaints=int(row["complaints"])) for row in csv.DictReader(handle)]


def provenance():
    return json.loads((DATA_DIR / "provenance.json").read_text(encoding="utf-8"))


def overview():
    data = rows()
    total = sum(row["complaints"] for row in data)
    issue_totals = defaultdict(int)
    for row in data:
        issue_totals[row["issue"]] += row["complaints"]
    top = sorted(issue_totals.items(), key=lambda item: (-item[1], item[0]))[:5]
    return {
        "period": "January–June 2024",
        "product": provenance()["product"],
        "complaints_in_filtered_slice": total,
        "top_issues": [{"issue": name, "count": count, "share_pct": round(100 * count / total, 1)}
                       for name, count in top],
        "source": provenance()["upstream_project"],
        "caution": "Complaint counts are not rates or representative of all consumer experiences.",
    }


def issue_trend(issue):
    if not isinstance(issue, str) or len(issue) > 100:
        raise ValueError("Choose an issue name from the dataset")
    selected = [row for row in rows() if row["issue"].casefold() == issue.casefold()]
    if not selected:
        raise ValueError("Unknown issue; use get_overview to see common issues")
    return {
        "issue": selected[0]["issue"],
        "months": [{"month": row["month"], "complaints": row["complaints"]} for row in selected],
        "total": sum(row["complaints"] for row in selected),
        "interpretation": "Counts describe this filtered public dataset; they do not establish incidence or cause.",
    }


def compare_months(issue, first_month, second_month):
    valid_months = {row["month"] for row in rows()}
    if first_month not in valid_months or second_month not in valid_months:
        raise ValueError("Months must be in YYYY-MM from January through June 2024")
    trend = issue_trend(issue)
    counts = {row["month"]: row["complaints"] for row in trend["months"]}
    return {"issue": trend["issue"], "first_month": first_month,
            "first_count": counts[first_month], "second_month": second_month,
            "second_count": counts[second_month],
            "count_difference": counts[second_month] - counts[first_month],
            "caution": "Difference in public complaint counts; not a rate or causal effect."}

