import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import my_tariff as t  # noqa: E402

SAMPLE = (Path(__file__).parent / "my_sample.html").read_text(encoding="utf-8")


class MyTariff(unittest.TestCase):
    def test_parse(self):
        h = t.parse(SAMPLE)["0101"]
        self.assertEqual(h["desc"], "Live horses, asses, mules and hinnies")
        a = h["lines"][0]
        self.assertEqual((a["code"], a["desc"], a["path"], a["unit"], a["rate"], a["sst"], a["duty"]),
                         ("0101.21.00.00", "Pure-bred breeding animals", ["Horses"], "u", "0%", "5%", "0"))
        b = [x for x in h["lines"] if x["code"] == "0101.30.10.00"][0]
        self.assertEqual(b["path"], ["Asses"])


if __name__ == "__main__":
    unittest.main()
