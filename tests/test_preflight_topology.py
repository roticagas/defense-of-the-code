import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import preflight_scan as ps  # noqa: E402


class TestPreflightTopology(unittest.TestCase):
    def test_harness_regex_avoids_domain_base_false_positives(self) -> None:
        for name in (
            "conftest.py",
            "spec_helper.rb",
            "base_test.py",
            "test_helper.py",
            "test_fixtures.py",
            "BaseTest.java",
            "AbstractBaseTest.kt",
            "IntegrationTestBase.java",
            "OrderTestHelper.java",
            "ApiSpecHelper.scala",
        ):
            self.assertTrue(ps.is_test_harness_file(Path(name)), f"Expected harness match for {name}")

        for name in (
            "DatabaseTest.java",
            "FirebaseTest.kt",
            "CodebaseTest.scala",
            "CoinbaseTest.java",
            "test_small.py",
            "OrderServiceSpec.scala",
        ):
            self.assertFalse(ps.is_test_harness_file(Path(name)), f"Unexpected harness match for {name}")

    def test_scan_test_topology_signals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests_dir = root / "tests"
            tests_dir.mkdir()

            big_test = tests_dir / "test_order_service.py"
            big_test.write_text("\n".join(f"def test_case_{i}(): pass" for i in range(420)), encoding="utf-8")
            small_test = tests_dir / "test_small.py"
            small_test.write_text("def test_ok(): pass\n", encoding="utf-8")
            harness = tests_dir / "conftest.py"
            harness.write_text("import pytest\n", encoding="utf-8")
            java_harness = root / "OrderTestHelper.java"
            java_harness.write_text("class OrderTestHelper {}\n", encoding="utf-8")

            # 1. Surgical edit (< 40 lines) on existing oversized test file stays quiet (DOOM Rule 6)
            ctx_surgical = ps.ScanContext([big_test], {big_test: {1, 2}}, "HEAD", "working tree", False)
            self.assertEqual(ps.scan_test_topology(ctx_surgical), [])

            # 2. Substantial growth (>= 40 lines) on oversized test file triggers EARTHSHAKER
            ctx_growing = ps.ScanContext(
                [big_test], {big_test: set(range(1, 45))}, "HEAD", "working tree", False
            )
            growing_signals = ps.scan_test_topology(ctx_growing)
            self.assertEqual(len(growing_signals), 1)
            self.assertIn("[TEST TOPOLOGY HINT]", growing_signals[0])
            self.assertIn("EARTHSHAKER", growing_signals[0])

            # 3. New/full oversized test file + modified shared harness trigger both heroes
            ctx_new_and_harness = ps.ScanContext(
                [big_test, small_test, harness, java_harness],
                {big_test: None, small_test: None, harness: {1}, java_harness: {1}},
                "HEAD",
                "working tree",
                False,
            )
            signals = ps.scan_test_topology(ctx_new_and_harness)
            self.assertEqual(len(signals), 3)
            self.assertTrue(any("EARTHSHAKER" in s for s in signals))
            self.assertEqual(sum(1 for s in signals if "ARC WARDEN" in s), 2)

            # 4. Whole-repo audit skips harness-modified signal but keeps oversized test files
            ctx_all = ps.ScanContext(
                [big_test, harness], {big_test: None, harness: None}, "HEAD", "whole-repo audit", True
            )
            all_signals = ps.scan_test_topology(ctx_all)
            self.assertEqual(len(all_signals), 1)
            self.assertIn("EARTHSHAKER", all_signals[0])

    def test_scan_test_topology_caps_at_five_signals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tests_dir = Path(tmp) / "tests"
            tests_dir.mkdir()
            files = []
            for idx in range(7):
                p = tests_dir / f"test_big_{idx}.py"
                p.write_text("\n".join(f"def test_{i}(): pass" for i in range(410)), encoding="utf-8")
                files.append(p)
            ctx = ps.ScanContext(files, {p: None for p in files}, "HEAD", "whole-repo audit", True)
            signals = ps.scan_test_topology(ctx)
            self.assertEqual(len(signals), 6)
            self.assertIn("+2 more", signals[-1])


if __name__ == "__main__":
    unittest.main()
