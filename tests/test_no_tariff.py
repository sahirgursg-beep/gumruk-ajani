import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import no_tariff as t  # noqa: E402

TREE = {"sections": [{"chapters": [{"divisions": [{"type": "subchapter", "id": "28.00", "headings": [
         {"type": "heading", "id": "2801", "description": "Fluorine.", "divisions": [{"type": "commodity", "id": "28011000", "item": " Chlorine "}]}]},
         {"type": "heading", "id": "0809", "description": "Apricots, cherries.",
         "divisions": [{"type": "subsubheading", "description": " Plums : ", "divisions": [
             {"type": "commodity", "id": "08094031", "item": " From 21 August to 10 October "},
             {"type": "commodity", "id": "08094060", "item": " Sloes "}]}]}]}]}]}
RATES = {"varer": [{"id": "08094031", "avtalesatser": [
    {"landgruppe": "TALL", "sats": [{"satsVerdi": "4,00", "satsEnhet": "K", "fomdato": "2020-01-01", "tomdato": "2026-10-10"},
                                    {"satsVerdi": "5,44", "satsEnhet": "K", "fomdato": "2026-10-11", "tomdato": ""}]},
    {"landgruppe": "TEU", "sats": [{"satsVerdi": "0,00", "satsEnhet": "K", "fomdato": "2014-09-01", "tomdato": ""}]}]}]}


class NoTest(unittest.TestCase):
    def test_walk_and_rates(self):
        h = t.walk(TREE)
        self.assertEqual(h["0809"]["desc"], "Apricots, cherries.")
        self.assertEqual(h["2801"]["lines"][0]["code"], "2801.10.00")
        self.assertEqual(t.apply_rates(h, RATES, date(2026, 12, 7)), 1)
        a, b = h["0809"]["lines"]
        self.assertEqual((a["code"], a["desc"], a["path"], a["rate"], a["duty"]),
                         ("0809.40.31", "From 21 August to 10 October", ["Plums"], "NOK 5.44/kg", ""))
        self.assertEqual((b["rate"], b["duty"]), ("Free", "0"))
        self.assertEqual(t.rate_of({"satsVerdi": "10,00", "satsEnhet": "P"}), ("10%", "10"))


if __name__ == "__main__":
    unittest.main()
