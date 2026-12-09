"""Tests for skills/codebase-map/scripts/build.py. Run: python3 -m unittest discover -s tests -v"""
import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "codebase-map"
BUILD = SKILL / "scripts" / "build.py"
EXAMPLE = json.loads((SKILL / "assets" / "example.json").read_text())


class BuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def build(self, data, *args):
        src = self.tmp / "data.json"
        src.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        out = self.tmp / "out.html"
        run = subprocess.run(
            [sys.executable, "-I", str(BUILD), str(src), "-o", str(out), *args],
            capture_output=True, text=True, timeout=60,
        )
        return run, out

    def invalid(self, change):
        data = copy.deepcopy(EXAMPLE)
        change(data)
        return data

    def test_example_builds(self):
        run, out = self.build(EXAMPLE)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("wrote", run.stdout)
        page = out.read_text()
        self.assertIn(f"<title>{EXAMPLE['title']}</title>", page)
        self.assertEqual(page.count("@font-face"), 3)
        self.assertNotRegex(page, r"/\*[A-Z_]+\*/|<!--[A-Z_]+-->")

    def test_invalid_data_lists_errors(self):
        cases = {
            "bad tone": (lambda d: d["verdicts"][0].update(tone="red"), "tone must be one of"),
            "step out of range": (lambda d: d["parts"][0].update(step=9), "step must be an index from 0 to 3"),
            "unknown verdict": (lambda d: d["parts"][0].update(verdict="nope"), "unknown verdict 'nope'"),
            "empty step": (lambda d: d["steps"].append("Unused step"), "step 4 ('Unused step') has no parts"),
            "duplicate id": (lambda d: d["parts"][1].update(id=d["parts"][0]["id"]), "id must be a unique non-empty string"),
            "list verdict": (lambda d: d["parts"][0].update(verdict=["port"]), "unknown verdict ['port']"),
            "object initial": (lambda d: d.update(initial={"id": "rules"}), "initial {'id': 'rules'} is not a part id"),
            "non-string hint": (lambda d: d.update(mapHint=True), "mapHint must be a string"),
            "empty code": (lambda d: d["parts"][0].update(code={"text": " "}), "code must be {file, lang, text} with non-empty text"),
            "string code": (lambda d: d["parts"][0].update(code="x = 1"), "code must be {file, lang, text}"),
            "non-string lang": (lambda d: d["parts"][0].update(code={"text": "x", "lang": 3}), "code must be {file, lang, text}"),
        }
        for name, (change, message) in cases.items():
            with self.subTest(name):
                run, out = self.build(self.invalid(change))
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("invalid data:", run.stderr)
                self.assertIn(message, run.stderr)
                self.assertFalse(out.exists())

    def test_all_errors_reported_together(self):
        def change(d):
            d["verdicts"][0]["tone"] = "red"
            d["parts"][0]["step"] = 9
        run, _ = self.build(self.invalid(change))
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("tone must be one of", run.stderr)
        self.assertIn("step must be an index", run.stderr)

    def test_non_object_root(self):
        run, out = self.build([EXAMPLE])
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("top level must be an object", run.stderr)
        self.assertFalse(out.exists())

    def test_script_close_tag_in_data(self):
        evil = "</script><script>alert(1)</script>"
        data = self.invalid(lambda d: (d.update(title=evil), d.update(lead=evil), d["parts"][0].update(what=evil)))
        run, out = self.build(data)
        self.assertEqual(run.returncode, 0, run.stderr)
        page = out.read_text()
        template = (SKILL / "assets" / "template.html").read_text()
        self.assertEqual(page.count("</script>"), template.count("</script>"))
        line = re.search(r"^const DATA = (.*);$", page, re.M).group(1)
        self.assertEqual(json.loads(line), data)

    def test_utf8_and_tokens_in_data(self):
        title = "Café — 日本語 /*DATA*/ <!--SECTIONS-->"
        data = self.invalid(lambda d: d.update(title=title))
        run, out = self.build(json.dumps(data, ensure_ascii=False))
        self.assertEqual(run.returncode, 0, run.stderr)
        page = out.read_text(encoding="utf-8")
        self.assertIn("<title>Café — 日本語 /*DATA*/ &lt;!--SECTIONS--&gt;</title>", page)
        line = re.search(r"^const DATA = (.*);$", page, re.M).group(1)
        self.assertEqual(json.loads(line), data)

    def test_sections_move_blocks(self):
        sections = self.tmp / "demos.html"
        sections.write_text(
            '<section id="demo"><h2>Demo</h2></section>\n'
            "<style>.demo-x { color: var(--t-info); }</style>\n"
            '<script>window.demoLoaded = true;</script>\n'
        )
        run, out = self.build(EXAMPLE, "--sections", str(sections))
        self.assertEqual(run.returncode, 0, run.stderr)
        page = out.read_text()
        head, body = page.split("</head>")
        self.assertIn(".demo-x { color: var(--t-info); }", head)
        self.assertNotIn("<style", body)
        self.assertLess(body.index('<section id="demo">'), body.index('id="plan-section"'))
        self.assertLess(body.index("const DATA"), body.index("window.demoLoaded"))
        self.assertLess(body.index("window.demoLoaded"), body.index("</body>"))

    def test_no_fonts(self):
        run, out = self.build(EXAMPLE, "--no-fonts")
        self.assertEqual(run.returncode, 0, run.stderr)
        page = out.read_text()
        self.assertNotIn("@font-face", page)
        self.assertNotIn("MapFont", page)
        self.assertIn("--font-ui: var(--t-font-sans);", page)


class SkillFileTest(unittest.TestCase):
    def test_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text()
        match = re.match(r"---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(match)
        fields = dict(line.split(": ", 1) for line in match.group(1).splitlines() if ": " in line and not line.startswith(" "))
        self.assertEqual(fields.get("name"), "codebase-map")
        self.assertGreater(len(fields.get("description", "").strip()), 20)
        self.assertIn("metadata:\n  author: Gaya KACI", match.group(1))

    def test_named_paths_exist(self):
        text = (SKILL / "SKILL.md").read_text()
        paths = set(re.findall(r"`((?:scripts|assets|references)/[\w./-]+)`", text))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path):
                self.assertTrue((SKILL / path).exists())


if __name__ == "__main__":
    unittest.main()
