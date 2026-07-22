#!/usr/bin/env python3
"""Validate structured bioinformatics paper report completeness."""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


CARD_ATTRS = {
    "panels": "data-panel-id",
    "tables": "data-table-id",
    "methods": "data-method-id",
}

REQUIRED_FIELDS = {
    "panels": {
        "visual-evidence": 24,
        "purpose": 18,
        "data-unit": 18,
        "how-to-read": 40,
        "reported-method": 30,
        "direct-result": 24,
        "conclusion-meaning": 35,
        "article-specific-teaching": 80,
        "limitations": 35,
        "logic-connection": 24,
    },
    "tables": {
        "question": 20,
        "structure": 30,
        "data-unit": 20,
        "reported-method": 25,
        "key-results": 35,
        "interpretation": 35,
        "limitations": 30,
        "logic-connection": 20,
    },
    "methods": {
        "role": 35,
        "input": 25,
        "operation-chain": 60,
        "software": 25,
        "parameters": 40,
        "customary-context": 50,
        "output-result": 35,
        "missing-risks": 40,
        "reproduction-steps": 60,
    },
}

EVIDENCE_FIELDS = {
    "panels": {"reported-method"},
    "tables": {"reported-method"},
    "methods": {"software", "parameters"},
}

EVIDENCE_STATES = ("Reported", "Derived", "Inferred", "NR", "Unclear", "Unverified")
UNIQUE_FIELDS = {
    "panels": {
        "purpose",
        "how-to-read",
        "direct-result",
        "conclusion-meaning",
        "article-specific-teaching",
        "limitations",
        "logic-connection",
    },
    "tables": {"question", "key-results", "interpretation", "limitations", "logic-connection"},
    "methods": {"role", "operation-chain", "output-result", "missing-risks", "reproduction-steps"},
}
NO_REUSED_SENTENCE_FIELDS = {"how-to-read", "article-specific-teaching", "limitations"}
MIN_REUSED_SENTENCE_LENGTH = 32
SIMILARITY_LIMITS = {
    "how-to-read": 0.90,
    "article-specific-teaching": 0.80,
    "limitations": 0.80,
}
BANNED_PANEL_PHRASES = (
    "\u4e0d\u518d\u91cd\u590d",
    "\u800c\u662f\u6bd4\u8f83\u672c\u9762\u677f\u6539\u53d8\u7684\u8f93\u5165\u4e0e\u7ed3\u8bba",
    "\u5fc5\u987b\u628a\u5177\u4f53\u8bfb\u6570",
    "\u56e0\u6b64\u5e94\u5355\u72ec\u5ba1\u8ba1\u8be5\u6570\u636e\u548c\u53c2\u6570\u80fd\u5426\u91cd\u590d",
    "\u4e0d\u80fd\u81ea\u52a8\u5916\u63a8\u5230\u672a\u6d4b\u91cf\u7684\u4eba\u7fa4\u3001\u673a\u5236\u6216\u4e34\u5e8a\u6548\u7528",
)
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
GROUPED_LABEL_RE = re.compile(
    r"(?i)(?:figure|fig\.?|panel|supplementary\s+figure)?\s*"
    r"(?:s?\d+)?[a-z]\s*(?:[-\u2013\u2014/&]|\band\b|\u548c)\s*"
    r"(?:s?\d+)?[a-z]\b"
)
GROUPED_ID_RE = re.compile(r"(?:^|-)\d+[a-z]-(?:\d+)?[a-z](?:-|$)")
PLACEHOLDER_RE = re.compile(r"^(?:\.{2,}|-+|tbd|todo|n/?a|same as above)$", re.I)


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def split_sentences(value: str) -> list[str]:
    return [
        normalize_text(item)
        for item in re.split(r"[.!?;\u3002\uff01\uff1f\uff1b]+", value)
        if normalize_text(item)
    ]


class StructuredReportParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.cards: dict[str, list[dict[str, Any]]] = {key: [] for key in CARD_ATTRS}
        self.active_card: dict[str, Any] | None = None
        self.active_field: str | None = None
        self.stack: list[tuple[str, dict[str, Any] | None, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {key: value or "" for key, value in attrs}
        self.stack.append((tag, self.active_card, self.active_field))

        card_match: tuple[str, str] | None = None
        for kind, attr_name in CARD_ATTRS.items():
            if attr_name in attr_map:
                card_match = (kind, attr_map[attr_name].strip())
                break

        if card_match:
            kind, card_id = card_match
            card = {"kind": kind, "id": card_id, "fields": {}}
            self.cards[kind].append(card)
            self.active_card = card
            self.active_field = None

        if self.active_card is not None and "data-field" in attr_map:
            field = attr_map["data-field"].strip()
            self.active_field = field
            self.active_card["fields"].setdefault(field, [])

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if not self.stack:
            return
        while self.stack:
            opened_tag, previous_card, previous_field = self.stack.pop()
            self.active_card = previous_card
            self.active_field = previous_field
            if opened_tag == tag:
                break

    def handle_data(self, data: str) -> None:
        if self.active_card is None or self.active_field is None:
            return
        self.active_card["fields"][self.active_field].append(data)


def load_manifest(path: Path) -> dict[str, list[dict[str, str]]]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read manifest: {exc}") from exc

    if not isinstance(raw, dict):
        raise ValueError("Manifest root must be a JSON object")

    result: dict[str, list[dict[str, str]]] = {}
    for kind in CARD_ATTRS:
        entries = raw.get(kind)
        if not isinstance(entries, list):
            raise ValueError(f"Manifest key '{kind}' must be a list")
        clean_entries: list[dict[str, str]] = []
        for index, entry in enumerate(entries, start=1):
            if not isinstance(entry, dict):
                raise ValueError(f"Manifest {kind}[{index}] must be an object")
            required = ("id", "label", "source") if kind != "methods" else ("id", "name", "source")
            cleaned: dict[str, str] = {}
            for key in required:
                value = entry.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"Manifest {kind}[{index}].{key} is required")
                cleaned[key] = value.strip()
            if kind != "methods":
                value = entry.get("kind")
                if value not in {"main", "supplementary"}:
                    raise ValueError(
                        f"Manifest {kind}[{index}].kind must be 'main' or 'supplementary'"
                    )
                cleaned["kind"] = value
            clean_entries.append(cleaned)
        result[kind] = clean_entries
    return result


def validate_manifest(manifest: dict[str, list[dict[str, str]]]) -> list[str]:
    errors: list[str] = []
    for kind, entries in manifest.items():
        ids = [entry["id"] for entry in entries]
        duplicates = sorted(item for item, count in Counter(ids).items() if count > 1)
        if duplicates:
            errors.append(f"Duplicate {kind} IDs in manifest: {', '.join(duplicates)}")
        for entry in entries:
            item_id = entry["id"]
            if not ID_RE.fullmatch(item_id):
                errors.append(f"Invalid ASCII kebab-case ID: {kind}/{item_id}")
            label = entry.get("label", entry.get("name", ""))
            if kind == "panels" and (
                GROUPED_LABEL_RE.search(label) or GROUPED_ID_RE.search(item_id)
            ):
                errors.append(
                    f"Grouped panel entry is forbidden: {item_id!r} / {label!r}; split every panel"
                )
    return errors


def validate_cards(
    manifest: dict[str, list[dict[str, str]]], parser: StructuredReportParser
) -> list[str]:
    errors: list[str] = []
    for kind in CARD_ATTRS:
        expected = [entry["id"] for entry in manifest[kind]]
        actual = [card["id"] for card in parser.cards[kind]]
        counts = Counter(actual)

        for item_id in expected:
            count = counts[item_id]
            if count == 0:
                errors.append(f"Missing {kind} card: {item_id}")
            elif count > 1:
                errors.append(f"{kind} card appears {count} times: {item_id}")

        unexpected = sorted(set(actual) - set(expected))
        if unexpected:
            errors.append(f"Unexpected {kind} cards not in manifest: {', '.join(unexpected)}")

        for card in parser.cards[kind]:
            item_id = card["id"]
            if item_id not in expected or counts[item_id] != 1:
                continue
            fields: dict[str, list[str]] = card["fields"]
            for field, minimum in REQUIRED_FIELDS[kind].items():
                text = normalize_text(" ".join(fields.get(field, [])))
                if not text:
                    errors.append(f"{kind}/{item_id}: missing field '{field}'")
                    continue
                if PLACEHOLDER_RE.fullmatch(text):
                    errors.append(f"{kind}/{item_id}/{field}: placeholder text is forbidden")
                    continue
                if len(text) < minimum:
                    errors.append(
                        f"{kind}/{item_id}/{field}: too brief ({len(text)} chars; minimum {minimum})"
                    )
                if field in EVIDENCE_FIELDS[kind] and not any(
                    state in text for state in EVIDENCE_STATES
                ):
                    errors.append(
                        f"{kind}/{item_id}/{field}: add an explicit evidence state "
                        f"({', '.join(EVIDENCE_STATES)})"
                    )

        for field in UNIQUE_FIELDS[kind]:
            text_to_ids: dict[str, list[str]] = {}
            for card in parser.cards[kind]:
                if card["id"] not in expected or counts[card["id"]] != 1:
                    continue
                value = normalize_text(" ".join(card["fields"].get(field, [])))
                if value:
                    text_to_ids.setdefault(value, []).append(card["id"])
            for item_ids in text_to_ids.values():
                if len(item_ids) > 1:
                    errors.append(
                        f"{kind}/{field}: exact boilerplate reused by "
                        f"{', '.join(item_ids)}; individualize the field"
                    )

        if kind == "panels":
            for card in parser.cards[kind]:
                if card["id"] not in expected or counts[card["id"]] != 1:
                    continue
                for field in NO_REUSED_SENTENCE_FIELDS:
                    value = normalize_text(" ".join(card["fields"].get(field, [])))
                    for phrase in BANNED_PANEL_PHRASES:
                        if phrase in value:
                            errors.append(
                                f"panels/{card['id']}/{field}: meta-reporting template phrase "
                                f"is forbidden: {phrase!r}"
                            )

            for field in NO_REUSED_SENTENCE_FIELDS:
                sentence_to_ids: dict[str, list[str]] = {}
                for card in parser.cards[kind]:
                    if card["id"] not in expected or counts[card["id"]] != 1:
                        continue
                    value = normalize_text(" ".join(card["fields"].get(field, [])))
                    for sentence in set(split_sentences(value)):
                        if len(sentence) >= MIN_REUSED_SENTENCE_LENGTH:
                            sentence_to_ids.setdefault(sentence, []).append(card["id"])
                for sentence, item_ids in sentence_to_ids.items():
                    if len(item_ids) > 1:
                        preview = sentence[:80] + ("..." if len(sentence) > 80 else "")
                        errors.append(
                            f"panels/{field}: reused sentence in {', '.join(item_ids)}: "
                            f"{preview!r}; rewrite around each panel"
                        )

            for field, limit in SIMILARITY_LIMITS.items():
                values = [
                    (
                        card["id"],
                        normalize_text(" ".join(card["fields"].get(field, []))),
                    )
                    for card in parser.cards[kind]
                    if card["id"] in expected and counts[card["id"]] == 1
                ]
                for index, (first_id, first_text) in enumerate(values):
                    if len(first_text) < 80:
                        continue
                    for second_id, second_text in values[index + 1 :]:
                        if len(second_text) < 80:
                            continue
                        ratio = difflib.SequenceMatcher(
                            None, first_text, second_text, autojunk=False
                        ).ratio()
                        if ratio >= limit:
                            errors.append(
                                f"panels/{field}: {first_id} and {second_id} are too similar "
                                f"({ratio:.2f} >= {limit:.2f}); rewrite substantively"
                            )
    return errors


def validate_report(manifest_path: Path, html_path: Path) -> list[str]:
    try:
        manifest = load_manifest(manifest_path)
    except ValueError as exc:
        return [str(exc)]

    try:
        html = html_path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        return [f"Cannot read HTML report: {exc}"]

    parser = StructuredReportParser()
    parser.feed(html)
    parser.close()

    errors = validate_manifest(manifest)
    errors.extend(validate_cards(manifest, parser))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate manifest coverage and structured teaching fields in a report."
    )
    parser.add_argument("manifest", type=Path, help="Temporary report manifest JSON")
    parser.add_argument("html", type=Path, help="Draft or final HTML report")
    args = parser.parse_args()

    errors = validate_report(args.manifest.resolve(), args.html.resolve())
    if errors:
        print("Report validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    manifest = load_manifest(args.manifest.resolve())
    print(
        "Report validation passed: "
        f"{len(manifest['panels'])} panels, "
        f"{len(manifest['tables'])} tables, "
        f"{len(manifest['methods'])} methods"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
