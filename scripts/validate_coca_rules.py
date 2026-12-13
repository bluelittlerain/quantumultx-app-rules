#!/usr/bin/env python3
"""Validate COCA rules, reviewed data, documentation, and product isolation."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_coca_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_BRAND_ROOTS = frozenset(
    {
        "coca-cola.com",
        "coca-colacompany.com",
        "coca.com",
        "wirexapp.com",
    }
)
FORBIDDEN_OTHER_HOSTS = frozenset(
    {
        "wirex.app.link",
        "wirexone.freshdesk.com",
    }
)


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    errors: list[str] = []
    main = list(rules_by_scope.get("coca-core", ()))

    for rule in main:
        if any(
            utils.matches_root(rule.value, forbidden)
            for forbidden in FORBIDDEN_BRAND_ROOTS
        ) or "coca-cola" in rule.value:
            errors.append(
                f"COCA main contains unrelated or Wirex domain: {rule.value}"
            )
        if rule.value in FORBIDDEN_OTHER_HOSTS:
            errors.append(
                f"COCA main contains another product's dedicated host: {rule.value}"
            )

    for name in ("COCA-Web3.list", "COCA-Regional.list"):
        if (root / "rule" / "QuantumultX" / "COCA" / name).exists():
            errors.append(f"unsubstantiated optional output exists: {name}")
    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG, root=ROOT, extra_checks=extra_checks
    )
    if errors:
        print("COCA validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"COCA validation passed: {len(rules['coca-core'])} main rules.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
