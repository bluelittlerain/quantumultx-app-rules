from __future__ import annotations

import re
import unittest
import urllib.parse
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
RULE_ROOT = ROOT / "rule" / "QuantumultX"


@dataclass(frozen=True)
class AppEntry:
    display_name: str
    directory: str
    main_rule: Path


def _rules_table_block(text: str) -> str:
    match = re.search(
        r"(?ms)^## 规则列表\s*$\n(?P<body>.*?)(?=^##\s|\Z)", text
    )
    if not match:
        raise AssertionError("README is missing a parseable '## 规则列表' section")
    return match.group("body")


def _local_rule_path(target: str) -> Path:
    parsed = urllib.parse.urlsplit(target)
    source_path = urllib.parse.unquote(parsed.path if parsed.scheme else target)
    marker = "/rule/QuantumultX/"
    normalized = source_path.replace("\\", "/")
    if marker in normalized:
        normalized = "rule/QuantumultX/" + normalized.split(marker, 1)[1]
    normalized = normalized.lstrip("/")
    return Path(*normalized.split("/"))


def parse_available_rules(text: str) -> list[AppEntry]:
    block = _rules_table_block(text)
    entries: list[AppEntry] = []
    for raw_line in block.splitlines():
        line = raw_line.strip()
        if not line.startswith("|") or line.startswith("| 应用") or line.startswith("| ---"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        app_match = re.search(
            r"\[(?P<name>[^\]]+)\]\(rule/QuantumultX/(?P<dir>[^/)]+)/README\.md\)",
            cells[0],
        )
        if not app_match:
            raise AssertionError(f"invalid app cell: {cells[0]!r}")
        main_match = re.search(r"\[[^\]]+\]\((?P<url>[^)]+)\)", cells[1])
        if not main_match:
            raise AssertionError(f"{app_match.group('name')}: missing main rule link")
        entries.append(
            AppEntry(
                display_name=app_match.group("name").strip(),
                directory=app_match.group("dir").strip(),
                main_rule=_local_rule_path(main_match.group("url").strip()),
            )
        )
    if not entries:
        raise AssertionError("rules table contains no application rows")
    return entries


class RootReadmeAppOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = README.read_text(encoding="utf-8")
        cls.entries = parse_available_rules(cls.text)

    def test_available_rules_are_casefold_sorted(self) -> None:
        names = [entry.display_name for entry in self.entries]
        self.assertEqual(names, sorted(names, key=str.casefold))

    def test_available_rules_are_unique(self) -> None:
        folded = [entry.display_name.casefold() for entry in self.entries]
        self.assertEqual(len(folded), len(set(folded)))

    def test_directories_and_main_rules_exist(self) -> None:
        for entry in self.entries:
            with self.subTest(app=entry.display_name):
                directory = RULE_ROOT / entry.directory
                expected_main = (
                    Path("rule")
                    / "QuantumultX"
                    / entry.directory
                    / f"{entry.directory}.list"
                )
                self.assertTrue(directory.is_dir(), f"missing directory: {directory}")
                self.assertEqual(entry.main_rule, expected_main)
                self.assertTrue(
                    (ROOT / entry.main_rule).is_file(),
                    f"missing main rule: {entry.main_rule.as_posix()}",
                )

    def test_all_formal_rule_directories_are_listed(self) -> None:
        formal_directories = {
            path.name
            for path in RULE_ROOT.iterdir()
            if path.is_dir()
            and (path / "README.md").is_file()
            and (path / f"{path.name}.list").is_file()
        }
        listed_directories = {entry.directory for entry in self.entries}
        self.assertEqual(listed_directories, formal_directories)

    def test_root_readme_contains_required_sections(self) -> None:
        for heading in ("## 规则列表", "## 使用方法", "## 说明", "## License"):
            self.assertIn(heading, self.text)


if __name__ == "__main__":
    unittest.main()
