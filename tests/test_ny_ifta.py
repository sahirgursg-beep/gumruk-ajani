import sys, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "pipelines"))
import ny_ifta

class T(unittest.TestCase):
    def setUp(self):
        self.d = ny_ifta.parse((Path(__file__).parent / "fixture_ifta105.html").read_text())
    def test_header(self):
        self.assertEqual(self.d["quarter"], "2026-Q3")
        self.assertEqual(self.d["period"], "July 1 - September 30, 2026")
    def test_rows(self):
        al = self.d["rows"][0]
        self.assertEqual((al["j"], al["name"], al["sur"]), ("AL", "Alabama", False))
        self.assertEqual(al["D"], ["125", 0.31, 0.1145])
        self.assertIn("D: 08/01/26", al["eff"])
        ky = self.d["rows"][1]
        self.assertEqual((ky["j"], ky["name"], ky["sur"]), ("KY", "Kentucky", True))
    def test_validate(self):
        ny_ifta.validate(self.d)
        bad = dict(self.d, rows=self.d["rows"][:10])
        self.assertRaises(ValueError, ny_ifta.validate, bad)
    def test_quarters(self):
        self.assertEqual(ny_ifta.quarters(date(2026, 11, 24), 3), [(2026, 4), (2026, 3), (2026, 2)])
        self.assertTrue(ny_ifta.BASE.format(y=2026, m=9, yy="26").endswith("/ifta105-926.htm"))

if __name__ == "__main__":
    unittest.main()
