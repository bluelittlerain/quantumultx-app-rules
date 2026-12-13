from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quantumultx_rule_utils as utils  # noqa: E402
import update_binance_quantumultx as updater  # noqa: E402
import validate_binance_rules as validator  # noqa: E402


class BinanceScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        text = (ROOT / updater.CONFIG.manual_relative).read_text(encoding="utf-8")
        cls.entries = utils.parse_manual(
            text, {spec.scope for spec in updater.CONFIG.outputs}
        )

    def test_binance_us_is_not_in_global_main(self) -> None:
        main = {entry.rule.value for entry in self.entries if entry.scope == "main"}
        self.assertNotIn("binance.us", main)

    def test_historical_binancezh_is_not_in_main(self) -> None:
        main = {entry.rule.value for entry in self.entries if entry.scope == "main"}
        self.assertFalse(any(value.startswith("binancezh.") for value in main))

    def test_appsflyer_domains_are_excluded(self) -> None:
        values = {entry.rule.value for entry in self.entries}
        self.assertFalse(
            any(
                utils.matches_root(value, "appsflyer.com")
                or utils.matches_root(value, "appsflyersdk.com")
                for value in values
            )
        )
        errors = validator.extra_checks(
            {"main": [utils.Rule("HOST", "zftksc.launches.appsflyersdk.com")]},
            ROOT,
        )
        self.assertTrue(errors)

    def test_unverified_appsflayer_is_not_approved(self) -> None:
        values = {entry.rule.value for entry in self.entries}
        self.assertNotIn("appsflayer.com", values)


if __name__ == "__main__":
    unittest.main()
