# -*- coding: utf-8 -*-
"""完整发布 bundle 构建/校验脚本测试。"""
import importlib.util
import json
import os
import shutil
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BUILDER = _load("build_complete_bundle", "scripts/build_complete_bundle.py")
VALIDATOR = _load("validate_complete_bundle", "scripts/validate_complete_bundle.py")


def _make_fake_bundle(base):
    b = os.path.join(base, "TEST-1-bundle")
    os.makedirs(b, exist_ok=True)
    for rel in VALIDATOR.REQUIRED_FILES:
        if rel in ("RELEASE_MANIFEST.json", "SHA256SUMS.txt"):
            continue
        p = os.path.join(b, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write("x\n")
    for name in VALIDATOR.GATES:
        p = os.path.join(b, "contributor", "ci", name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write("rem test\n")
    for rel in ("tool/arch_quality-1.0.0-py3-none-any.whl",
                "tool/arch_quality-1.0.0.tar.gz",
                "tool/arch_quality_opencode-1.0.0-py3-none-any.whl"):
        p = os.path.join(b, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(b"fake")
    with open(os.path.join(b, "RELEASE_NOTES-TEST-1.md"), "w", encoding="utf-8") as f:
        f.write("notes\n")
    manifest = {
        "release": "TEST-1",
        "status": "released",
        "bundle": {
            "format": "complete-bundle",
            "training_version": "1.1",
            "components": {
                "ci": {
                    "path": "ci/",
                    "training_workshop": "capabilities/04-培训包/workshop-04-CI门禁与流水线.md",
                },
                "contributor_ci": {"path": "contributor/ci/"},
            },
        },
    }
    with open(os.path.join(b, "RELEASE_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    with open(os.path.join(b, "SHA256SUMS.txt"), "w", encoding="utf-8") as f:
        f.write(BUILDER._sha256sums(b))
    return b


class TestCompleteBundle(unittest.TestCase):
    def test_builder_rejects_missing_standard_package(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError):
                BUILDER.build(release="TEST-1", standard_dir=os.path.join(d, "nope"),
                              tool_dir=d, out=os.path.join(d, "out"),
                              zip_path=os.path.join(d, "x.zip"), no_zip=True,
                              skip_validation_outputs=True)

    def test_validator_missing_bundle(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(VALIDATOR.validate(os.path.join(d, "missing"), skip_zip=True), 1)

    def test_validator_fake_bundle_passes_and_detects_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            b = _make_fake_bundle(d)
            self.assertEqual(VALIDATOR.validate(b, skip_zip=True), 0)
            target = os.path.join(b, "ci", "README.md")
            with open(target, "a", encoding="utf-8") as f:
                f.write("tampered\n")
            self.assertEqual(VALIDATOR.validate(b, skip_zip=True), 1)

    def test_manifest_meta_model_files_exist(self):
        import json
        manifest_path = os.path.join(ROOT, "docs", "zh", "标准发布", "RELEASE_MANIFEST.json")
        with open(manifest_path, encoding="utf-8-sig") as f:
            m = json.load(f)
        meta = m.get("meta_model") or {}
        files = meta.get("files") or {}
        self.assertEqual(set(files), {"draft", "usage", "registry", "schema"})
        for rel in files.values():
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), rel)

    def test_real_bundle_if_present(self):
        b = os.path.join(ROOT, "dist", "ARCHQ-2027.1.2-bundle")
        if not os.path.isdir(b):
            self.skipTest("ARCHQ-2027.1.2-bundle not built")
        self.assertEqual(VALIDATOR.validate(b, skip_zip=True), 0)


if __name__ == "__main__":
    unittest.main()
