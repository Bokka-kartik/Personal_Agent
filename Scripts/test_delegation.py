"""Offline delegation decisions and the actual context-free BMad handoffs."""
from pathlib import Path
import sys
import tomllib
import unittest


LIB = Path(__file__).resolve().parents[1] / ".agents" / "skills"
sys.path.insert(0, str(LIB / "dispatching-parallel-agents" / "scripts"))
from delegation import Budget, Instance


def workflow(skill):
    return tomllib.loads((LIB / skill / "customize.toml").read_text(encoding="utf-8"))["workflow"]


class HandoffTests(unittest.TestCase):
    def test_implementation_worker_receives_only_its_reserved_sessions(self):
        for skill in ("bmad-build", "bmad-build-auto"):
            with self.subTest(skill=skill):
                step = (LIB / skill / "step-03-implement.md").read_text(encoding="utf-8")
                handoff = workflow(skill)["implementation_handoff"]
                # Only the quoted prompt reaches this worker, without the parent's history.
                prompt = "\n".join(line[1:] for line in handoff.splitlines() if line.startswith(">"))
                self.assertIn("{{ workflow.implementation_handoff }}", step)
                self.assertIn("{remaining_sessions}", step)
                for grant in (0, 2):
                    parent = Budget(3)
                    child = parent.reserve(["worker"], {"worker": Instance("small", True, 40, True)},
                                           can_pin_and_verify=True, descendants=grant)
                    delivered = prompt.format(plan_file="ticket.md", remaining_sessions=child.remaining_sessions)
                    self.assertIn(f"remaining_sessions={grant}", delivered)
                    self.assertRegex(delivered, r"(?i)zero.*inline.*blocked")

    def test_unattended_ticket_worker_receives_a_share(self):
        worker = workflow("bmad-agent-dev")["unattended_worker"]
        self.assertIn("remaining_sessions=0", worker.replace("{remaining_sessions}", "0"))


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.order = ["preferred", "backup"]
        self.instances = {
            "parent": Instance("large", True, 12, True),
            "preferred": Instance("small", True, 40, True),
            "backup": Instance("large", True, 90, True),
        }

    def reserve(self, budget, **options):
        return budget.reserve(self.order, self.instances, can_pin_and_verify=True, **options)

    def test_child_uses_owner_order_without_migrating_parent_or_resetting_budget(self):
        budget = Budget(1)
        # Two host snapshots, three percentage points apart.
        self.instances["parent"] = Instance("large", True, 9, True)
        child = self.reserve(budget)
        self.assertEqual((child.action, child.alias, child.model), ("launch", "preferred", "small"))
        self.assertEqual(self.instances["parent"].remaining_5h, 9)
        self.assertEqual((budget.remaining, child.remaining_sessions), (0, 0))
        self.order = ["backup"]
        self.assertEqual(self.reserve(budget).action, "inline")
        self.assertEqual(self.reserve(Budget(child.remaining_sessions), independent=True).action,
                         "blocked")

    def test_siblings_and_descendants_cannot_spend_the_same_grant(self):
        root = Budget(3)
        first = self.reserve(root, descendants=1)
        second = self.reserve(root)
        self.assertEqual((root.remaining, first.remaining_sessions, second.remaining_sessions), (0, 1, 0))
        child = Budget(first.remaining_sessions)
        self.order = ["backup"]
        grandchild = self.reserve(child)
        self.assertEqual((grandchild.alias, grandchild.remaining_sessions), ("backup", 0))
        self.assertEqual(self.reserve(child).action, "inline")
        self.assertEqual(self.reserve(root, independent=True).action, "blocked")

    def test_fallback_requires_confirmed_unavailability_and_authorization(self):
        for available, remaining in ((True, 0), (False, None)):
            self.instances["preferred"] = Instance("small", available, remaining, True)
            self.assertEqual(self.reserve(Budget(1)).alias, "backup")
        self.order = ["preferred"]
        self.assertEqual(self.reserve(Budget(1), independent=True).action, "blocked")

    def test_unknown_quota_stale_data_or_unsupported_targeting_cannot_route(self):
        budget = Budget(1)
        for quota, current in ((None, True), (80, False), (-1, True), (101, True), (True, True)):
            self.instances["preferred"] = Instance("small", True, quota, current)
            self.assertEqual(self.reserve(budget).action, "inline")
        self.order = ["unknown", "backup"]
        self.assertEqual(self.reserve(budget, independent=True).action, "blocked")
        self.assertEqual(budget.reserve(["backup"], self.instances, can_pin_and_verify=False).action,
                         "inline")
        self.assertEqual(budget.remaining, 1)

    def test_only_explicit_routes_can_spend_a_session(self):
        for alias, model in (("", "small"), ("preferred", " "), ("preferred", None)):
            with self.subTest(alias=alias, model=model):
                route = Budget(1).reserve([alias], {alias: Instance(model, True, 90, True)},
                                          can_pin_and_verify=True)
                self.assertEqual(route.action, "inline")

    def test_invalid_or_oversized_grants_cannot_create_sessions(self):
        budget = Budget(1)
        for grant in (-1, True, 0.5, 1):
            self.assertEqual(self.reserve(budget, descendants=grant).action, "inline")
        self.assertEqual(budget.remaining, 1)
        for grant in (None, -1, "1", True):
            self.assertEqual(self.reserve(Budget(grant)).action, "inline")
