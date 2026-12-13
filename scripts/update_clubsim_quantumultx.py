#!/usr/bin/env python3
"""Update independent ClubSim Quantumult X rule resources."""

from pathlib import Path

from quantumultx_rule_utils import AppConfig, OutputSpec, run_update_cli


ROOT = Path(__file__).resolve().parents[1]
NETWORK_DOMAINS = frozenset(
    {
        "csl.prod.ondemandconnectivity.com",
        "hhk.prod.ondemandconnectivity.com",
        "epdg.epc.mnc000.mcc454.pub.3gppnetwork.org",
        "ss.epdg.epc.mnc000.mcc454.pub.3gppnetwork.org",
        "ss.epdg.epc.geo.mnc000.mcc454.pub.3gppnetwork.org",
    }
)
CONFIG = AppConfig(
    policy="ClubSim",
    manual_relative="data/clubsim_manual_domains.txt",
    excluded_relative="data/clubsim_excluded_domains.txt",
    candidates_relative="data/clubsim_candidates.tsv",
    readme_relatives=(
        "README.md",
        "rule/QuantumultX/ClubSim/README.md",
    ),
    outputs=(
        OutputSpec(
            scope="prepaid-app",
            relative_path="rule/QuantumultX/ClubSim/ClubSim.list",
            name="ClubSim",
            description="Club Sim prepaid app account and service rules",
            source="Club Sim official website and official app static resources",
            minimum_rules=1,
            count_marker="CLUBSIM_MAIN_COUNTS",
            updated_marker="CLUBSIM_MAIN_UPDATED",
        ),
        OutputSpec(
            scope="network",
            relative_path="rule/QuantumultX/ClubSim/ClubSim-Network.list",
            name="ClubSim Network",
            description="Club Sim optional eSIM, ePDG and network-service rules",
            source="Reviewed ClubSim public network sources",
            minimum_rules=5,
            count_marker="CLUBSIM_NETWORK_COUNTS",
            updated_marker="CLUBSIM_NETWORK_UPDATED",
        ),
    ),
    candidate_scopes=("monthly-app",),
    service_files=(
        "scripts/discover_clubsim_domains.py",
        "scripts/update_clubsim_quantumultx.py",
        "scripts/validate_clubsim_rules.py",
        "tests/test_clubsim_rules.py",
        ".github/workflows/update-clubsim-quantumultx.yml",
    ),
)


if __name__ == "__main__":
    raise SystemExit(run_update_cli(CONFIG, root=ROOT))
