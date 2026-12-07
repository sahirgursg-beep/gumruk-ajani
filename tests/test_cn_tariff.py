import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import cn_tariff as c  # noqa: E402

TEXT = """序号 税则号列                货品名称   最惠国税率(%)                协定税率(%)                 特惠税率(%) 普通税率(%)
      02.03     鲜、冷、冻猪肉：
               -鲜或冷的：
               --整头及半头：
77   0203.1110 ---乳猪               20       0     东盟AS,智CL,新西兰NZ,秘PE,哥CR,瑞CH,    0 惠LD,    70
                                                  冰IS,澳AU,格GE,毛MU,柬KH,港HK,澳门       柬KH,
39   0106.1211 ----改良种用              10∆0     0     东盟AS,智CL,新西兰NZ,秘PE,哥CR,瑞CH,       0 惠LD     50
286 0304.5100 --罗非鱼（口孵非鲫属）
                         、鲶鱼[（鱼      7       0     东盟AS,智CL,新西兰NZ,秘PE,哥CR,瑞CH, 0 惠LD,   70
"""


class CnTest(unittest.TestCase):
    def test_parse(self):
        out = c.parse(TEXT)
        pork = out["0203"]["lines"][0]
        self.assertEqual((pork["code"], pork["desc"], pork["path"], pork["mfn"], pork["general"]),
                         ("0203.11.10", "乳猪", ["鲜或冷的", "整头及半头"], "20", "70"))
        self.assertEqual(out["0203"]["desc"], "鲜、冷、冻猪肉")
        horse = out["0106"]["lines"][0]
        self.assertEqual((horse["mfn"], horse["provisional"], horse["duty"]), ("10", "0", "0"))
        fish = out["0304"]["lines"][0]
        self.assertEqual((fish["desc"], fish["mfn"], fish["general"]), ("罗非鱼（口孵非鲫属）、鲶鱼[（鱼", "7", "70"))


if __name__ == "__main__":
    unittest.main()
