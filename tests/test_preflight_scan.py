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

    def test_scan_version_hazards(self) -> None:
        signals = ps.scan_version_hazards(
            [Path("app/controllers/v1/OrderController.scala"), Path("app/security/JwtFilter.scala")]
        )
        self.assertEqual(len(signals), 1)
        self.assertIn("[CROSS-VERSION HAZARD SIGNAL]", signals[0])


if __name__ == "__main__":
    unittest.main()
