"""Validate the canonical entry point for each top-level agent skill."""

import argparse
import os
from pathlib import Path
import re
import sys

import yaml


NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
# Keep the imported skill's existing invocation name until it is deliberately migrated.
LEGACY_NAMES = {"ship": "gstack-ship"}


def validate(root):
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
            if name not in {skill.name, LEGACY_NAMES.get(skill.name)}:
                errors.append(f"{entry}: declared name {name!r} does not match folder {skill.name!r}")
            if name in seen:
                errors.append(f"{entry}: duplicate skill name {name!r} (also in {seen[name]})")
            seen[name] = entry
        description = meta.get("description")
        if not isinstance(description, str) or not description.strip():
            errors.append(f"{entry}: expected a nonempty description string")
        if not content[header.end():].strip():
            errors.append(f"{entry}: instructions after the front matter are empty")

    if count == 0:
        errors.append(f"{root}: no skills found")
    return count, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(".agents/skills"))
    count, errors = validate(parser.parse_args().root)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        print(f"{len(errors)} error(s) across {count} skill folder(s).", file=sys.stderr)
        return 1
    print(f"Validated {count} skill entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
