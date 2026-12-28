import csv
import parser
import unittest
from parser import extractDataFrom
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


class ScorecardTests(unittest.TestCase):
    def test_nested_teams(self):
        teams = ("Bangladesh", "Bangladesh A")
        for first, second in (teams, teams[::-1]):
            for winner in teams:
                with self.subTest(first=first, winner=winner):
                    fields = extractDataFrom(
                        f'<a class="teamLink">{first}</a>'
                        f'<a class="teamLink">{second}</a>'
                        f"Toss  - <span class='normal'>{winner}, "
                        "who chose to bat</span>"
                        f'<div class="innings-requirement">'
                        f"{winner} won by 6 runs</div>"
                    )
                    self.assertEqual(fields[2:4], (winner, "bat"))
                    self.assertEqual(fields[5], winner)

    def test_two_formats_with_missing_team_and_quotes(self):
        with TemporaryDirectory() as directory:
            folders = [Path(directory) / name for name in ("a-odi", "b-t20")]
            for folder in folders:
                folder.mkdir()
                (folder / "99.html").write_text(
                    '<a class="teamLink"></a><a class="teamLink">India</a>'
                    "Toss  - <span class='normal'>India, "
                    "who chose to field</span>"
                    '<div class="innings-requirement">'
                    'India won by 5 runs ("D/L")</div>'
                    '<div data-matchId="99"></div>',
                    encoding="utf-8",
                )
            output = Path(directory) / "result.csv"
            with patch.multiple(
                parser,
                INPUT_FOLDER=list(map(str, folders)),
                FINAL_OUTPUT_FILE=str(output),
            ):
                parser.main()
            with output.open(encoding="utf-8", newline="") as data:
                header, odi, t20 = csv.reader(data, strict=True)
            self.assertEqual(len(header), 14)
            for row, fmt in ((odi, "ODI"), (t20, "T20")):
                self.assertEqual(len(row), 14)
                self.assertEqual(row[3:5], ["India", "bowl"])
                self.assertEqual(row[5], 'India won by 5 runs ("D/L")')
                self.assertEqual(row[6], "India")
                self.assertEqual(row[12:], ["99", fmt])

    def test_historical_results(self):
        root = Path(__file__).resolve().parents[1]
        path = root / "data" / "final_output.csv"
        with path.open(encoding="utf-8", newline="") as data:
            rows = csv.reader(data)
            next(rows)
            for url, first, second, _, _, outcome, winner, *_ in rows:
                fields = extractDataFrom(
                    f'<a class="teamLink">{first}</a>'
                    f'<a class="teamLink">{second}</a>'
                    f'<div class="innings-requirement">{outcome}</div>'
                )
                self.assertEqual(fields[5], winner, url)
                name, sep, _ = outcome.partition(" won ")
                if sep and name in (first, second):
                    self.assertEqual(winner, name, url)
