import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import preflight_scan as ps  # noqa: E402


class TestPreflightScan(unittest.TestCase):
    def test_split_words_camel_and_snake(self) -> None:
        self.assertEqual(ps.split_words("parse_modified_lines"), ["parse", "modified", "lines"])
        self.assertEqual(ps.split_words("calculateInvoiceTotalAmount"), ["calculate", "Invoice", "Total", "Amount"])
        self.assertEqual(ps.split_words("__init__"), ["init"])

    def test_is_test_file_patterns(self) -> None:
        self.assertTrue(ps.is_test_file(Path("tests/test_order.py")))
        self.assertTrue(ps.is_test_file(Path("src/OrderServiceSpec.scala")))
        self.assertTrue(ps.is_test_file(Path("src/OrderServiceSuite.scala")))
        self.assertTrue(ps.is_test_file(Path("src/app.spec.ts")))
        self.assertFalse(ps.is_test_file(Path("src/Latest.java")))
        self.assertFalse(ps.is_test_file(Path("src/Contest.java")))

    def test_format_line_ranges(self) -> None:
        self.assertEqual(ps.format_line_ranges(None), "all lines (new/explicit file)")
        self.assertEqual(ps.format_line_ranges(set()), "deletions only")
        self.assertEqual(ps.format_line_ranges({1, 2, 3, 7, 9, 10}), "L1-L3, L7, L9-L10")

    def test_scan_file_law3_and_law5(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            util_dir = Path(tmp) / "util"
            util_dir.mkdir()
            util_file = util_dir / "helper.py"
            util_file.write_text(
                "\n".join(
                    [
                        "from app.services.billing import charge",
                        "def compute_invoice_tax_summary_report_total():",
                        "    return 0",
                        "def get_order_total():",
                        "    return 1",
                    ]
                ),
                encoding="utf-8",
            )
            findings = ps.scan_file(util_file, None)
            self.assertEqual(len(findings), 2)
            self.assertIn("[LAW-3 VIOLATION]", findings[0])
            self.assertIn("[LAW-5 HINT]", findings[1])

    def test_scan_file_ignores_android_util_import(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            util_dir = Path(tmp) / "util"
            util_dir.mkdir()
            kt_file = util_dir / "UiHelper.kt"
            kt_file.write_text("import android.view.View\n", encoding="utf-8")
            self.assertEqual(ps.scan_file(kt_file, None), [])

    def test_extract_dominator_tokens_filters_short_noise(self) -> None:
        ledger = "\n".join(
            [
                "- **Dominator Gatekeeper:** `AuthActionBuilder` and `app/security/JwtFilter.scala` protect `api` `v1`.",
                "- **Other line:** `IgnoredService`",
            ]
        )
        tokens = ps.extract_dominator_tokens(ledger)
        self.assertIn("authactionbuilder", tokens)
        self.assertIn("app/security/jwtfilter.scala", tokens)
        self.assertNotIn("api", tokens)
        self.assertNotIn("v1", tokens)
        self.assertNotIn("ignoredservice", tokens)

    def test_scan_invariants_ledger_recommends_mid_lane_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "system-invariants.md"
            ledger.write_text(
                "- **Dominator Gatekeeper:** `app/security/AuthFilter.scala`\n",
                encoding="utf-8",
            )
            signals = ps.scan_invariants_ledger([Path("app/security/AuthFilter.scala")], ledger_path=ledger)
            joined = "\n".join(signals)
            self.assertIn("[INVARIANTS LEDGER]", joined)
            self.assertIn("[DOMINATOR TOUCHED]", joined)
            self.assertIn("TEMPLAR ASSASSIN", joined)
            self.assertNotIn("VIPER", joined)

    def test_scan_repo_standards_discovers_known_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(ps.scan_repo_standards(root), [])

            (root / "REVIEW.md").write_text("# Review\n", encoding="utf-8")
            (root / ".github").mkdir()
            (root / ".github" / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")

            signals = ps.scan_repo_standards(root)
            self.assertEqual(len(signals), 1)
            self.assertIn("[REPO STANDARDS]", signals[0])
            self.assertIn("REVIEW.md", signals[0])
            self.assertIn(".github/CONTRIBUTING.md", signals[0])
            self.assertNotIn("CODING_STANDARDS.md", signals[0])

    def test_scan_version_hazards(self) -> None:
        signals = ps.scan_version_hazards(
            [Path("app/controllers/v1/OrderController.scala"), Path("app/security/JwtFilter.scala")]
        )
        self.assertEqual(len(signals), 1)
        self.assertIn("[CROSS-VERSION HAZARD SIGNAL]", signals[0])

    def test_scan_supply_chain_signals(self) -> None:
        files = [
            Path("src/app.py"),
            Path("package-lock.json"),
            Path(".github/workflows/ci.yml"),
            Path(".env.example"),
            Path(".env.production"),
        ]
        signals = ps.scan_supply_chain_signals(files)
        self.assertEqual(len(signals), 1)
        self.assertIn("[SUPPLY CHAIN / INFRA SIGNAL]", signals[0])
        self.assertIn("package-lock.json", signals[0])
        self.assertIn(".github/workflows/ci.yml", signals[0])
        self.assertIn(".env.production", signals[0])
        self.assertNotIn(".env.example", signals[0])

    def test_scan_diff_shape_triggers_on_large_or_multi_new_files(self) -> None:
        targets = [Path(f"src/mod_{i}.py") for i in range(6)]
        changed = {p: (None if i < 3 else {1, 2}) for i, p in enumerate(targets)}
        ctx = ps.ScanContext(targets, changed, "HEAD", "working tree (HEAD)", False)
        signals = ps.scan_diff_shape(ctx, total_changed=120)
        self.assertEqual(len(signals), 1)
        self.assertIn("[DIFF SHAPE / AI-WAVE SIGNAL]", signals[0])
        self.assertIn("3 new/full", signals[0])

    def test_scan_diff_shape_skips_whole_repo_and_small_diffs(self) -> None:
        targets = [Path("src/a.py"), Path("src/b.py")]
        ctx_small = ps.ScanContext(targets, {p: {1, 2} for p in targets}, "HEAD", "working tree", False)
        ctx_whole = ps.ScanContext(targets, {p: None for p in targets}, "HEAD", "whole-repo", True)
        self.assertEqual(ps.scan_diff_shape(ctx_small, total_changed=20), [])
        self.assertEqual(ps.scan_diff_shape(ctx_whole, total_changed=900), [])


if __name__ == "__main__":
    unittest.main()
