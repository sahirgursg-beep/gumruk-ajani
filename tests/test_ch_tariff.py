import sys
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import ch_tariff as t  # noqa: E402

H = ("TN8 Nr", "ZCO Code", "ZEL Tariflinie", "ANS Generaleinfuhrbewilligungscode", "ANS Laufnr", "ANS Txt D", "ANS Txt F",
     "ANS Txt I", "ANS Txt E", "ANS Ansatzart", "LDG Nr", "LDG Ltxt D", "LDG Ltxt F", "LDG Ltxt I", "LDG Ltxt E",
     "ANS berechnet", "ANS Einheit", "ANS Vdat berechnet", "ANS Bdat berechnet", "BGL Code", "BGL Txt D Faktor",
     "BGL Txt F Faktor", "BGL Txt I Faktor", "BGL Txt E Faktor")
END = datetime(2999, 12, 31)


def row(code, zco, grp, value, frm, to=END, unit="per 100 kg gross"):
    r = [None] * len(H)
    r[0], r[1], r[10], r[15], r[17], r[18], r[23] = code, zco, grp, value, frm, to, unit
    return tuple(r)


RATES = [("duty rates",), H,
         row("9403.1000", "00", "100000", 0, datetime(2024, 1, 1)),
         row("9403.1000", "00", "100001", 0, datetime(2024, 1, 1)),
         row("0406.9099", "00", "100000", 400, datetime(2020, 1, 1), datetime(2023, 12, 31)),  # expired
         row("0406.9099", "00", "100000", 383, datetime(2024, 1, 1)),
         row("0406.9099", "00", "100001", 0, datetime(2024, 1, 1)),
         row("0406.9099", "01", "100000", 1, datetime(2024, 1, 1)),
         row("2802.0000", "00", "100000", 0, datetime(2024, 1, 1))]  # relief code: ignored
STRUCT = [("Typ", "Numm", "Einrueck", None, "Text D", "Text F", "Text I", "Text E"),
          ("TN4", "0406", None, "", "", "", "", "Cheese and curd"),
          ("TN6", "0406.90", 1, "-", "", "", "", "other cheese"),
          ("TN8", "0406.9099", 2, "- -", "", "", "", "other"),
          ("TN8", "2802.0000", 0, "", "", "", "", "Sulphur, sublimed or precipitated; colloidal sulphur"),
          ("TN4", "9403", None, "", "", "", "", "Other furniture and parts thereof"),
          ("TN8", "9403.1000", 1, "-", "", "", "", "metal furniture of a kind used in offices")]


class ChTariff(unittest.TestCase):
    def test_build(self):
        rates = t.read_rates(RATES, date(2026, 12, 7))
        heads = t.build(t.read_structure(STRUCT), rates)
        cheese = heads["0406"]["lines"][0]
        self.assertEqual((cheese["rate"], cheese["eu"], cheese["path"], cheese["duty"]),
                         ("CHF 383.00 per 100 kg gross", "Free", ["other cheese"], ""))
        desk = heads["9403"]["lines"][0]
        self.assertEqual((desk["rate"], desk["duty"], "eu" in desk), ("Free", "0", False))
        self.assertEqual(heads["0406"]["desc"], "Cheese and curd")
        self.assertEqual(heads["2802"]["lines"][0]["code"], "2802.0000")


if __name__ == "__main__":
    unittest.main()
