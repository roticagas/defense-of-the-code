import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import validate_skill as vs  # noqa: E402


class TestValidateSkill(unittest.TestCase):
    def test_detects_broken_markdown_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "references").mkdir()
            (root / "SKILL.md").write_text(
                "See [missing](./references/does-not-exist.md) and `[ignored](./nope.md)`.\n",
                encoding="utf-8",
            )
            issues = vs.check_markdown_links(root)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].check, "BROKEN_LINK")
            self.assertIn("does-not-exist.md", issues[0].detail)

    def test_detects_inventory_slot_overflow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = "\n".join(
                f"| Item {i} ([item-{i}.md](./references/items/item-{i}.md)) | `ELDER TITAN` | always |"
                for i in range(1, 8)
            )
            (root / "SKILL.md").write_text(rows + "\n", encoding="utf-8")
            issues = vs.check_inventory_slots(root, max_slots=6)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].check, "INVENTORY_SLOTS")

    def test_detects_cross_lane_hero_in_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_dir = root / "references" / "heroes" / "plan-squads"
            plan_dir.mkdir(parents=True)
            (plan_dir / "squad-4-rollout.md").write_text("## VIPER — Security Specialist\n", encoding="utf-8")
            scripts_dir = root / "scripts"
            scripts_dir.mkdir()
            (scripts_dir / "preflight_scan.py").write_text(
                'print("— assemble EARTHSHAKER / VIPER.")\n',
                encoding="utf-8",
            )
            issues = vs.check_cross_lane_refs(root)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0].check, "CROSS_LANE_HERO")
            self.assertIn("VIPER", issues[0].detail)

    def test_detects_missing_slash_command_and_anchor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "SKILL.md").write_text(
                "> **Explicit Activation Rule:** `/blueprint`, `/review`, `/doc`.\n",
                encoding="utf-8",
            )
            issues = vs.check_slash_commands(root)
            details = [issue.detail for issue in issues]
            self.assertTrue(any("/audit" in d for d in details))
            self.assertTrue(any("anchor not found" in d for d in details))

    def test_detects_invalid_hero_kit_and_latex_hygiene(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            squad_dir = root / "references" / "heroes" / "review-squads"
            squad_dir.mkdir(parents=True)
            (squad_dir / "squad-1-topology.md").write_text(
                "## EARTHSHAKER — Captain\n\n### Kit\n- **🔵 Active 1 — Fissure:** missing trigger.\n",
                encoding="utf-8",
            )
            (root / "SKILL.md").write_text("Flow A $\\rightarrow$ B for node $N$.\n", encoding="utf-8")
            kit_issues = vs.check_hero_kits(root)
            self.assertTrue(any("expected 1 Passive" in i.detail for i in kit_issues))
            self.assertTrue(any("missing '*trigger:'" in i.detail for i in kit_issues))
            hygiene_issues = vs.check_prompt_hygiene(root)
            self.assertEqual(len(hygiene_issues), 2)

    def test_real_repo_passes_all_checks(self) -> None:
        issues = vs.run_all_checks(REPO_ROOT)
        self.assertEqual(issues, [], f"Unexpected validation issues: {issues}")


if __name__ == "__main__":
    unittest.main()
