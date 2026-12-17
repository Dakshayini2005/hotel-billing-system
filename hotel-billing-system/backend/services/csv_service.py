"""Reads the stays CSV. Each physical line is parsed on its own, so one broken
line (for example a stray quote) can never swallow the lines after it."""
import csv

from core.validation import REQUIRED_COLUMNS


class CsvFileError(ValueError):
    """The file as a whole cannot be processed."""


def decode_csv(data: bytes) -> str:
    try:
        return data.decode("utf-8-sig")  # also removes Excel's BOM
    except UnicodeDecodeError:
        raise CsvFileError("The file is not UTF-8 text. Save it as 'CSV UTF-8' and try again.")


def split_line(line: str):
    """Return the list of values on a line, or None if the line is malformed."""
    if "\x00" in line:
        return None
    try:
        return next(csv.reader([line], strict=True))
    except csv.Error:
        return None


def read_rows(text: str) -> list:
    """Return a list of (line_number, row_dict, problem) tuples.

    problem is None for a well-formed line. The header is line 1.
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not text.strip():
        raise CsvFileError("The CSV file is empty.")

    header = [name.strip() for name in (split_line(lines[0]) or [])]
    missing = [name for name in REQUIRED_COLUMNS if name not in header]
    if missing:
        raise CsvFileError("Missing required columns: " + ", ".join(missing))
    if len(header) != len(set(header)):
        raise CsvFileError("The header row contains a repeated column name.")

    rows = []
    for line_number, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        values = split_line(line)
        if values is None:
            rows.append((line_number, {}, "Malformed CSV line (check the quotes)"))
            continue
        problem = None
        if len(values) > len(header):
            problem = "Line has more values than the header (check for extra commas)"
        rows.append((line_number, dict(zip(header, values)), problem))

    if not rows:
        raise CsvFileError("The CSV file has a header but no booking rows.")
    return rows
