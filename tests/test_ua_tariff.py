import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import ua_tariff as t  # noqa: E402

EU = {"headings": {"9403": {"desc": "Other furniture and parts thereof", "lines": [
    {"code": "9403202000", "desc": "Other metal furniture – Beds"},
    {"code": "9403208000", "desc": "Other metal furniture – Other"}]}}}
ROWS = [{"uktzedCode": "9403202000", "importDutyPreferentialRate": "0 %", "importDutyFullRate": "5 %",
         "importDutyLegalActId": "ЗУ 2697-IX 19.10.2022", "exportDutyRate": "", "exportDutyLegalActId": ""},
        {"uktzedCode": "9403208010", "importDutyPreferentialRate": "2,5 %", "importDutyFullRate": "10 %",
         "importDutyLegalActId": "", "exportDutyRate": "", "exportDutyLegalActId": ""}]


class UaTariff(unittest.TestCase):
    def test_build(self):
        names, heads = t.eu_names(EU)
        h = t.build(ROWS, names, heads)["9403"]
        a, b = h["lines"]
        self.assertEqual(h["desc"], "Other furniture and parts thereof")
        self.assertEqual((a["code"], a["desc"], a["desc_from"], a["mfn"], a["full"], a["duty"]),
                         ("9403.20.20.00", "Other metal furniture – Beds", "EU 10", "0 %", "5 %", "0"))
        self.assertEqual((b["desc_from"], b["duty"], b["mfn"]), ("EU 8", "2.5", "2.5 %"))
        self.assertEqual(t.english("0,05 EUR за л"), "0.05 EUR per l")


if __name__ == "__main__":
    unittest.main()
