import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import gcc_tariff as g  # noqa: E402

ROWS = [["OldHSCode", "NewHSCode", "LongDescAr", "LongDescEn", "StatisticalQtyUnit", "DutyPercentage", "VGNMat"],
        ["94031010", "940310100000", "طاولات", "Metal office desk, being furniture.", "Kilograms", 5, "Existing Matching"],
        ["01012110", "010121100001", "خيول", "Live pure-bred breeding  horses", "Kilograms", "0", "New Sub"],
        [None, "bad", None, None, None, None, None]]


class GccTest(unittest.TestCase):
    def test_parse(self):
        h = g.parse_rows(ROWS)
        ln = h["9403"]["lines"][0]
        self.assertEqual((ln["code"], ln["duty"], ln["unit"], ln["old"]), ("9403.10.10.0000", "5", "Kilograms", "94031010"))
        self.assertEqual(h["0101"]["lines"][0]["desc"], "Live pure-bred breeding horses")
        self.assertEqual(g.workbook_url('<a href="/en/Docs/HSCodeMaster-v3.3customers.xlsx">x</a>'),
                         "https://www.dubaicustoms.gov.ae/en/Docs/HSCodeMaster-v3.3customers.xlsx")


if __name__ == "__main__":
    unittest.main()
