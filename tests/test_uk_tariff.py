import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import uk_tariff  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures" / "uk"


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


class UkTariffTest(unittest.TestCase):
    def test_chapter_headings(self):
        self.assertEqual(uk_tariff.headings_in_chapter(load("chapter_95.json")), ["9503", "9504", "9505", "9506", "9507", "9508"])

    def test_heading_lines(self):
        h = uk_tariff.parse_heading(load("heading_9503.json"))
        codes = {l["code"]: l for l in h["lines"]}
        self.assertIn("9503001000", codes)
        self.assertEqual(codes["9503001000"]["duty"], "0.00 %")
        self.assertEqual(codes["9503001000"]["vat"], ["20.00 %"])
        self.assertNotIn("9503002100", codes)  # not a leaf
        self.assertTrue(all(len(c) == 10 for c in codes))

    def test_authorised_use_fallback(self):
        h = uk_tariff.parse_heading(load("heading_0101.json"))
        codes = {l["code"]: l for l in h["lines"]}
        self.assertEqual(codes["0101299000"]["duty"], "10.00 %")
        self.assertEqual(codes["0101291000"]["duty"], "0.00 %")  # only a type 105 measure
        self.assertEqual(codes["0101300000"]["duty"], "6.00 %")


if __name__ == "__main__":
    unittest.main()
