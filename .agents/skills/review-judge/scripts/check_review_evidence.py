"""Check that reported review findings are anchored to changed diff lines."""

import argparse
import codecs
import json
from pathlib import Path
import re
import sys


HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def diff_path(line, prefix):
    value = line[4:].split("\t", 1)[0]
    if value.startswith('"'):
        if not value.endswith('"'):
            raise ValueError("unterminated quoted Git path")
        # Git quotes UTF-8 bytes with octal escapes, not Unicode code points.
        value = codecs.escape_decode(value[1:-1].encode("utf-8"))[0].decode("utf-8", "surrogateescape")
    if value == "/dev/null":
        return None
    if not isinstance(value, str) or not value.startswith(prefix) or len(value) <= len(prefix):
        raise ValueError("expected standard Git a/ or b/ patch paths")
    return value[len(prefix):]


def changed_lines(patch):
    anchors = set()
    old_path = new_path = None
    old_left = new_left = 0
    old_line = new_line = 0
    for row in patch.split("\n"):
        if row.startswith("\\ No newline at end of file"):
            continue
        if old_left or new_left:
            tag = row[:1]
            if tag not in (" ", "-", "+"):
                raise ValueError("incomplete or invalid diff hunk")
            if tag in (" ", "-"):
                if old_left < 1 or old_path is None:
                    raise ValueError("invalid old-side hunk")
                if tag == "-":
                    anchors.add((old_path, old_line, "old"))
                old_line += 1
                old_left -= 1
            if tag in (" ", "+"):
                if new_left < 1 or new_path is None:
                    raise ValueError("invalid new-side hunk")
                if tag == "+":
                    anchors.add((new_path, new_line, "new"))
                new_line += 1
                new_left -= 1
            continue
        if row.startswith("diff --git "):
            old_path = new_path = None
        elif row.startswith("--- "):
            old_path = diff_path(row, "a/")
        elif row.startswith("+++ "):
            new_path = diff_path(row, "b/")
        elif row.startswith("@@"):
            hunk = HUNK.match(row)
            if not hunk or (old_path is None and new_path is None):
                raise ValueError("only normal unified Git diffs with file headers are supported")
            a, ac, b, bc = hunk.groups()
            old_line, new_line = int(a), int(b)
            old_left, new_left = int(ac or "1"), int(bc or "1")
    if old_left or new_left:
        raise ValueError("diff ended inside a hunk")
    return anchors


def check(patch, findings):
    if not isinstance(findings, list):
        raise ValueError("expected a JSON array of findings")
    anchors = changed_lines(patch)
    errors = []
    for i, finding in enumerate(findings, 1):
        if not isinstance(finding, dict):
            errors.append(f"finding {i}: expected an object")
            continue
        path = finding.get("path")
        line = finding.get("line")
        side = finding.get("side")
        if not isinstance(path, str) or type(line) is not int or line < 1 or side not in ("old", "new"):
            errors.append(f"finding {i}: expected path, positive integer line, and old/new side")
        elif (path, line, side) not in anchors:
            errors.append(f"finding {i}: {path!r}:{line} ({side}) is not a changed line")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diff", type=Path, help="unified Git diff file")
    parser.add_argument("findings", help="JSON array file, or - for stdin")
    args = parser.parse_args()
    try:
        patch = args.diff.read_text(encoding="utf-8")
        data = sys.stdin.read() if args.findings == "-" else Path(args.findings).read_text(encoding="utf-8")
        findings = json.loads(data)
        errors = check(patch, findings)
    except (OSError, UnicodeError, ValueError, SyntaxError) as exc:
        print(f"Evidence gate could not run: {exc}", file=sys.stderr)
        return 2
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print(f"Validated {len(findings)} finding anchor(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
