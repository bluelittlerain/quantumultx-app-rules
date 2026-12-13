from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quantumultx_rule_utils as utils  # noqa: E402
import update_wirexone_quantumultx as updater  # noqa: E402
import validate_wirexone_rules as validator  # noqa: E402


class WirexOneScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        text = (ROOT / updater.CONFIG.manual_relative).read_text(encoding="utf-8")
        cls.entries = utils.parse_manual(text, {"wirexone-core"})
        cls.exclusions = utils.parse_exclusions(
            (ROOT / updater.CONFIG.excluded_relative).read_text(encoding="utf-8")
        )

    def test_parent_covers_confirmed_wirex_hosts(self) -> None:
        roots = [entry.rule for entry in self.entries]
        for host in ("one.wirexapp.com", "help.wirexapp.com", "status.wirexapp.com"):
            collapsed = utils.process_rules([*roots, utils.Rule("HOST", host)])
            self.assertNotIn(utils.Rule("HOST", host), collapsed)

    def test_dedicated_freshdesk_host_allowed_while_root_rejected(self) -> None:
        rule = utils.Rule("HOST", "wirexone.freshdesk.com")
        self.assertEqual(utils.process_rules([rule]), [rule])
        with self.assertRaises(utils.SafetyError):
            utils.process_rules([utils.Rule("HOST-SUFFIX", "freshdesk.com")])

    def test_validator_rejects_unconfirmed_domains_and_honors_passed_root(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            temp_root = Path(directory)
            optional = (
                temp_root / "rule" / "QuantumultX" / "WirexOne" / "WirexOne-Web3.list"
            )
            optional.parent.mkdir(parents=True)
            optional.write_text("# test\n", encoding="utf-8")

            errors = validator.extra_checks(
                {
                    "wirexone-core": [
                        utils.Rule("HOST-SUFFIX", "wirex.com"),
                        utils.Rule("HOST", "wirex.app.link"),
                    ]
                },
                temp_root,
            )
            self.assertGreaterEqual(len(errors), 3)


if __name__ == "__main__":
    unittest.main()
