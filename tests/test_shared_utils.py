from __future__ import annotations

import datetime as dt
import email.message
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quantumultx_rule_utils as utils  # noqa: E402


class FakeHttpResponse:
    def __init__(
        self,
        body: bytes | str,
        *,
        content_type: str = "text/plain; charset=utf-8",
        url: str = "https://source.invalid/rules",
    ) -> None:
        self.payload = body.encode("utf-8") if isinstance(body, str) else body
        self.headers = {"Content-Type": content_type}
        self._url = url

    def __enter__(self) -> FakeHttpResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self, limit: int = -1) -> bytes:
        return self.payload if limit < 0 else self.payload[:limit]

    def geturl(self) -> str:
        return self._url


def make_http_error(
    code: int,
    reason: str = "Error",
    *,
    retry_after: str | None = None,
) -> urllib.error.HTTPError:
    headers = email.message.Message()
    if retry_after is not None:
        headers["Retry-After"] = retry_after
    return urllib.error.HTTPError(
        "https://source.invalid/rules", code, reason, headers, None
    )


class RuleParsingAndNormalizationTests(unittest.TestCase):
    def test_type_aliases_convert_to_quantumultx_syntax(self) -> None:
        self.assertEqual(
            utils.make_rule("DOMAIN", "api.service.example."),
            utils.Rule("HOST", "api.service.example"),
        )
        self.assertEqual(
            utils.make_rule("DOMAIN-SUFFIX", "Service.Example"),
            utils.Rule("HOST-SUFFIX", "service.example"),
        )
        self.assertEqual(
            utils.make_rule("IP-CIDR6", "2001:db8::1/48"),
            utils.Rule("IP6-CIDR", "2001:db8::/48"),
        )

    def test_parse_upstream_supports_v2fly_and_clash_formats(self) -> None:
        payload = (
            "full:api.service.example\n"
            "domain:root.example\n"
            "+.suffix.example\n"
            "DOMAIN-SUFFIX,legacy.example\n"
            "keyword:ignored\n"
            "regexp:^ignored$\n"
        )
        self.assertEqual(
            utils.parse_upstream(payload),
            [
                utils.Rule("HOST", "api.service.example"),
                utils.Rule("HOST-SUFFIX", "legacy.example"),
                utils.Rule("HOST-SUFFIX", "root.example"),
                utils.Rule("HOST-SUFFIX", "suffix.example"),
            ],
        )

    def test_parse_upstream_rejects_empty_and_html(self) -> None:
        with self.assertRaises(utils.UpstreamError):
            utils.parse_upstream("   \n")
        with self.assertRaises(utils.UpstreamError):
            utils.parse_upstream("<!doctype html><html><body>err</body></html>")

    def test_duplicates_and_parent_coverage_collapse(self) -> None:
        rules = [
            utils.Rule("HOST-SUFFIX", "Service.Example"),
            utils.Rule("HOST-SUFFIX", "service.example"),
            utils.Rule("HOST-SUFFIX", "sub.service.example"),
            utils.Rule("HOST", "api.service.example"),
            utils.Rule("HOST", "dedicated.other.example"),
        ]
        self.assertEqual(
            utils.process_rules(rules),
            [
                utils.Rule("HOST", "dedicated.other.example"),
                utils.Rule("HOST-SUFFIX", "service.example"),
            ],
        )

    def test_shared_roots_are_rejected(self) -> None:
        for root in (
            "cloudfront.net",
            "app.link",
            "freshdesk.com",
            "sumsub.com",
            "walletconnect.org",
            "onelink.me",
        ):
            with self.subTest(root=root):
                with self.assertRaises(utils.SafetyError):
                    utils.process_rules([utils.Rule("HOST-SUFFIX", root)])
                with self.assertRaises(utils.SafetyError):
                    utils.process_rules([utils.Rule("HOST-SUFFIX", f"sub.{root}")])
                with self.assertRaises(utils.SafetyError):
                    utils.process_rules([utils.Rule("HOST", root)])

    def test_is_excluded_exact_vs_subdomain_host_mode(self) -> None:
        exclusions = {"app.link": "shared deep-link root"}
        tenant = utils.Rule("HOST", "wwallet.app.link")
        self.assertFalse(utils.is_excluded(tenant, exclusions))
        self.assertTrue(
            utils.is_excluded(tenant, exclusions, match_host_subdomains=True)
        )
        self.assertTrue(
            utils.is_excluded(utils.Rule("HOST-SUFFIX", "sub.app.link"), exclusions)
        )


