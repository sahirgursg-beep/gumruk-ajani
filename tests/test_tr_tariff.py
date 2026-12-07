import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import tr_tariff as t  # noqa: E402

NAN = float("nan")

TGTC_ROWS = [
    ["0100.00.00.00.01", "Önce gelen başlıksız satır", "-", "5"],
    ["00.99", "(Mülga)", NAN, NAN],
    [NAN, NAN, "ÖLÇÜ\nBİRİMİ", "474\nVERGİ\nHADDİ"],
    ["POZİSYON NO", "EŞYANIN TANIMI", NAN, NAN],
    ["1", "2", "3", "4"],
    ["01.01", " Canlı atlar,eşekler,katırlar ve bardola", " ", NAN],
    [NAN, " - Atlar: ", NAN, NAN],
    ["0101.21.00.00.00", " - - Damızlıklar ", "Baş", "10"],
    ["0101.29", " - - Diğerleri :", NAN, NAN],
    ["0101.29.10.00.00", " - - - Kesimlik atlar", " Baş", "35"],
    ["0101.30", " - Eşekler:", NAN, NAN],
    ["0101.30.00.90.00", " - - Diğerleri", "Baş", "35"],
    ["01.02", " Canlı büyükbaş hayvanlar:", NAN, NAN],
    ["0102.21.10.00.00", "  - - - Düveler (doğurmamış dişi", " Baş", "10 "],
    [NAN, "sığırlar)", NAN, NAN],
    ["0501.00.00.00.00", "İnsan saçı (işlenmemiş)", "-", "25"],
]

SANAYI_ROWS = [
    ["85. FASIL", NAN, NAN, NAN, NAN, NAN, NAN, NAN, NAN],
    ["GTİP", "DİPNOT", "GÜMRÜK VERGİSİ ORANI (%)", NAN, NAN, NAN, NAN, NAN, NAN],
    [NAN, NAN, "1", "2", "3", "GTS ÜLKELERİ", NAN, NAN, "7"],
    [NAN, NAN, NAN, NAN, NAN, "4", "5", "6", NAN],
    ["850110100000", NAN, "0", "4.7", "0", "0", "0", "0", "4.7"],
    ["850110910000", NAN, "0", "2.7", "0", "0", "0", "0", "2.7"],
    ["870321101000", NAN, "0(1) (2)", "10", "0", "0", "0", "0", "10(3)"],
]

TARIM_ROWS = [
    [NAN] * 14,
    ["I SAYILI LİSTE (TARIM ÜRÜNLERİ)"] + [NAN] * 13,
    ["GTİP", "DİPNOT", "GÜMRÜK VERGİSİ ORANI (%)"] + [NAN] * 11,
    [NAN, NAN, "AB, BK", "GÜR", "B-HER", "G.KORE", "MLZ", "SNG", "KOS", "VNZ", "BAE", "TPS-OIC", "D-8", "DÜ"],
    ["10129100000", NAN, "30", "30", "0", "0", "0", "0", "30", "0", "30", "30", "25", "30"],
]

BALIK_ROWS = [
    ["GTİP", "DİPNOT", "GÜMRÜK VERGİSİ ORANI (%)", NAN, NAN, "EK MALİ YÜKÜMLÜLÜK (%)", NAN, NAN],
    [NAN, NAN, "EFTA", "AB, BK", "DÜ", "EFTA", "AB, BK", "DÜ"],
    ["30111000000", NAN, "0", "30", "30", "0", "25", "35"],
]


class TgtcTest(unittest.TestCase):
    def setUp(self):
        self.out = t.parse_tgtc(TGTC_ROWS)

    def test_headings_and_lines(self):
        self.assertEqual(sorted(self.out), ["0100", "0101", "0102", "0501"])
        self.assertEqual(self.out["0501"]["desc"], "İnsan saçı (işlenmemiş)")
        self.assertEqual(self.out["0501"]["lines"][0]["code"], "050100000000")
        codes = [ln["code"] for ln in self.out["0101"]["lines"]]
        self.assertEqual(codes, ["010121000000", "010129100000", "010130009000"])

    def test_path_context(self):
        ln = self.out["0101"]["lines"][1]
        self.assertEqual(ln["desc"], "Kesimlik atlar")
        self.assertEqual(ln["path"], ["Atlar", "Diğerleri"])
        self.assertEqual(self.out["0101"]["lines"][2]["path"], ["Eşekler"])
        self.assertEqual(ln["unit"], "Baş")
        self.assertEqual(ln["base"], 35.0)

    def test_wrapped_description(self):
        self.assertEqual(self.out["0102"]["lines"][0]["desc"], "Düveler (doğurmamış dişi sığırlar)")


class RatesTest(unittest.TestCase):
    def test_sanayi_column_7_is_du(self):
        r = t.parse_rates(SANAYI_ROWS, "II")
        self.assertEqual(r["850110100000"], {"du": 4.7, "eu": 0.0, "list": "II"})

    def test_footnotes(self):
        r = t.parse_rates(SANAYI_ROWS, "II")["870321101000"]
        self.assertEqual((r["du"], r["eu"], r["notes"]), (10.0, 0.0, ["1", "2", "3"]))
        self.assertEqual(t.rate("T2"), "T2")

    def test_tarim_leading_zero_and_du(self):
        r = t.parse_rates(TARIM_ROWS, "I")
        self.assertEqual(r["010129100000"]["du"], 30.0)
        self.assertEqual(r["010129100000"]["eu"], 30.0)

    def test_second_du_is_emy(self):
        r = t.parse_rates(BALIK_ROWS, "IV")
        self.assertEqual(r["030111000000"]["du"], 30.0)
        self.assertEqual(r["030111000000"]["emy"], 35.0)

    def test_labels(self):
        self.assertEqual(t.list_label("II Sayìlì Liste (84-85-90-97. Fasìllar).xlsx"), "II")
        self.assertEqual(t.list_label("IV sayılı Liste.xlsx"), "IV")
        self.assertIsNone(t.list_label("EK-2.xls"))
        self.assertEqual(t.igv_annex("İGV/EK 2 -3.xlsx", "Nihai İGV Ek 3"), "EK-3")
        self.assertIsNone(t.igv_annex("İGV/EK 2 -3.xlsx", "Çalışma İGV Ek 3 "))

    def test_new_splits(self):
        tg = t.parse_tgtc(TGTC_ROWS)
        rates = {"010129100011": {"du": 30.0}, "010129100019": {"du": 20.0}}
        self.assertEqual(t.add_new_splits(tg, rates), 2)
        codes = [ln["code"] for ln in tg["0101"]["lines"]]
        self.assertNotIn("010129100000", codes)
        new = [ln for ln in tg["0101"]["lines"] if ln["code"] == "010129100011"][0]
        self.assertEqual((new["desc"], new["split_from"]), ("Kesimlik atlar", "010129100000"))

    def test_merge(self):
        tg = t.parse_tgtc(TGTC_ROWS)
        n, cov = t.merge(tg, {"010129100000": {"du": 30.0, "eu": 0.0, "list": "I"}},
                         {"010129100000": [{"annex": "EK-1", "du": 25.0}]})
        self.assertEqual((n, cov), (6, 1))
        ln = tg["0101"]["lines"][1]
        self.assertEqual(ln["du"], 30.0)
        self.assertEqual(ln["igv"][0]["du"], 25.0)


if __name__ == "__main__":
    unittest.main()
