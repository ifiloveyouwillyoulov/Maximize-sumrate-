"""Decision gate for reusing MetaDE hyperparameters across realizations."""

from dataclasses import dataclass
import json
import os


@dataclass(frozen=True)
class TransferPolicy:
    """Predeclared acceptance criteria for landscape-safe transfer."""
    max_median_loss: float = 1.0
    max_p90_loss: float = 5.0
    min_realizations: int = 6
    require_same_configuration: bool = True

    def decide(self, median_loss, p90_loss, realizations,
               same_configuration=True):
        checks = {
            "enough_realizations": realizations >= self.min_realizations,
            "same_configuration": (
                same_configuration or not self.require_same_configuration),
            "median_within_limit": median_loss <= self.max_median_loss,
            "p90_within_limit": p90_loss <= self.max_p90_loss,
        }
        allowed = all(checks.values())
        failed = [name for name, passed in checks.items() if not passed]
        reason = "approved" if allowed else "failed: " + ", ".join(failed)
        return {
            "allowed": allowed,
            "reason": reason,
            "checks": checks,
            "median_loss": float(median_loss),
            "p90_loss": float(p90_loss),
            "realizations": int(realizations),
        }

    def decide_from_summary(self, summary, objective):
        entry = summary.get(objective)
        if entry is None:
            return {"allowed": False, "reason": "no landscape benchmark"}
        return self.decide(
            entry["median"], entry.get("p90", float("inf")),
            entry.get("realizations", self.min_realizations),
            entry.get("same_configuration", True),
        )


def load_decision(path, objective, policy=None):
    """Load a landscape summary and return a conservative decision."""
    policy = TransferPolicy() if policy is None else policy
    if not os.path.exists(path):
        return {"allowed": False, "reason": "no landscape benchmark"}
    with open(path, encoding="utf-8") as handle:
        summary = json.load(handle)
    return policy.decide_from_summary(summary, objective)
