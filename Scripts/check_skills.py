"""Validate the canonical entry point for each top-level agent skill."""

import argparse
import os
from pathlib import Path
import re
import sys

import yaml

if __package__:
    from .skill_overlap import Entry, screen, unrecorded
else:
    from skill_overlap import Entry, screen, unrecorded


NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
# A tool name with an optional (pattern), so spaces inside the pattern do not split it.
TOOL = re.compile(r"[^\s,()]+(?:\([^)]*\))?")
UNRESTRICTED = re.compile(r"Bash(?:\(\s*\*?\s*\))?")
# Longer detail belongs in the skill's reference files.
MAX_LINES = 200


def validate(root, *, entries=None):
    errors = []
    seen = {}
    count = 0
    if not root.is_dir() or root.is_symlink():
        return count, [f"{root}: expected a regular skills directory"]

    for skill in sorted(root.iterdir()):
        if skill.is_symlink():
            errors.append(f"{skill}: symbolic links are not allowed")
            continue
        if not skill.is_dir():
            continue  # The library also holds top-level license files.
        count += 1
        entry = skill / "SKILL.md"
        # Hosts may discover examples recursively even when the installer only
        # counts top-level folders. Templates must use ordinary filenames.
        for directory, _, files in os.walk(skill):
            for filename in files:
                if filename.lower() == "skill.md" and Path(directory) != skill:
                    errors.append(f"{Path(directory) / filename}: nested skill entry point")
        if not NAME.fullmatch(skill.name):
            errors.append(f"{skill}: folder name must use lowercase kebab-case")
        if not entry.is_file() or entry.is_symlink():
            errors.append(f"{entry}: expected a regular SKILL.md file")
            continue
        try:
            content = entry.read_text(encoding="utf-8-sig")
            header = FRONTMATTER.match(content)
            if not header:
                errors.append(f"{entry}: missing or unterminated YAML front matter")
                continue
            meta = yaml.safe_load(header.group(1))
        except (OSError, UnicodeError, yaml.YAMLError) as exc:
            errors.append(f"{entry}: cannot read front matter: {exc}")
            continue
        if not isinstance(meta, dict):
            errors.append(f"{entry}: front matter must be a YAML mapping")
            continue
        name = meta.get("name")
        if not isinstance(name, str) or not NAME.fullmatch(name):
            errors.append(f"{entry}: name must use lowercase kebab-case")
        else:
            if name != skill.name:
                errors.append(f"{entry}: declared name {name!r} does not match folder {skill.name!r}")
            if name in seen:
                errors.append(f"{entry}: duplicate skill name {name!r} (also in {seen[name]})")
            seen[name] = entry
        description = meta.get("description")
        if not isinstance(description, str) or not description.strip():
            errors.append(f"{entry}: expected a nonempty description string")
        tools = meta.get("allowed-tools")
        if isinstance(tools, str):
            tools = [tools]
        if isinstance(tools, list) and any(
            UNRESTRICTED.fullmatch(tool) for item in tools for tool in TOOL.findall(str(item))
        ):
            errors.append(f"{entry}: allowed-tools must not pre-approve unrestricted Bash")
        lines = len(content.splitlines())
        if lines > MAX_LINES:
            errors.append(f"{entry}: {lines} lines, limit {MAX_LINES}; move detail into references/")
        body = content[header.end():].strip()
        if not body:
            errors.append(f"{entry}: instructions after the front matter are empty")
        if entries is not None and isinstance(description, str):
            entries[skill.name] = Entry(entry, description.strip(), body)

    if count == 0:
        errors.append(f"{root}: no skills found")
    return count, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(".agents/skills"))
    parser.add_argument("--overlap-base", metavar="REV",
                        help="screen changes from a Git commit through the working tree")
    args = parser.parse_args()
    entries = {} if args.overlap_base is not None else None
    count, errors = validate(args.root, entries=entries)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        print(f"{len(errors)} error(s) across {count} skill folder(s).", file=sys.stderr)
        if entries is not None:
            print("Overlap screen unavailable: fix invalid entries first.", file=sys.stderr)
        return 1
    print(f"Validated {count} skill entries.")
    if entries is not None:
        try:
            commit, changed = screen(args.root, args.overlap_base, entries)
            missing = unrecorded(args.root, commit, changed)
            if missing:
                print(f"No new audit record in Docs/Audit/ for: {', '.join(missing)}", file=sys.stderr)
                return 1
        except (OSError, ValueError) as exc:
            print(f"Overlap screen unavailable: {exc}", file=sys.stderr)
            return 1
    else:
        print("Format only. Overlap screen not run (supply --overlap-base REV).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
