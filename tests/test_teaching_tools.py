import importlib.util
import io
import json
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]


class TeachingToolsTest(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.directory = Path(workspace.name)

    def run_script(self, script, *args, no_site=False, expected=0):
        interpreter = [sys.executable, "-S"] if no_site else [sys.executable]
        result = subprocess.run(
            [*interpreter, str(ROOT / "scripts" / script), *map(str, args)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def generate(self, subject, topic, grade, filename, *extra, **options):
        return self.run_script(
            "generate_paper.py", "--subject", subject, "--topic", topic, "--grade", grade,
            "--output", self.directory / filename, *extra, **options,
        )

    def read_json(self, filename):
        return json.loads((self.directory / filename).read_text(encoding="utf-8"))

    def test_remainder_answer_and_topic_alias(self):
        self.generate("数学", "最大公约数", "五年级", "gcd.json")
        data = self.read_json("gcd.json")
        self.assertEqual(data["practice_kind"], "worksheet")
        item = data["questions"]["challenge"][-1]
        dividend1, dividend2, remainder = map(int, re.findall(r"\d+", item["content"]))
        answer = int(re.match(r"\d+", item["answer"])[0])
        valid = [
            divisor for divisor in range(remainder + 1, min(dividend1, dividend2) + 1)
            if dividend1 % divisor == dividend2 % divisor == remainder
        ]
        self.assertEqual(answer, max(valid))

    def test_markdown_preserves_answer_question_numbers(self):
        self.generate("数学", "倒数", "六年级", "outline.md")
        text = (self.directory / "outline.md").read_text(encoding="utf-8")
        self.assertIn("3. ×", text.split("## 参考答案与评分要点")[1])

    @unittest.skipUnless(importlib.util.find_spec("docx"), "python-docx 未安装")
    def test_word_preserves_answer_question_numbers_and_reading_material(self):
        from docx import Document

        self.generate("数学", "倒数", "六年级", "outline.docx")
        document = Document(self.directory / "outline.docx")
        self.assertIn("3. ×", [paragraph.text for paragraph in document.paragraphs])
        self.generate("语文", "阅读理解", "高一", "reading.docx", "--student-copy")
        document = Document(self.directory / "reading.docx")
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        self.assertIn("阅读材料", paragraphs)
        self.assertTrue(any("广场客流记录" in paragraph for paragraph in paragraphs))
        self.assertNotIn("参考答案与评分要点", paragraphs)

    def test_buoyancy_requires_appropriate_stage_and_supports_student_copy(self):
        self.generate("物理", "浮力", "小学一年级", "too-early.json", expected=2)
        self.assertFalse((self.directory / "too-early.json").exists())
        result = self.generate("物理", "阿基米德原理", "8年级", "student.json", "--student-copy")
        data = self.read_json("student.json")
        items = [item for group in data["questions"].values() for item in group]
        self.assertEqual(data["stage"], "初中")
        self.assertEqual(len(items), 8)
        self.assertTrue(all(set(item) <= {"type", "content", "figure"} for item in items))
        figure = data["questions"]["improve"][1]["figure"]
        self.assertTrue((self.directory / figure["file"]).is_file())
        self.assertNotIn('"answer"', result.stdout)
        self.assertNotIn('"hint"', result.stdout)

    def test_reading_changes_with_stage_and_includes_scoring_guidance(self):
        materials = set()
        for grade in ("小学五年级", "七年级", "十一年级"):
            with self.subTest(grade=grade):
                self.generate("语文", "现代文阅读", grade, "reading.json")
                data = self.read_json("reading.json")
                materials.add(data["material"])
                self.assertEqual(data["practice_kind"], "worksheet")
                self.assertTrue(all(item["answer"] for group in data["questions"].values() for item in group))
                self.assertIn("评分要点", data["questions"]["challenge"][0]["answer"])
        self.assertEqual(len(materials), 3)

    def test_word_fallback_still_respects_student_copy(self):
        self.generate("物理", "浮力", "初二", "student.docx", "--student-copy", no_site=True)
        text = (self.directory / "student.md").read_text(encoding="utf-8")
        self.assertFalse((self.directory / "student.docx").exists())
        self.assertNotIn("参考答案", text)
        self.assertNotIn("提示：", text)
        self.assertIn("buoyancy-volume-problem.png", text)
        self.assertNotIn("buoyancy-volume-solution.png", text)

    def test_outline_cannot_be_exported_as_student_worksheet(self):
        args = ("数学", "倒数", "六年级")
        blocked = self.generate(*args, "student.md", "--student-copy", expected=2)
        self.assertIn("备课提纲", blocked.stderr)
        self.assertFalse((self.directory / "student.md").exists())
        self.generate(*args, "outline.json")
        self.assertEqual(self.read_json("outline.json")["practice_kind"], "outline")

    def test_grade_range_blocks_out_of_range_worksheets(self):
        for subject, topic, grade in (
            ("数学", "最大公因数", "小学一年级"),
            ("数学", "分数应用题", "五年级"),
            ("物理", "浮力", "初一"),
        ):
            with self.subTest(subject=subject, topic=topic, grade=grade):
                result = self.generate(subject, topic, grade, "blocked.md", expected=2)
                self.assertIn("核对年级", result.stderr)
                self.assertFalse((self.directory / "blocked.md").exists())

    def test_textbook_alignment_requires_verified_edition_and_term(self):
        self.generate("数学", "分数应用题", "六年级", "general.json")
        general = self.read_json("general.json")
        self.assertEqual(general["alignment"]["kind"], "general")
        self.assertNotIn("textbook", general["alignment"])
        self.assertEqual(len(general["questions"]["basic"]), 3)
        self.generate("数学", "分数除法", "小学6年级上册", "textbook.json",
                      "--textbook", "人教版", "--unit", "分数除法")
        verified = self.read_json("textbook.json")["alignment"]
        self.assertEqual(verified["kind"], "textbook")
        self.assertEqual(verified["grade_number"], 6)
        self.assertEqual(verified["textbook"]["unit"], "分数除法")
        self.assertTrue(verified["textbook"]["source"].startswith("https://www.moe.gov.cn/"))
        for grade, textbook, unit in (("六年级上册", "北师大版", "分数除法"),
                                      ("六年级下册", "人教版", "分数除法"),
                                      ("六年级上册", "人教版", "圆")):
            with self.subTest(grade=grade, textbook=textbook, unit=unit):
                self.generate("数学", "分数应用题", grade, "unverified.json",
                              "--textbook", textbook, "--unit", unit, expected=2)
                self.assertFalse((self.directory / "unverified.json").exists())

    def test_markdown_figure_links_remain_portable_without_solution_assets(self):
        filename = "六上 分数.md"
        args = ("数学", "分数应用题", "六年级上册", filename)
        self.generate(*args)
        path = self.directory / filename
        teacher_links = re.findall(r"!\[[^\]]+\]\(([^)]+)\)", path.read_text())
        self.assertEqual(len(teacher_links), 2)
        self.generate(*args, "--student-copy")
        links = re.findall(r"!\[[^\]]+\]\(([^)]+)\)", path.read_text())
        self.assertEqual(len(links), 1)
        figure = self.directory / unquote(links[0])
        self.assertEqual(figure.name, "fraction-tank-problem.png")
        self.assertEqual([item.name for item in figure.parent.iterdir()], [figure.name])

    def test_text_release_checks_downloaded_figure_and_keeps_an_offline_alternative(self):
        script = runpy.run_path(str(ROOT / "scripts" / "generate_paper.py"))
        read_bytes = script["read_figure_bytes"]
        figure = {"file": "assets/diagrams/fraction-tank-problem.png", "alt": "五格中三格共 18 升"}
        public_bytes = (ROOT / figure["file"]).read_bytes()
        target = self.directory / "worksheet.md"
        data = {"student_copy": True, "questions": {"basic": [{"figure": figure}]}}
        stub = read_bytes.__globals__
        with patch.dict(stub, {"figure_source": lambda _: self.directory / "fraction-tank-problem.png",
                               "urlopen": lambda *args, **kwargs: io.BytesIO(public_bytes)}):
            exported = script["export_figures"](target, data)
        copied = exported["questions"]["basic"][0]["figure"]
        self.assertEqual((target.parent / copied["file"]).read_bytes(), public_bytes)
        for untrusted_data in (b"", b"unexpected image data"):
            with patch.dict(stub, {"figure_source": lambda _: self.directory / "fraction-tank-problem.png",
                                   "urlopen": lambda *args, **kwargs: io.BytesIO(untrusted_data)}):
                offline = script["export_figures"](target, data)["questions"]["basic"][0]["figure"]
            self.assertTrue(offline["online_only"])
            self.assertIn(figure["alt"], script["markdown_figure"](offline))

    @unittest.skipUnless(importlib.util.find_spec("docx"), "python-docx 未安装")
    def test_word_student_and_teacher_embed_the_right_figures(self):
        from docx import Document

        args = ("数学", "分数应用题", "六年级")
        self.generate(*args, "student.docx", "--student-copy")
        self.generate(*args, "teacher.docx")
        student = Document(self.directory / "student.docx")
        teacher = Document(self.directory / "teacher.docx")
        self.assertEqual(len(student.inline_shapes), 1)
        self.assertEqual(len(teacher.inline_shapes), 2)
        self.assertIn("18 升", student.inline_shapes[0]._inline.docPr.get("descr"))
        self.assertIn("30 升", teacher.inline_shapes[1]._inline.docPr.get("descr"))
        self.assertFalse(any("30 升" in p.text for p in student.paragraphs))

    def learning(self, *args, **options):
        return self.run_script("learning_record.py", "--db", self.directory / "learning.sqlite3", *args, **options)

    def record(self, event, phase, result, help_level, student="小树", **options):
        return self.learning(
            "record", "--id", event, "--student", student, "--subject", "数学",
            "--topic", "最大公因数", "--phase", phase, "--result", result, "--help-level", help_level,
            "--date", "2026-12-01", **options,
        )

    def test_report_counts_independent_work_and_isolates_learners(self):
        empty = self.learning("report", "--student", "小树")
        self.assertEqual(json.loads(empty.stdout), [])
        self.assertFalse((self.directory / "learning.sqlite3").exists())
        self.record("one", "transfer", "correct", "hint")
        self.record("two", "transfer", "correct", "none")
        self.record("three", "retest", "incorrect", "none")
        self.record("four", "retest", "correct", "none", student="小松")
        summary, = json.loads(self.learning("report", "--student", "小树").stdout)
        self.assertEqual(summary["attempts"], 3)
        self.assertEqual(summary["independent_transfer"], {"correct": 1, "total": 1})
        self.assertEqual(summary["independent_retest"], {"correct": 0, "total": 1})
        self.assertEqual(json.loads(self.learning("forget", "--student", "小树").stdout), {"deleted": 3})
        self.assertEqual(json.loads(self.learning("report", "--student", "小树").stdout), [])
        self.assertEqual(len(json.loads(self.learning("report", "--student", "小松").stdout)), 1)

    def test_record_retry_is_idempotent_even_when_concurrent(self):
        def submit():
            return json.loads(self.record("one", "transfer", "correct", "none").stdout)["recorded"]

        with ThreadPoolExecutor(max_workers=2) as executor:
            first, second = executor.submit(submit), executor.submit(submit)
            self.assertEqual({first.result(), second.result()}, {False, True})
        self.record("one", "transfer", "incorrect", "none", expected=1)
        summary, = json.loads(self.learning("report", "--student", "小树").stdout)
        self.assertEqual(summary["attempts"], 1)
        self.assertEqual(summary["latest_attempt"]["result"], "correct")


if __name__ == "__main__":
    unittest.main()
