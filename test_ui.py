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


    def test_case_navigation_review_and_followup(self):
        app = AppTest.from_file("app.py", default_timeout=45).run()

        def click(label):
            next(button for button in app.button if button.label == label).click().run()
            self.assertFalse(app.exception)

        for label in ("研判", "卷宗", "复核", "跟进"):
            click(label)
            self.assertEqual(app.session_state["desk_tab"], label)
            click("← 返回工作台")
            self.assertEqual(app.session_state["desk_tab"], "工作台")
        click("上传处罚通知")
        self.assertEqual(app.session_state["desk_tab"], "卷宗")
        click("耳机来源")
        click("补齐证据")
        app.text_input(key="appeal_deadline").set_value("12 月 20 日 18:00").run()
        self.assertTrue(any("12 月 20 日 18:00" in el.value for el in app.get("html")))
        for key in ("checked", "confirm"):
            app.checkbox(key=key).check().run()
        click("整理卷宗并检查起草条件")
        click("检查申诉稿")
        self.assertEqual(app.session_state["desk_tab"], "复核")
        draft = app.text_area(key="draft1")
        draft.set_value(draft.value + "\n[Z] 未录入的材料").run()
        self.assertTrue(any("未录入的材料编号" in item.value for item in app.warning))
        next(el for el in app.text_area if el.label == "平台回复原文").set_value("请补交订单详情")
        next(el for el in app.text_input if el.label == "下一步待办").set_value("补交订单详情截图")
        click("保存回复")
        self.assertEqual(len(app.session_state["platform_replies"]), 1)
        click("查看跟进记录")
        self.assertEqual(app.session_state["desk_tab"], "跟进")
        click("返回卷宗补证")
        self.assertEqual(app.session_state["desk_tab"], "卷宗")
        self.assertIn("京东", app.text_area(key="O").value)
        click("新建空白卷宗")
        self.assertFalse(app.session_state["platform_replies"])
        self.assertFalse(app.session_state.get("appeal_deadline", ""))


    def test_phone_case_shows_evidence_and_holds_draft(self):
        app = AppTest.from_file("app.py", default_timeout=45).run()
        next(b for b in app.button if b.label == "综合案例 · 手机交易纠纷").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["desk_tab"], "卷宗")
        for key in ("N", "P", "C", "O", "L"):
            self.assertTrue(app.text_area(key=key).value)
            self.assertTrue(any(e.label.startswith(f"[{key}] ") for e in app.expander))
        self.assertFalse(app.text_area(key="D").value)
        self.assertTrue(any("2 处可能冲突" in w.value for w in app.warning))
        self.assertTrue(any("2026-10-23 18:00" in el.value for el in app.get("html")))
        for key in ("checked", "confirm"):
            app.checkbox(key=key).check().run()
        next(b for b in app.button if b.label == "整理卷宗并检查起草条件").click().run()
        self.assertFalse(app.exception)
        result = app.session_state["result"][3]
        self.assertEqual(len(result["topics"]), 3)
        self.assertEqual(len(result["pairs"]), 2)
        self.assertFalse(result["draft"])
