#!/usr/bin/env python3
"""Update the independent COCA Quantumult X rule resource."""

from pathlib import Path

from quantumultx_rule_utils import AppConfig, OutputSpec, run_update_cli


ROOT = Path(__file__).resolve().parents[1]
CONFIG = AppConfig(
    policy="COCA",
    manual_relative="data/coca_manual_domains.txt",
    excluded_relative="data/coca_excluded_domains.txt",
    candidates_relative="data/coca_candidates.tsv",
    readme_relatives=(
        "README.md",
        "rule/QuantumultX/COCA/README.md",
    ),
    outputs=(
        OutputSpec(
            scope="coca-core",
            relative_path="rule/QuantumultX/COCA/COCA.list",
            name="COCA",
            description="COCA crypto card and wallet official app and service domain rules",
            source="COCA official sources and reviewed public upstreams",
            minimum_rules=2,
            count_marker="COCA_MAIN_COUNTS",
            updated_marker="COCA_MAIN_UPDATED",
        ),
    ),
    candidate_scopes=(
        "analytics",
        "authentication",
        "card",
        "classic-wirex",
        "exchange",
        "shared-third-party",
        "status",
        "support",
        "walletconnect",
        "web3",
        "wirex-shared",
        "wirexone",
    ),
    service_files=(
        "scripts/update_coca_quantumultx.py",
        "scripts/validate_coca_rules.py",
        "tests/test_coca_rules.py",
        ".github/workflows/update-coca-quantumultx.yml",
    ),
)


if __name__ == "__main__":
    raise SystemExit(run_update_cli(CONFIG, root=ROOT))
