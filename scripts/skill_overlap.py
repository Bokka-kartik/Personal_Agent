"""Read-only candidate selection. Semantic judgments belong to skill-overlap-auditor."""

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
import re
import subprocess
from textwrap import shorten


@dataclass
class Entry:
    path: Path
    description: str
    body: str

    def cue(self, labels):
        # Optional author labels are evidence, never a required schema.
        match = re.search(rf"(?im)^(?:#+ +)?(?:{labels})[ \t]*(?::[ \t]*|\n+)"
                          r"(.+(?:\n[a-z][^:\n]*$)*)", self.body)
        return " ".join(match[1].split()) if match else ""

    @cached_property
    def trigger(self):
        cue = self.cue("triggers?|when to use|when to activate|use when")
        if not cue:
            match = re.search(r"\buse (?:when|for) ([^.]+)", self.description, re.I)
            cue = match[1].strip() if match else ""
        return cue

    @cached_property
    def output(self):
        return self.cue("deliverables?|outputs?|output format")

    @cached_property
    def links(self):
        return set(re.findall(r"\]\(\.\./([a-z0-9-]+)/SKILL\.md(?:#[^)]*)?\)", self.body))

    def idea(self):
        return self.cue("method|contribution|technique") or next(
            (line for line in self.body.splitlines() if line.strip() and not line.startswith("#")), "")


def changes(root, base):
    def git(*args):
        result = subprocess.run(["git", *args], cwd=root, capture_output=True)
        if result.returncode:
            raise ValueError(result.stderr.decode(errors="replace").strip() or "Git failed")
        return result.stdout.decode("utf-8")

    if not base.strip():
        raise ValueError("expected a Git baseline")
    commit = git("rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").strip()
    # Compare the validated tree, including staged, unstaged and new local files.
    diff = git("diff", "--no-renames", "--relative", "--name-status", "-z", commit, "--", ".")
    fields = diff.split("\0")[:-1]
    paths = dict(zip(fields[1::2], fields[::2]))
    for path in git("ls-files", "--others", "--exclude-standard", "-z", "--", ".").split("\0")[:-1]:
        paths[path] = "A"
    changed = {}
    for path, status in sorted(paths.items()):
        folder, _, relative = path.partition("/")
        if relative:
            changed.setdefault(folder, {})[relative] = status
    return commit, changed


def description(text):
    match = re.search(r"(?m)^description:.*(?:\n[ \t]+.*)*", text.replace("\r\n", "\n"))
    return " ".join(match[0].split()) if match else ""


def unrecorded(root, base, entries):
    """Added, removed or re-described skills that no changed audit record names."""
    commit, changed = changes(root, base)
    project = root.resolve().parents[1]
    if not (project / "docs" / "audit" / "README.md").is_file():
        return []  # This project keeps no audit log.
    records = ""
    for name in changes(project / "docs", base)[1].get("audit", {}):
        path = project / "docs" / "audit" / name
        if name != "README.md" and path.is_file():
            records += path.read_text(encoding="utf-8")

    def needs_record(name, files):
        if name not in entries or files.get("SKILL.md") == "A":
            return True
        if "SKILL.md" not in files:
            return False
        before = subprocess.run(["git", "show", f"{commit}:./{name}/SKILL.md"], cwd=root,
                                capture_output=True, check=True).stdout.decode("utf-8")
        return description(before) != description(entries[name].path.read_text(encoding="utf-8"))

    return [name for name, files in changed.items()
            if f"`{name}`" not in records and needs_record(name, files)]


def words(text):
    return set(re.findall(r"\w+", text.casefold())) - {
        "a", "an", "and", "as", "for", "in", "of", "on", "or", "the", "to",
        "this", "use", "when", "user", "asks", "skill", "skills", "with", "is",
    }


TRIGGER_CONFLICT = "same trigger, different outputs"


