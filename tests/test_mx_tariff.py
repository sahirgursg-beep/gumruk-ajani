import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import mx_tariff as m  # noqa: E402

R = lambda *c: "<tr>" + "".join(f"<td><p>{x}</p></td>" for x in c) + "</tr>"
HTML = "<p>Última Reforma DOF 29-12-2025</p><table>" + "".join([
    R("CÓDIGO", "", "DESCRIPCIÓN", "UNIDAD", "CUOTA (ARANCEL)"),
    R("94.03", "", "Los demás muebles y sus partes.", "", "", ""),
    R("9403.10", "-", "Muebles de metal de los tipos utilizados en oficinas.", "", "", ""),
    R("9403.10.03", "", "Muebles de metal de los tipos utilizados en oficinas. Arancel modificado con vigencia "
      "temporal DOF 15-08-2023 (antes Imp. 15) Fracción reformada DOF 29-12-2025 (mantiene Imp. 35)",
      "Pza", "35", "Ex."),
    R("", "-", "Muebles de otras materias, incluidos el ratán (roten), mimbre, bambú o materias similares:", "", "", ""),
    R("9403.82", "--", "De bambú.", "", "", ""),
    R("9403.82.01", "", "De bambú. Fracción reformada DOF 29-12-2025 (antes Imp. 15)", "Pza", "25", "Ex."),
    R("01.01", "", "Caballos, asnos, mulos y burdéganos, vivos.", "", "", ""),
    R("", "-", "Caballos:", "", "", ""),
    R("0101.21", "--", "Reproductores de raza pura.", "", "", ""),
    R("0101.21.01", "", "Reproductores de raza pura.", "Cbza", "Ex.", "Ex."),
]) + "</table>"


class MxTest(unittest.TestCase):
    def test_parse(self):
        out, reform = m.parse_html(HTML)
        self.assertEqual(reform, "29-12-2025")
        self.assertEqual(out["9403"]["desc"], "Los demás muebles y sus partes")
        a, b = out["9403"]["lines"]
        self.assertEqual((a["code"], a["desc"], a["unit"], a["igi"], a["duty"]),
                         ("9403.10.03", "Muebles de metal de los tipos utilizados en oficinas", "Pza", "35", "35"))
        self.assertEqual(b["path"][-1], "De bambú")
        self.assertEqual(len(b["path"]), 2)
        horse = out["0101"]["lines"][0]
        self.assertEqual((horse["igi"], horse["duty"], horse["path"]), ("Ex.", "0", ["Caballos", "Reproductores de raza pura"]))


if __name__ == "__main__":
    unittest.main()
