import sys
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import br_tariff as b  # noqa: E402

TEC = [["NCM", "DESCRIÇÃO", "TEC (%)"],
       ["94.03", "Outros móveis e suas partes.", None],
       ["9403.10.00", "-Móveis de metal, do tipo utilizado em escritórios", 18],
       ["9403.20", "-Outros móveis de metal:", None],
       ["9403.20.10", "Camas hospitalares", 12.6],
       ["9403.20.90", "Outros", 18],
       ["01.02", "Animais vivos da espécie bovina.", None],
       ["0102.21", "--Reprodutores de raça pura", None],
       ["0102.21.10", "Prenhes ou com cria ao pé", 0]]
TEB = [["NCM", "Descrição", "TEC (%)", "BIT/BK", "Anexo III", "Alíquota aplicada (%) ", "Fund", "Atos"],
       ["9403.10.00", "-Móveis de metal", 18, None, 16.2, 16.2, None, "272/2021"]]
LETEC = [["NCM", "Nº Ex", "Alíquota (%)", "Descrição", "Quota", "Unidade quota", "Início de vigência", "Término de vigência"],
         ["9403.20.90", "-", 35, "Outros", "-", "-", datetime(2025, 1, 1), "-"],
         ["9403.20.10", "001", 0, "Camas", "-", "-", datetime(2025, 1, 1), "-"],
         ["0102.21.10", "-", 2, "Prenhes", "-", "-", datetime(2020, 1, 1), datetime(2021, 1, 1)]]


class BrTest(unittest.TestCase):
    def test_tree_and_rates(self):
        h = b.parse_tec(TEC)
        self.assertEqual(h["9403"]["desc"], "Outros móveis e suas partes")
        l0, l1, l2 = h["9403"]["lines"]
        self.assertEqual((l0["code"], l0["desc"], l0["path"], l0["tec"]), ("9403.10.00", "Móveis de metal, do tipo utilizado em escritórios", [], "18"))
        self.assertEqual((l1["path"], l1["tec"]), (["Outros móveis de metal"], "12.6"))
        self.assertEqual(h["0102"]["lines"][0]["path"], ["Reprodutores de raça pura"])
        self.assertEqual(b.apply_teb(h, TEB), 1)
        self.assertEqual((l0["duty"], l0["basis"]), ("16.2", "Anexo II"))
        self.assertEqual(b.apply_exceptions(h, "Anexo V - LETEC", LETEC, date(2026, 12, 7)), 1)
        self.assertEqual((l2["duty"], l2["basis"]), ("35", "Anexo V"))
        self.assertEqual(l1["duty"], "12.6")              # Ex-tarifário only: not applied to the line
        self.assertEqual(h["0102"]["lines"][0]["duty"], "0")  # expired exception


if __name__ == "__main__":
    unittest.main()
