import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import za_tariff as z  # noqa: E402

TEXT = """Date: 2026-11-13                                                           SCHEDULE 1 / PART 1 / SECTION XX                                                           Customs & Excise Tariff
Heading /      CD      Article Description                                                              Statistical                                    Rate of Duty
94.03                  Other furniture and parts thereof:
9403.10            7   -        Metal furniture of a kind used in offices                                 kg        20%         free         free          free          18%               8%
9403.20                -        Other metal furniture:
9403.20.05         2   --       School-desks and similar desks, with metal frame and solid wooden         kg        20%         free         20%           free          18%               8%
                                desk-tops
9403.20.90         7   --       Other                                                                     kg        20%         free         20%           free          18%               8%
02.05                  Meat of horses, asses, mules or hinnies, fresh, chilled or frozen:
0205.00            5            Meat of horses, asses, mules or hinnies, fresh, chilled or frozen         kg        40%         free         free          free          40%               free
Date: 2025-05-09 SCHEDULE 1 / PART 1 / SECTION I Customs & Excise Tariff
"""


class ZaTest(unittest.TestCase):
    def test_parse(self):
        h, updated = z.parse(TEXT)
        self.assertEqual(updated, "2026-11-13")
        self.assertEqual(h["9403"]["desc"], "Other furniture and parts thereof")
        a, b, c = h["9403"]["lines"]
        self.assertEqual((a["code"], a["cd"], a["unit"], a["general"], a["mercosur"], a["afcfta"], a["duty"]),
                         ("9403.10", "7", "kg", "20%", "18%", "8%", "20"))
        self.assertEqual(b["desc"], "School-desks and similar desks, with metal frame and solid wooden desk-tops")
        self.assertEqual(c["path"], ["Other metal furniture"])
        self.assertEqual(z.duty_number("free"), "0")
        horse = h["0205"]["lines"][0]
        self.assertEqual((horse["code"], horse["general"], horse["path"]), ("0205.00", "40%", []))
        self.assertEqual(z.duty_number("40% or 375c/kg"), "")


if __name__ == "__main__":
    unittest.main()
