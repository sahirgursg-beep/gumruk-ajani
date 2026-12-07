import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import eac_tariff as t  # noqa: E402

S1 = """
 10.06                  Rice.


          1006.10.00    - Rice in the husk (paddy or rough)                                       kg           SI

 83.06                  Bells, gongs and the like, non-electric, of base metal;
                        statuettes and other ornaments, of base metal.


          8306.10.00    - Bells, gongs and the like                                             kg         25%

                        - Statuettes and other ornaments:

          8306.21.00    -- Plated with precious metal                                           kg         25%
"""
S2 = """
                                           SCHEDULE 2
                                          SENSITIVE ITEMS
 10.06                  Rice.
          1006.10.00    - Rice in the husk (paddy or rough)                                  75% or $345/MT
                                                                                            whichever is higher
"""


class EacTariff(unittest.TestCase):
    def test_parse(self):
        h = t.parse(S1 + "\n" * 5 + "x" * len(S1) + S2)
        rice = h["1006"]["lines"][0]
        self.assertEqual((rice["rate"], rice["sensitive"], rice["duty"]), ("75% or $345/MT whichever is higher", True, ""))
        a, b = h["8306"]["lines"]
        self.assertEqual((a["unit"], a["rate"], a["duty"]), ("kg", "25%", "25"))
        self.assertEqual(b["path"], ["Statuettes and other ornaments"])
        self.assertTrue(h["8306"]["desc"].startswith("Bells, gongs"))


if __name__ == "__main__":
    unittest.main()
