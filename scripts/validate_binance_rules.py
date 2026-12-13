#!/usr/bin/env python3
"""Validate Binance core, ecosystem, and regional Quantumult X rules."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_binance_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    del root
    errors: list[str] = []
    main = list(rules_by_scope.get("main", ()))
    ecosystem = list(rules_by_scope.get("ecosystem", ()))
    regional = list(rules_by_scope.get("regional", ()))
    main_values = {rule.value for rule in main}
    ecosystem_values = {rule.value for rule in ecosystem}
    regional_values = {rule.value for rule in regional}

    if main_values & ecosystem_values:
        errors.append("Binance main and ecosystem scopes overlap")
    if main_values & regional_values:
        errors.append("Binance main and regional scopes overlap")
    if ecosystem_values & regional_values:
        errors.append("Binance ecosystem and regional scopes overlap")

    for rule in main:
        if rule.value == "binance.us":
            errors.append("Binance main: Binance.US must remain regional")
        if rule.value.startswith("binancezh.") or rule.value in {
            "bnappzh.co",
            "bnbzh.ac",
        }:
            errors.append(f"Binance main: historical mirror included: {rule.value}")
        if rule.value == "appsflayer.com":
            errors.append("Binance main: unverified appsflayer.com is forbidden")

    for rule in [*main, *ecosystem, *regional]:
        if utils.matches_root(rule.value, "appsflyer.com") or utils.matches_root(
            rule.value, "appsflyersdk.com"
        ):
            errors.append(
                f"Binance: AppsFlyer attribution domain is forbidden: {rule.value}"
            )

    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG, root=ROOT, extra_checks=extra_checks
    )
    if errors:
        print("Binance validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "Binance validation passed: "
        f"{len(rules['main'])} main, {len(rules['ecosystem'])} ecosystem, "
        f"{len(rules['regional'])} regional rules."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
