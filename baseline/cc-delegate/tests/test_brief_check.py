import unittest

import cc_delegate as cc


BRIEF = """## 目标
修复任务说明检查。
## 前提
- 已核实：现有行为可复现。
  - 出处：测试输出。
## 要做的事
1. 修复章节边界。
2. 补充回归测试。
## 约束
保持已知标签的识别方式。
## 验证
运行 unittest。
## 交付
不超过 500 字。
"""
PREMISE_LABEL_GAP = "前提分「已核实」和「推测」"


class BriefCheckTests(unittest.TestCase):
    def check_gaps(self, task):
        return cc.brief_gaps(task, "codex", "write", "code", ())

    def premise_gaps(self, task):
        heading, body = next((heading, body) for name, heading, body in cc._brief_section_parts(task)
                             if name == "前提")
        return cc.premise_gaps(heading, body)

    def test_unknown_markdown_heading_ends_premise_at_each_level(self):
        for level in range(1, 7):
            with self.subTest(level=level):
                task = BRIEF.replace("## 要做的事", f"{'#' * level} 要做的事")
                premise = cc.brief_sections(task)["前提"]
                self.assertIn("  - 出处：测试输出。", premise)
                self.assertNotIn("要做的事", premise)
                self.assertNotIn("修复章节边界", premise)
                self.assertEqual(self.premise_gaps(task), [])
                self.assertEqual(self.check_gaps(task), [])

    def test_unlabelled_premise_still_reports_a_gap(self):
        task = BRIEF.replace("  - 出处：测试输出。\n", "  - 出处：测试输出。\n- 没有标注的前提。\n")
        self.assertEqual(self.premise_gaps(task), [PREMISE_LABEL_GAP])
        self.assertEqual(self.check_gaps(task), [PREMISE_LABEL_GAP])

    def test_list_form_delivery_labels_are_recognized(self):
        for label in ("- 交付：", "1. 交付："):
            with self.subTest(label=label):
                task = f"## 前提\n- 推测：可以复现。\n{label} 不超过 500 字。\n"
                sections = cc.brief_sections(task)
                self.assertEqual(sections["前提"].strip(), "- 推测：可以复现。")
                self.assertEqual(sections["交付"].strip(), "不超过 500 字。")

    def test_optional_label_only_starts_a_section_as_a_markdown_heading(self):
        task = "## 目标\n修复检查。\n- 问题：待修复。\n## 问题\n详细说明。\n"
        sections = cc.brief_sections(task)
        self.assertEqual(sections["目标"].strip(), "修复检查。\n- 问题：待修复。")
        self.assertEqual(sections["其他"].strip(), "详细说明。")

    def test_hash_text_without_a_markdown_heading_marker_stays_in_the_section(self):
        body = "正文。\n#标签\n####### 七个井号\n"
        self.assertEqual(cc.brief_sections(f"## 目标\n{body}")["目标"], f"\n{body}")
