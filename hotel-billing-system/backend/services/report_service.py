"""Summaries and report files, shared by the CLI and the API."""
import csv
import io
import json

SUM_FIELDS = ["bookings", "nights", "taxable_paise", "gst_paise", "round_off_paise", "total_paise"]


def summarize(bills: list) -> dict:
    """Property-wise totals plus the grand total.

    taxable = room charge + extras, gst = room GST + extras GST.
    """
    groups = {}
    totals = dict.fromkeys(SUM_FIELDS, 0)
    for bill in bills:
        amounts = {
            "bookings": 1,
            "nights": bill["nights"],
            "taxable_paise": bill["room_charge_paise"] + bill["extras_paise"],
            "gst_paise": bill["room_gst_paise"] + bill["extras_gst_paise"],
            "round_off_paise": bill["round_off_paise"],
            "total_paise": bill["total_paise"],
        }
        group = groups.setdefault(bill["property"], dict.fromkeys(SUM_FIELDS, 0))
        for field in SUM_FIELDS:
            group[field] += amounts[field]
            totals[field] += amounts[field]

    properties = [{"property": name, **groups[name]} for name in sorted(groups)]
    return {"totals": totals, "properties": properties}


def bills_to_json(bills: list) -> str:
    return json.dumps(bills, indent=2, ensure_ascii=False)


def safe_cell(value):
    """Stop spreadsheet programs from running uploaded text as a formula."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def rejects_to_csv(rejects: list, columns=("line_number", "booking_id", "reason")) -> str:
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(columns)
    for reject in rejects:
        writer.writerow([safe_cell(reject[column]) for column in columns])
    return output.getvalue()
