import sys, unittest
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import eia_diesel as d

FIX = (Path(__file__).resolve().parent / "fixture_eia_us.html").read_text(encoding="latin-1")


class ParseTests(unittest.TestCase):
    def test_parses_weekly_history(self):
        rows = sorted(d.parse(FIX))
        self.assertGreater(len(rows), 1500)
        self.assertEqual(rows[-1][0], date(2026, 11, 16))
        self.assertAlmostEqual(rows[-1][1], 5.937)
        dates = [r[0] for r in rows]
        self.assertEqual(len(dates), len(set(dates)))
        gaps = {(b - a).days for a, b in zip(dates[-200:], dates[-199:])}
        self.assertEqual(gaps, {7})

    def test_rejects_changed_layout(self):
        with self.assertRaises(SystemExit):
            d.validate({"us": []})

    def test_rejects_stale_data(self):
        old = [(date.today() - timedelta(days=60 + 7 * i), 4.0) for i in range(600)][::-1]
        with self.assertRaises(SystemExit):
            d.validate({"us": old})


if __name__ == "__main__":
    unittest.main()
