#!/usr/bin/env python3
"""Validate OKX core and optional Web3 Quantumult X rules."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping, Sequence

import quantumultx_rule_utils as utils
import update_okx_quantumultx as updater


ROOT = Path(__file__).resolve().parents[1]


def extra_checks(
    rules_by_scope: Mapping[str, Sequence[utils.Rule]], root: Path
) -> list[str]:
    del root
    errors: list[str] = []
    main = list(rules_by_scope.get("main", ()))
    web3 = list(rules_by_scope.get("web3", ()))
    main_values = {rule.value for rule in main}
    web3_values = {rule.value for rule in web3}

    if main_values & web3_values:
        errors.append("OKX main and Web3 scopes overlap")
    for forbidden in ("xlayer.tech", "oklink.com"):
        if forbidden in main_values:
            errors.append(f"OKX main: Web3 domain mixed in: {forbidden}")
    for rule in [*main, *web3]:
        if utils.matches_root(rule.value, "cloudflare.net"):
            errors.append(f"OKX: Cloudflare CNAME was included: {rule.value}")
    return errors


def main() -> int:
    errors, rules = utils.validate_service(
        updater.CONFIG, root=ROOT, extra_checks=extra_checks
    )
    if errors:
        print("OKX validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "OKX validation passed: "
        f"{len(rules['main'])} main and {len(rules['web3'])} Web3 rules."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
