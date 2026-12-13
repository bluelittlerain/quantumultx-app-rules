#!/usr/bin/env python3
"""Validate Ether.fi Quantumult X rules and public documentation."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_etherfi_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_EXTERNAL_HOSTS = frozenset(
    {
        "etherfi.gitbook.io",
        "etherfi.onelink.me",
    }
)


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    errors: list[str] = []
    main = list(rules_by_scope.get("main", ()))

    for rule in main:
        if rule.value in FORBIDDEN_EXTERNAL_HOSTS:
            errors.append(
                f"EtherFi main contains excluded external host: {rule.value}"
            )
    if (root / "rule" / "QuantumultX" / "EtherFi" / "EtherFi-Web3.list").exists():
        errors.append(
            "EtherFi-Web3.list exists without an approved independent first-party root"
        )
    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG, root=ROOT, extra_checks=extra_checks
    )
    if errors:
        print("EtherFi validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"EtherFi validation passed: {len(rules['main'])} main rules.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
