#!/usr/bin/env python3
"""Validate ClubSim prepaid app and optional network Quantumult X rules."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_clubsim_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    errors: list[str] = []
    main = list(rules_by_scope.get("prepaid-app", ()))
    network = list(rules_by_scope.get("network", ()))
    main_values = {rule.value for rule in main}
    network_values = {rule.value for rule in network}

    if main_values & network_values:
        errors.append("ClubSim prepaid-app and network scopes overlap")
    for rule in main:
        if (
            rule.value in updater.NETWORK_DOMAINS
            or "epdg." in rule.value
            or utils.matches_root(rule.value, "ondemandconnectivity.com")
        ):
            errors.append(
                f"ClubSim main: network domain leaked into main rules: {rule.value}"
            )
    if (root / "rule" / "QuantumultX" / "ClubSim" / "ClubSim-Monthly.list").exists():
        errors.append(
            "ClubSim-Monthly.list exists without independently validated monthly domains"
        )
    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG, root=ROOT, extra_checks=extra_checks
    )
    if errors:
        print("ClubSim validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "ClubSim validation passed: "
        f"{len(rules['prepaid-app'])} main and {len(rules['network'])} network rules."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
