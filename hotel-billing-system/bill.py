"""Command-line billing:  python bill.py stays.csv

Writes bills.json and rejects.csv to the current folder and prints a
property-wise summary. Uses only the Python standard library.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from services.billing_service import process_csv  # noqa: E402
from services.csv_service import CsvFileError  # noqa: E402
from services.report_service import bills_to_json, rejects_to_csv, summarize  # noqa: E402


def rupees(paise: int) -> str:
    """Format paise as rupees using integer arithmetic only."""
    sign = "-" if paise < 0 else ""
    whole, fraction = divmod(abs(paise), 100)
    return f"{sign}{whole:,}.{fraction:02d}"


def print_summary(summary: dict) -> None:
    line = "{:<14}{:>9}{:>8}{:>16}{:>14}{:>16}"
    print("\nProperty-wise summary (Rs)")
    print(line.format("Property", "Bookings", "Nights", "Taxable", "GST", "Total"))
    print("-" * 77)
    rows = summary["properties"] + [{"property": "ALL", **summary["totals"]}]
    for row in rows:
        print(line.format(row["property"] or "(blank)", row["bookings"], row["nights"],
                          rupees(row["taxable_paise"]), rupees(row["gst_paise"]),
                          rupees(row["total_paise"])))


def main(arguments: list) -> int:
    if len(arguments) != 1:
        print("Usage: python bill.py stays.csv", file=sys.stderr)
        return 2
    try:
        bills, rejects = process_csv(Path(arguments[0]).read_bytes())
        Path("bills.json").write_text(bills_to_json(bills), encoding="utf-8")
        Path("rejects.csv").write_text(rejects_to_csv(rejects), encoding="utf-8", newline="")
    except (OSError, CsvFileError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Valid bookings: {len(bills)}   Rejected rows: {len(rejects)}")
    print("Wrote bills.json and rejects.csv")
    print_summary(summarize(bills))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
