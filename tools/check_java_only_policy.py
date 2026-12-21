#!/usr/bin/env python3
"""Enforce the Exiled Kingdoms Java-only development contract in pull requests."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import PurePosixPath

SOURCE_EXTENSIONS = {
    ".java", ".smali", ".kt", ".kts", ".scala", ".groovy",
    ".c", ".cc", ".cpp", ".h", ".hpp", ".m", ".mm", ".rs",
    ".js", ".jsx", ".ts", ".tsx", ".py",
}
NON_JAVA_RUNTIME_EXTENSIONS = SOURCE_EXTENSIONS - {".java", ".smali", ".py", ".kts"}
PYTHON_ALLOWED_PREFIXES = ("tools/", "tests/", "scripts/")
BRIDGE_DOC_PREFIX = "docs/java-migration/bridges/"
APPROVAL_MARKER = "[SMALI-BRIDGE-APPROVED]"


def changed_paths(base: str, head: str) -> tuple[list[str], list[str]]:
    raw = subprocess.check_output(
        ["git", "diff", "--name-status", "-z", f"{base}...{head}"],
        text=True,
    )
    tokens = raw.split("\0")
    changed: list[str] = []
    added: list[str] = []
    i = 0
    while i < len(tokens) and tokens[i]:
        status = tokens[i]
        path = tokens[i + 1]
        i += 2
        if status.startswith(("R", "C")):
            path = tokens[i]
            i += 1
        changed.append(path)
        if status.startswith("A"):
            added.append(path)
    return changed, added


def main() -> int:
    base = os.environ.get("BASE_REF", "origin/main")
    head = os.environ.get("HEAD_REF", "HEAD")
    pr_body = os.environ.get("PR_BODY", "")

    try:
        changed, added = changed_paths(base, head)
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: cannot inspect git diff {base}...{head}: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    added_set = set(added)
    smali_changes = [p for p in changed if p.endswith(".smali")]

    # New Smali classes are never accepted: new classes belong in Java.
    for path in smali_changes:
        if path in added_set:
            errors.append(f"New Smali file is forbidden: {path}")

    if smali_changes:
        if APPROVAL_MARKER not in pr_body:
            errors.append(
                f"Smali modifications require {APPROVAL_MARKER} in the PR description."
            )
        bridge_docs = [
            p for p in changed
            if p.startswith(BRIDGE_DOC_PREFIX) and p.endswith(".md")
        ]
        if not bridge_docs:
            errors.append(
                f"Smali modifications require a bridge note under {BRIDGE_DOC_PREFIX}."
            )

    for path in changed:
        suffix = PurePosixPath(path).suffix.lower()
        if suffix not in SOURCE_EXTENSIONS or suffix in {".java", ".smali"}:
            continue
        if suffix == ".py" and path.startswith(PYTHON_ALLOWED_PREFIXES):
            continue
        if suffix == ".kts" and path.endswith(("build.gradle.kts", "settings.gradle.kts")):
            continue
        if suffix in NON_JAVA_RUNTIME_EXTENSIONS or suffix in {".py", ".kts"}:
            errors.append(
                f"Non-Java source file changed: {path}. New functional/runtime code must be Java."
            )

    if errors:
        print("JAVA-ONLY POLICY: FAILED")
        for error in errors:
            print(f" - {error}")
        return 1

    print("JAVA-ONLY POLICY: PASS")
    print(f"Inspected {len(changed)} changed paths.")
    print("New functional source is Java-only; any legacy Smali bridge changes are gated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