class HttpRetryTests(unittest.TestCase):
    def test_fetch_response_retries_transient_http_and_network_errors(self) -> None:
        sleeps: list[float] = []
        calls = 0

        def opener(request: urllib.request.Request, timeout: int) -> FakeHttpResponse:
            nonlocal calls
            del request, timeout
            calls += 1
            if calls == 1:
                raise make_http_error(503, "Unavailable")
            if calls == 2:
                raise TimeoutError("timed out")
            return FakeHttpResponse("ok")

        request = urllib.request.Request("https://source.invalid/rules")
        response = utils.fetch_response(
            request, timeout=5, opener=opener, sleeper=sleeps.append, attempts=3
        )
        self.assertEqual(response.payload, b"ok")
        self.assertEqual(calls, 3)
        self.assertEqual(sleeps, [1.0, 2.0])

    def test_fetch_response_does_not_retry_404_or_excessive_retry_after(self) -> None:
        sleeps: list[float] = []
        calls = 0

        def not_found(request: urllib.request.Request, timeout: int) -> FakeHttpResponse:
            nonlocal calls
            del request, timeout
            calls += 1
            raise make_http_error(404, "Not Found")

        request = urllib.request.Request("https://source.invalid/rules")
        with self.assertRaises(utils.UpstreamError):
            utils.fetch_response(
                request, timeout=5, opener=not_found, sleeper=sleeps.append, attempts=3
            )
        self.assertEqual(calls, 1)
        self.assertEqual(sleeps, [])

        def long_retry(request: urllib.request.Request, timeout: int) -> FakeHttpResponse:
            del request, timeout
            raise make_http_error(429, "Too Many Requests", retry_after="60")

        with self.assertRaises(utils.UpstreamError):
            utils.fetch_response(
                request,
                timeout=5,
                opener=long_retry,
                sleeper=sleeps.append,
                attempts=3,
                max_retry_after_seconds=10,
            )
        self.assertEqual(sleeps, [])

    def test_fetch_response_enforces_size_limit(self) -> None:
        request = urllib.request.Request("https://source.invalid/rules")
        with self.assertRaises(utils.UpstreamError):
            utils.fetch_response(
                request,
                timeout=5,
                maximum_bytes=4,
                opener=lambda req, timeout: FakeHttpResponse("12345"),
                sleeper=lambda delay: None,
            )


