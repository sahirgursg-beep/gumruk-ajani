import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import lk_tariff as t  # noqa: E402

PAGE = """
Section XX - Chapter 94 - Page 2                                                                    Sri Lanka Customs National Imports Tariff Guide - 2026
                                                                                                                              Preferential Duty                                          PAL               Cess        Surcharge                S
                                                                                                   ICL/                                                                Gen                                                 on
   HS Hdg        HS Code                                Description                         Unit                                                                              VAT                                                     SSCL      C
                                                                                                   SLSI
                                                                                                          AP   AD   BN   GT    IN    PK     SA    SF     SD     SG     Duty         Gen        SG   GEN           SG
                                                                                                                                                                                                                        Customs
                                                                                                                                                                                                                          Duty                  L
  94.03                              Other furniture and parts thereof.
              9403.30          -     Wooden furniture of a kind used in offices :
              9403.30.10       ---   Used                                                    u      LS                                                                 20%    18%    Ex              15%                             2.5%
              9403.30.90       ---   Other                                                   u                                                                         20%    18%   10%              15%                             2.5%
              9403.91          --    Of wood                                                 kg                                 Free   Free         Free   Free  Free  Free   18%    Ex                                                 2.5%
"""


class LkTariff(unittest.TestCase):
    def test_page(self):
        h = t.parse(PAGE)["9403"]
        self.assertEqual(h["desc"], "Other furniture and parts thereof")
        a, b, c = h["lines"]
        self.assertEqual((a["code"], a["path"], a["unit"]), ("9403.30.10", ["Wooden furniture of a kind used in offices"], "u"))
        self.assertEqual((a["general"], a["vat"], a["pal"], a["cess"], a["sscl"], a["duty"]), ("20%", "18%", "Ex", "15%", "2.5%", "20"))
        self.assertEqual(b["pal"], "10%")
        self.assertEqual((c["general"], c["duty"], c["pref"]["IN"]), ("Free", "0", "Free"))
        self.assertNotIn("AP", a.get("pref", {}))  # the licence mark LS is not a preferential rate

    def test_duty_number(self):
        self.assertEqual(t.duty_number("Free"), "0")
        self.assertEqual(t.duty_number("Rs.30/= per kg"), "")


if __name__ == "__main__":
    unittest.main()
