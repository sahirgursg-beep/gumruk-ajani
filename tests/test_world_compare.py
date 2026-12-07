import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "site"))
import world_compare as w  # noqa: E402


class WorldTest(unittest.TestCase):
    def test_summarize(self):
        self.assertEqual(w.summarize(["0.00 %", "0.00 %"]), "Free")
        self.assertEqual(w.summarize(["Free", "6.5%", "8%", "2%"]), "Free to 8%")
        self.assertEqual(w.summarize(["2.7 %", "3.4 %"]), "2.7% / 3.4%")

    def test_section(self):
        docs = {"uk": {"fetched": "2026-12-07", "headings": {"9403": {"lines": [{"code": "9403601000", "duty": "0.00 %"}]}}},
                "tr": {"fetched": "2026-12-07", "headings": {"9403": {"lines": [{"code": "940360100000", "du": 0.0, "igv": [{"annex": "EK-1", "du": 30.0}]}]}}},
                "ca": {"fetched": "2026-12-07", "headings": {"9403": {"lines": [{"code": "9403.60.00.00", "mfn": "9.5%"}]}}}}
        html = w.section("9403", {"940360": ["Free"]}, docs)
        self.assertIn("9403.60", html)
        self.assertIn("Free + 30% add.", html)
        self.assertIn("9.5%", html)
        self.assertIn("in 4 markets", html)
        self.assertEqual(w.section("9403", {}, {"uk": docs["uk"]}), "")


if __name__ == "__main__":
    unittest.main()
