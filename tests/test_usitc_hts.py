import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "pipelines"))
import usitc_hts as h

ROWS = [
    {"htsno": "0101", "indent": "0", "description": "Live horses, asses, mules and hinnies:", "general": "", "special": "", "other": ""},
    {"htsno": "", "indent": "1", "description": "Horses:", "superior": "true", "general": "", "special": "", "other": ""},
    {"htsno": "0101.21.00", "indent": "2", "description": "Purebred breeding animals", "general": "Free", "special": "", "other": "Free", "units": ["No."]},
    {"htsno": "0101.29.00", "indent": "2", "description": "Other", "general": "Free", "special": "", "other": "20%", "units": []},
    {"htsno": "0101.29.00.10", "indent": "3", "description": "Imported for immediate slaughter", "general": "", "special": "", "other": "", "units": ["No."],
     "footnotes": [{"value": "See 9903.88.03. "}]},
]

class T(unittest.TestCase):
    def test_build(self):
        ch, search = h.build(ROWS)
        rows = ch["01"]
        self.assertEqual([r[0] for r in rows], ["0101", "0101.21.00", "0101.29.00", "0101.29.00.10"])
        stat = rows[-1]
        self.assertEqual(stat[3:6], ["Free", "", "20%"])
        self.assertEqual(stat[8], 1)
        self.assertEqual(stat[7], ["See 9903.88.03."])
        self.assertIn(["0101.21.00", "Live horses, asses, mules and hinnies › Horses › Purebred breeding animals"], search)

if __name__ == "__main__":
    unittest.main()
