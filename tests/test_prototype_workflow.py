"""Contracts for the offline Godot prototype handoff and lock fixtures."""
import copy
import hashlib
import json
import re
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill/dcc-gameplay-design-review"


def read_json(name):
    return json.loads((SKILL / "assets" / name).read_text())


def validate(name, value):
    schema = read_json(name)
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(value)


def semver(value):
    return tuple(int(part) for part in value.split("."))


class PrototypeWorkflowTests(unittest.TestCase):
    def test_lock_examples_are_valid_and_private_fixtures(self):
        template = read_json("template-lock.example.json")
        asset = read_json("asset-lock.example.json")
        validate("template-lock.schema.json", template)
        validate("asset-lock.schema.json", asset)
        self.assertTrue(template["example_only"])
        self.assertTrue(asset["example_only"])

    def test_template_lock_rejects_missing_license_changed_hash_and_unsafe_path(self):
        template = read_json("template-lock.example.json")
        for field in ("license",):
            broken = copy.deepcopy(template)
            del broken[field]
            with self.subTest(field=field), self.assertRaises(ValidationError):
                validate("template-lock.schema.json", broken)
        for path in (
            "../escape.gd",
            "/absolute.gd",
            "C:\\outside.gd",
            "scenes/../escape.gd",
            "scenes//starter.tscn",
            "scenes/",
            "a\n/../escape.gd",
            "a\n\\evil.gd",
            "a\n//b.gd",
            "a\nb/",
            "a\r/../escape.gd",
        ):
            broken = copy.deepcopy(template)
            broken["members"][0]["path"] = path
            with self.subTest(path=path), self.assertRaises(ValidationError):
                validate("template-lock.schema.json", broken)
        broken = copy.deepcopy(template)
        broken["members"][0]["sha256"] = "not-a-hash"
        with self.assertRaises(ValidationError):
            validate("template-lock.schema.json", broken)

    def test_template_lock_keeps_code_and_data_classification_distinct(self):
        template = read_json("template-lock.example.json")
        classes = {member["path"]: member["classification"] for member in template["members"]}
        self.assertEqual(classes["project.godot"], "data")
        self.assertEqual(classes["scripts/starter.gd"], "script")
        for classification in ("tool_script", "autoload", "extension"):
            variant = copy.deepcopy(template)
            variant["members"][0]["classification"] = classification
            validate("template-lock.schema.json", variant)
        invalid = copy.deepcopy(template)
        invalid["members"][0]["classification"] = "executable"
        with self.assertRaises(ValidationError):
            validate("template-lock.schema.json", invalid)

    def test_incompatible_template_version_is_rejected(self):
        template = read_json("template-lock.example.json")
        requested = semver("4.4")
        supported = (semver(template["godot"]["min_version"]), semver(template["godot"]["max_version"]))
        self.assertFalse(supported[0] <= requested <= supported[1])

    def test_asset_lock_separates_license_redistribution_and_terms(self):
        asset = read_json("asset-lock.example.json")
        validate("asset-lock.schema.json", asset)
        self.assertIn("copyright_license", asset)
        self.assertIn("redistribution", asset)
        self.assertIn("website_api_terms", asset)
        for field in ("copyright_license", "redistribution", "website_api_terms"):
            broken = copy.deepcopy(asset)
            del broken[field]
            with self.subTest(field=field), self.assertRaises(ValidationError):
                validate("asset-lock.schema.json", broken)
        for path in (
            "../escape.glb",
            "/absolute.glb",
            "C:\\outside.glb",
            "scenes//watchtower.glb",
            "scenes/",
            "a\n/../escape.glb",
            "a\n\\evil.glb",
            "a\n//b.glb",
            "a\nb/",
            "a\r/../escape.glb",
        ):
            broken = copy.deepcopy(asset)
            broken["files"][0]["path"] = path
            with self.subTest(path=path), self.assertRaises(ValidationError):
                validate("asset-lock.schema.json", broken)

    def test_locks_track_executable_review_separately_from_licensing(self):
        template = read_json("template-lock.example.json")
        asset = read_json("asset-lock.example.json")
        self.assertEqual(template["members"][2]["executable_review"]["status"], "not_reviewed")
        self.assertEqual(asset["files"][0]["classification"], "asset")
        self.assertEqual(asset["files"][0]["executable_review"]["status"], "not_required")
        for schema_name, example, key in (
            ("template-lock.schema.json", template, "members"),
            ("asset-lock.schema.json", asset, "files"),
        ):
            missing = copy.deepcopy(example)
            del missing[key][0]["executable_review"]
            with self.subTest(schema=schema_name, case="missing_review"), self.assertRaises(ValidationError):
                validate(schema_name, missing)
            unreviewed = copy.deepcopy(example)
            unreviewed[key][0]["classification"] = "script"
            unreviewed[key][0]["executable_review"] = {"status": "not_reviewed", "evidence_ref": None}
            validate(schema_name, unreviewed)
            self.assertNotEqual(unreviewed[key][0]["executable_review"]["status"], "approved")

    def test_asset_changed_hash_is_detected_against_fixture_bytes(self):
        asset = read_json("asset-lock.example.json")
        fixture_bytes = b"synthetic watchtower fixture"
        locked_hash = asset["files"][0]["sha256"]
        self.assertEqual(hashlib.sha256(fixture_bytes).hexdigest(), locked_hash)
        changed_hash = hashlib.sha256(fixture_bytes + b" changed").hexdigest()
        self.assertNotEqual(locked_hash, changed_hash)

    def test_workflow_preserves_primitive_fallback_and_evidence_boundaries(self):
        workflow = (SKILL / "references/godot-prototype-workflow.md").read_text()
        for phrase in (
            "Staged brief",
            "Primitive starter",
            "Optional asset replacement",
            "Acceptance",
            "Release handoff",
            "never silently substitute",
            "executable-content review",
            "engine adapter owns archive extraction bounds",
            "no owner defines a limit",
        ):
            self.assertIn(phrase, workflow)
        for evidence in ("static", "fixture", "native", "manual-input"):
            self.assertIn("`%s`" % evidence, workflow)
        self.assertIn("Windows", workflow)
        self.assertIn("cross-platform", workflow)

    def test_godot_mapping_references_single_four_switch_source(self):
        mapping = (SKILL / "references/godot-game-feel-mapping.md").read_text()
        self.assertIn("game-feel-four-switches.md", mapping)
        self.assertIn("parameter mapping only", mapping)
        self.assertNotIn("deadzone_normalized`:", mapping)
        self.assertNotIn("startup_seconds`:", mapping)

    def test_lock_reference_links_resolve(self):
        for name in ("godot-prototype-workflow.md", "godot-game-feel-mapping.md", "template-and-asset-locks.md"):
            document = SKILL / "references" / name
            for link in re.findall(r"\]\(([^)]+)\)", document.read_text()):
                if link.startswith("http"):
                    continue
                self.assertTrue((document.parent / link).resolve().is_file(), link)


if __name__ == "__main__":
    unittest.main()
