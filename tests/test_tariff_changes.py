import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import tariff_changes as t  # noqa: E402


class ChangesTest(unittest.TestCase):
    def test_diff(self):
        old = {"headings": {"9403": {"lines": [{"code": "940360100000", "desc": "A", "du": 0, "igv": [{"du": 25}]},
                                               {"code": "940360900000", "desc": "B", "du": 0}]}}}
        new = {"headings": {"9403": {"lines": [{"code": "940360100000", "desc": "A", "du": 0, "igv": [{"du": 30}]},
                                               {"code": "940360950000", "desc": "C", "du": 0}]}}}
        kinds = {c["code"]: c["kind"] for c in t.diff("tr", old, new)}
        self.assertEqual(kinds, {"940360100000": "rate", "940360900000": "removed", "940360950000": "added"})


if __name__ == "__main__":
    unittest.main()
