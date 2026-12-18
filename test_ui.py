import unittest
from streamlit.testing.v1 import AppTest

class Desk(unittest.TestCase):
    def test_workbench(self):
        app=AppTest.from_file("app.py",default_timeout=45).run()
        def click(label):
            next(b for b in app.button if b.label==label).click().run()
            self.assertFalse(app.exception)
        for label in ["耳机来源","屏幕争议"]:
            click(label)
            for c in app.checkbox:
                c.check().run()
            click("整理卷宗并检查起草条件")
            r=app.session_state["result"][3]
            if label=="耳机来源":
                self.assertTrue(r["draft"])
                app.text_area(key="O").set_value("更正").run()
                self.assertFalse(app.checkbox[0].value)
                self.assertFalse(app.get("download_button"))
            else:
                self.assertTrue(r["pairs"] and not r["draft"])
        click("新建空白卷宗")
        self.assertFalse(app.text_area(key="N").value)
