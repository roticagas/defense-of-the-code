#!/usr/bin/env python3
"""
Repository consistency validator for Defense of the Code:
1. Verifies all relative markdown links resolve to existing files.
2. Verifies squad count, hero count, zero-overlap across lanes, and sync with SKILL.md / plugin.json / README.md.
3. Verifies item table parity between SKILL.md, references/items/, and commander files.
4. Enforces the 6-slot per-lane inventory cap (excluding slot-free items like AGHANIM'S SHARD).
5. Guards against cross-lane hero recommendations in Mid-Lane scripts (e.g., Top-Lane VIPER in preflight_scan.py).
6. Verifies slash-command parity across SKILL.md sections.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import re
import sys
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
FENCED_BLOCK_RE = re.compile(r"```.*?```", re.DOTALL)
HERO_HEADER_RE = re.compile(r"^##\s+([A-Z][A-Z\s'-]+?)\s+—", re.MULTILINE)
ITEM_ROW_RE = re.compile(r"^\|\s*[^|]*\(\./references/items/([a-z0-9-]+\.md)\)\s*([^|]*)\|\s*([^|]+)\|", re.MULTILINE)

COMMANDER_FILES = {
    "ELDER TITAN": ("top", "references/commanders/plan-elder-titan.md"),
    "ANCIENT APPARITION": ("top", "references/commanders/plan-ancient-apparition.md"),
    "ORACLE": ("mid", "references/commanders/review-oracle.md"),
    "DOOM": ("mid", "references/commanders/review-doom.md"),
    "INVOKER": ("bot", "references/commanders/doc-invoker.md"),
    "SILENCER": ("bot", "references/commanders/doc-silencer.md"),
}

LANE_DIRS = {
    "top": "plan-squads",
    "mid": "review-squads",
    "bot": "doc-squads",
}

EXPECTED_LANE_COMMANDS = ("/blueprint", "/review", "/doc", "/audit")


@dataclass(frozen=True)
class ValidationIssue:
    check: str
    file_path: str
    detail: str


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    issues = run_all_checks(root)
    if issues:
        print(f"=== Skill Validation FAILED ({len(issues)} issue(s)) ===")
        for issue in issues:
            print(f" - [{issue.check}] {issue.file_path}: {issue.detail}")
        sys.exit(1)
    print("=== Skill Validation PASSED (0 issues) ===")


def run_all_checks(root: Path) -> list[ValidationIssue]:
    return [
        *check_markdown_links(root),
        *check_hero_counts(root),
        *check_item_ownership(root),
        *check_inventory_slots(root),
        *check_cross_lane_refs(root),
        *check_slash_commands(root),
        *check_hero_kits(root),
        *check_prompt_hygiene(root),
    ]


def check_markdown_links(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    md_files = [
        p
        for p in [root / "SKILL.md", root / "README.md", root / "README.th.md", *sorted((root / "references").rglob("*.md"))]
        if p.is_file()
    ]
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        cleaned = INLINE_CODE_RE.sub("", FENCED_BLOCK_RE.sub("", text))
        for raw_target in LINK_RE.findall(cleaned):
            target = raw_target.strip()
            if target.startswith(("http://", "https://", "mailto:", "file://", "#")):
                continue
            rel_target = target.split("#", 1)[0]
            if not rel_target:
                continue
            resolved = (md_path.parent / rel_target).resolve()
            if not resolved.exists():
                issues.append(
                    ValidationIssue(
                        "BROKEN_LINK",
                        str(md_path.relative_to(root)),
                        f"Broken relative link '{target}'",
                    )
                )
    return issues


def check_hero_counts(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    heroes_by_lane = collect_heroes_by_lane(root)
    squad_files = sorted((root / "references" / "heroes").glob("*-squads/squad-*.md"))

    seen: dict[str, str] = {}
    for lane, names in heroes_by_lane.items():
        for name in names:
            if name in seen:
                issues.append(
                    ValidationIssue(
                        "HERO_COUNT",
                        "references/heroes/",
                        f"Hero '{name}' overlaps between {seen[name]} and {lane}",
                    )
                )
            seen[name] = lane

    total_heroes = sum(len(names) for names in heroes_by_lane.values()) + len(COMMANDER_FILES)
    total_squads = len(squad_files)

    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
    if f"{total_heroes}-hero" not in skill_text or f"{total_heroes} unique heroes across {total_squads} squads" not in skill_text:
        issues.append(
            ValidationIssue(
                "HERO_COUNT",
                "SKILL.md",
                f"Expected {total_heroes} heroes and {total_squads} squads to match actual files",
            )
        )

    plugin_data = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
    if f"{total_heroes} unique heroes across {total_squads} specialist squads" not in plugin_data.get("description", ""):
        issues.append(
            ValidationIssue(
                "HERO_COUNT",
                "plugin.json",
                f"Description count out of sync (actual: {total_heroes} heroes, {total_squads} squads)",
            )
        )

    readme_text = (root / "README.md").read_text(encoding="utf-8")
    if f"`{total_squads} Squads`, `{total_heroes} Heroes`" not in readme_text:
        issues.append(
            ValidationIssue(
                "HERO_COUNT",
                "README.md",
                f"Roster header count out of sync (actual: {total_squads} squads, {total_heroes} heroes)",
            )
        )

    return issues


def check_item_ownership(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
    rows = parse_item_rows(skill_text)

    actual_items = {p.name for p in (root / "references" / "items").glob("*.md")}
    listed_items = {item_file for item_file, _, _ in rows}

    for missing in sorted(actual_items - listed_items):
        issues.append(ValidationIssue("ITEM_OWNER", "SKILL.md", f"Item '{missing}' missing from SKILL.md table"))
    for extra in sorted(listed_items - actual_items):
        issues.append(ValidationIssue("ITEM_OWNER", "SKILL.md", f"Item '{extra}' listed in SKILL.md does not exist"))

    for item_file, _, buyers_cell in rows:
        for buyer in extract_buyer_commanders(buyers_cell):
            _, cmd_rel = COMMANDER_FILES[buyer]
            cmd_text = (root / cmd_rel).read_text(encoding="utf-8")
            if item_file not in cmd_text:
                issues.append(
                    ValidationIssue(
                        "ITEM_OWNER",
                        cmd_rel,
                        f"SKILL.md lists {buyer} as buyer of '{item_file}', but {cmd_rel} never references it",
                    )
                )
    return issues


def check_inventory_slots(root: Path, max_slots: int = 6) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
    lane_items: dict[str, set[str]] = {"top": set(), "mid": set(), "bot": set()}

    for item_file, note, buyers_cell in parse_item_rows(skill_text):
        if "slot-free" in note.lower():
            continue
        for buyer in extract_buyer_commanders(buyers_cell):
            lane, _ = COMMANDER_FILES[buyer]
            lane_items[lane].add(item_file)

    for lane, items in lane_items.items():
        if len(items) > max_slots:
            issues.append(
                ValidationIssue(
                    "INVENTORY_SLOTS",
                    "SKILL.md",
                    f"{lane.title()} Lane carries {len(items)}/{max_slots} slotted items: {sorted(items)}",
                )
            )
    return issues


def check_cross_lane_refs(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    preflight_path = root / "scripts" / "preflight_scan.py"
    if not preflight_path.is_file():
        return issues

    heroes_by_lane = collect_heroes_by_lane(root)
    non_mid_heroes = heroes_by_lane["top"] | heroes_by_lane["bot"]
    text = preflight_path.read_text(encoding="utf-8")

    for line_no, line in enumerate(text.splitlines(), start=1):
        if "assemble" not in line.lower():
            continue
        for hero in sorted(non_mid_heroes):
            if re.search(rf"\b{re.escape(hero)}\b", line):
                issues.append(
                    ValidationIssue(
                        "CROSS_LANE_HERO",
                        f"scripts/preflight_scan.py:{line_no}",
                        f"Mid-Lane scanner recommends non-Mid hero '{hero}'",
                    )
                )
    return issues


def check_slash_commands(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")

    activation_match = re.search(r"^\>\s+\*\*Explicit Activation Rule:\*\*.*$", skill_text, re.MULTILINE)
    if not activation_match:
        issues.append(ValidationIssue("SLASH_CMD", "SKILL.md", "Explicit Activation Rule anchor not found"))
    else:
        line = activation_match.group(0)
        for cmd in EXPECTED_LANE_COMMANDS:
            if cmd not in line:
                issues.append(
                    ValidationIssue("SLASH_CMD", "SKILL.md", f"Explicit Activation Rule missing '{cmd}'")
                )

    routing_match = re.search(r"An explicit lane command \([^)]+\)", skill_text)
    if not routing_match:
        issues.append(ValidationIssue("SLASH_CMD", "SKILL.md", "Lane Routing explicit command anchor not found"))
    else:
        snippet = routing_match.group(0)
        for cmd in EXPECTED_LANE_COMMANDS:
            if cmd not in snippet:
                issues.append(
                    ValidationIssue("SLASH_CMD", "SKILL.md", f"Lane Routing explicit command list missing '{cmd}'")
                )

    return issues


def check_hero_kits(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    squad_files = sorted((root / "references" / "heroes").glob("*-squads/squad-*.md"))
    for squad_file in squad_files:
        text = squad_file.read_text(encoding="utf-8")
        matches = list(HERO_HEADER_RE.finditer(text))
        for idx, match in enumerate(matches):
            hero_name = match.group(1).strip()
            start = match.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
            section = text[start:end]
            if "### Kit" not in section:
                continue
            rel_path = str(squad_file.relative_to(root))
            passives = re.findall(r"^- \*\*🟢 Passive\b", section, re.MULTILINE)
            actives = re.findall(r"^- \*\*🔵 Active\b.*$", section, re.MULTILINE)
            ultimates = re.findall(r"^- \*\*🟣 Ultimate\b.*$", section, re.MULTILINE)
            if len(passives) != 1:
                issues.append(ValidationIssue("HERO_KIT", rel_path, f"{hero_name}: expected 1 Passive, found {len(passives)}"))
            if not 1 <= len(actives) <= 3:
                issues.append(ValidationIssue("HERO_KIT", rel_path, f"{hero_name}: expected 1–3 Actives, found {len(actives)}"))
            if len(ultimates) > 1:
                issues.append(ValidationIssue("HERO_KIT", rel_path, f"{hero_name}: expected 0–1 Ultimate, found {len(ultimates)}"))
            for line in actives + ultimates:
                if "*trigger:" not in line:
                    issues.append(ValidationIssue("HERO_KIT", rel_path, f"{hero_name}: Active/Ultimate missing '*trigger:' clause"))
    return issues


def check_prompt_hygiene(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    md_files = [
        p
        for p in [root / "SKILL.md", root / "README.md", root / "README.th.md", *sorted((root / "references").rglob("*.md"))]
        if p.is_file()
    ]
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        cleaned = INLINE_CODE_RE.sub("", FENCED_BLOCK_RE.sub("", text))
        rel_path = str(md_path.relative_to(root))
        if "$\\rightarrow$" in cleaned:
            issues.append(ValidationIssue("PROMPT_HYGIENE", rel_path, "Use Unicode '→' instead of LaTeX '$\\rightarrow$'"))
        if "$N$" in cleaned:
            issues.append(ValidationIssue("PROMPT_HYGIENE", rel_path, "Use backticked '`N`' instead of LaTeX '$N$'"))
    return issues


def collect_heroes_by_lane(root: Path) -> dict[str, set[str]]:
    result: dict[str, set[str]] = {"top": set(), "mid": set(), "bot": set()}
    for lane, folder in LANE_DIRS.items():
        for squad_file in sorted((root / "references" / "heroes" / folder).glob("squad-*.md")):
            text = squad_file.read_text(encoding="utf-8")
            for name in HERO_HEADER_RE.findall(text):
                result[lane].add(name.strip())
    return result


def parse_item_rows(skill_text: str) -> list[tuple[str, str, str]]:
    return [(m.group(1), m.group(2), m.group(3)) for m in ITEM_ROW_RE.finditer(skill_text)]


def extract_buyer_commanders(buyers_cell: str) -> list[str]:
    buyers: list[str] = []
    for segment in buyers_cell.split(","):
        head = segment.split("→", 1)[0]
        for token in re.findall(r"`([^`]+)`", head):
            if token in COMMANDER_FILES and token not in buyers:
                buyers.append(token)
    return buyers


if __name__ == "__main__":
    main()
