import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import kr_tariff as k  # noqa: E402

R = lambda *c: "<tr>" + "".join(f"<td>{x}</td>" for x in c) + "</tr>"
PAGE = "<table><thead><tr><th>관세율구분부호</th></tr></thead><tbody>" + "".join([
    R("A", "기본세율", "8", "2024-01-01", "2024-12-31"),
    R("A", "기본세율", "8", "2025-01-01", "2025-12-31"),
    R("C", "WTO협정세율", "0", "2025-01-01", "2025-12-31"),
    R("FUS1", "한ㆍ미 FTA협정세율(선택1)", "0", "2025-01-01", "2025-12-31"),
    R("FCN1", "한ㆍ중국 FTA협정세율(선택1)", "0", "2025-01-01", "2025-12-31"),
]) + "</tbody></table>"


class KrTest(unittest.TestCase):
    def test_parse(self):
        r = k.parse_rates(PAGE)
        self.assertEqual(r, {"basic": "8", "wto": "0", "korus": "0", "year": "2025"})
        self.assertEqual(k.applied(r), "0")
        self.assertEqual(k.applied({"basic": "8"}), "8")

    def test_build(self):
        codes = [{"code": "9403100000", "desc": "Metal furniture", "desc_ko": "금속 가구"}]
        out = k.build(codes, {"9403100000": k.parse_rates(PAGE)})
        ln = out["9403"]["lines"][0]
        self.assertEqual((ln["code"], ln["duty"], ln["korus"]), ("9403.10.0000", "0", "0"))


if __name__ == "__main__":
    unittest.main()
