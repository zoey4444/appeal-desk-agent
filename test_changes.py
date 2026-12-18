import unittest, json
from types import SimpleNamespace
from appeal import LABELS,review
from streamlit.testing.v1 import AppTest

def check(chat,engine=None):
    docs=dict.fromkeys(LABELS,"")
    docs.update(N="描述不符",P="原装屏",C=chat)
    return review(dict(docs=docs,platform="闲鱼",when="2026-10-20",checked=True),engine,True)
class Changes(unittest.TestCase):
    def test_negation(self):
        for s in ["没换过屏","没有换过屏","换过屏吗？","另一台换过屏","售出后才换过屏"]:
            self.assertFalse(check(s)["pairs"],s)
        self.assertTrue(check("去年换过屏")["pairs"])
    def test_quotes(self):
        for quote in ["换过屏","没有换过屏"]:
            model=SimpleNamespace(invoke=lambda _:SimpleNamespace(content=json.dumps(dict(pairs=[],evidence={"C":[quote]}))))
            self.assertEqual(bool(check("没有换过屏",model)["draft"]),quote=="没有换过屏")
    def test_revision(self):
        a=AppTest.from_file("app.py",default_timeout=45).run()
        def click(label):
            next(b for b in a.button if b.label==label).click().run()
            self.assertFalse(a.exception)
        def run():
            for c in a.checkbox:
                c.check().run()
            click("整理卷宗并检查起草条件")
        click("耳机来源")
        run()
        run()
        self.assertTrue(a.session_state["reused"])
        a.text_area(key="D").set_value("实物上有型号，序列号未展示").run()
        run()
        self.assertFalse(a.session_state["reused"])
        self.assertTrue(a.session_state["delta"])
        self.assertEqual(len(a.session_state["versions"]),3)
    def test_bulk(self):
        a=AppTest.from_file("app.py",default_timeout=45).run()
        a.text_area(key="bulk").set_value("处罚通知：2026-10-20 来源存疑\n商品页：耳机888\n订单：1644").run()
        next(b for b in a.button if b.label=="分栏填入").click().run()
        self.assertFalse(a.exception)
        self.assertEqual(a.text_area(key="P").value,"耳机888")
        self.assertEqual(a.text_area(key="O").value,"1644")
        self.assertEqual(str(a.date_input[0].value),"2026-10-20")
    def test_batch_images(self):
        from unittest.mock import patch
        from io import BytesIO
        from PIL import Image
        import streamlit as st
        imgs=[]
        for color in ["red","blue","green"]:
            buf=BytesIO()
            Image.new("RGB",(64,64),color).save(buf,"PNG")
            imgs.append(buf)
        def reply(kind,text):
            return SimpleNamespace(content=json.dumps(dict(kind=kind,text=text)))
        with patch.object(st,"file_uploader",return_value=imgs+[imgs[0]]),patch("langchain_openai.ChatOpenAI") as client,patch.dict("os.environ",{"DEEPSEEK_API_KEY":"mock","DEEPSEEK_VISION_MODEL":"mock"}):
            call=client.return_value.invoke
            call.side_effect=[reply("N","2026-10-20 来源存疑"),reply("O","购买凭证"),reply("?","内容待定")]
            a=AppTest.from_file("app.py",default_timeout=45).run()
            self.assertEqual(call.call_count,0)
            a.toggle[0].set_value(True).run()
            a.run()
            self.assertFalse(a.exception)
            self.assertTrue(any(h.value=="材料预览" for h in a.subheader))
            self.assertFalse(a.get("download_button"))
            self.assertTrue(next(b for b in a.button if b.label=="整理卷宗并检查起草条件").disabled)
            self.assertEqual(call.call_count,3)
            self.assertEqual(a.text_area(key="O").value,"购买凭证")
            self.assertEqual(len(a.session_state["pending"]),1)
