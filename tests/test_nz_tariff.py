import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import nz_tariff as n  # noqa: E402

DET = [l.split("~") for l in """94~03~10~02~00~G~20~~~~~N~Jan  1 2010 12:00AM~Dec 31 3000 11:59PM~METAL DRAFTING STANDS
94~03~10~09~01~K~20~NMB~~~~N~Jul  1 1997 12:00AM~Jun 20 2000 11:59PM~METAL DESKS
94~03~10~09~01~K~20~NMB~~~~N~Jul 15 2010 12:00AM~Dec 31 3000 11:59PM~METAL   DESKS""".splitlines()]
RATES = [l.split("~") for l in """94~03~10~02~00~NML~Jan  1 2010 12:00AM~Dec 31 3000 11:59PM~~1~~~~~~
94~03~10~09~01~NML~Jan  1 2002 12:00AM~Jun 30 2008 11:59PM~~3~7.000000~~~~~
94~03~10~09~01~NML~Jul  1 2008 12:00AM~Dec 31 3000 11:59PM~~3~5.000000~~~~~
94~03~10~09~01~CN~Jul  1 2008 12:00AM~Dec 31 3000 11:59PM~~1~~~~~~""".splitlines()]


class NzTest(unittest.TestCase):
    def test_parse(self):
        h = n.parse(DET, RATES, date(2026, 12, 7))
        a, b = h["9403"]["lines"]
        self.assertEqual((a["code"], a["desc"], a["duty"]), ("9403.10.02.00G", "METAL DRAFTING STANDS", "Free"))
        self.assertEqual((b["code"], b["desc"], b["unit"], b["duty"]), ("9403.10.09.01K", "METAL DESKS", "NMB", "5%"))
        self.assertEqual(n.rate_text("4", "2.5"), "formula 4 (A=2.5)")


if __name__ == "__main__":
    unittest.main()
