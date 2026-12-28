from __future__ import annotations

import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quantumultx_rule_utils as utils  # noqa: E402
import update_bybit_quantumultx as updater  # noqa: E402
import validate_bybit_rules as validator  # noqa: E402


def yaml_source(count: int, extra: tuple[str, ...] = ()) -> str:
    lines = ["payload:"]
    lines.extend(f"  - +.upstream{index}.example" for index in range(count))
    lines.extend(f"  - {item}" for item in extra)
    return "\n".join(lines) + "\n"


class BybitSafeUpdateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "data").mkdir(parents=True)
        (self.root / "rule" / "QuantumultX" / "Bybit").mkdir(parents=True)
        (self.root / "data" / "bybit_manual_domains.txt").write_text(
            "# type,domain,scope,source\n"
            "HOST-SUFFIX,bybit.com,main,official docs\n"
            "HOST-SUFFIX,bybit.eu,regional,official regional docs\n",
            encoding="utf-8",
        )
        (self.root / "data" / "bybit_excluded_domains.txt").write_text(
            "# domain,reason\n"
            "bybit.eu,regional only\n"
            "cloudflare.com,shared CDN root\n"
            "wsot2022.com,historical 2022 campaign\n",
            encoding="utf-8",
        )
        readme = (
            "# Test\n"
            "https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bybit/Bybit.list\n"
            "https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bybit/Bybit-Regional.list\n"
            "<!-- BYBIT_MAIN_COUNTS_START -->0<!-- BYBIT_MAIN_COUNTS_END -->\n"
            "<!-- BYBIT_MAIN_UPDATED_START -->2026-01-01 00:00:00 UTC<!-- BYBIT_MAIN_UPDATED_END -->\n"
            "<!-- BYBIT_REGIONAL_COUNTS_START -->0<!-- BYBIT_REGIONAL_COUNTS_END -->\n"
            "<!-- BYBIT_REGIONAL_UPDATED_START -->2026-01-01 00:00:00 UTC<!-- BYBIT_REGIONAL_UPDATED_END -->\n"
        )
        (self.root / "README.md").write_text(readme, encoding="utf-8")
        (self.root / "rule" / "QuantumultX" / "Bybit" / "README.md").write_text(
            readme, encoding="utf-8"
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def _prepare(self, text: str, **kwargs: object) -> utils.UpdatePlan:
        return updater.prepare_update(
            root=self.root,
            fetcher=lambda: ("https://upstream.invalid/bybit.yaml", text),
            **kwargs,
        )

    def test_exclusions_filter_shared_regional_and_wsot2022_before_safety_check(
        self,
    ) -> None:
        source = yaml_source(
            8,
            extra=(
                "+.cloudflare.com",
                "+.bybit.eu",
                "+.wsot2022.com",
            ),
        )
        plan = self._prepare(
            source, now=dt.datetime(2026, 7, 28, tzinfo=dt.timezone.utc)
        )
        for item in plan.files:
            utils.atomic_write(item.path, item.new_content)
        main_text = (
            self.root / "rule" / "QuantumultX" / "Bybit" / "Bybit.list"
        ).read_text(encoding="utf-8")
        regional_text = (
            self.root / "rule" / "QuantumultX" / "Bybit" / "Bybit-Regional.list"
        ).read_text(encoding="utf-8")

        self.assertIn("HOST-SUFFIX,bybit.com,Bybit", main_text)
        self.assertNotIn("cloudflare.com", main_text)
        self.assertNotIn("bybit.eu", main_text)
        self.assertNotIn("wsot2022.com", main_text)
        self.assertIn("HOST-SUFFIX,bybit.eu,Bybit", regional_text)
        self.assertIn("# DESCRIPTION:", main_text)
        self.assertIn("# TOTAL: 9\n\nHOST-SUFFIX,", main_text)

        errors, _ = utils.validate_service(
            updater.CONFIG,
            root=self.root,
            verify_manual_match=False,
            check_manual_exclusions=False,
            extra_checks=validator.extra_checks,
        )
        self.assertEqual(errors, [])

    def test_unexcluded_shared_root_from_upstream_still_fails_safety_check(
        self,
    ) -> None:
        source = yaml_source(8, extra=("+.cloudfront.net",))
        with self.assertRaises(utils.SafetyError):
            self._prepare(source)

    def test_empty_and_html_upstream_do_not_overwrite_existing_file(self) -> None:
        output = self.root / "rule" / "QuantumultX" / "Bybit" / "Bybit.list"
        output.write_text("keep existing\n", encoding="utf-8")
        for payload in ("", "<!doctype html><html><body>error</body></html>"):
            with self.assertRaises(utils.UpstreamError):
                self._prepare(payload)
            self.assertEqual(output.read_text(encoding="utf-8"), "keep existing\n")

    def test_abnormal_count_drop_is_blocked(self) -> None:
        old_rules = [
            utils.Rule("HOST-SUFFIX", f"old{index}.example") for index in range(20)
        ]
        old_content, _, _ = utils.render_rule_file(
            spec=updater.CONFIG.outputs[0],
            policy="Bybit",
            rules=old_rules,
            old_content="",
            now=dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc),
        )
        (self.root / "rule" / "QuantumultX" / "Bybit" / "Bybit.list").write_text(
            old_content, encoding="utf-8"
        )
        with self.assertRaises(utils.SafetyError):
            self._prepare(yaml_source(8))

    def test_unchanged_body_preserves_timestamp(self) -> None:
        source = yaml_source(8)
        plan1 = self._prepare(
            source, now=dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
        )
        for item in plan1.files:
            utils.atomic_write(item.path, item.new_content)

        plan2 = self._prepare(
            source, now=dt.datetime(2026, 7, 28, tzinfo=dt.timezone.utc)
        )
        self.assertFalse(plan2.changed)


class BybitRepositoryDataTests(unittest.TestCase):
    def test_historical_and_telemetry_domains_are_excluded(self) -> None:
        exclusions = utils.parse_exclusions(
            (ROOT / updater.CONFIG.excluded_relative).read_text(encoding="utf-8")
        )
        for domain in (
            "wsot2022.com",
            "ffbbbdc6d3c353211fe2ba39c9f744cd.com",
            "ffe390afd658c19dcbf707e0597b846d.de",
        ):
            self.assertIn(domain, exclusions)


if __name__ == "__main__":
    unittest.main()
