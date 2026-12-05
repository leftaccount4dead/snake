#!/usr/bin/env python3
"""Checks the hand-generated pbxproj: unique IDs, balanced braces, no dangling refs."""

import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
path = root / "Snake.xcodeproj/project.pbxproj"
text = path.read_text()

errors = []

# 1. Braces and parens balance.
for open_c, close_c in (("{", "}"), ("(", ")")):
    if text.count(open_c) != text.count(close_c):
        errors.append(f"unbalanced {open_c}{close_c}: "
                      f"{text.count(open_c)} vs {text.count(close_c)}")

# 2. Every object ID is 24 hex chars.
ids = re.findall(r"^\t\t([0-9A-F]{24}) ", text, re.MULTILINE)
if len(ids) != len(set(ids)):
    errors.append("duplicate object IDs")
for bad in re.findall(r"^\t\t([^\s/]+) /\*", text, re.MULTILINE):
    if not re.fullmatch(r"[0-9A-F]{24}", bad):
        errors.append(f"malformed object ID: {bad}")

# 3. Every referenced ID is defined.
defined = set(ids)
referenced = set(re.findall(r"\b[0-9A-F]{24}\b", text))
missing = referenced - defined
if missing:
    errors.append(f"referenced but not defined: {sorted(missing)}")

# 4. Every source file in the group tree is on disk.
for name in re.findall(r"path = ([\w.]+\.swift);", text):
    if not list(root.rglob(name)):
        errors.append(f"missing file on disk: {name}")

# 5. Every Swift file on disk is in the project.
on_disk = {p.name for p in (root / "Snake").rglob("*.swift")} | \
          {p.name for p in (root / "SnakeTests").rglob("*.swift")}
in_proj = set(re.findall(r"path = ([\w.]+\.swift);", text))
for name in sorted(on_disk - in_proj):
    errors.append(f"Swift file not in project: {name}")

# 6. Info.plist and assets exist.
for rel in ("Snake/Info.plist", "Snake/Assets.xcassets/Contents.json",
            "Snake/Assets.xcassets/AppIcon.appiconset/Contents.json"):
    if not (root / rel).exists():
        errors.append(f"missing: {rel}")

if errors:
    print("FAILED")
    for e in errors:
        print(" -", e)
    sys.exit(1)

print(f"OK: {len(ids)} objects, {len(on_disk)} Swift files, all refs resolve")
