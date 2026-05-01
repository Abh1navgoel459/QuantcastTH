import argparse
import csv
import re
import sys
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Iterable, Iterator


DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EXPECTED_HEADER = ["cookie", "timestamp"]


def parse_date(value: str) -> date:
    if not DATE_PATTERN.match(value):
        raise argparse.ArgumentTypeError("date must be in YYYY-MM-DD format")

    try:
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError("date must be in YYYY-MM-DD format")


def timestamp_to_utc_date(timestamp: str) -> date:
    parsed = datetime.fromisoformat(timestamp)
    if parsed.tzinfo is None:
        raise ValueError(f"timestamp must include a timezone: {timestamp}")
    return parsed.astimezone(UTC).date()


def most_active_cookies(rows: Iterable[dict[str, str]], target_date: date) -> list[str]:
    counts = Counter()

    for row in rows:
        row_date = timestamp_to_utc_date(row["timestamp"])

        if row_date > target_date:
            continue
        if row_date < target_date:
            break

        counts[row["cookie"]] += 1

    if not counts:
        return []

    max_count = max(counts.values())
    return [cookie for cookie, count in counts.items() if count == max_count]


def read_cookie_log(path: str) -> Iterator[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != EXPECTED_HEADER:
            raise ValueError("CSV header must be: cookie,timestamp")
        yield from reader


def find_most_active_cookies(path: str, target_date: date) -> list[str]:
    return most_active_cookies(read_cookie_log(path), target_date)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Print the most active cookie or cookies for a UTC date."
    )
    parser.add_argument("cookie_log", help="Path to the cookie log CSV file")
    parser.add_argument(
        "-d",
        "--date",
        required=True,
        type=parse_date,
        help="UTC date to inspect, formatted as YYYY-MM-DD",
    )
    args = parser.parse_args(argv)

    try:
        cookies = find_most_active_cookies(args.cookie_log, args.date)
    except (OSError, KeyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    for cookie in cookies:
        print(cookie)
    return 0
