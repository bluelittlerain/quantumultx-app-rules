#!/usr/bin/env python3
"""Build the Bybit Quantumult X rule sets from MetaCubeX upstream and approved data."""

from __future__ import annotations

import datetime as dt
import sys
import urllib.request
from pathlib import Path
from typing import Callable, Sequence

import quantumultx_rule_utils as utils
import repository_identity


ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = repository_identity.user_agent("bybit-updater")
NETWORK_TIMEOUT_SECONDS = 20
MINIMUM_UPSTREAM_RULES = 8

# Try the known current layout first, then historical/possible layouts. HTTP or
# transport errors advance to the next candidate; malformed content fails hard.
UPSTREAM_CANDIDATES = (
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/bybit.yaml",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/classical/bybit.yaml",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/master/geo/geosite/bybit.yaml",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/master/geo/classical/bybit.yaml",
)

CONFIG = utils.AppConfig(
    policy="Bybit",
    manual_relative="data/bybit_manual_domains.txt",
    excluded_relative="data/bybit_excluded_domains.txt",
    readme_relatives=(
        "README.md",
        "rule/QuantumultX/Bybit/README.md",
    ),
    outputs=(
        utils.OutputSpec(
            scope="main",
            relative_path="rule/QuantumultX/Bybit/Bybit.list",
            name="Bybit",
            description="Bybit official app and service domain rules",
            source="Bybit official documentation, MetaCubeX/meta-rules-dat",
            minimum_rules=8,
            count_marker="BYBIT_MAIN_COUNTS",
            updated_marker="BYBIT_MAIN_UPDATED",
        ),
        utils.OutputSpec(
            scope="regional",
            relative_path="rule/QuantumultX/Bybit/Bybit-Regional.list",
            name="Bybit Regional",
            description="Optional independent Bybit regional service domain rules",
            source="Bybit official V5 API and WebSocket documentation",
            minimum_rules=1,
            count_marker="BYBIT_REGIONAL_COUNTS",
            updated_marker="BYBIT_REGIONAL_UPDATED",
        ),
    ),
    service_files=(
        "scripts/update_bybit_quantumultx.py",
        "scripts/validate_bybit_rules.py",
        "tests/test_bybit_rules.py",
        ".github/workflows/update-bybit-quantumultx.yml",
    ),
)


class _CandidateUnavailable(utils.UpstreamError):
    """A candidate URL failed to fetch and the next candidate may be tried."""


def fetch_url(url: str) -> str:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/plain, application/yaml, text/yaml, */*;q=0.1",
        },
    )
    try:
        response = utils.fetch_response(
            request,
            timeout=NETWORK_TIMEOUT_SECONDS,
            maximum_bytes=utils.DEFAULT_MAX_RESPONSE_BYTES,
        )
    except utils.UpstreamError as exc:
        raise _CandidateUnavailable(str(exc)) from exc
    if "text/html" in response.content_type.casefold():
        raise utils.UpstreamError(f"upstream returned HTML content type: {url}")
    try:
        return response.payload.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise utils.UpstreamError(f"upstream was not UTF-8: {url}") from exc


def locate_upstream(
    candidates: Sequence[str] = UPSTREAM_CANDIDATES,
    opener: Callable[[str], str] = fetch_url,
) -> tuple[str, str]:
    errors: list[str] = []
    for url in candidates:
        try:
            text = opener(url)
        except _CandidateUnavailable as exc:
            errors.append(f"{url}: {exc}")
            continue
        return url, text
    details = "\n".join(f"  - {error}" for error in errors)
    raise utils.UpstreamError(
        f"no usable MetaCubeX Bybit source was found:\n{details}"
    )


def prepare_update(
    *,
    root: Path = ROOT,
    config: utils.AppConfig = CONFIG,
    fetcher: Callable[[], tuple[str, str]] = locate_upstream,
    now: dt.datetime | None = None,
    minimum_upstream: int = MINIMUM_UPSTREAM_RULES,
) -> utils.UpdatePlan:
    now = now or dt.datetime.now(dt.timezone.utc)
    source_url, upstream_text = fetcher()
    upstream_raw = utils.parse_upstream(upstream_text)
    if len(upstream_raw) < minimum_upstream:
        raise utils.SafetyError(
            f"upstream rule count {len(upstream_raw)} is below minimum "
            f"{minimum_upstream}"
        )

    allowed_scopes = {spec.scope for spec in config.outputs}
    manual_entries = utils.parse_manual(
        utils.read_utf8(root / config.manual_relative), allowed_scopes
    )
    exclusions = utils.parse_exclusions(
        utils.read_utf8(root / config.excluded_relative)
    )

    manual_main = [entry.rule for entry in manual_entries if entry.scope == "main"]
    manual_regional = [
        entry.rule for entry in manual_entries if entry.scope == "regional"
    ]
    for rule in manual_main:
        if utils.is_excluded(rule, exclusions):
            raise utils.SafetyError(
                f"approved main rule is also excluded: {rule.kind},{rule.value}"
            )

    # Filter exclusions before shared-root validation so excluded upstream
    # roots (e.g. cloudflare.com or regional domains) are dropped cleanly
    # instead of aborting the update.
    filtered_upstream = [
        rule
        for rule in upstream_raw
        if not utils.is_excluded(rule, exclusions, match_host_subdomains=True)
    ]
    main_rules = utils.process_rules([*filtered_upstream, *manual_main])
    regional_rules = utils.process_rules(manual_regional)

    return utils.prepare_outputs(
        config,
        {"main": main_rules, "regional": regional_rules},
        root=root,
        now=now,
        manual_count=len(manual_entries),
        excluded_count=len(exclusions),
        upstream_count=len(upstream_raw),
        upstream_source=source_url,
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = utils.build_parser(CONFIG.policy).parse_args(argv)
    try:
        plan = prepare_update()
    except utils.RuleError as exc:
        print(f"Bybit update failed: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # Keep scheduled updates safely non-destructive.
        print(f"Bybit unexpected update failure: {exc}", file=sys.stderr)
        return 2
    return utils.apply_plan_cli(plan, args=args, root=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
