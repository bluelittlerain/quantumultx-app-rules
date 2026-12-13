from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quantumultx_rule_utils as utils  # noqa: E402
import update_krakenpro_quantumultx as updater  # noqa: E402
import validate_krakenpro_rules as validator  # noqa: E402


class KrakenProScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        text = (ROOT / updater.CONFIG.manual_relative).read_text(encoding="utf-8")
        cls.entries = utils.parse_manual(text, {"main"})
        cls.exclusions = utils.parse_exclusions(
            (ROOT / updater.CONFIG.excluded_relative).read_text(encoding="utf-8")
        )

    def test_kraken_parent_covers_core_hosts(self) -> None:
        roots = [entry.rule for entry in self.entries]
        for host in (
            "api.kraken.com",
            "futures.kraken.com",
            "id.kraken.com",
            "ws-auth.kraken.com",
            "ws.kraken.com",
        ):
            collapsed = utils.process_rules([*roots, utils.Rule("HOST", host)])
            self.assertNotIn(utils.Rule("HOST", host), collapsed)

    def test_brand_collisions_and_shared_services_are_excluded(self) -> None:
        for domain in (
            "cloudflare.com",
            "krak.app",
            "kraken.io",
            "kraken.pro",
            "kraken.tech",
            "kraken.zone",
            "onelink.me",
            "walletconnect.com",
        ):
            self.assertIn(domain, self.exclusions)
        errors = validator.extra_checks(
            {"main": [utils.Rule("HOST-SUFFIX", "kraken.io")]}, ROOT
        )
        self.assertTrue(errors)

    def test_no_unsubstantiated_optional_outputs(self) -> None:
        self.assertEqual([spec.scope for spec in updater.CONFIG.outputs], ["main"])
        self.assertFalse(
            (ROOT / "rule/QuantumultX/KrakenPro/KrakenPro-Web3.list").exists()
        )
        self.assertFalse(
            (ROOT / "rule/QuantumultX/KrakenPro/KrakenPro-Regional.list").exists()
        )


if __name__ == "__main__":
    unittest.main()
