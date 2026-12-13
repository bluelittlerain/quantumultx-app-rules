from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quantumultx_rule_utils as utils  # noqa: E402
import update_coca_quantumultx as updater  # noqa: E402
import validate_coca_rules as validator  # noqa: E402


class COCAScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        text = (ROOT / updater.CONFIG.manual_relative).read_text(encoding="utf-8")
        cls.entries = utils.parse_manual(text, {"coca-core"})
        cls.exclusions = utils.parse_exclusions(
            (ROOT / updater.CONFIG.excluded_relative).read_text(encoding="utf-8")
        )

    def test_parent_covers_confirmed_coca_hosts(self) -> None:
        roots = [entry.rule for entry in self.entries]
        for host in ("api-prod.coca.xyz", "docs.coca.xyz", "help.coca.xyz"):
            collapsed = utils.process_rules([*roots, utils.Rule("HOST", host)])
            self.assertNotIn(utils.Rule("HOST", host), collapsed)

    def test_dedicated_branch_host_allowed_while_shared_root_rejected(self) -> None:
        rule = utils.Rule("HOST", "wwallet.app.link")
        self.assertEqual(utils.process_rules([rule]), [rule])
        with self.assertRaises(utils.SafetyError):
            utils.process_rules([utils.Rule("HOST-SUFFIX", "app.link")])

    def test_validator_rejects_homonyms_wirex_and_optional_files_using_passed_root(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            temp_root = Path(directory)
            optional = temp_root / "rule" / "QuantumultX" / "COCA" / "COCA-Web3.list"
            optional.parent.mkdir(parents=True)
            optional.write_text("# test\n", encoding="utf-8")

            errors = validator.extra_checks(
                {
                    "coca-core": [
                        utils.Rule("HOST-SUFFIX", "coca-cola.com"),
                        utils.Rule("HOST-SUFFIX", "wirexapp.com"),
                    ]
                },
                temp_root,
            )
            self.assertGreaterEqual(len(errors), 3)


if __name__ == "__main__":
    unittest.main()
