#!/usr/bin/env python3
"""
Preflight scanner for ORACLE & EARTHSHAKER:
1. Detects tracked (staged/unstaged) and untracked changed files. Supports --base <ref> for branch/PR diffs,
   and automatically falls back to the latest commit (HEAD~1..HEAD) if the working tree is clean.
2. Optionally dumps a unified diff snapshot (--dump-diff <path>) so read-only subagents can inspect exact changes.
3. Detects Leaf-Node Utility files importing from domain/service/db layers (Law 3: Fan-Out > 0).
4. Flags verbose function/method names on newly added/modified lines as soft hints (Law 5: ~2-3 lexeme guideline),
   automatically skipping unit test files and test_* methods.

Note: --base diffs from merge-base(<base>, HEAD) directly against the working tree, so both
committed branch changes and uncommitted local edits (plus untracked files) are included;
pass optional target paths alongside --base (or working-tree mode) to scope layer-by-layer reviews.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import re
import subprocess
import sys
from pathlib import Path

FUNC_PATTERN = re.compile(
    r"^\s*(?:"
    # Keyword declarations: Python def, JS/TS function, Go/Swift func (incl. receivers), Kotlin fun, Rust fn
    r"(?:(?:export|default|pub(?:\([^)]*\))?|async|suspend|override|open|inline|unsafe|const|static"
    r"|private|public|protected|internal)\s+)*"
    r"(?:def|function\*?|func|fun|fn)\s+(?:\([^)]*\)\s*)?(?:<[^>]*>\s*)?(?:[A-Za-z_][\w.]*\.)?"
    r"([a-zA-Z_][a-zA-Z0-9_]*)\s*[<(]"
    r"|"
    # Modifier-prefixed methods: Java, C#, Dart, TS classes
    r"(?:(?:public|private|protected|internal|static|final|override|virtual|synchronized|async|abstract)\s+)+"
    r"(?:[a-zA-Z_][a-zA-Z0-9_<>,.\[\]?]*\s+)?([a-zA-Z_][a-zA-Z0-9_]*)\s*\("
    r"|"
    # Arrow functions: JS/TS
    r"(?:export\s+)?(?:const|let|var)\s+([a-zA-Z_$][\w$]*)\s*=\s*(?:async\s+)?"
    r"(?:\([^)]*\)|[a-zA-Z_$][\w$]*)\s*(?::\s*[^=]+)?=>"
    r"|"
    # Unmodified typed methods: `void` or PascalCase return type (Java package-private, Dart, C#)
    r"(?:void|[A-Z]\w*(?:<[^>]*>)?\??)\s+([a-z_][a-zA-Z0-9_]*)\s*\("
    r")"
)

IGNORED_KEYWORDS = {
    "if", "for", "while", "switch", "catch", "return", "super", "this", "new",
    "sizeof", "typeof", "delete", "await", "yield",
}
IGNORED_PREFIXES = {"get", "set", "is", "has", "can", "should", "on", "to", "from"}

FORBIDDEN_UTIL_IMPORTS = re.compile(
    # Android framework imports (e.g. `android.view.View`) are platform APIs, not domain layers.
    r"^(?!\s*import\s+androidx?\.)"
    r"(?:\s*(?:import|from|#include)\b|.*\brequire\s*\(|.*\bimport\s*\().*"
    r"(?:^|[/._\s\"'])(?:services?|controllers?|repositor(?:y|ies)|daos?|stores?|blocs?|views?|handlers?|usecases?)(?:$|[/._\s\"';])",
    re.IGNORECASE,
)

# Case-sensitive on purpose: `FooTest.java` is a test, `Latest.java` / `Contest.java` are not.
TEST_SUFFIX_RE = re.compile(r"(?:_test\.\w+|_spec\.rb|(?:Test|Tests|Spec|Suite)\.(?:java|kt|cs|swift|scala|groovy))$")

SWALLOWED_EXCEPTION_RE = re.compile(
    r"(?:^\s*except\s*:$"
    r"|^\s*except\b[^:]*:\s*pass\b"
    r"|\bcatch\s*\([^)]*\)\s*\{\s*\}"
    r"|\.catch\(\s*\([^)]*\)\s*=>\s*(?:\{\s*\}|undefined|null)\s*\))"
)
PYTHON_EXCEPT_HEADER_RE = re.compile(r"^\s*except\b[^:]*:\s*(?:#.*)?$")
PYTHON_PASS_LINE_RE = re.compile(r"^\s*pass\b\s*(?:#.*)?$")

TEST_SKIP_RE = re.compile(
    r"^\s*(?:@(?:Ignore|Disabled)\b"
    r"|@pytest\.mark\.skip(?:if)?\b"
    r"|@unittest\.skip(?:If|Unless)?\b"
    r"|(?:describe|it|test|context)\.skip\s*\("
    r"|(?:xdescribe|xit|xtest)\s*\("
    r"|t\.Skip\s*\()"
)

HUNK_HEADER_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


SUPPLY_CHAIN_FILENAMES = {
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lockb",
    "pyproject.toml",
    "poetry.lock",
    "uv.lock",
    "pipfile",
    "pipfile.lock",
    "build.sbt",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "cargo.toml",
    "cargo.lock",
    "go.mod",
    "go.sum",
    "gemfile",
    "gemfile.lock",
    "pubspec.yaml",
    "pubspec.lock",
    ".gitlab-ci.yml",
}
REQUIREMENTS_RE = re.compile(r"^requirements.*\.txt$")
DOCKERFILE_RE = re.compile(r"^(?:dockerfile(?:\..*)?|docker-compose.*\.ya?ml)$")
ENV_FILE_RE = re.compile(r"^\.env(?:\..+)?$")
ENV_SAFE_EXAMPLES = {".env.example", ".env.template", ".env.sample"}
LARGE_DIFF_LINES_THRESHOLD = 400
LARGE_DIFF_FILES_THRESHOLD = 6
LARGE_DIFF_NEW_FILES_THRESHOLD = 3
TEST_GOD_FILE_LINES_THRESHOLD = 400
TEST_GROWTH_LINES_THRESHOLD = 40
TEST_HARNESS_SNAKE_RE = re.compile(
    r"^(?:conftest\.py|spec_helper\.rb"
    r"|(?:abstract_|base_)test(?:_case|_suite)?\.\w+"
    r"|test_(?:base|helper|harness|fixtures?)\.\w+)$",
    re.IGNORECASE,
)
# Case-sensitive on purpose: `BaseTest.java` is a harness, `DatabaseTest.java` / `FirebaseTest.kt` are not.
TEST_HARNESS_CAMEL_RE = re.compile(
    r"^(?:(?:Abstract)?BaseTest\w*|\w*TestBase\w*|\w*TestHelper|\w*TestHarness|\w*SpecHelper)\.\w+$"
)


@dataclass(frozen=True)
class ScanContext:
    targets: list[Path]
    changed_lines: dict[Path, set[int] | None]
    diff_ref: str
    mode_label: str
    is_whole_repo: bool


def main() -> None:
    args = parse_args()
    ctx = resolve_scan_context(args)

    if not ctx.targets:
        if args.base_ref or args.files:
            scope = f" under {', '.join(args.files)}" if args.files else ""
            base_note = f" against '{args.base_ref}'" if args.base_ref else ""
            print(f"No target files detected{base_note}{scope}.")
        else:
            print("No target files detected via working tree, latest commit (HEAD~1..HEAD), or CLI args.")
        sys.exit(0)

    if args.dump_diff:
        dump_unified_diff(Path(args.dump_diff), ctx.targets, ctx.changed_lines, ctx.diff_ref)

    total_changed = count_changed_lines(ctx.targets, ctx.changed_lines)
    signals = [
        *scan_invariants_ledger(ctx.targets),
        *scan_specs_ledger(),
        *scan_repo_standards(),
        *scan_version_hazards(ctx.targets),
        *scan_supply_chain_signals(ctx.targets),
        *scan_diff_shape(ctx, total_changed),
        *scan_test_topology(ctx),
        *scan_blast_radius(ctx),
    ]
    findings_by_file = scan_targets(ctx)
    render_report(ctx, signals, findings_by_file, total_changed)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preflight scanner for Defense of the Code")
    parser.add_argument("files", nargs="*", help="Optional target files or directories to scan")
    parser.add_argument("--base", dest="base_ref", help="Compare against a base branch/ref (e.g., main, origin/develop)")
    parser.add_argument("--all", action="store_true", dest="scan_all", help="Scan entire repository/codebase (All-Lane Whole-Repo Audit mode)")
    parser.add_argument("--dump-diff", dest="dump_diff", help="Write unified diff snapshot to this file path")
    args = parser.parse_args()
    if args.scan_all and args.base_ref:
        parser.error("--all and --base cannot be combined.")
    return args


def resolve_scan_context(args: argparse.Namespace) -> ScanContext:
    if args.scan_all:
        if args.files:
            targets = resolve_cli_targets(args.files)
            changed_lines: dict[Path, set[int] | None] = {p: None for p in targets}
            label = f"subsystem audit (--all: {', '.join(args.files)})"
            return ScanContext(targets, changed_lines, "HEAD", label, True)
        targets, changed_lines, diff_ref, mode_label = collect_repo_targets()
        return ScanContext(targets, changed_lines, diff_ref, mode_label, True)

    if args.base_ref:
        targets, changed_lines, diff_ref, mode_label = collect_changed_targets(
            args.base_ref, path_filters=args.files or None
        )
        return ScanContext(targets, changed_lines, diff_ref, mode_label, False)

    if args.files:
        targets, changed_lines, diff_ref, mode_label = collect_changed_targets(
            None, path_filters=args.files, allow_head_fallback=False
        )
        if targets:
            seen_resolved = {p.resolve() for p in targets}
            for raw in args.files:
                explicit_file = Path(raw)
                if explicit_file.is_file() and explicit_file.resolve() not in seen_resolved:
                    seen_resolved.add(explicit_file.resolve())
                    targets.append(explicit_file)
                    changed_lines[explicit_file] = None
            return ScanContext(targets, changed_lines, diff_ref, mode_label, False)
        targets = resolve_cli_targets(args.files)
        changed_lines = {p: None for p in targets}
        is_whole_repo = any(Path(arg).is_dir() for arg in args.files)
        return ScanContext(targets, changed_lines, "HEAD", "explicit CLI targets", is_whole_repo)

    targets, changed_lines, diff_ref, mode_label = collect_changed_targets(None)
    return ScanContext(targets, changed_lines, diff_ref, mode_label, False)


def resolve_cli_targets(raw_args: list[str]) -> list[Path]:
    raw_targets: list[Path] = []
    for arg in raw_args:
        p = Path(arg)
        if p.is_file():
            raw_targets.append(p)
        elif p.is_dir():
            dir_tracked = run_git(["ls-files", "--", str(p)])
            if dir_tracked.strip():
                for line in dir_tracked.splitlines():
                    sub_p = Path(line.strip())
                    if sub_p.is_file():
                        raw_targets.append(sub_p)
            else:
                for sub_p in p.rglob("*"):
                    if sub_p.is_file() and not any(part.startswith(".") for part in sub_p.parts):
                        raw_targets.append(sub_p)

    seen: set[Path] = set()
    targets: list[Path] = []
    for p in raw_targets:
        if p not in seen:
            seen.add(p)
            targets.append(p)
    return targets


def scan_targets(ctx: ScanContext) -> dict[Path, list[str]]:
    findings_by_file: dict[Path, list[str]] = {}
    for target in ctx.targets:
        findings = scan_file(target, ctx.changed_lines.get(target))
        if findings:
            findings_by_file[target] = findings
    return findings_by_file


def render_report(
    ctx: ScanContext, signals: list[str], findings_by_file: dict[Path, list[str]], total_changed: int | None = None
) -> None:
    if total_changed is None:
        total_changed = count_changed_lines(ctx.targets, ctx.changed_lines)
    unit = "total" if ctx.is_whole_repo else "changed"
    print(
        f"=== Preflight Scan on {len(ctx.targets)} file(s) [{ctx.mode_label} | ~{total_changed} {unit} line(s)] ==="
    )
    for sig in signals:
        print(sig)

    if ctx.is_whole_repo:
        if findings_by_file:
            print(f"\n[SIGNALS DETECTED in {len(findings_by_file)} file(s)]")
            for target, f_list in findings_by_file.items():
                print(f" * {target}")
                for msg in f_list:
                    print(f"   {msg}")
        else:
            print("No Law 3 utility boundary violations or Law 5 naming issues detected across scanned files.")
    else:
        for target in ctx.targets:
            print(f" * {target} [{format_line_ranges(ctx.changed_lines.get(target))}]")
            for msg in findings_by_file.get(target, []):
                print(f"   {msg}")


def collect_repo_targets() -> tuple[list[Path], dict[Path, set[int] | None], str, str]:
    tracked_out = run_git(["ls-files"])
    files: list[Path] = []
    seen: set[Path] = set()
    changed_lines: dict[Path, set[int] | None] = {}

    for line in tracked_out.splitlines():
        p = Path(line.strip())
        if p.is_file() and p not in seen:
            seen.add(p)
            files.append(p)
            changed_lines[p] = None

    diff_ref = "HEAD"
    mode_label = "whole-repo audit (--all)"
    return files, changed_lines, diff_ref, mode_label


def collect_changed_targets(
    base_ref: str | None = None,
    path_filters: list[str] | None = None,
    allow_head_fallback: bool = True,
) -> tuple[list[Path], dict[Path, set[int] | None], str, str]:
    if base_ref:
        merge_base = run_git(["merge-base", base_ref, "HEAD"]).strip()
        if not merge_base:
            sys.exit(
                f"Error: no merge base between '{base_ref}' and HEAD. "
                f"Check the ref exists locally (e.g. origin/{base_ref}) and the clone is not shallow."
            )
        diff_ref = merge_base
        tracked_out = run_git(["diff", "--relative", "--name-only", diff_ref])
        untracked_out = run_git(["ls-files", "--others", "--exclude-standard"])
        dirty_in_scope = [
            d
            for raw in run_git(["diff", "--relative", "--name-only", "HEAD"]).splitlines()
            if (d := raw.strip())
            and Path(d).is_file()
            and (not path_filters or matches_cli_paths(Path(d), path_filters))
        ]
        if dirty_in_scope:
            sample = ", ".join(dirty_in_scope[:3])
            extra = f" +{len(dirty_in_scope) - 3} more" if len(dirty_in_scope) > 3 else ""
            mode_label = f"branch diff vs {base_ref} (includes uncommitted edits: {sample}{extra})"
        else:
            mode_label = f"branch diff ({base_ref}...HEAD)"
    else:
        tracked_out = run_git(["diff", "--relative", "--name-only", "HEAD"])
        diff_ref = "HEAD"
        mode_label = "working tree (HEAD)"

        if not tracked_out.strip():
            tracked_out = run_git(["diff", "--relative", "--name-only", "--cached"])
            if tracked_out.strip():
                diff_ref = "--cached"
                mode_label = "staged (--cached)"

        untracked_out = run_git(["ls-files", "--others", "--exclude-standard"])

        if allow_head_fallback and not tracked_out.strip() and not untracked_out.strip():
            tracked_out = run_git(["diff", "--relative", "--name-only", "HEAD~1", "HEAD"])
            if tracked_out.strip():
                diff_ref = "HEAD~1..HEAD"
                mode_label = "latest commit (HEAD~1..HEAD)"

    files: list[Path] = []
    seen: set[Path] = set()
    changed_lines: dict[Path, set[int] | None] = {}

    for line in tracked_out.splitlines():
        p = Path(line.strip())
        if p.is_file() and p not in seen and (not path_filters or matches_cli_paths(p, path_filters)):
            seen.add(p)
            files.append(p)
            changed_lines[p] = parse_modified_lines(p, diff_ref)

    for line in untracked_out.splitlines():
        p = Path(line.strip())
        if p.is_file() and p not in seen and (not path_filters or matches_cli_paths(p, path_filters)):
            seen.add(p)
            files.append(p)
            changed_lines[p] = None

    if path_filters:
        mode_label = f"{mode_label} [scoped: {', '.join(path_filters)}]"

    return files, changed_lines, diff_ref, mode_label


def matches_cli_paths(candidate: Path, cli_paths: list[str]) -> bool:
    cand_resolved = candidate.resolve()
    for raw in cli_paths:
        target_resolved = Path(raw).resolve()
        if cand_resolved == target_resolved or target_resolved in cand_resolved.parents:
            return True
    return False


def run_git(args: list[str], timeout: int = 15) -> str:
    try:
        # quotePath=false keeps non-ASCII (e.g. Thai) file names unescaped so Path() can find them.
        proc = subprocess.run(
            ["git", "-c", "core.quotePath=false", *args],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
        )
        return proc.stdout
    except (subprocess.CalledProcessError, OSError, subprocess.TimeoutExpired) as exc:
        stderr_msg = getattr(exc, "stderr", "") or str(exc)
        if stderr_msg.strip():
            print(f"[preflight_scan] git {' '.join(args[:2])} warning: {stderr_msg.strip()}", file=sys.stderr)
        return ""


def parse_modified_lines(path: Path, diff_ref: str) -> set[int] | None:
    diff_out = run_git(["diff", "--relative", "-U0", diff_ref, "--", str(path)])

    if not diff_out.strip():
        return None

    lines: set[int] = set()
    for raw in diff_out.splitlines():
        m = HUNK_HEADER_RE.match(raw)
        if m:
            start = int(m.group(1))
            count = int(m.group(2)) if m.group(2) is not None else 1
            if count > 0:
                lines.update(range(start, start + count))
    return lines


def dump_unified_diff(
    out_path: Path, files: list[Path], changed_lines: dict[Path, set[int] | None], diff_ref: str
) -> None:
    chunks: list[str] = []
    for p in files:
        if changed_lines.get(p) is not None:
            file_diff = run_git(["diff", "--relative", diff_ref, "--", str(p)])
            if file_diff.strip():
                chunks.append(file_diff)
        elif p.is_file():
            try:
                content = p.read_text(encoding="utf-8", errors="ignore")
                numbered = "\n".join(
                    f"+{i}: {line}" for i, line in enumerate(content.splitlines(), start=1)
                )
                chunks.append(f"diff --git a/{p} b/{p}\nnew/full file\n--- /dev/null\n+++ b/{p}\n{numbered}\n")
            except Exception:
                pass

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(chunks) if chunks else "No diff detected.\n", encoding="utf-8")
    print(f"Diff snapshot written to: {out_path}")


def count_changed_lines(files: list[Path], changed_lines: dict[Path, set[int] | None]) -> int:
    total = 0
    for p in files:
        lines = changed_lines.get(p)
        if lines is not None:
            total += len(lines)
        elif p.is_file():
            try:
                total += len(p.read_text(encoding="utf-8", errors="ignore").splitlines())
            except Exception:
                pass
    return total


def format_line_ranges(line_nums: set[int] | None) -> str:
    if line_nums is None:
        return "all lines (new/explicit file)"
    if not line_nums:
        return "deletions only"
    sorted_nums = sorted(line_nums)
    ranges: list[str] = []
    start = prev = sorted_nums[0]
    for n in sorted_nums[1:]:
        if n == prev + 1:
            prev = n
        else:
            ranges.append(f"L{start}-L{prev}" if start != prev else f"L{start}")
            start = prev = n
    ranges.append(f"L{start}-L{prev}" if start != prev else f"L{start}")
    return ", ".join(ranges)


def extract_dominator_tokens(ledger_text: str) -> set[str]:
    tokens: set[str] = set()
    for line in ledger_text.splitlines():
        if any(kw in line.lower() for kw in ("dominator", "gatekeeper")):
            for token in re.findall(r"`([^`]+)`", line):
                cleaned = token.strip().strip("/")
                if not cleaned:
                    continue
                is_path_or_symbol = (
                    "/" in cleaned
                    or "." in cleaned
                    or ("_" in cleaned and len(cleaned) >= 5)
                    or (len(cleaned) >= 5 and any(c.isupper() for c in cleaned) and any(c.islower() for c in cleaned))
                )
                if is_path_or_symbol:
                    tokens.add(cleaned.lower())
    return tokens


def scan_invariants_ledger(
    files: list[Path], ledger_path: Path = Path(".dotc/system-invariants.md")
) -> list[str]:
    if not ledger_path.is_file():
        return []

    signals = ["[INVARIANTS LEDGER] Found .dotc/system-invariants.md — load AGHANIM'S SHARD in Stage 1."]
    try:
        content = ledger_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return signals

    dominator_tokens = extract_dominator_tokens(content)
    if not dominator_tokens:
        return signals

    touched = [
        str(p)
        for p in files
        if any(tok in str(p).lower() for tok in dominator_tokens)
    ]
    if touched:
        sample = ", ".join(touched[:5])
        signals.append(
            f"[DOMINATOR TOUCHED] {sample} matches Dominator/Gatekeeper in .dotc/system-invariants.md "
            "— assemble EARTHSHAKER / BREWMASTER / TEMPLAR ASSASSIN / BOUNTY HUNTER."
        )
    return signals


def scan_specs_ledger(specs_dir: Path = Path(".dotc/specs")) -> list[str]:
    """Discover saved Top-Lane feature specs under .dotc/specs/ for Mid-Lane Spec-vs-Implementation checks."""
    if not specs_dir.is_dir():
        return []
    specs = sorted(p.name for p in specs_dir.glob("*.md") if p.is_file())
    if not specs:
        return []
    sample = ", ".join(specs[:5])
    suffix = f" (+{len(specs) - 5} more)" if len(specs) > 5 else ""
    return [
        f"[SPECS LEDGER] Found .dotc/specs/ ({sample}{suffix}) — load matching spec(s) in Stage 1 "
        "and assemble RUBICK (Squad 6) to verify Spec-vs-Implementation."
    ]


def scan_blast_radius(ctx: ScanContext) -> list[str]:
    """Flag modified non-test function signatures that are referenced across 3+ files."""
    if ctx.is_whole_repo:
        return []

    candidate_names: list[str] = []
    seen_names: set[str] = set()
    for target in ctx.targets:
        active_lines = ctx.changed_lines.get(target)
        if active_lines is None or is_test_file(target):
            continue
        try:
            lines = target.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            continue
        for idx, line in enumerate(lines, start=1):
            if idx not in active_lines:
                continue
            func_name = extract_func_name(line, min_length=4)
            if not func_name or func_name in seen_names:
                continue
            seen_names.add(func_name)
            candidate_names.append(func_name)
            if len(candidate_names) >= 5:
                break
        if len(candidate_names) >= 5:
            break

    signals: list[str] = []
    for func_name in candidate_names:
        matched = run_git(["grep", "-l", "-w", "--", func_name])
        if not matched.strip():
            continue
        ref_count = len([line for line in matched.splitlines() if line.strip()])
        if ref_count >= 3:
            signals.append(
                f"[BLAST RADIUS HINT] '{func_name}' referenced in {ref_count} file(s) "
                "— check callers & contracts (BREWMASTER / Caller Vision)."
            )
    return signals


REPO_STANDARD_FILES = (
    "REVIEW.md",
    "CODING_STANDARDS.md",
    "CONTRIBUTING.md",
    ".github/CONTRIBUTING.md",
    "CLAUDE.md",
    "AGENTS.md",
)


def scan_repo_standards(root: Path = Path(".")) -> list[str]:
    """Discover repo-level review/coding standard files at the repository root."""
    found = [rel for rel in REPO_STANDARD_FILES if (root / rel).is_file()]
    if not found:
        return []
    joined = ", ".join(found)
    return [
        f"[REPO STANDARDS] Found {joined} — read repo rules in Stage 1 "
        "(repo conventions override generic style defaults)."
    ]


def scan_version_hazards(files: list[Path]) -> list[str]:
    legacy_files: list[str] = []
    gate_files: list[str] = []

    for p in files:
        parts_lower = [part.lower() for part in p.parts]
        name_lower = p.name.lower()

        is_legacy = (
            "legacy" in parts_lower
            or any("legacy" in part for part in parts_lower)
            or "v1" in parts_lower
            or name_lower.startswith("legacy")
        )
        is_gate = (
            any(
                k in parts_lower or any(k in part for part in parts_lower)
                for k in ("security", "auth", "filters", "middleware", "interceptors", "guards")
            )
            or name_lower in ("routes", "application.conf")
            or "jwt" in name_lower
        )

        if is_legacy and len(legacy_files) < 3:
            legacy_files.append(str(p))
        if is_gate and len(gate_files) < 3:
            gate_files.append(str(p))

    if legacy_files and gate_files:
        return [
            "\n[CROSS-VERSION HAZARD SIGNAL] Detected edits touching BOTH legacy/v1 components "
            f"({', '.join(legacy_files)}) AND shared gatekeeper/security components "
            f"({', '.join(gate_files)}).\n"
            " -> MANDATORY INVARIANT: Verify that shared gatekeepers/ActionBuilders do NOT leak modern "
            "error envelopes (e.g. 401/403/500 ApiResponse) into legacy wire contracts. "
            "Assemble BREWMASTER & EARTHSHAKER with priority on Legacy Error Envelope Isolation.\n"
        ]
    return []


def is_supply_chain_or_infra_file(path: Path) -> bool:
    name_lower = path.name.lower()
    parts_lower = [part.lower() for part in path.parts]

    if name_lower in SUPPLY_CHAIN_FILENAMES:
        return True
    if REQUIREMENTS_RE.match(name_lower) or DOCKERFILE_RE.match(name_lower):
        return True
    if ENV_FILE_RE.match(name_lower) and name_lower not in ENV_SAFE_EXAMPLES:
        return True
    if len(parts_lower) >= 3 and parts_lower[0] == ".github" and parts_lower[1] == "workflows":
        return True
    return False


def scan_supply_chain_signals(files: list[Path]) -> list[str]:
    matched = [str(p) for p in files if is_supply_chain_or_infra_file(p)]
    if not matched:
        return []
    sample = ", ".join(matched[:5])
    suffix = f" (+{len(matched) - 5} more)" if len(matched) > 5 else ""
    return [
        f"[SUPPLY CHAIN / INFRA SIGNAL] {sample}{suffix} — verify dependency/action SHA pinning, "
        "post-install hooks, container base/privileges, and env/config drift (assemble Squad 4 / RUBICK)."
    ]


def scan_diff_shape(ctx: ScanContext, total_changed: int) -> list[str]:
    if ctx.is_whole_repo:
        return []
    new_files = sum(1 for p in ctx.targets if ctx.changed_lines.get(p) is None)
    is_large = total_changed >= LARGE_DIFF_LINES_THRESHOLD or (
        len(ctx.targets) >= LARGE_DIFF_FILES_THRESHOLD and new_files >= LARGE_DIFF_NEW_FILES_THRESHOLD
    )
    if not is_large:
        return []
    return [
        f"[DIFF SHAPE / AI-WAVE SIGNAL] ~{total_changed} changed line(s) across {len(ctx.targets)} file(s) "
        f"({new_files} new/full). Check for duplicate helpers/wrappers, swallowed errors, over-mocked tests, "
        "and consider Deep Mode or layer-by-layer review."
    ]


def is_test_harness_file(path: Path) -> bool:
    name = path.name
    return TEST_HARNESS_SNAKE_RE.match(name) is not None or TEST_HARNESS_CAMEL_RE.match(name) is not None


def scan_test_topology(ctx: ScanContext) -> list[str]:
    signals: list[str] = []
    for path in ctx.targets:
        active_lines = ctx.changed_lines.get(path)
        if is_test_harness_file(path):
            if not ctx.is_whole_repo:
                signals.append(
                    f"[TEST TOPOLOGY HINT] {path} -> Shared test harness modified — "
                    "verify fixture/state isolation with ARC WARDEN (Active 2)."
                )
            continue

        if not is_test_file(path):
            continue

        try:
            line_count = len(path.read_text(encoding="utf-8", errors="ignore").splitlines())
        except Exception:
            continue

        if line_count <= TEST_GOD_FILE_LINES_THRESHOLD:
            continue

        if active_lines is None:
            signals.append(
                f"[TEST TOPOLOGY HINT] {path} ({line_count} lines) -> Oversized test file — "
                "check for God Test Class with EARTHSHAKER (Active 3)."
            )
        elif len(active_lines) >= TEST_GROWTH_LINES_THRESHOLD:
            signals.append(
                f"[TEST TOPOLOGY HINT] {path} ({line_count} lines, +{len(active_lines)} changed) -> "
                "Growing oversized test file — check if new flow/collaborator tests should split "
                "with EARTHSHAKER (Active 3)."
            )

    if len(signals) > 5:
        extra = len(signals) - 5
        return [*signals[:5], f"[TEST TOPOLOGY HINT] (+{extra} more oversized test/harness file(s))"]
    return signals


def scan_file(path: Path, active_lines: set[int] | None) -> list[str]:
    findings: list[str] = []
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return findings

    is_util = any(
        part.lower() in {"util", "utils", "utility", "utilities", "common", "helper", "helpers"}
        for part in path.parts
    )
    skip_naming = is_test_file(path)

    for idx, line in enumerate(lines, start=1):
        if active_lines is not None and idx not in active_lines:
            continue

        if is_util and FORBIDDEN_UTIL_IMPORTS.search(line):
            findings.append(
                f"[LAW-3 VIOLATION] {path}:{idx} -> Utility file imports business/state layer: {line.strip()}"
            )

        if skip_naming:
            if active_lines is not None and TEST_SKIP_RE.search(line):
                findings.append(
                    f"[TEST INTEGRITY HINT] {path}:{idx} -> Added/modified skipped test marker — "
                    "verify intent with DOOM."
                )
            continue

        next_line = lines[idx] if idx < len(lines) else ""
        is_multiline_pass = (
            PYTHON_EXCEPT_HEADER_RE.match(line) is not None
            and PYTHON_PASS_LINE_RE.match(next_line) is not None
        )
        if SWALLOWED_EXCEPTION_RE.search(line) or is_multiline_pass:
            findings.append(
                f"[FAULT HINT] {path}:{idx} -> Possible swallowed/bare exception handler — "
                "verify with WRAITH KING."
            )

        func_name = extract_func_name(line)
        if func_name:
            words = split_words(func_name)
            core_words = (
                words[1:]
                if len(words) > 1 and words[0].lower() in IGNORED_PREFIXES
                else words
            )

            if len(core_words) >= 5:
                findings.append(
                    f"[LAW-5 HINT] {path}:{idx} -> '{func_name}' has {len(core_words)} core words "
                    f"({'/'.join(core_words)}). Consider shortening if it stays clear."
                )

    return findings


def extract_func_name(line: str, min_length: int = 1) -> str | None:
    """Extract a non-test, non-keyword function name from a declaration line."""
    match = FUNC_PATTERN.search(line)
    if not match:
        return None
    func_name = next((g for g in match.groups() if g), None)
    if not func_name or len(func_name) < min_length or func_name in IGNORED_KEYWORDS:
        return None
    if func_name.startswith("__") and func_name.endswith("__"):
        return None
    if func_name.lower().startswith("test_"):
        return None
    return func_name


def is_test_file(path: Path) -> bool:
    name_lower = path.name.lower()
    parts_lower = {p.lower() for p in path.parts}
    if parts_lower & {"test", "tests", "__tests__", "spec", "specs"}:
        return True
    return (
        name_lower.startswith("test_")
        or TEST_SUFFIX_RE.search(path.name) is not None
        or ".test." in name_lower
        or ".spec." in name_lower
    )


def split_words(identifier: str) -> list[str]:
    cleaned = identifier.strip("_")
    if not cleaned:
        return []
    if "_" in cleaned:
        return [w for w in cleaned.split("_") if w]
    return re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?=[A-Z]|$)|[0-9]+", cleaned)


if __name__ == "__main__":
    main()
