#!/usr/bin/env python3
"""Validate Wirex One rules, reviewed data, documentation, and isolation."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_wirexone_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_UNCONFIRMED_ROOTS = frozenset(
    {
        "wirex.com",
        "wirexapp.tech",
        "wirexpaychain.com",
    }
)


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    errors: list[str] = []
    main = list(rules_by_scope.get("wirexone-core", ()))

    for rule in main:
        if any(
            utils.matches_root(rule.value, forbidden)
            for forbidden in FORBIDDEN_UNCONFIRMED_ROOTS
        ) or rule.value == "wirex.app.link":
            errors.append(
                f"WirexOne main contains unconfirmed or separate-product domain: {rule.value}"
            )
    for name in ("WirexOne-Web3.list", "WirexOne-Regional.list"):
        if (root / "rule" / "QuantumultX" / "WirexOne" / name).exists():
            errors.append(f"unsubstantiated optional output exists: {name}")
    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG, root=ROOT, extra_checks=extra_checks
    )
    if errors:
        print("Wirex One validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Wirex One validation passed: {len(rules['wirexone-core'])} main rules.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