class DeterministicUpdateAndValidationTests(unittest.TestCase):
    def _make_project(self, root: Path) -> utils.AppConfig:
        config = utils.AppConfig(
            policy="Sample",
            manual_relative="manual.txt",
            excluded_relative="excluded.txt",
            candidates_relative="candidates.tsv",
            readme_relatives=("README.md",),
            outputs=(
                utils.OutputSpec(
                    scope="main",
                    relative_path="rule.list",
                    name="Sample",
                    description="Sample app rules",
                    source="Official public source",
                    minimum_rules=2,
                    count_marker="SAMPLE_COUNTS",
                    updated_marker="SAMPLE_UPDATED",
                ),
            ),
        )
        (root / "manual.txt").write_text(
            "# type,domain,scope,source\n"
            "HOST-SUFFIX,approved-one.example.net,main,official public source\n"
            "HOST-SUFFIX,approved-two.example.net,main,official public source\n",
            encoding="utf-8",
        )
        (root / "excluded.txt").write_text(
            "# domain,reason\nblocked.example.net,not approved\n",
            encoding="utf-8",
        )
        (root / "candidates.tsv").write_text(
            "\t".join(utils.CANDIDATE_HEADER)
            + "\n"
            + "candidate.example.net\tHOST-SUFFIX\tmain\tconfirmed\t"
            "https://source.invalid/rules\tpublic candidate\tlow\t"
            "must not enter automatically\n",
            encoding="utf-8",
        )
        (root / "README.md").write_text(
            "# Sample\n\n"
            f"Raw: https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule.list\n"
            "<!-- SAMPLE_COUNTS_START -->0 条<!-- SAMPLE_COUNTS_END -->\n"
            "<!-- SAMPLE_UPDATED_START -->2026-01-01 00:00:00 UTC<!-- SAMPLE_UPDATED_END -->\n",
            encoding="utf-8",
        )
        return config

    def test_offline_prepare_update_excludes_candidates_and_preserves_timestamp(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = self._make_project(root)
            t1 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
            plan = utils.prepare_update(config, root=root, now=t1)
            for item in plan.files:
                utils.atomic_write(item.path, item.new_content)
            rule_text = (root / "rule.list").read_text(encoding="utf-8")
            self.assertIn("approved-one.example.net", rule_text)
            self.assertNotIn("candidate.example.net", rule_text)

            t2 = dt.datetime(2026, 2, 1, tzinfo=dt.timezone.utc)
            second = utils.prepare_update(config, root=root, now=t2)
            self.assertFalse(second.changed)

            errors, _ = utils.validate_service(config, root=root)
            self.assertEqual(errors, [])

    def test_abnormal_output_decline_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = self._make_project(root)
            old_rules = [
                utils.Rule("HOST-SUFFIX", f"old-{index}.example.net")
                for index in range(10)
            ]
            old_content, _, _ = utils.render_rule_file(
                spec=config.outputs[0],
                policy=config.policy,
                rules=old_rules,
                old_content="",
                now=dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc),
            )
            (root / "rule.list").write_text(old_content, encoding="utf-8")
            with self.assertRaises(utils.SafetyError):
                utils.prepare_update(config, root=root)

    def test_validate_service_handles_missing_rule_file_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = self._make_project(root)
            errors, _ = utils.validate_service(config, root=root)
            self.assertTrue(
                any("required file is missing" in err for err in errors)
            )


class SensitiveAndPrivacyScannerTests(unittest.TestCase):
    def test_scanners_detect_sensitive_and_privacy_patterns(self) -> None:
        self.assertIn(
            "UUID-like credential",
            utils.find_sensitive(
                "12345678" + "-1234" + "-4abc" + "-8def" + "-1234567890ab"
            ),
        )
        self.assertIn(
            "sensitive URL parameter",
            utils.find_sensitive("https://service.example/path?" + "to" + "ken=abc"),
        )
        self.assertIn(
            "password assignment",
            utils.find_sensitive("pass" + "word=secret-value"),
        )
        self.assertIn(
            "private subscription scheme",
            utils.find_sensitive("vl" + "ess" + "://node.example"),
        )
        self.assertIn(
            "payment card number",
            utils.find_sensitive("4111" + " 1111" + " 1111" + " 1111"),
        )
        self.assertIn(
            "IBAN",
            utils.find_sensitive("DE89" + " 3704 0044 0532 0130 00"),
        )
        self.assertIn(
            "phone number",
            utils.find_sensitive("pho" + "ne: +1 415 555 0199"),
        )
        self.assertTrue(utils.find_privacy_issues("建议选择" + "台湾" + "节点"))
        self.assertTrue(utils.find_placeholders("<" + "OWNER" + ">"))

    def test_scan_repo_sensitive_skips_venv_and_passes_on_repository(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            venv_file = root / ".venv" / "lib" / "fixture.py"
            venv_file.parent.mkdir(parents=True)
            venv_file.write_text(
                "pass" + "word=secret-value\n", encoding="utf-8"
            )
            self.assertEqual(utils.scan_repo_sensitive(root), [])

        self.assertEqual(utils.scan_repo_sensitive(ROOT), [])


if __name__ == "__main__":
    unittest.main()
