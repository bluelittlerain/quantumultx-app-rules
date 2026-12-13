#!/usr/bin/env python3
"""Validate Bybit global and optional regional Quantumult X rules."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_bybit_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    errors: list[str] = []
    main = list(rules_by_scope.get("main", ()))
    regional = list(rules_by_scope.get("regional", ()))
    main_values = {rule.value for rule in main}
    regional_values = {rule.value for rule in regional}

    if main_values & regional_values:
        errors.append("Bybit main and regional scopes overlap")

    try:
        manual_entries = utils.parse_manual(
            utils.read_utf8(root / updater.CONFIG.manual_relative),
            {"main", "regional"},
        )
        exclusions = utils.parse_exclusions(
            utils.read_utf8(root / updater.CONFIG.excluded_relative)
        )
    except utils.RuleError as exc:
        return [f"Bybit approved data: {exc}"]

    manual_main = [entry.rule for entry in manual_entries if entry.scope == "main"]
    manual_regional = utils.process_rules(
        entry.rule for entry in manual_entries if entry.scope == "regional"
    )
    if regional != manual_regional:
        errors.append(
            "Bybit regional: formal rules do not match approved manual data"
        )
    if main and utils.process_rules([*main, *manual_main]) != main:
        errors.append(
            "Bybit main: missing one or more approved manual main rules"
        )
    for rule in manual_main:
        if utils.is_excluded(rule, exclusions):
            errors.append(
                f"Bybit manual main rule is also excluded: {rule.kind},{rule.value}"
            )
    for rule in main:
        if utils.is_excluded(rule, exclusions, match_host_subdomains=True):
            errors.append(
                f"Bybit main contains excluded domain: {rule.kind},{rule.value}"
            )
    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG,
        root=ROOT,
        verify_manual_match=False,
        check_manual_exclusions=False,
        extra_checks=extra_checks,
    )
    if errors:
        print("Bybit validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "Bybit validation passed: "
        f"{len(rules['main'])} main and {len(rules['regional'])} regional rules."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
