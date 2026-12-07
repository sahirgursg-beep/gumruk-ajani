import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import ca_tariff as c  # noqa: E402

N = float("nan")
ROWS = [
    {"TARIFF": "01.01", "DESC1": "Live horses, asses, mules and hinnies.", "UOM": N},
    {"TARIFF": "0101.2", "DESC1": "Horses:"},
    {"TARIFF": "0101.29.00", "DESC1": "Other", "MFN": "Free", "GT": "35%", "UST": "Free", "UKT": "Free"},
    {"TARIFF": "0101.29.00.10", "DESC1": "For slaughter", "UOM": "NMB"},
    {"TARIFF": "0101.29.00.90", "DESC1": "Other", "UOM": "NMB"},
    {"TARIFF": "0101.30.00", "DESC1": "Asses", "MFN": "Free"},
    {"TARIFF": "0101.30.00.00", "DESC1": "Asses", "UOM": "NMB"},
]


class CaTest(unittest.TestCase):
    def test_parse(self):
        out = c.parse(ROWS)
        lines = out["0101"]["lines"]
        self.assertEqual([l["code"] for l in lines], ["0101.29.00.10", "0101.29.00.90", "0101.30.00.00"])
        self.assertEqual(lines[0]["path"], ["Horses", "Other"])
        self.assertEqual((lines[0]["mfn"], lines[0]["gt"], lines[0]["ukt"]), ("Free", "35%", "Free"))
        self.assertEqual(lines[2]["path"], [])
        self.assertEqual(out["0101"]["desc"], "Live horses, asses, mules and hinnies")


if __name__ == "__main__":
    unittest.main()
