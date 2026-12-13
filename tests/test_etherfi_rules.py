from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quantumultx_rule_utils as utils  # noqa: E402
import update_etherfi_quantumultx as updater  # noqa: E402
import validate_etherfi_rules as validator  # noqa: E402


class EtherFiScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        text = (ROOT / updater.CONFIG.manual_relative).read_text(encoding="utf-8")
        cls.entries = utils.parse_manual(text, {"main"})
        cls.exclusions = utils.parse_exclusions(
            (ROOT / updater.CONFIG.excluded_relative).read_text(encoding="utf-8")
        )

    def test_shared_wallet_services_are_excluded(self) -> None:
        for domain in ("reown.com", "walletconnect.com", "walletconnect.org"):
            self.assertIn(domain, self.exclusions)
            with self.assertRaises(utils.SafetyError):
                utils.process_rules([utils.Rule("HOST-SUFFIX", domain)])

    def test_external_doc_and_deeplink_are_rejected_by_validator(self) -> None:
        approved = {entry.rule.value for entry in self.entries}
        self.assertNotIn("etherfi.gitbook.io", approved)
        self.assertNotIn("etherfi.onelink.me", approved)
        errors = validator.extra_checks(
            {"main": [utils.Rule("HOST", "etherfi.gitbook.io")]}, ROOT
        )
        self.assertTrue(errors)

    def test_no_unsubstantiated_web3_output(self) -> None:
        self.assertEqual([spec.scope for spec in updater.CONFIG.outputs], ["main"])
        self.assertFalse(
            (ROOT / "rule/QuantumultX/EtherFi/EtherFi-Web3.list").exists()
        )


if __name__ == "__main__":
    unittest.main()
