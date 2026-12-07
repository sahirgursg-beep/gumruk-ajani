import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import jp_tariff as j  # noqa: E402

PAGE = (Path(__file__).parent / "fixtures" / "jp_ch94.html").read_text()


class JpTest(unittest.TestCase):
    def test_parse(self):
        out = j.parse_chapter(PAGE)
        lines = out["9401"]["lines"]
        codes = [l["code"] for l in lines]
        self.assertEqual(codes, ["9401.10.000", "9401.31.010", "9401.31.090", "9401.61.010"])
        self.assertEqual(lines[1]["duty"], "Free")          # unparenthesised WTO rate applies
        self.assertEqual(lines[1]["general"], "4.3%")
        self.assertEqual(lines[1]["path"], ["Swivel seats with variable height adjustment", "Of wood"])
        self.assertEqual(lines[1]["desc"], "Covered with leather")
        self.assertEqual(lines[3]["duty"], "Free")          # inherited from the HS row
        self.assertEqual(lines[3]["path"], ["Upholstered"])  # the swivel-seat group does not leak
        self.assertEqual(lines[0]["unit"], "NO")
        self.assertEqual(out["9401"]["desc"], "Seats (other than ...)")


if __name__ == "__main__":
    unittest.main()
