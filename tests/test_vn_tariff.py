import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import vn_tariff as v  # noqa: E402

N = float("nan")
ROWS = [
    [N, N, "Mã hàng", "Mô tả hàng hoá - Tiếng Việt", "Mô tả hàng hoá - Tiếng Anh", "Đơn vị\ntính", "NK\nTT", "NK\nưu\nđãi", "VAT", "CPTPP"],
    [N, N, "94.03", "Đồ nội thất khác", "Other furniture and parts thereof.", N, N, N, N, N],
    [N, N, N, "- Đồ nội thất bằng gỗ:", "- Wooden furniture:", N, N, N, N, N],
    [N, N, "9403.30.00", "- - Loại dùng trong văn phòng", "- - Of a kind used in offices", "chiếc", "37.5", "25", "10", "0"],
]


class VnTest(unittest.TestCase):
    def test_parse(self):
        out = v.parse(ROWS)
        ln = out["9403"]["lines"][0]
        self.assertEqual((ln["code"], ln["desc"], ln["path"], ln["duty"], ln["normal"], ln["vat"], ln["cptpp"]),
                         ("9403.30.00", "Of a kind used in offices", ["Wooden furniture"], "25", "37.5", "10", "0"))
        self.assertEqual(out["9403"]["desc"], "Other furniture and parts thereof.")


if __name__ == "__main__":
    unittest.main()
