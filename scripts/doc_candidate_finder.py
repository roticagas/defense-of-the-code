#!/usr/bin/env python3
"""
Doc & Spec finder for RUBICK:
Lists all documentation, API spec, schema, and environment template files in the repository
so RUBICK can pinpoint exact files that need updating after code changes.
"""
import os
import re
from pathlib import Path

DOC_EXTENSIONS = {".md", ".yaml", ".yml", ".json", ".proto", ".graphql", ".sql"}
DOC_KEYWORDS = {
    "readme", "architecture", "openapi", "swagger", "spec", "specs", "schema", "schemas",
    "env", "config", "migration", "migrations", "rfc", "adr", "adrs",
    "doc", "docs", "changelog", "runbook",
}
TOKEN_SPLIT_RE = re.compile(r"[^a-z0-9]+")
IGNORE_DIRS = {
    ".git", "node_modules", "venv", ".venv", "dist", "build", "target",
    ".idea", ".vscode", ".agents", ".agent", "_agents", "_agent", ".claude",
}


def is_doc_candidate(rel_path: Path) -> bool:
    lower_name = rel_path.name.lower()
    if lower_name.startswith(".env"):
        return True
    if rel_path.suffix.lower() not in DOC_EXTENSIONS:
        return False
    if lower_name.startswith("docker-compose"):
        return True
    tokens = {
        tok
        for part in rel_path.parts
        for tok in TOKEN_SPLIT_RE.split(part.lower())
        if tok
    }
    return bool(tokens & DOC_KEYWORDS)


def find_candidate_docs(root: Path) -> list[Path]:
    candidates = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            rel_path = fpath.relative_to(root)
            if is_doc_candidate(rel_path):
                candidates.append(rel_path)
    return sorted(candidates)


if __name__ == "__main__":
    root_dir = Path.cwd()
    docs = find_candidate_docs(root_dir)
    print(f"=== Found {len(docs)} Spec/Doc/Config candidate(s) in repository ===")
    for doc in docs:
        print(f" - {doc}")
