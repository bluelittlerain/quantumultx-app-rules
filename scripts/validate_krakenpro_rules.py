#!/usr/bin/env python3
"""Validate Kraken Pro Quantumult X rules and reviewed domain data."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_krakenpro_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_COLLISION_ROOTS = frozenset(
    {
        "krak.app",
        "kraken.io",
        "kraken.pro",
        "kraken.tech",
        "kraken.zone",
    }
)


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    errors: list[str] = []
    main = list(rules_by_scope.get("main", ()))

    for rule in main:
        if any(
            utils.matches_root(rule.value, forbidden)
            for forbidden in FORBIDDEN_COLLISION_ROOTS
        ):
            errors.append(
                f"KrakenPro main contains unrelated or unconfirmed domain: {rule.value}"
            )
    for name in ("KrakenPro-Web3.list", "KrakenPro-Regional.list"):
        if (root / "rule" / "QuantumultX" / "KrakenPro" / name).exists():
            errors.append(f"unsubstantiated optional output exists: {name}")
    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG, root=ROOT, extra_checks=extra_checks
    )
    if errors:
        print("Kraken Pro validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Kraken Pro validation passed: {len(rules['main'])} main rules.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