def compare(entry, other):
    """Rank explicit cues above loose vocabulary. Scores only order the shortlist."""
    if entry.description == other.description and entry.body == other.body:
        return 5, "same description and instructions"
    same_trigger = entry.trigger and entry.trigger.casefold() == other.trigger.casefold()
    both_outputs = entry.output and other.output
    same_output = both_outputs and entry.output.casefold() == other.output.casefold()
    if same_trigger and both_outputs and not same_output:
        return 4, TRIGGER_CONFLICT
    if same_trigger or entry.description == other.description:
        return 3, "shared trigger or description"
    left, right = words(entry.description), words(other.description)
    shared = left & right
    score = len(shared) / max(1, len(left | right))
    if score >= 0.25 or (same_output and shared):
        reason = "shared terms " + ", ".join(sorted(shared)[:5])
        return score, reason
    if other.path.parent.name in entry.links or entry.path.parent.name in other.links:
        return 0.1, "direct reference only, verify boundary"
    return 0, ""


def shortlist(name, entries, added):
    """Always show trigger conflicts. Reserve a regular slot for the best existing match."""
    conflicts, candidates = [], []
    for key, other in entries.items():
        if key == name:
            continue
        score, reason = compare(entries[name], other)
        if reason == TRIGGER_CONFLICT:
            conflicts.append((score, key, reason))
        elif score:
            candidates.append((score, key, reason))

    candidates.sort(reverse=True)
    selected = candidates[:3]
    if all(key in added for _, key, _ in selected):
        for match in candidates[3:]:
            if match[1] not in added:
                selected[-1] = match
                break
    return conflicts + selected


def brief(text):
    # Keep untrusted multiline excerpts on a single prefixed log line.
    return shorten(text, width=150, placeholder="...").replace("##[", "# #[")


def screen(root, base, entries):
    commit, changed = changes(root, base)
    print(f"Overlap candidates from {commit} to working tree. Text hints only. "
          "Semantic audit not run.")
    if not changed:
        print("No changed skills.")
    added = {name for name, files in changed.items() if files.get("SKILL.md") == "A"}
    for name, files in changed.items():
        if name not in entries:
            print(f"Removed or missing entry {brief(name)}. Verify preservation and approval.")
            continue
        entry = entries[name]
        matches = shortlist(name, entries, added)
        kind = "added" if name in added else "modified"
        print(f"\nSemantic review required via skill-overlap-auditor - {kind} {name}")
        print(f"  Intent cue: {brief(entry.description)}")
        print(f"  Trigger: {brief(entry.trigger) or 'check description and host metadata'}")
        print(f"  Deliverable: {brief(entry.output) or 'inspect instructions'}")
        evidence = [entry.path.as_posix()]
        support = [file for file in files if file != "SKILL.md"]
        if support:
            evidence.extend(brief((entry.path.parent / file).as_posix()) for file in support[:3])
            if len(support) > 3:
                evidence.append(f"{len(support) - 3} more support paths")
        for _, peer, reason in matches:
            source = "added" if peer in added else "existing"
            other = entries[peer]
            print(f"  Closest: {peer} ({source}) | Overlap/conflict: {reason}")
            print(f"    Compare with: {brief(other.output or other.description)}")
            evidence.append(other.path.as_posix())
        idea = entry.idea()
        if not matches:
            print("  Closest: no strong text match. Overlap/conflict: unknown.")
        elif any(entry.body == entries[key].body for _, key, _ in matches):
            idea = "no new method visible in entry text"
        elif "SKILL.md" in files:
            first = matches[0][1]
            method = brief(entries[first].idea()) or "unknown"
            print(f"  Method to compare ({first}): {method}")
        if "SKILL.md" not in files:
            idea = "inspect changed support files"
        print(f"  Unique contribution to verify: {brief(idea) or 'unknown'}")
        print(f"  Evidence: {', '.join(evidence)}")
        print("  Semantic review pending. Check methods, metadata and callers.")
