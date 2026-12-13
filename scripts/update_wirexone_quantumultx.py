#!/usr/bin/env python3
"""Update the independent Wirex One Quantumult X rule resource."""

from pathlib import Path

from quantumultx_rule_utils import AppConfig, OutputSpec, run_update_cli


ROOT = Path(__file__).resolve().parents[1]
CONFIG = AppConfig(
    policy="WirexOne",
    manual_relative="data/wirexone_manual_domains.txt",
    excluded_relative="data/wirexone_excluded_domains.txt",
    candidates_relative="data/wirexone_candidates.tsv",
    readme_relatives=(
        "README.md",
        "rule/QuantumultX/WirexOne/README.md",
    ),
    outputs=(
        OutputSpec(
            scope="wirexone-core",
            relative_path="rule/QuantumultX/WirexOne/WirexOne.list",
            name="WirexOne",
            description="Wirex One official app and service domain rules",
            source="Wirex One official sources and reviewed public upstreams",
            minimum_rules=2,
            count_marker="WIREXONE_MAIN_COUNTS",
            updated_marker="WIREXONE_MAIN_UPDATED",
        ),
    ),
    candidate_scopes=(
        "analytics",
        "blockchain",
        "card",
        "classic-wirex",
        "identity",
        "shared-third-party",
        "status",
        "support",
        "wallet",
        "wirex-shared-core",
    ),
    service_files=(
        "scripts/update_wirexone_quantumultx.py",
        "scripts/validate_wirexone_rules.py",
        "tests/test_wirexone_rules.py",
        ".github/workflows/update-wirexone-quantumultx.yml",
    ),
)


if __name__ == "__main__":
    raise SystemExit(run_update_cli(CONFIG, root=ROOT))
