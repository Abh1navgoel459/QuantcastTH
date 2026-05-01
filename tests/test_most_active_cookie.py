import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path

from most_active_cookie_app import most_active_cookies


SAMPLE_LOG = """cookie,timestamp
AtY0laUfhglK3lC7,2018-12-09T14:19:00+00:00
SAZuXPGUrfbcn5UA,2018-12-09T10:13:00+00:00
5UAVanZf6UtGyKVS,2018-12-09T07:25:00+00:00
AtY0laUfhglK3lC7,2018-12-09T06:19:00+00:00
SAZuXPGUrfbcn5UA,2018-12-08T22:03:00+00:00
4sMM2LxV07bPJzwf,2018-12-08T21:30:00+00:00
fbcn5UAVanZf6UtG,2018-12-08T09:30:00+00:00
4sMM2LxV07bPJzwf,2018-12-07T23:30:00+00:00
"""


def run_command(log_contents, selected_date):
    with tempfile.TemporaryDirectory() as tmp_dir:
        log_file = Path(tmp_dir) / "cookie_log.csv"
        log_file.write_text(log_contents, encoding="utf-8")

        return subprocess.run(
            ["./most_active_cookie", str(log_file), "-d", selected_date],
            check=False,
            capture_output=True,
            text=True,
        )


class MostActiveCookieTest(unittest.TestCase):
    def test_counts_cookies_for_selected_date(self) -> None:
        rows = [
            {"cookie": "a", "timestamp": "2018-12-09T10:00:00+00:00"},
            {"cookie": "b", "timestamp": "2018-12-09T09:00:00+00:00"},
            {"cookie": "a", "timestamp": "2018-12-09T08:00:00+00:00"},
            {"cookie": "b", "timestamp": "2018-12-08T08:00:00+00:00"},
        ]

        self.assertEqual(most_active_cookies(rows, date(2018, 12, 9)), ["a"])

    def test_treats_selected_date_as_utc(self) -> None:
        rows = [
            {"cookie": "a", "timestamp": "2018-12-08T23:30:00-02:00"},
            {"cookie": "b", "timestamp": "2018-12-09T20:00:00+00:00"},
        ]

        self.assertEqual(
            most_active_cookies(rows, date(2018, 12, 9)),
            ["a", "b"],
        )

    def test_uses_sorted_log_to_ignore_older_rows(self) -> None:
        rows = [
            {"cookie": "newer", "timestamp": "2018-12-10T00:00:00+00:00"},
            {"cookie": "target", "timestamp": "2018-12-09T23:59:59+00:00"},
            {"cookie": "target", "timestamp": "2018-12-09T00:00:00+00:00"},
            {"cookie": "older", "timestamp": "2018-12-08T23:59:59+00:00"},
        ]

        self.assertEqual(most_active_cookies(rows, date(2018, 12, 9)), ["target"])

    def test_cli_reports_invalid_timestamp(self) -> None:
        result = run_command("cookie,timestamp\na,2018-12-09T10:00:00\n", "2018-12-09")

        self.assertEqual(result.returncode, 1)
        self.assertIn("timezone", result.stderr)

    def test_cli_reports_invalid_header(self) -> None:
        result = run_command("id,timestamp\na,2018-12-09T10:00:00+00:00\n", "2018-12-09")

        self.assertEqual(result.returncode, 1)
        self.assertIn("CSV header", result.stderr)

    def test_finds_single_most_active_cookie(self) -> None:
        result = run_command(SAMPLE_LOG, "2018-12-09")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "AtY0laUfhglK3lC7\n")

    def test_returns_all_tied_most_active_cookies_in_log_order(self) -> None:
        result = run_command(SAMPLE_LOG, "2018-12-08")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "SAZuXPGUrfbcn5UA",
                "4sMM2LxV07bPJzwf",
                "fbcn5UAVanZf6UtG",
            ],
        )

    def test_returns_empty_list_when_no_cookie_matches_date(self) -> None:
        result = run_command(SAMPLE_LOG, "2018-12-06")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_cli_requires_date_argument(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            log_file = Path(tmp_dir) / "cookie_log.csv"
            log_file.write_text(SAMPLE_LOG, encoding="utf-8")

            result = subprocess.run(
                ["./most_active_cookie", str(log_file)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(result.returncode, 2)
        self.assertIn("required", result.stderr)
