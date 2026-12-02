import io, sys, unittest, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import cpsc_flags as c


def book(n1=300, n2=100, head=("PGA Flag", "PGA Flag Description", " HTS Code", "Product Category")):
    strings, sheets = [], []
    def s(x):
        strings.append(x); return len(strings) - 1
    def sheet(flag, n):
        rows = [head] + [(flag, "desc", f"{9500000000 + i}", "Toys ") for i in range(n)]
        xml = "".join("<row>" + "".join(f'<c r="A1" t="s"><v>{s(v)}</v></c>' for v in r) + "</row>" for r in rows)
        return f"<worksheet><sheetData>{xml}</sheetData></worksheet>"
    sheets = ["<worksheet><sheetData><row><c t=\"s\"><v>%d</v></c></row></sheetData></worksheet>" % s("Summary"), sheet("CP1", n1), sheet("CP2", n2)]
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("xl/workbook.xml", '<workbook><sheets><sheet name="Summary"/><sheet name="CP1"/><sheet name="CP2"/></sheets></workbook>')
        for i, x in enumerate(sheets, 1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", x)
        z.writestr("xl/sharedStrings.xml", "<sst>" + "".join(f"<si><t>{x}</t></si>" for x in strings) + "</sst>")
    return b.getvalue()


class T(unittest.TestCase):
    def test_parse(self):
        codes = c.parse(book())
        self.assertEqual(len(codes), 300)  # CP2 rows reuse the same codes and overwrite them
        self.assertEqual(codes["9500000000"], ["CP2", "Toys"])

    def test_bad_columns(self):
        with self.assertRaises(ValueError):
            c.parse(book(head=("Flag", "x", "Code", "Cat")))

    def test_counts(self):
        with self.assertRaises(ValueError):
            c.parse(book(n1=5))

    def test_date(self):
        self.assertEqual(c.list_date(c.URL), "2026-10-01")


if __name__ == "__main__":
    unittest.main()
