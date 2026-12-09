import argparse
import os
import subprocess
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

        root_v1_signals = ps.scan_version_hazards([Path("v1/routes.py"), Path("auth/guard.py")])
        self.assertEqual(len(root_v1_signals), 1)
        self.assertIn("[CROSS-VERSION HAZARD SIGNAL]", root_v1_signals[0])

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

    def test_base_includes_uncommitted_edits_and_scopes_paths(self) -> None:
        old_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            try:
                os.chdir(repo)
                subprocess.run(["git", "init", "-b", "main"], check=True, capture_output=True)
                subprocess.run(["git", "config", "user.email", "test@example.com"], check=True)
                subprocess.run(["git", "config", "user.name", "Test"], check=True)

                (repo / "controllers").mkdir()
                (repo / "services").mkdir()
                (repo / "controllers" / "kept.py").write_text("x = 1\n", encoding="utf-8")
                (repo / "controllers" / "auth.py").write_text("a = 1\nb = 2\n", encoding="utf-8")
                (repo / "services" / "order.py").write_text("s = 1\n", encoding="utf-8")
                subprocess.run(["git", "add", "."], check=True)
                subprocess.run(["git", "commit", "-m", "init"], check=True, capture_output=True)

                subprocess.run(["git", "checkout", "-b", "feat"], check=True, capture_output=True)
                (repo / "controllers" / "auth.py").write_text("a = 10\nb = 2\n", encoding="utf-8")
                subprocess.run(["git", "commit", "-am", "edit auth"], check=True, capture_output=True)

                # Uncommitted working-tree edit on services/order.py + extra line on controllers/auth.py
                (repo / "controllers" / "auth.py").write_text("a = 10\nb = 2\nc = 30\n", encoding="utf-8")
                (repo / "services" / "order.py").write_text("s = 1\ns2 = 2\n", encoding="utf-8")

                # 1. --base main without path filter includes committed + uncommitted edits
                ctx_base = ps.resolve_scan_context(
                    argparse.Namespace(files=[], base_ref="main", scan_all=False, dump_diff=None)
                )
                self.assertEqual(ctx_base.targets, [Path("controllers/auth.py"), Path("services/order.py")])
                self.assertEqual(ctx_base.changed_lines[Path("controllers/auth.py")], {1, 3})
                self.assertEqual(ctx_base.changed_lines[Path("services/order.py")], {2})
                self.assertIn("includes uncommitted edits", ctx_base.mode_label)

                # 2. --base main controllers/ scopes strictly to changed files under controllers/
                ctx_scoped = ps.resolve_scan_context(
                    argparse.Namespace(files=["controllers"], base_ref="main", scan_all=False, dump_diff=None)
                )
                self.assertEqual(ctx_scoped.targets, [Path("controllers/auth.py")])
                self.assertEqual(ctx_scoped.changed_lines[Path("controllers/auth.py")], {1, 3})
                self.assertNotIn("services/order.py", ctx_scoped.mode_label)

                # 3. controllers/ without flags scopes to dirty working-tree lines when dirty
                ctx_dirty_dir = ps.resolve_scan_context(
                    argparse.Namespace(files=["controllers"], base_ref=None, scan_all=False, dump_diff=None)
                )
                self.assertFalse(ctx_dirty_dir.is_whole_repo)
                self.assertEqual(ctx_dirty_dir.targets, [Path("controllers/auth.py")])
                self.assertEqual(ctx_dirty_dir.changed_lines[Path("controllers/auth.py")], {3})

                # 3b. Explicit dirty file + explicit clean file keeps both targets
                ctx_mixed_files = ps.resolve_scan_context(
                    argparse.Namespace(
                        files=["controllers/auth.py", "controllers/kept.py"],
                        base_ref=None,
                        scan_all=False,
                        dump_diff=None,
                    )
                )
                self.assertEqual(
                    ctx_mixed_files.targets,
                    [Path("controllers/auth.py"), Path("controllers/kept.py")],
                )
                self.assertEqual(ctx_mixed_files.changed_lines[Path("controllers/auth.py")], {3})
                self.assertIsNone(ctx_mixed_files.changed_lines[Path("controllers/kept.py")])

                # 4. --all controllers/ scans every file in controllers/ even when dirty
                ctx_audit_dir = ps.resolve_scan_context(
                    argparse.Namespace(files=["controllers"], base_ref=None, scan_all=True, dump_diff=None)
                )
                self.assertTrue(ctx_audit_dir.is_whole_repo)
                self.assertEqual(
                    set(ctx_audit_dir.targets),
                    {Path("controllers/auth.py"), Path("controllers/kept.py")},
                )

                # 5. Clean directory without flags falls back to full explicit scan
                subprocess.run(["git", "checkout", "--", "."], check=True)
                ctx_clean_dir = ps.resolve_scan_context(
                    argparse.Namespace(files=["controllers"], base_ref=None, scan_all=False, dump_diff=None)
                )
                self.assertTrue(ctx_clean_dir.is_whole_repo)
                self.assertEqual(
                    set(ctx_clean_dir.targets),
                    {Path("controllers/auth.py"), Path("controllers/kept.py")},
                )
            finally:
                os.chdir(old_cwd)

    def test_scan_specs_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            specs_dir = Path(tmp) / ".dotc" / "specs"
            self.assertEqual(ps.scan_specs_ledger(specs_dir), [])
            specs_dir.mkdir(parents=True)
            (specs_dir / "webhook-retry.md").write_text("# Spec\n", encoding="utf-8")
            signals = ps.scan_specs_ledger(specs_dir)
            self.assertEqual(len(signals), 1)
            self.assertIn("[SPECS LEDGER]", signals[0])
            self.assertIn("webhook-retry.md", signals[0])
            self.assertIn("RUBICK", signals[0])

    def test_scan_file_swallowed_exceptions_and_test_skip_markers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src_file = Path(tmp) / "worker.py"
            src_file.write_text(
                "\n".join(
                    [
                        "try:",
                        "    do_work()",
                        "except Exception: pass",
                        "try:",
                        "    do_multiline()",
                        "except RuntimeError:",
                        "    pass",
                        "try:",
                        "    do_other()",
                        "except ValueError as err:",
                        "    raise RuntimeError(err)",
                    ]
                ),
                encoding="utf-8",
            )
            findings = ps.scan_file(src_file, {3, 6, 10})
            self.assertEqual(len(findings), 2)
            self.assertIn("[FAULT HINT]", findings[0])
            self.assertIn("worker.py:3", findings[0])
            self.assertIn("worker.py:6", findings[1])
            self.assertIn("WRAITH KING", findings[0])

            js_file = Path(tmp) / "client.ts"
            js_file.write_text("fetch('/x').catch(() => {})\n", encoding="utf-8")
            js_findings = ps.scan_file(js_file, {1})
            self.assertEqual(len(js_findings), 1)
            self.assertIn("[FAULT HINT]", js_findings[0])

            test_file = Path(tmp) / "test_worker.py"
            test_file.write_text(
                "\n".join(
                    [
                        "@pytest.mark.skip(reason='flaky')",
                        "def test_ok():",
                        "    sample = '@pytest.mark.skip(reason=\"fixture\")'",
                        "    assert sample",
                    ]
                ),
                encoding="utf-8",
            )
            self.assertEqual(ps.scan_file(test_file, None), [])
            skip_findings = ps.scan_file(test_file, {1, 3})
            self.assertEqual(len(skip_findings), 1)
            self.assertIn("test_worker.py:1", skip_findings[0])
            self.assertIn("[TEST INTEGRITY HINT]", skip_findings[0])

    def test_scan_blast_radius_flags_heavily_referenced_modified_func(self) -> None:
        old_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            try:
                os.chdir(repo)
                subprocess.run(["git", "init", "-b", "main"], check=True, capture_output=True)
                subprocess.run(["git", "config", "user.email", "test@example.com"], check=True)
                subprocess.run(["git", "config", "user.name", "Test"], check=True)

                (repo / "core.py").write_text("def compute_bill(amount):\n    return amount\n", encoding="utf-8")
                (repo / "a.py").write_text("from core import compute_bill\ncompute_bill(1)\n", encoding="utf-8")
                (repo / "b.py").write_text("from core import compute_bill\ncompute_bill(2)\n", encoding="utf-8")
                subprocess.run(["git", "add", "."], check=True)
                subprocess.run(["git", "commit", "-m", "init"], check=True, capture_output=True)

                (repo / "core.py").write_text(
                    "def compute_bill(amount, tax=0):\n    return amount + tax\n", encoding="utf-8"
                )
                ctx = ps.ScanContext([Path("core.py")], {Path("core.py"): {1}}, "HEAD", "working tree", False)
                signals = ps.scan_blast_radius(ctx)
                self.assertEqual(len(signals), 1)
                self.assertIn("[BLAST RADIUS HINT]", signals[0])
                self.assertIn("compute_bill", signals[0])
                self.assertIn("BREWMASTER", signals[0])
            finally:
                os.chdir(old_cwd)

    def test_extract_func_name_and_subdirectory_diff(self) -> None:
        self.assertEqual(ps.extract_func_name("def run():", min_length=4), None)
        self.assertEqual(ps.extract_func_name("def __init__(self):"), None)
        self.assertEqual(ps.extract_func_name("def test_alpha():"), None)
        self.assertEqual(ps.extract_func_name("def compute_bill(x):", min_length=4), "compute_bill")

        old_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            try:
                os.chdir(repo)
                subprocess.run(["git", "init", "-b", "main"], check=True, capture_output=True)
                subprocess.run(["git", "config", "user.email", "test@example.com"], check=True)
                subprocess.run(["git", "config", "user.name", "Test"], check=True)

                (repo / "sub").mkdir()
                (repo / "sub" / "mod.py").write_text("a = 1\n", encoding="utf-8")
                subprocess.run(["git", "add", "."], check=True)
                subprocess.run(["git", "commit", "-m", "init"], check=True, capture_output=True)

                (repo / "sub" / "mod.py").write_text("a = 1\nb = 2\n", encoding="utf-8")
                os.chdir(repo / "sub")
                targets, changed, _, _ = ps.collect_changed_targets(None)
                self.assertEqual(targets, [Path("mod.py")])
                self.assertEqual(changed[Path("mod.py")], {2})
            finally:
                os.chdir(old_cwd)


if __name__ == "__main__":
    unittest.main()
