import unittest
from types import SimpleNamespace
from appeal import review,LABELS

class Cases(unittest.TestCase):
    def run_case(self,notice="商品来源存疑，已屏蔽",model=None,confirmed=True,**kw):
        case=dict(docs={k:kw.pop(k,"") for k in LABELS},platform="闲鱼",when="2026-10-20",checked=True)
        case["docs"]["N"]=notice
        return review({**case,**kw},model,confirmed)
    def test_source(self):
        r=self.run_case(P="挂牌888元",O="购入1644.30元")
        self.assertTrue(r["draft"] and r["gaps"]==[LABELS["D"]] and not r["pairs"])
    def test_conflict(self):
        r=self.run_case("描述不符",P="原装屏",C="换过屏")
        self.assertTrue(r["pairs"] and not r["draft"])
    def test_unsupported(self):
        self.assertFalse(self.run_case(P="商品",platform="其他")["draft"])
    def test_date(self):
        self.assertFalse(self.run_case(P="商品",when="2025-01-01")["draft"])
    def test_check(self):
        self.assertFalse(self.run_case(P="商品",checked=False)["draft"])
    def test_confirm(self):
        self.assertFalse(self.run_case(P="商品",confirmed=False)["draft"])
    def test_missing(self):
        self.assertFalse(self.run_case()["draft"])
    def test_invalid_quote(self):
        m=SimpleNamespace(invoke=lambda _:SimpleNamespace(content='{"pairs":[["P","虚构","O","未知"]]}'))
        self.assertFalse(self.run_case(P="耳机",model=m)["draft"])
    def test_delivery(self):
        self.assertIn("4.3 交付",self.run_case("物流争议",L="2026-10-10 已揽收")["draft"])
    def test_refund(self):
        self.assertIn("4.4",self.run_case("退款申请",O="申请中")["draft"])
if __name__=="__main__":
    unittest.main()
