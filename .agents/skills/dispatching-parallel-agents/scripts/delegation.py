"""Reference decisions for a serial host coordinator. No discovery, I/O or launches."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Instance:
    model: str
    available: bool
    remaining_5h: float | None  # Host-reported percent, never a session count.
    current: bool


@dataclass(frozen=True)
class Decision:
    action: str
    alias: str | None = None
    model: str | None = None
    remaining_sessions: int = 0  # Exclusive to the child's subtree.


class Budget:
    """One coordinator per allocation. Serialize reservations before dispatch."""

    def __init__(self, remaining):
        self.remaining = remaining if type(remaining) is int and remaining >= 0 else 0

    def reserve(self, order, instances, *, can_pin_and_verify, descendants=0, independent=False):
        """Order contains only authorized aliases. The host supplies fresh eligibility."""
        fallback = Decision("blocked" if independent else "inline")
        if (can_pin_and_verify is not True or not isinstance(order, (list, tuple))
                or type(descendants) is not int
                or not 0 <= descendants < self.remaining):
            return fallback

        for alias in order:
            if not isinstance(alias, str) or not alias.strip():
                return fallback
            route = instances.get(alias)
            if route is None or route.current is not True:
                return fallback
            if route.available is False:
                continue
            quota = route.remaining_5h
            if (route.available is not True or not isinstance(route.model, str) or not route.model.strip()
                    or type(quota) not in (int, float) or not 0 <= quota <= 100):
                return fallback
            if quota == 0:
                continue
            self.remaining -= 1 + descendants
            return Decision("launch", alias, route.model, descendants)
        return fallback
