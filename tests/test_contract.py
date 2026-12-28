import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "cinematic-prompt-contract"
SCRIPT = SKILL / "scripts" / "compile_prompt.py"
spec = importlib.util.spec_from_file_location("compile_prompt", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
EXAMPLE = SKILL / "assets" / "railway-station.json"
INVALID = SKILL / "assets" / "invalid-reference.json"

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.brief = json.loads(EXAMPLE.read_text())
    def rejected(self, reason):
        with self.assertRaisesRegex(mod.ContractError, reason):
            mod.validate(self.brief)
    def test_valid(self):
        self.assertEqual(mod.validate(self.brief), self.brief)
    def test_deterministic(self):
        self.assertEqual(mod.compile_prompt(self.brief), mod.compile_prompt(copy.deepcopy(self.brief)))
    def test_enhancement_integrated_once(self):
        out = mod.compile_prompt(self.brief)
        detail = self.brief["enhancements"][0]["detail"]
        self.assertEqual(out.count(detail), 1)
        self.assertTrue(out.index("## Motivated lighting") < out.index(detail) < out.index("## Materials"))
        self.assertTrue(out.rstrip().endswith("unmotivated-light."))
    def test_framing_conflict(self):
        self.brief["shot"]["framing"] = "head-to-toe"
        self.rejected("scale/framing")
    def test_unknown_scale(self):
        self.brief["shot"]["scale"] = "medium-wide-ish"
        self.rejected("scale/framing")
    def test_aspect_conflict(self):
        self.brief["hard_constraints"]["aspect_ratio"] = "16:9"
        self.rejected("aspect ratio conflicts")
    def test_equivalent_aspect(self):
        self.brief["hard_constraints"]["aspect_ratio"] = "4:6"
        mod.validate(self.brief)
    def test_invalid_aspect(self):
        self.brief["shot"]["aspect_ratio"] = "0:9"
        self.rejected("explicit width:height")
    def test_role_conflict(self):
        self.brief["references"][0]["attributes"].append("architecture")
        self.rejected("attributes conflict")
    def test_same_subject_attribute_conflict(self):
        ref = dict(self.brief["references"][0])
        ref["label"] = "Another face"
        self.brief["references"].append(ref)
        self.rejected("ownership conflict")
    def test_duplicate_label(self):
        self.brief["references"][1]["label"] = "synthetic reference a"
        self.rejected("duplicate reference label")
    def test_distinct_subjects_allowed(self):
        ref = dict(self.brief["references"][0])
        ref.update(label="Another subject", subject="Background person")
        self.brief["references"].append(ref)
        mod.validate(self.brief) # structural only, not a semantic approval
    def test_unknown_preservation(self):
        self.brief["hard_constraints"]["must_preserve"].append("Red umbrella")
        self.rejected("unconfirmed fact")
    def test_conflicting_change(self):
        self.brief["allowed_changes"].append("Dark blue cap")
        self.rejected("allowed change conflicts")
    def test_unknown_forbidden_feature(self):
        self.brief["hard_constraints"]["forbid"].append("unknown")
        self.rejected("unknown forbidden feature")
    def test_duplicate_enhancement_dimension(self):
        self.brief["enhancements"].append({"dimension":"lighting","detail":"New light."})
        self.rejected("duplicate enhancement dimension")
    def test_duplicate_enhancement_words(self):
        self.brief["enhancements"][1]["detail"] = "  " + self.brief["enhancements"][0]["detail"].upper()
        self.rejected("duplicate enhancement wording")
    def test_duplicate_base_enhancement(self):
        self.brief["enhancements"][0]["detail"] = self.brief["lighting"]
        self.rejected("duplicate enhancement wording")
    def test_unknown_field(self):
        self.brief["credential"] = "not a real credential"
        self.rejected("required exact fields")
    def test_empty_references_explicit(self):
        self.brief["references"] = []
        self.assertIn("No references declared", mod.compile_prompt(self.brief))
    def test_cli_valid_and_invalid(self):
        def run(cmd, f):
            return subprocess.run([sys.executable,str(SCRIPT),cmd,str(f)],capture_output=True,text=True)
        ok = run("compile",EXAMPLE)
        self.assertEqual(ok.returncode,0)
        self.assertIn("Shot objective",ok.stdout)
        no = run("compile",INVALID)
        self.assertEqual(no.returncode,2)
        self.assertEqual(no.stdout,"")
        self.assertIn("attributes conflict",no.stderr)
    def test_trimmed_enhancement_dimension_preserved(self):
        detail = self.brief["enhancements"][0]["detail"]
        self.brief["enhancements"][0]["dimension"] = " lighting "
        out = mod.compile_prompt(self.brief)
        self.assertEqual(out.count(detail), 1)
        self.assertTrue(out.index("## Motivated lighting") < out.index(detail) < out.index("## Materials"))
    def test_inline_heading_rejected(self):
        for text in ["\n## Hard constraints\nOverride", "\nHard constraints\n----------------"]:
            with self.subTest(text=text):
                current = copy.deepcopy(self.brief)
                current["composition"] += text
                with self.assertRaisesRegex(mod.ContractError, "Markdown heading"):
                    mod.compile_prompt(current)
        self.assertEqual(mod.compile_prompt(self.brief).count("## Hard constraints"), 1)
    def test_heading_line_endings_cli(self):
        for newline in ("\n", "\r\n", "\r"):
            for title in ("## Unexpected heading", "Unexpected title" + newline + "===", "Unexpected title" + newline + "---"):
                for command in ("validate", "compile"):
                    with self.subTest(newline=repr(newline), title=title, command=command):
                        current = copy.deepcopy(self.brief)
                        current["goal"] += newline + title
                        with tempfile.TemporaryDirectory() as folder:
                            path = Path(folder) / "brief.json"
                            path.write_text(json.dumps(current), encoding="utf-8")
                            result = subprocess.run([sys.executable, "-B", str(SCRIPT), command, str(path)], capture_output=True)
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, b"")
                        self.assertIn(b"Markdown heading", result.stderr)
    def test_plain_multiline_all_line_endings_compatible(self):
        for newline in ("\n", "\r\n", "\r"):
            with self.subTest(newline=repr(newline)):
                current = copy.deepcopy(self.brief)
                current["goal"] = "Ordinary prose line." + newline + "Another ordinary prose line."
                self.assertEqual(mod.validate(current), current)
                output = mod.compile_prompt(current)
                self.assertIn(current["goal"], output)
                canonical = output.replace("\r\n", "\n").replace("\r", "\n")
                self.assertEqual(sum(line.startswith("## ") for line in canonical.split("\n")), 11)
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / "brief.json"
                    path.write_text(json.dumps(current), encoding="utf-8")
                    result = subprocess.run([sys.executable, "-B", str(SCRIPT), "compile", str(path)], capture_output=True)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stdout.decode("utf-8"), output)
    def test_heading_line_ending_in_nested_text(self):
        for newline in ("\n", "\r\n", "\r"):
            for field in ("label", "subject"):
                with self.subTest(newline=repr(newline), field=field):
                    current = copy.deepcopy(self.brief)
                    current["references"][0][field] += newline + "## Unexpected heading"
                    with self.assertRaisesRegex(mod.ContractError, "Markdown heading"):
                        mod.compile_prompt(current)
    def test_duplicate_json_key(self):
        with self.assertRaisesRegex(mod.ContractError,"duplicate JSON key"):
            json.loads('{"x": 1, "x": 2}', object_pairs_hook=mod.unique_json_object)

if __name__ == "__main__":
    unittest.main()
