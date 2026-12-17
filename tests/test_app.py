import csv
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError
from xml.etree import ElementTree as ET

import main
import rankings
from bgg_client import BGG
from http_client import fetch
from recommendations import recommended, select

CSV = b"ID,Rank,Average,Name\n1,1,8,Owned\n2,2,7,Other\n3,801,9,Low\n"
GAME = b"""<items><item id="2"><name type="primary" value="A &lt;B&gt;"/>
<statistics><ratings><average value="7"/><averageweight value="3"/></ratings></statistics>
<poll name="other"/><poll name="suggested_numplayers" totalvotes="100">
<results numplayers="2"><result value="Recommended" numvotes="2"/>
<result value="Not Recommended" numvotes="3"/><result value="Best" numvotes="2"/>
</results></poll></item></items>"""


class Tests(unittest.TestCase):
    @patch("rankings.fetch")
    def test_fallback(self, get):
        missing = HTTPError("url", 404, "missing", {}, None)
        get.side_effect = [missing, CSV]
        day, rows = rankings.candidates(date(2026, 1, 1))
        self.assertEqual(day, date(2025, 12, 31))
        self.assertEqual(set(rows), {1, 2})
        get.side_effect = [missing] * 7
        with self.assertRaises(RuntimeError):
            rankings.candidates(day)

    @patch("http_client.time.sleep")
    @patch("http_client.urlopen")
    def test_retry(self, get, sleep):
        queued, ready = MagicMock(), MagicMock()
        queued.__enter__.return_value.status = 202
        ready.__enter__.return_value.status = 200
        ready.__enter__.return_value.read.return_value = b"ok"
        get.side_effect = [queued, HTTPError("", 429, "", {}, None), ready]
        self.assertEqual(fetch("https://example.org"), b"ok")
        self.assertEqual(sleep.call_count, 2)

    def test_poll(self):
        game = ET.fromstring(GAME)[0]
        self.assertTrue(recommended(game, 2))
        self.assertFalse(recommended(game, 3))
        game.find(".//result").set("numvotes", "1")
        self.assertFalse(recommended(game, 2))

    def test_missing_rating(self):
        self.assertEqual(select(ET.fromstring(GAME.replace(b"average ", b"missing ")), {2: {}}), [])

    @patch("bgg_client.time.sleep")
    @patch("bgg_client.fetch")
    def test_batches(self, get, sleep):
        get.side_effect = ["<items>" + "".join(f'<item id="{i}"/>' for i in range(20)) +
                           "</items>", '<items><item id="20"/></items>']
        self.assertEqual(len(list(BGG(None).games(range(21)))), 21)
        self.assertIn("id=0,1,2,", get.call_args_list[0].args[0])
        self.assertIn("id=20&", get.call_args.args[0])

    @patch("bgg_client.time.sleep")
    @patch("rankings.fetch", return_value=CSV)
    @patch("bgg_client.fetch")
    def test_run(self, get, rankings_get, sleep):
        get.side_effect = [b'<items totalitems="1"><item objectid="1"/></items>', GAME]
        with TemporaryDirectory() as folder:
            main.run(Path(folder))
            self.assertIn("id=2&", get.call_args.args[0])
            with next(Path(folder).glob("*.csv")).open(encoding="utf8") as file:
                self.assertEqual([row["Name"] for row in csv.DictReader(file)], ["A <B>"])
            self.assertIn("A &lt;B&gt;", next(Path(folder).glob("*.html")).read_text(encoding="utf8"))

    @patch("rankings.fetch", return_value=CSV)
    @patch("http_client.urlopen", side_effect=HTTPError("", 401, "", {}, None))
    def test_denied_access_preserves_reports(self, get, ranking_get):
        with TemporaryDirectory() as folder:
            report = Path(folder) / f"{date.today()}.csv"
            report.write_text("previous")
            with self.assertRaisesRegex(RuntimeError, "BGG_API_TOKEN"):
                main.run(Path(folder))
            self.assertEqual(report.read_text(), "previous")
            self.assertEqual(list(Path(folder).iterdir()), [report])
