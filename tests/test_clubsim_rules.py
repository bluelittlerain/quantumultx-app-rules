from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import discover_clubsim_domains as discover  # noqa: E402
import quantumultx_rule_utils as utils  # noqa: E402
import update_clubsim_quantumultx as updater  # noqa: E402
import validate_clubsim_rules as validator  # noqa: E402


UPSTREAM_TEXT = """\
# NAME: ClubSim
DOMAIN,csl.prod.ondemandconnectivity.com
DOMAIN,hhk.prod.ondemandconnectivity.com
DOMAIN,epdg.epc.mnc000.mcc454.pub.3gppnetwork.org
DOMAIN,ss.epdg.epc.mnc000.mcc454.pub.3gppnetwork.org
DOMAIN,ss.epdg.epc.geo.mnc000.mcc454.pub.3gppnetwork.org
"""

OFFICIAL_URL = "https://www.clubsim.com.hk/"
HISTORICAL_CLEARLUV_URL = (
    "https://raw.githubusercontent.com/ClearLuv/iOS_collecton/"
    "main/Rule/ClubSim.list"
)
COMMUNITY_URL_A = "https://raw.githubusercontent.com/example/a/main/ClubSim.list"
COMMUNITY_URL_B = "https://raw.githubusercontent.com/example/b/main/ClubSim.list"
OFFICIAL_HTML = """\
<!doctype html>
<a href="https://www.clubsim.com.hk/en/login">Login</a>
<a href="https://clubsim.page.link/open">App</a>
"""


def make_discovery_fetcher(responses: dict[str, str | BaseException]):
    def fetch(url: str) -> tuple[str, str, str]:
        if url not in responses:
            raise AssertionError(f"unexpected URL: {url}")
        result = responses[url]
        if isinstance(result, BaseException):
            raise result
        content_type = "text/html" if url == OFFICIAL_URL else "text/plain"
        return result, url, content_type

    return fetch


class ClubSimScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        text = (ROOT / updater.CONFIG.manual_relative).read_text(encoding="utf-8")
        cls.entries = utils.parse_manual(
            text, {spec.scope for spec in updater.CONFIG.outputs}
        )

    def test_prepaid_app_and_network_scopes_are_disjoint(self) -> None:
        main = {
            entry.rule.value for entry in self.entries if entry.scope == "prepaid-app"
        }
        network = {
            entry.rule.value for entry in self.entries if entry.scope == "network"
        }
        self.assertTrue(main.isdisjoint(network))
        self.assertFalse(main & updater.NETWORK_DOMAINS)

    def test_network_leak_into_main_is_rejected_by_validator(self) -> None:
        errors = validator.extra_checks(
            {
                "prepaid-app": [
                    utils.Rule("HOST", "epdg.epc.mnc000.mcc454.pub.3gppnetwork.org")
                ],
                "network": [],
            },
            ROOT,
        )
        self.assertTrue(errors)

    def test_dedicated_page_link_host_is_allowed_while_root_is_blocked(self) -> None:
        rule = utils.Rule("HOST", "clubsim.page.link")
        self.assertEqual(utils.process_rules([rule]), [rule])
        with self.assertRaises(utils.SafetyError):
            utils.process_rules([utils.Rule("HOST-SUFFIX", "page.link")])


class DiscoveryTests(unittest.TestCase):
    def _discover(
        self,
        community_responses: dict[str, str | BaseException],
        community_sources: tuple[str, ...],
    ) -> discover.DiscoveryReport:
        responses: dict[str, str | BaseException] = {
            OFFICIAL_URL: OFFICIAL_HTML,
            **community_responses,
        }
        return discover.discover_candidates(
            fetcher=make_discovery_fetcher(responses),
            pages=(OFFICIAL_URL,),
            community_sources=community_sources,
        )

    def test_historical_clearluv_is_not_an_active_source(self) -> None:
        self.assertNotIn(HISTORICAL_CLEARLUV_URL, discover.COMMUNITY_RULE_URLS)
        self.assertGreaterEqual(len(discover.COMMUNITY_RULE_URLS), 2)

    def test_community_failures_are_skipped_with_warnings(self) -> None:
        report = self._discover(
            {
                COMMUNITY_URL_A: discover.DiscoveryError("HTTP Error 404: Not Found"),
                COMMUNITY_URL_B: "<!doctype html><html>Error</html>",
            },
            (COMMUNITY_URL_A, COMMUNITY_URL_B),
        )
        self.assertEqual(report.community_sources_successful, 0)
        self.assertEqual(report.community_sources_skipped, 2)
        self.assertIn(
            "clubsim.com.hk", {candidate.domain for candidate in report.candidates}
        )

    def test_one_community_failure_and_one_success_corroborates_network(self) -> None:
        report = self._discover(
            {
                COMMUNITY_URL_A: TimeoutError("timed out"),
                COMMUNITY_URL_B: UPSTREAM_TEXT,
            },
            (COMMUNITY_URL_A, COMMUNITY_URL_B),
        )
        self.assertEqual(report.community_sources_successful, 1)
        self.assertEqual(report.community_sources_skipped, 1)
        self.assertEqual(
            report.corroborated_network_domains, discover.NETWORK_DOMAINS
        )

    def test_community_shared_domain_is_classified_as_excluded(self) -> None:
        report = self._discover(
            {
                COMMUNITY_URL_A: UPSTREAM_TEXT
                + "DOMAIN-SUFFIX,gstatic.com\nDOMAIN,new.clubsim.example\n"
            },
            (COMMUNITY_URL_A,),
        )
        by_domain = {c.domain: c for c in report.candidates}
        self.assertEqual(by_domain["gstatic.com"].status, "excluded")
        self.assertEqual(by_domain["new.clubsim.example"].status, "needs-review")

    def test_no_official_pages_is_a_hard_failure(self) -> None:
        with self.assertRaises(discover.DiscoveryError):
            discover.discover_candidates(
                fetcher=make_discovery_fetcher({}),
                pages=(),
                community_sources=(),
            )

    def test_url_sanitization_and_public_host_checks(self) -> None:
        private_parameter = "tok" + "en=redacted"
        clean = discover.sanitize_url(
            "https://www.clubsim.com.hk/en/login?" + private_parameter + "#step"
        )
        self.assertEqual(clean, "https://www.clubsim.com.hk/en/login")
        self.assertFalse(discover.is_public_domain_candidate("localhost"))
        self.assertFalse(discover.is_public_domain_candidate("10.0.0.1"))
        self.assertTrue(discover.is_public_domain_candidate("clubsim.com.hk"))

    def test_official_apk_static_inspection_verifies_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            apk = Path(directory) / "ClubSim v2.3.9 [Prod][200167].apk"
            with zipfile.ZipFile(apk, "w") as archive:
                archive.writestr(
                    "AndroidManifest.xml",
                    b"com.pccw.clubsim https://api.clubsim.com.hk/v1",
                )
            report = discover.inspect_apk_file(
                apk,
                "https://www.clubsim.com.hk/api/apk/"
                "ClubSim%20v2.3.9%20%5BProd%5D%5B200167%5D.apk",
            )
            self.assertTrue(report.package_verified)
            self.assertEqual(report.version, "2.3.9")
            self.assertEqual(report.version_code, "200167")
            self.assertEqual(
                report.sha256, hashlib.sha256(apk.read_bytes()).hexdigest().upper()
            )
            self.assertIn("api.clubsim.com.hk", report.domains)


if __name__ == "__main__":
    unittest.main()
