"""Exercise the installed workflow's actual gh commands against a stateful fake."""

import importlib.util
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/finishing-a-development-branch"
spec = importlib.util.spec_from_file_location("metadata", SKILL / "scripts/github_metadata.py")
metadata = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metadata)

REPO = "fixture/widgets"
ROOT = f"repos/{REPO}"
ISSUE = ROOT + "/issues/17"
VALUES = ISSUE + "/issue-field-values"
FAILURE = {
    "expected": "Saved filters survive a reload",
    "observed": "Reload resets all filters on the release candidate",
    "blocks_release": "The release gate requires the persistence check",
    "workaround": "Reapply the filters manually",
    "localized": "One serializer and its regression test",
    "target_date": "2028-02-29",
}


class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.item = {"number": 17, "type": None, "labels": [{"name": "keep"}],
                     "repository_url": "https://api.github.com/" + ROOT,
                     "assignees": [{"login": "unchanged"}]}
        self.fields = [
            {"name": name, "fullDatabaseId": str(fid), "__typename": "IssueFieldSingleSelect",
             "options": [{"name": v} for v in ("High", "Medium", "Low")]}
            for fid, name in [(72, "Priority"), (8, "Effort"), (45, "Severity")]
        ]
        self.fields.append({"name": "Target date", "fullDatabaseId": "63",
                            "__typename": "IssueFieldDate"})
        self.values = {91: "unrelated"}
        self.writes = []
        self.denied = self.dropped = None
        fake = patch.object(metadata.subprocess, "run", side_effect=self.gh)
        fake.start()
        self.addCleanup(fake.stop)

    def gh(self, args, *, input, **kwargs):
        self.assertEqual(args[:2], ["gh", "api"])
        path, method = args[2], args[args.index("--method") + 1]
        body = json.loads(input) if input else None
        if path == "graphql":
            self.assertEqual(body["variables"], {"owner": "fixture", "repo": "widgets"})
            self.assertIn("issueFields(", body["query"])
            data = {"data": {"repository": {"viewerCanSeeIssueFields": True, "issueFields": {
                "nodes": self.fields, "pageInfo": {"hasNextPage": False}}}}}
        elif method == "GET":
            if path == ISSUE:
                data = self.item
            elif path == ROOT + "/issue-types":
                data = [{"name": n, "is_enabled": True}
                        for n in ("Bug", "Task", "Experiment", "Feature", "Documentation")]
            elif path == VALUES:
                data = [{"issue_field_id": fid, **({"value": 9, "single_select_option": {"name": v}}
                         if fid in (72, 8, 45) else {"value": v})} for fid, v in self.values.items()]
            elif path == ROOT + "/labels":
                data = [{"name": "enhancement"}, {"name": "bug"}]
            elif path == ISSUE + "/labels":
                data = self.item["labels"]
            else:
                self.fail(path)
        else:
            self.writes.append((method, path, body))
            if self.denied == path:
                return subprocess.CompletedProcess(args, 1, "", "gh: Forbidden (HTTP 403)")
            if path != self.dropped:
                if path == ISSUE:
                    self.item["type"] = {"name": body["type"]}
                elif path == VALUES:
                    self.values.update({v["field_id"]: v["value"] for v in body["issue_field_values"]})
                elif path == ISSUE + "/labels":
                    self.item["labels"].extend({"name": v} for v in body["labels"])
                else:
                    self.fail(path)
            data = {}
        if "--paginate" in args:
            data = [data[:1], data[1:]]
        return subprocess.CompletedProcess(args, 0, json.dumps(data), "")

    def test_infers_from_evidence_and_verifies_native_writes(self):
        result = metadata.sync(REPO, "issue", 17, FAILURE, apply=True)
        self.assertEqual(self.writes, [
            ("PATCH", ISSUE, {"type": "Bug"}),
            ("POST", VALUES, {"issue_field_values": [
                {"field_id": 72, "value": "High"}, {"field_id": 8, "value": "Low"},
                {"field_id": 45, "value": "Medium"}, {"field_id": 63, "value": "2028-02-29"},
            ]}),
        ])
        self.assertEqual(set(result["result"].values()), {"verified"})
        self.assertEqual(self.values[91], "unrelated")
        self.writes.clear()
        metadata.sync(REPO, "issue", 17, FAILURE, apply=True)
        self.assertFalse(self.writes)

    def test_other_deliverables_do_not_get_bug_severity_or_guessed_dates(self):
        for evidence, expected in [
            ({"maintenance": "Rebuild the existing search index"}, "Task"),
            ({"new_capability": "Allow saving searches"}, "Feature"),
            ({"docs_only": "Explain how to save searches"}, "Documentation"),
            ({"hypothesis": "Caching reduces lag", "measurement": "Compare p95"}, "Experiment"),
        ]:
            with self.subTest(expected=expected):
                self.item["type"] = None
                self.writes.clear()
                metadata.sync(REPO, "issue", 17, dict(evidence, blocked="Example only"), apply=True)
                self.assertEqual(self.writes, [("PATCH", ISSUE, {"type": expected})])

    def test_unknowns_conflicts_preview_and_invalid_inputs(self):
        metadata.sync(REPO, "issue", 17, FAILURE)
        metadata.sync(REPO, "issue", 17, {}, apply=True)
        metadata.sync(REPO, "issue", 17, {"expected": "A", "observed": "A"}, apply=True)
        metadata.sync(REPO, "issue", 17, {"maintenance": "Upgrade", "docs_only": "Guide",
                      "localized": "One file", "migration": "Many systems"}, apply=True)
        for bad in [{"target_date": "2027-02-29"}, {"assignees": ["anyone"]}, {"observed": ""}]:
            with self.assertRaises(ValueError):
                metadata.sync(REPO, "issue", 17, bad, apply=True)
        self.assertFalse(self.writes)

    def test_update_preserves_existing_values_unless_authorized(self):
        self.item["type"] = {"name": "Task"}
        self.values.update({72: "Low", 63: "2027-01-01"})
        result = metadata.sync(REPO, "issue", 17, FAILURE, apply=True)
        self.assertEqual(self.writes, [("POST", VALUES, {"issue_field_values": [
            {"field_id": 8, "value": "Low"}]})])
        self.assertIn("preserved", result["result"]["Type"])
        metadata.sync(REPO, "issue", 17, FAILURE, apply=True, replace=["Priority"])
        self.assertEqual(self.values[72], "High")
        self.assertEqual(self.values[63], "2027-01-01")

    def test_missing_fields_options_and_denial(self):
        self.fields.pop()
        self.fields[0]["options"] = []
        self.denied = VALUES
        report = metadata.sync(REPO, "issue", 17, FAILURE, apply=True)["result"]
        self.assertIn("unavailable", report["Target date"])
        self.assertIn("unavailable", report["Priority"])
        self.assertIn("403", report["Effort"])
        self.assertEqual(report["Type"], "verified")
        self.assertEqual(self.values, {91: "unrelated"})

    def test_type_denial_does_not_block_independent_fields(self):
        self.denied = ISSUE
        report = metadata.sync(REPO, "issue", 17, FAILURE, apply=True)["result"]
        self.assertIn("403", report["Type"])
        self.assertIn("skipped", report["Severity"])
        self.assertNotIn(45, self.values)
        self.assertEqual(report["Effort"], "verified")

    def test_existing_bug_can_receive_new_impact_evidence(self):
        self.item["type"] = {"name": "Bug"}
        result = metadata.sync(REPO, "issue", 17, {"blocked": "No user can save"}, apply=True)
        self.assertEqual(result["result"]["Severity"], "verified")
        self.assertEqual(self.writes, [("POST", VALUES, {"issue_field_values": [
            {"field_id": 45, "value": "High"}]})])

    def test_redirected_repository_stops_before_writing(self):
        self.item["repository_url"] = "https://api.github.com/repos/other/widgets"
        with self.assertRaises(ValueError):
            metadata.sync(REPO, "issue", 17, FAILURE, apply=True)
        self.assertFalse(self.writes)

    def test_success_status_is_not_proof(self):
        self.dropped = ISSUE
        report = metadata.sync(REPO, "issue", 17, FAILURE, apply=True)["result"]
        self.assertIn("unverified", report["Type"])
        self.assertNotIn(45, self.values)
        self.dropped = VALUES
        report = metadata.sync(REPO, "issue", 17, FAILURE, apply=True)["result"]
        self.assertEqual(report["Severity"], "unverified")

    def test_pr_only_adds_an_existing_label_and_does_not_follow_links(self):
        self.item["pull_request"] = {}
        with self.assertRaises(ValueError):
            metadata.sync(REPO, "issue", 17, FAILURE, apply=True)
        result = metadata.sync(REPO, "pr", 17, {"new_capability": "Allow saving searches"}, apply=True)
        self.assertEqual(result["result"]["Label"], "verified enhancement")
        metadata.sync(REPO, "pr", 17, {"docs_only": "Explain searches"}, apply=True)
        self.assertEqual(self.writes, [("POST", ISSUE + "/labels", {"labels": ["enhancement"]})])
        self.assertEqual(self.item["labels"][0]["name"], "keep")


if __name__ == "__main__":
    unittest.main()
