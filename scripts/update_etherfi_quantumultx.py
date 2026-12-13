#!/usr/bin/env python3
"""Update the independent Ether.fi Quantumult X rule resource."""

from pathlib import Path

from quantumultx_rule_utils import AppConfig, OutputSpec, run_update_cli


ROOT = Path(__file__).resolve().parents[1]
CONFIG = AppConfig(
    policy="EtherFi",
    manual_relative="data/etherfi_manual_domains.txt",
    excluded_relative="data/etherfi_excluded_domains.txt",
    candidates_relative="data/etherfi_candidates.tsv",
    readme_relatives=(
        "README.md",
        "rule/QuantumultX/EtherFi/README.md",
    ),
    outputs=(
        OutputSpec(
            scope="main",
            relative_path="rule/QuantumultX/EtherFi/EtherFi.list",
            name="EtherFi",
            description="Ether.fi official app and core first-party service domain rules",
            source=(
                "ether.fi official website, Help Center, documentation, "
                "and official app listings"
            ),
            minimum_rules=1,
            count_marker="ETHERFI_MAIN_COUNTS",
            updated_marker="ETHERFI_MAIN_UPDATED",
        ),
    ),
    service_files=(
        "scripts/update_etherfi_quantumultx.py",
        "scripts/validate_etherfi_rules.py",
        "tests/test_etherfi_rules.py",
        ".github/workflows/update-etherfi-quantumultx.yml",
    ),
)


if __name__ == "__main__":
    raise SystemExit(run_update_cli(CONFIG, root=ROOT))
