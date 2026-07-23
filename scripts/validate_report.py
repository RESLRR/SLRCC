#!/usr/bin/env python3
"""Validate structured clinical paper report completeness."""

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
from urllib.parse import unquote, urlparse


CARD_ATTRS = {
    "figures": "data-figure-id",
    "panels": "data-panel-id",
    "texts": "data-text-id",
    "tables": "data-table-id",
    "methods": "data-method-id",
}

REQUIRED_FIELDS = {
    "figures": {},
    "panels": {
        "panel-conclusion": 35,
        "method-used": 25,
        "settings-parameters": 45,
    },
    "tables": {
        "question": 20,
        "structure": 35,
        "cohort-time-axis": 30,
        "reported-method": 30,
        "key-results": 40,
        "effect-interpretation": 40,
        "clinical-meaning": 40,
        "bias-limitations": 45,
        "logic-connection": 25,
        "reproduction-needs": 35,
    },
    "methods": {
        "role": 35,
        "design-input": 35,
        "eligibility-time-zero": 40,
        "variable-operationalization": 45,
        "operation-chain": 60,
        "model-specification": 45,
        "software": 25,
        "methods-legend-crosscheck": 45,
        "parameters-thresholds": 45,
        "missing-data": 35,
        "assumptions-diagnostics": 45,
        "validation-sensitivity": 35,
        "customary-context": 50,
        "output-result": 35,
        "missing-risks": 45,
        "reproduction-steps": 60,
    },
}

TEXT_COMMON_FIELDS = {
    "source-locator": 18,
    "original": 20,
    "translation": 20,
}

TEXT_KIND_FIELDS = {
    "abstract": {
        "plain-language-meaning": 40,
        "claims-evidence-map": 45,
    },
    "result": {},
    "discussion": {
        "author-argument": 35,
        "evidence-link": 35,
        "clinical-implication": 35,
        "citations-critique": 35,
    },
    "conclusion": {
        "supported-conclusion": 35,
        "clinical-applicability": 35,
        "evidence-boundary": 35,
    },
}

TEXT_LENGTH_FLOORS = {
    "abstract": {"original": 200, "translation": 100},
    "result": {"original": 30, "translation": 20},
    "discussion": {"original": 60, "translation": 35},
    "conclusion": {"original": 20, "translation": 20},
}

EVIDENCE_FIELDS: dict[str, set[str]] = {}

EVIDENCE_STATES = ("Reported", "Derived", "Inferred", "NR", "NotApplicable", "Unclear", "Unverified")
EVIDENCE_PREFIX_RE = re.compile(
    r"^\s*(?:Reported|Derived|Inferred|NR|Unclear|Unverified)\s*:", re.I
)
VISIBLE_STATUS_PREFIX_RE = re.compile(
    r"(?:^|[\s;\uff1b\u3002\uff01\uff1f(\uff08])"
    r"(?:(?:Reported|Derived|Inferred|NotApplicable|Unclear|Unverified)\s*[:\uff1a]|"
    r"(?:NR|N/?A)(?:\s*[:\uff1a]|\b)|"
    r"(?:\u5df2\u62a5\u544a|\u53ef\u63a8\u5bfc|\u63a8\u65ad|\u672a\u62a5\u544a|"
    r"\u4e0d\u9002\u7528|\u4e0d\u6e05\u695a|\u4e0d\u660e\u786e|\u672a\u9a8c\u8bc1)\s*[:\uff1a])",
    re.I,
)
PARAMETER_EVIDENCE_PARTS = {
    "author-statement": 20,
    "source-check": 30,
    "meaning-impact": 30,
}
UNIQUE_FIELDS = {
    "panels": {"panel-conclusion", "method-used", "settings-parameters"},
    "tables": {
        "question", "key-results", "effect-interpretation", "clinical-meaning",
        "bias-limitations", "logic-connection", "reproduction-needs"
    },
    "methods": {
        "role", "operation-chain", "model-specification", "output-result",
        "missing-risks", "reproduction-steps"
    },
}
NO_REUSED_SENTENCE_FIELDS = {"panel-conclusion", "method-used", "settings-parameters"}
MIN_REUSED_SENTENCE_LENGTH = 32
SIMILARITY_LIMITS = {
    "panel-conclusion": 0.90,
    "method-used": 0.95,
    "settings-parameters": 0.90,
}
PANEL_FIELD_MAXIMUMS = {"panel-conclusion": 350, "method-used": 450, "settings-parameters": 900}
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

ALLOWED_STUDY_TAGS = {
    "observational", "mimic-eicu", "prediction-ml", "causal-inference",
    "survival", "diagnostic", "longitudinal", "rct", "meta-analysis",
}
BASE_PARAMETER_CATEGORIES = {
    "cohort-eligibility", "time-axis-window", "variable-definition", "missing-data",
    "software-version", "model-specification", "validation-sensitivity",
}
TAG_PARAMETER_CATEGORIES = {
    "mimic-eicu": {
        "database-version", "identifier-join", "code-itemid", "deduplication",
        "measurement-aggregation",
    },
    "prediction-ml": {
        "target-horizon", "data-split", "preprocessing-feature-selection",
        "hyperparameter-tuning", "discrimination-calibration",
    },
    "causal-inference": {
        "estimand-strategy", "confounder-adjustment", "propensity-balance-overlap",
        "censoring",
    },
    "survival": {"time-origin-censoring", "proportional-hazards-competing-risk"},
    "diagnostic": {"index-reference-threshold", "sensitivity-specificity"},
    "longitudinal": {"repeated-measure-correlation", "followup-missingness"},
    "rct": {"randomization-concealment", "blinding-adherence", "intention-to-treat"},
    "meta-analysis": {
        "search-selection", "risk-of-bias", "heterogeneity-model",
        "publication-bias-certainty",
    },
}

WORKLOAD_INVENTORY_RE = re.compile(
    r"<!--\s*workload-inventory\s*:\s*(\{.*?\})\s*-->", re.I | re.S
)
WORKLOAD_KEYS = (
    "main_figures",
    "main_panels",
    "main_tables",
    "supplementary_figures",
    "supplementary_tables",
    "analysis_items",
)
FORBIDDEN_WORKLOAD_PATTERNS = (
    re.compile(r"\b(?:estimated\s+time|time\s+required|person[- ]?days?|difficulty\s+(?:rating|level)|"
               r"(?:compute|computational)\s+cost|cost\s+estimate|feasibility\s+(?:rating|assessment|estimate))\b", re.I),
    re.compile(
        r"(?:\u9884\u8ba1[^\n]{0,12}(?:\u8017\u65f6|\u5c0f\u65f6|\u5929|\u5468|\u6708)|"
        r"\u8017\u65f6|\u5de5\u671f|\u4eba\u65e5|\u96be\u5ea6(?:\u8bc4\u7ea7|\u7b49\u7ea7|\u8bc4\u4f30)|"
        r"(?:\u8ba1\u7b97|\u7b97\u529b|\u590d\u73b0)\u6210\u672c|\u8d39\u7528\u4f30\u7b97|"
        r"\u53ef\u884c\u6027(?:\u8bc4\u5206|\u8bc4\u7ea7|\u8bc4\u4f30|\u5224\u65ad))"
    ),
)


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def split_sentences(value: str) -> list[str]:
    return [
        normalize_text(item)
        for item in re.split(r"[.!?;\u3002\uff01\uff1f\uff1b]+", value)
        if normalize_text(item)
    ]


def attrs_hidden(attrs: dict[str, str]) -> bool:
    style = attrs.get("style", "").replace(" ", "").lower()
    return (
        "hidden" in attrs
        or attrs.get("aria-hidden", "").lower() == "true"
        or "display:none" in style
        or "visibility:hidden" in style
    )


class StructuredReportParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.cards: dict[str, list[dict[str, Any]]] = {key: [] for key in CARD_ATTRS}
        self.active_card: dict[str, Any] | None = None
        self.active_field: str | None = None
        self.active_parameter: dict[str, Any] | None = None
        self.active_evidence_part: str | None = None
        self.current_figure: str | None = None
        self.effective_hidden = False
        self.class_context: set[str] = set()
        self.event_index = 0
        self.images_outside_figures: list[dict[str, str]] = []
        self.forbidden_media: list[str] = []
        self.stack: list[
            tuple[
                str,
                dict[str, Any] | None,
                str | None,
                dict[str, Any] | None,
                str | None,
                str | None,
                bool,
                set[str],
            ]
        ] = []

    def figure_card(self, figure_id: str) -> dict[str, Any] | None:
        for card in reversed(self.cards["figures"]):
            if card["id"] == figure_id:
                return card
        return None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {key: value or "" for key, value in attrs}
        classes = set(attr_map.get("class", "").split())
        ancestor_classes = set(self.class_context)
        self.event_index += 1
        self.stack.append(
            (
                tag,
                self.active_card,
                self.active_field,
                self.active_parameter,
                self.active_evidence_part,
                self.current_figure,
                self.effective_hidden,
                set(self.class_context),
            )
        )
        tag_effective_hidden = self.effective_hidden or attrs_hidden(attr_map)
        void_tag = tag.lower() in {
            "area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr",
        }
        if not void_tag:
            self.effective_hidden = tag_effective_hidden
            self.class_context.update(classes)

        card_match: tuple[str, str] | None = None
        for kind, attr_name in CARD_ATTRS.items():
            if attr_name in attr_map:
                card_match = (kind, attr_map[attr_name].strip())
                break

        if card_match:
            kind, card_id = card_match
            parent_figure = self.current_figure
            parent_card_kind = self.active_card["kind"] if self.active_card else None
            parent_card_id = self.active_card["id"] if self.active_card else None
            card = {
                "kind": kind,
                "id": card_id,
                "fields": {},
                "attrs": attr_map,
                "parent_figure": parent_figure,
                "parent_card_kind": parent_card_kind,
                "parent_card_id": parent_card_id,
                "inside_field": self.active_field is not None,
                "effective_hidden": tag_effective_hidden,
                "ancestor_classes": ancestor_classes,
                "start_index": self.event_index,
                "image_count": 0,
                "images": [],
                "field_counts": Counter(),
                "hidden_fields": set(),
                "classes": set(),
                "parameter_items": [],
            }
            self.cards[kind].append(card)
            self.active_card = card
            self.active_field = None
            if kind == "figures":
                self.current_figure = card_id

        if self.active_card is not None and "data-field" in attr_map:
            field = attr_map["data-field"].strip()
            self.active_field = field
            self.active_card["fields"].setdefault(field, [])
            self.active_card["field_counts"][field] += 1
            if tag_effective_hidden:
                self.active_card["hidden_fields"].add(field)

        if self.active_card is not None and self.active_field is not None:
            if tag_effective_hidden:
                self.active_card["hidden_fields"].add(self.active_field)

        if self.active_card is not None:
            self.active_card["classes"].update(classes)
            if (
                self.active_card["kind"] == "methods"
                and "data-parameter-id" in attr_map
            ):
                parameter = {
                    "id": attr_map["data-parameter-id"].strip(),
                    "field": self.active_field,
                    "hidden": tag_effective_hidden,
                    "text": [],
                    "parts": {},
                    "part_counts": Counter(),
                    "hidden_parts": set(),
                }
                self.active_card["parameter_items"].append(parameter)
                self.active_parameter = parameter

            if self.active_parameter is not None and "data-evidence-part" in attr_map:
                part = attr_map["data-evidence-part"].strip()
                self.active_evidence_part = part
                self.active_parameter["parts"].setdefault(part, [])
                self.active_parameter["part_counts"][part] += 1
                if tag_effective_hidden:
                    self.active_parameter["hidden_parts"].add(part)

            if self.active_parameter is not None and self.active_evidence_part is not None:
                if tag_effective_hidden:
                    self.active_parameter["hidden_parts"].add(self.active_evidence_part)

        if tag.lower() == "img":
            if self.current_figure:
                figure = self.figure_card(self.current_figure)
                if figure is not None:
                    figure["image_count"] += 1
                    figure["images"].append(
                        {
                            **attr_map,
                            "_effective_hidden": str(tag_effective_hidden),
                            "_ancestor_classes": " ".join(sorted(self.class_context)),
                            "_index": str(self.event_index),
                        }
                    )
            else:
                self.images_outside_figures.append(
                    {
                        **attr_map,
                        "_effective_hidden": str(tag_effective_hidden),
                        "_ancestor_classes": " ".join(sorted(self.class_context)),
                        "_index": str(self.event_index),
                    }
                )
            if self.active_card is not None and self.active_card["kind"] != "figures":
                self.active_card["image_count"] += 1
                self.active_card["images"].append(
                    {
                        **attr_map,
                        "_effective_hidden": str(tag_effective_hidden),
                        "_ancestor_classes": " ".join(sorted(self.class_context)),
                        "_index": str(self.event_index),
                    }
                )

        style = attr_map.get("style", "").lower()
        if tag.lower() in {"svg", "image", "object", "embed", "canvas"} or (
            "url(" in style or "background-image" in style
        ):
            owner = self.active_card["id"] if self.active_card else "outside-card"
            self.forbidden_media.append(f"<{tag}> or CSS media in {owner}")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if not self.stack:
            return
        while self.stack:
            (
                opened_tag,
                previous_card,
                previous_field,
                previous_parameter,
                previous_evidence_part,
                previous_figure,
                previous_hidden,
                previous_classes,
            ) = self.stack.pop()
            self.active_card = previous_card
            self.active_field = previous_field
            self.active_parameter = previous_parameter
            self.active_evidence_part = previous_evidence_part
            self.current_figure = previous_figure
            self.effective_hidden = previous_hidden
            self.class_context = previous_classes
            if opened_tag == tag:
                break

    def handle_data(self, data: str) -> None:
        if self.active_card is None or self.active_field is None:
            if self.active_parameter is not None:
                self.active_parameter["text"].append(data)
            return
        self.active_card["fields"][self.active_field].append(data)
        if self.active_parameter is not None:
            self.active_parameter["text"].append(data)
        if self.active_parameter is not None and self.active_evidence_part is not None:
            self.active_parameter["parts"][self.active_evidence_part].append(data)


def load_manifest(path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read manifest: {exc}") from exc

    if not isinstance(raw, dict):
        raise ValueError("Manifest root must be a JSON object")

    profile = raw.get("study_profile")
    if not isinstance(profile, dict):
        raise ValueError("Manifest study_profile must be an object")
    clean_profile: dict[str, Any] = {}
    for key in ("design", "data_source", "source"):
        value = profile.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Manifest study_profile.{key} is required")
        clean_profile[key] = value.strip()
    tags = profile.get("tags")
    if not isinstance(tags, list) or not tags:
        raise ValueError("Manifest study_profile.tags must be a non-empty list")
    if any(not isinstance(tag, str) or tag not in ALLOWED_STUDY_TAGS for tag in tags):
        raise ValueError(
            "Manifest study_profile.tags contains an unsupported tag; allowed: "
            + ", ".join(sorted(ALLOWED_STUDY_TAGS))
        )
    clean_profile["tags"] = list(dict.fromkeys(tags))

    result: dict[str, Any] = {"study_profile": clean_profile}
    for kind in CARD_ATTRS:
        entries = raw.get(kind)
        if not isinstance(entries, list):
            raise ValueError(f"Manifest key '{kind}' must be a list")
        clean_entries: list[dict[str, Any]] = []
        for index, entry in enumerate(entries, start=1):
            if not isinstance(entry, dict):
                raise ValueError(f"Manifest {kind}[{index}] must be an object")
            name_key = "name" if kind == "methods" else "label"
            required = ("id", name_key, "source")
            cleaned: dict[str, Any] = {}
            for key in required:
                value = entry.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"Manifest {kind}[{index}].{key} is required")
                cleaned[key] = value.strip()

            if kind in {"figures", "panels", "tables"}:
                value = entry.get("kind")
                if value not in {"main", "supplementary"}:
                    raise ValueError(
                        f"Manifest {kind}[{index}].kind must be 'main' or 'supplementary'"
                    )
                cleaned["kind"] = value
            elif kind == "texts":
                value = entry.get("kind")
                if value not in TEXT_KIND_FIELDS:
                    raise ValueError(
                        f"Manifest texts[{index}].kind must be one of "
                        f"{', '.join(TEXT_KIND_FIELDS)}"
                    )
                cleaned["kind"] = value

            figure_id = entry.get("figure_id")
            if figure_id is not None:
                if not isinstance(figure_id, str) or not figure_id.strip():
                    raise ValueError(f"Manifest {kind}[{index}].figure_id must be a string")
                cleaned["figure_id"] = figure_id.strip()

            if kind == "methods":
                parameter_items = entry.get("parameter_items")
                if not isinstance(parameter_items, list) or not parameter_items:
                    raise ValueError(
                        f"Manifest methods[{index}].parameter_items must be a non-empty list"
                    )
                cleaned_items: list[dict[str, str]] = []
                for parameter_index, item in enumerate(parameter_items, start=1):
                    if not isinstance(item, dict):
                        raise ValueError(
                            f"Manifest methods[{index}].parameter_items[{parameter_index}] "
                            "must be an object"
                        )
                    cleaned_item: dict[str, str] = {}
                    for key in (
                        "id",
                        "name",
                        "category",
                        "methods_source",
                        "methods_state",
                        "legend_source",
                        "legend_state",
                        "state",
                    ):
                        value = item.get(key)
                        if not isinstance(value, str) or not value.strip():
                            raise ValueError(
                                f"Manifest methods[{index}].parameter_items"
                                f"[{parameter_index}].{key} is required"
                            )
                        cleaned_item[key] = value.strip()
                    if cleaned_item["state"] not in EVIDENCE_STATES:
                        raise ValueError(
                            f"Manifest parameter {cleaned_item['id']} has invalid state "
                            f"{cleaned_item['state']}"
                        )
                    for state_key in ("methods_state", "legend_state"):
                        if cleaned_item[state_key] not in EVIDENCE_STATES:
                            raise ValueError(
                                f"Manifest parameter {cleaned_item['id']}.{state_key} has "
                                f"invalid state {cleaned_item[state_key]}"
                            )
                    cleaned_items.append(cleaned_item)
                cleaned["parameter_items"] = cleaned_items

            clean_entries.append(cleaned)
        result[kind] = clean_entries
    return result


def validate_manifest(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    all_ids: dict[str, str] = {}
    figure_ids = {entry["id"] for entry in manifest["figures"]}

    for kind in CARD_ATTRS:
        entries = manifest[kind]
        ids = [entry["id"] for entry in entries]
        duplicates = sorted(item for item, count in Counter(ids).items() if count > 1)
        if duplicates:
            errors.append(f"Duplicate {kind} IDs in manifest: {', '.join(duplicates)}")
        for entry in entries:
            item_id = entry["id"]
            if not ID_RE.fullmatch(item_id):
                errors.append(f"Invalid ASCII kebab-case ID: {kind}/{item_id}")
            if item_id in all_ids and all_ids[item_id] != kind:
                errors.append(
                    f"Manifest ID must be globally unique: {item_id} used by "
                    f"{all_ids[item_id]} and {kind}"
                )
            all_ids[item_id] = kind
            label = entry.get("label", entry.get("name", ""))
            if kind == "panels" and (
                GROUPED_LABEL_RE.search(label) or GROUPED_ID_RE.search(item_id)
            ):
                errors.append(
                    f"Grouped panel entry is forbidden: {item_id!r} / {label!r}; split every panel"
                )

    for panel in manifest["panels"]:
        figure_id = panel.get("figure_id")
        if not figure_id:
            errors.append(f"Panel {panel['id']} is missing figure_id")
        elif figure_id not in figure_ids:
            errors.append(f"Panel {panel['id']} refers to unknown figure_id {figure_id}")
        else:
            figure = next(item for item in manifest["figures"] if item["id"] == figure_id)
            if panel["kind"] != figure["kind"]:
                errors.append(
                    f"Panel {panel['id']} kind {panel['kind']} does not match "
                    f"parent figure {figure_id} kind {figure['kind']}"
                )

    for text in manifest["texts"]:
        figure_id = text.get("figure_id")
        if figure_id and text["kind"] != "result":
            errors.append(
                f"Only result text units may have figure_id: {text['id']} ({text['kind']})"
            )
        if figure_id and figure_id not in figure_ids:
            errors.append(f"Text {text['id']} refers to unknown figure_id {figure_id}")

    for kind in {"figures", "tables", "methods"}:
        for entry in manifest[kind]:
            if entry.get("figure_id"):
                errors.append(f"Manifest {kind}/{entry['id']} must not define figure_id")

    if not manifest["methods"]:
        errors.append("Manifest must contain at least one distinct method")
    parameter_ids: list[str] = []
    for method in manifest["methods"]:
        local_ids = [item["id"] for item in method["parameter_items"]]
        local_duplicates = sorted(
            item for item, count in Counter(local_ids).items() if count > 1
        )
        if local_duplicates:
            errors.append(
                f"Method {method['id']} has duplicate parameter IDs: "
                f"{', '.join(local_duplicates)}"
            )
        for item_id in local_ids:
            if not ID_RE.fullmatch(item_id):
                errors.append(f"Invalid parameter ASCII kebab-case ID: {item_id}")
        parameter_ids.extend(local_ids)
    global_parameter_duplicates = sorted(
        item for item, count in Counter(parameter_ids).items() if count > 1
    )
    if global_parameter_duplicates:
        errors.append(
            "Parameter IDs must be globally unique: "
            + ", ".join(global_parameter_duplicates)
        )

    reported_categories = {
        item["category"]
        for method in manifest["methods"]
        for item in method["parameter_items"]
    }
    required_categories = set(BASE_PARAMETER_CATEGORIES)
    for tag in manifest["study_profile"]["tags"]:
        required_categories.update(TAG_PARAMETER_CATEGORIES.get(tag, set()))
    missing_categories = sorted(required_categories - reported_categories)
    if missing_categories:
        errors.append(
            "Missing required clinical parameter categories: "
            + ", ".join(missing_categories)
            + "; add specific Reported or NR parameter items"
        )

    kind_counts = Counter(entry["kind"] for entry in manifest["texts"])
    if kind_counts["abstract"] != 1:
        errors.append(f"Manifest must contain exactly one abstract text unit; found {kind_counts['abstract']}")
    if kind_counts["conclusion"] != 1:
        errors.append(
            f"Manifest must contain exactly one conclusion text unit; found {kind_counts['conclusion']}"
        )
    if kind_counts["discussion"] < 1:
        errors.append("Manifest must contain at least one discussion text unit")
    if kind_counts["result"] < 1:
        errors.append("Manifest must contain at least one conclusion-bearing result text unit")

    mapped_results = Counter(
        entry.get("figure_id")
        for entry in manifest["texts"]
        if entry["kind"] == "result" and entry.get("figure_id")
    )
    for figure in manifest["figures"]:
        if figure["kind"] == "main" and mapped_results[figure["id"]] < 1:
            errors.append(
                f"Main figure {figure['id']} needs a mapped result text unit, even when explicitly NR"
            )
    return errors


def expected_workload_inventory(manifest: dict[str, Any]) -> dict[str, Any]:
    main_figures = [item["id"] for item in manifest["figures"] if item["kind"] == "main"]
    main_figure_set = set(main_figures)
    return {
        "main_figures": main_figures,
        "main_panels": {
            figure_id: [
                panel["id"]
                for panel in manifest["panels"]
                if panel.get("figure_id") == figure_id and panel["kind"] == "main"
            ]
            for figure_id in main_figures
        },
        "main_tables": [
            item["id"] for item in manifest["tables"] if item["kind"] == "main"
        ],
        "supplementary_figures": [
            item["id"] for item in manifest["figures"] if item["kind"] == "supplementary"
        ],
        "supplementary_tables": [
            item["id"] for item in manifest["tables"] if item["kind"] == "supplementary"
        ],
        "analysis_items": [item["id"] for item in manifest["methods"]],
    }


def load_workload_inventory(ledger: str) -> dict[str, Any]:
    matches = WORKLOAD_INVENTORY_RE.findall(ledger)
    if len(matches) != 1:
        raise ValueError(
            "Markdown ledger must contain exactly one workload-inventory JSON comment"
        )
    try:
        inventory = json.loads(matches[0])
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid workload-inventory JSON: {exc}") from exc
    if not isinstance(inventory, dict):
        raise ValueError("workload-inventory must be a JSON object")
    if set(inventory) != set(WORKLOAD_KEYS):
        missing = sorted(set(WORKLOAD_KEYS) - set(inventory))
        extra = sorted(set(inventory) - set(WORKLOAD_KEYS))
        details = []
        if missing:
            details.append("missing " + ", ".join(missing))
        if extra:
            details.append("unexpected " + ", ".join(extra))
        raise ValueError("workload-inventory keys mismatch: " + "; ".join(details))
    for key in WORKLOAD_KEYS:
        value = inventory[key]
        if key == "main_panels":
            if not isinstance(value, dict) or any(
                not isinstance(figure_id, str)
                or not isinstance(panel_ids, list)
                or any(not isinstance(panel_id, str) for panel_id in panel_ids)
                for figure_id, panel_ids in value.items()
            ):
                raise ValueError("workload-inventory.main_panels must map figure IDs to ID lists")
        elif not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            raise ValueError(f"workload-inventory.{key} must be a list of IDs")
    return inventory


def validate_ledger(manifest: dict[str, Any], ledger_path: Path) -> list[str]:
    try:
        ledger = ledger_path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        return [f"Cannot read Markdown ledger: {exc}"]

    try:
        actual = load_workload_inventory(ledger)
    except ValueError as exc:
        return [str(exc)]

    errors: list[str] = []
    expected = expected_workload_inventory(manifest)
    for key in WORKLOAD_KEYS:
        if key == "main_panels":
            if list(actual[key]) != list(expected[key]) or actual[key] != expected[key]:
                errors.append(
                    f"workload-inventory/{key} mismatch; expected {expected[key]}, "
                    f"found {actual[key]}"
                )
        elif actual[key] != expected[key]:
            errors.append(
                f"workload-inventory/{key} mismatch; expected {expected[key]}, "
                f"found {actual[key]}"
            )

    for pattern in FORBIDDEN_WORKLOAD_PATTERNS:
        match = pattern.search(ledger)
        if match:
            errors.append(
                "Markdown ledger contains a forbidden workload estimate: "
                f"{match.group(0)!r}"
            )
    return errors


def card_text(card: dict[str, Any], field: str) -> str:
    return normalize_text(" ".join(card["fields"].get(field, [])))


def validate_field(
    kind: str,
    item_id: str,
    field: str,
    minimum: int,
    text: str,
    require_evidence: bool = False,
) -> list[str]:
    errors: list[str] = []
    if not text:
        return [f"{kind}/{item_id}: missing field '{field}'"]
    if PLACEHOLDER_RE.fullmatch(text):
        return [f"{kind}/{item_id}/{field}: placeholder text is forbidden"]
    if len(text) < minimum:
        errors.append(
            f"{kind}/{item_id}/{field}: too brief ({len(text)} chars; minimum {minimum})"
        )
    if require_evidence and not EVIDENCE_PREFIX_RE.match(text):
        errors.append(
            f"{kind}/{item_id}/{field}: start with a canonical evidence state "
            f"({', '.join(EVIDENCE_STATES)})"
        )
    if VISIBLE_STATUS_PREFIX_RE.search(text):
        errors.append(
            f"{kind}/{item_id}/{field}: do not expose evidence-state prefixes in reader text"
        )
    return errors


def validate_cards(manifest: dict[str, Any], parser: StructuredReportParser) -> list[str]:
    errors: list[str] = []
    manifest_by_kind = {
        kind: {entry["id"]: entry for entry in manifest[kind]}
        for kind in CARD_ATTRS
    }
    card_by_kind: dict[str, dict[str, dict[str, Any]]] = {}

    for kind in CARD_ATTRS:
        expected = list(manifest_by_kind[kind])
        actual = [card["id"] for card in parser.cards[kind]]
        counts = Counter(actual)
        card_by_kind[kind] = {
            card["id"]: card
            for card in parser.cards[kind]
            if counts[card["id"]] == 1
        }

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
            if card["effective_hidden"]:
                errors.append(f"{kind}/{card['id']}: hidden cards are forbidden")

    for kind, field_map in REQUIRED_FIELDS.items():
        for item_id, card in card_by_kind[kind].items():
            if item_id not in manifest_by_kind[kind]:
                continue
            for field, minimum in field_map.items():
                count = card["field_counts"][field]
                if count != 1:
                    errors.append(
                        f"{kind}/{item_id}/{field}: expected exactly one field, found {count}"
                    )
                if field in card["hidden_fields"]:
                    errors.append(f"{kind}/{item_id}/{field}: hidden field content is forbidden")
                errors.extend(
                    validate_field(
                        kind,
                        item_id,
                        field,
                        minimum,
                        card_text(card, field),
                        field in EVIDENCE_FIELDS.get(kind, set()),
                    )
                )
            unexpected_fields = sorted(set(card["fields"]) - set(field_map))
            if kind in {"figures", "panels"} and unexpected_fields:
                errors.append(
                    f"{kind}/{item_id}: unexpected fields are forbidden: "
                    + ", ".join(unexpected_fields)
                )
            if kind == "panels":
                for field, maximum in PANEL_FIELD_MAXIMUMS.items():
                    value = card_text(card, field)
                    if len(value) > maximum:
                        errors.append(
                            f"panels/{item_id}/{field}: too long ({len(value)} chars; "
                            f"maximum {maximum})"
                        )

    for item_id, card in card_by_kind["texts"].items():
        entry = manifest_by_kind["texts"].get(item_id)
        if entry is None:
            continue
        fields = {**TEXT_COMMON_FIELDS, **TEXT_KIND_FIELDS[entry["kind"]]}
        for field, minimum in fields.items():
            minimum = TEXT_LENGTH_FLOORS[entry["kind"]].get(field, minimum)
            count = card["field_counts"][field]
            if count != 1:
                errors.append(
                    f"texts/{item_id}/{field}: expected exactly one field, found {count}"
                )
            if field in card["hidden_fields"]:
                errors.append(f"texts/{item_id}/{field}: hidden field content is forbidden")
            errors.extend(
                validate_field(
                    "texts",
                    item_id,
                    field,
                    minimum,
                    card_text(card, field),
                    False,
                )
            )
        unexpected_fields = sorted(set(card["fields"]) - set(fields))
        if unexpected_fields:
            errors.append(
                f"texts/{item_id}: unexpected fields are forbidden: "
                + ", ".join(unexpected_fields)
            )
        original = card_text(card, "original")
        translation = card_text(card, "translation")
        if original and normalize_text(original).casefold() == normalize_text(translation).casefold():
            errors.append(
                f"texts/{item_id}: translation is identical to original text"
            )

    for figure_id, card in card_by_kind["figures"].items():
        if figure_id not in manifest_by_kind["figures"]:
            continue
        if card["parent_card_kind"] is not None or card["parent_figure"] is not None:
            errors.append(f"figures/{figure_id}: figure groups must not be nested in another card")
        if card["inside_field"]:
            errors.append(f"figures/{figure_id}: card must not begin inside a data-field")
        if card["attrs"].get("data-layout") != "figure-left-text-right":
            errors.append(
                f"figures/{figure_id}: data-layout must be 'figure-left-text-right'"
            )
        if card["image_count"] != 1:
            errors.append(
                f"figures/{figure_id}: expected exactly one complete image, found {card['image_count']}"
            )
        elif card["images"]:
            image = card["images"][0]
            if not image.get("src"):
                errors.append(f"figures/{figure_id}: complete image is missing src")
            if not normalize_text(image.get("alt", "")):
                errors.append(f"figures/{figure_id}: complete image is missing descriptive alt text")
            if image.get("data-image-role") != "complete-figure":
                errors.append(
                    f"figures/{figure_id}: image must declare data-image-role='complete-figure'"
                )
            if image.get("_effective_hidden", "False").lower() == "true":
                errors.append(f"figures/{figure_id}: complete image must be visible")
            image_ancestors = set(image.get("_ancestor_classes", "").split())
            if not {"figure-reader", "figure-visual"}.issubset(image_ancestors):
                errors.append(
                    f"figures/{figure_id}: complete image must be inside figure-reader > "
                    "figure-visual"
                )
            if "figure-commentary" in image_ancestors:
                errors.append(f"figures/{figure_id}: complete image is inside the text column")
        required_classes = {
            "figure-group", "figure-reader", "figure-visual", "figure-commentary",
        }
        missing_classes = sorted(required_classes - card["classes"])
        if missing_classes:
            errors.append(
                f"figures/{figure_id}: missing required layout classes: {', '.join(missing_classes)}"
            )

    for panel_id, card in card_by_kind["panels"].items():
        entry = manifest_by_kind["panels"].get(panel_id)
        if entry is None:
            continue
        if (
            card["parent_figure"] != entry.get("figure_id")
            or card["parent_card_kind"] != "figures"
            or card["parent_card_id"] != entry.get("figure_id")
        ):
            errors.append(
                f"panels/{panel_id}: must be a direct child card of figure "
                f"{entry.get('figure_id')}"
            )
        if card["inside_field"]:
            errors.append(f"panels/{panel_id}: card must not begin inside a data-field")
        if card["image_count"]:
            errors.append(
                f"panels/{panel_id}: panel crops or images are forbidden; found {card['image_count']}"
            )
        if not {"figure-reader", "figure-commentary"}.issubset(card["ancestor_classes"]):
            errors.append(
                f"panels/{panel_id}: panel card must be inside the figure commentary column"
            )
        if "figure-visual" in card["ancestor_classes"]:
            errors.append(f"panels/{panel_id}: panel card is inside the image column")

    for text_id, card in card_by_kind["texts"].items():
        entry = manifest_by_kind["texts"].get(text_id)
        if entry is None:
            continue
        expected_parent = entry.get("figure_id")
        expected_parent_kind = "figures" if expected_parent else None
        if (
            card["parent_figure"] != expected_parent
            or card["parent_card_kind"] != expected_parent_kind
            or card["parent_card_id"] != expected_parent
        ):
            errors.append(
                f"texts/{text_id}: expected direct parent figure "
                f"{expected_parent or 'none'}"
            )
        if card["inside_field"]:
            errors.append(f"texts/{text_id}: card must not begin inside a data-field")
        if card["image_count"]:
            errors.append(f"texts/{text_id}: source-text cards must not contain images")
        if expected_parent:
            if not {"figure-reader", "figure-commentary"}.issubset(
                card["ancestor_classes"]
            ):
                errors.append(
                    f"texts/{text_id}: mapped Results card must be in the right commentary column"
                )
            if "figure-visual" in card["ancestor_classes"]:
                errors.append(f"texts/{text_id}: mapped Results card is inside the image column")
        required_classes = {"text-card", "original", "translation"}
        if entry["kind"] != "result":
            required_classes.update({"bilingual", "bilingual-grid"})
        missing_classes = sorted(required_classes - card["classes"])
        if missing_classes:
            errors.append(
                f"texts/{text_id}: missing required layout classes: {', '.join(missing_classes)}"
            )

    for kind in {"tables", "methods"}:
        for item_id, card in card_by_kind[kind].items():
            if item_id not in manifest_by_kind[kind]:
                continue
            if card["parent_card_kind"] is not None or card["parent_figure"] is not None:
                errors.append(f"{kind}/{item_id}: card must not be nested inside another card")
            if card["inside_field"]:
                errors.append(f"{kind}/{item_id}: card must not begin inside a data-field")

    for method_id, card in card_by_kind["methods"].items():
        entry = manifest_by_kind["methods"].get(method_id)
        if entry is None:
            continue
        expected_parameters = [item["id"] for item in entry["parameter_items"]]
        actual_parameters = [item["id"] for item in card["parameter_items"]]
        if actual_parameters != expected_parameters:
            errors.append(
                f"methods/{method_id}: parameter item coverage/order mismatch; "
                f"expected {expected_parameters}, found {actual_parameters}"
            )
        expected_by_id = {item["id"]: item for item in entry["parameter_items"]}
        for parameter in card["parameter_items"]:
            parameter_id = parameter["id"]
            if parameter_id not in expected_by_id:
                continue
            if parameter["field"] != "parameters-thresholds":
                errors.append(
                    f"methods/{method_id}/{parameter_id}: parameter marker must be inside "
                    "the 'parameters-thresholds' field"
                )
            if parameter["hidden"]:
                errors.append(
                    f"methods/{method_id}/{parameter_id}: hidden parameter item is forbidden"
                )
            expected_parts = set(PARAMETER_EVIDENCE_PARTS)
            actual_parts = set(parameter["parts"])
            if actual_parts != expected_parts:
                errors.append(
                    f"methods/{method_id}/{parameter_id}: evidence explanation parts mismatch; "
                    f"expected {sorted(expected_parts)}, found {sorted(actual_parts)}"
                )
            for part, minimum in PARAMETER_EVIDENCE_PARTS.items():
                count = parameter["part_counts"][part]
                part_text = normalize_text(" ".join(parameter["parts"].get(part, [])))
                if count != 1:
                    errors.append(
                        f"methods/{method_id}/{parameter_id}/{part}: expected exactly one "
                        f"evidence explanation part, found {count}"
                    )
                if part in parameter["hidden_parts"]:
                    errors.append(
                        f"methods/{method_id}/{parameter_id}/{part}: hidden evidence "
                        "explanation is forbidden"
                    )
                if len(part_text) < minimum:
                    errors.append(
                        f"methods/{method_id}/{parameter_id}/{part}: explanation is too brief "
                        f"({len(part_text)} chars; minimum {minimum})"
                    )
                if VISIBLE_STATUS_PREFIX_RE.search(part_text):
                    errors.append(
                        f"methods/{method_id}/{parameter_id}/{part}: do not expose "
                        "evidence-state labels; explain the evidence instead"
                    )
            value = normalize_text(" ".join(parameter["text"]))
            if len(value) < 30:
                errors.append(
                    f"methods/{method_id}/{parameter_id}: parameter item is too brief "
                    f"({len(value)} chars; minimum 30)"
                )
            if VISIBLE_STATUS_PREFIX_RE.search(value):
                errors.append(
                    f"methods/{method_id}/{parameter_id}: do not expose evidence-state prefixes"
                )
            for source_key, label in (
                ("methods_source", "Methods source"),
                ("legend_source", "figure-legend source"),
            ):
                expected_source = normalize_text(expected_by_id[parameter_id][source_key])
                source_text = normalize_text(
                    " ".join(parameter["parts"].get("source-check", []))
                )
                if expected_source.casefold() not in source_text.casefold():
                    errors.append(
                        f"methods/{method_id}/{parameter_id}: source-check must include "
                        f"the manifest {label}: {expected_source!r}"
                    )

    for figure in manifest["figures"]:
        figure_id = figure["id"]
        expected_panels = [
            item["id"] for item in manifest["panels"] if item.get("figure_id") == figure_id
        ]
        actual_panels = [
            card["id"] for card in parser.cards["panels"] if card["parent_figure"] == figure_id
        ]
        if actual_panels != expected_panels:
            errors.append(
                f"figures/{figure_id}: panel order differs from manifest; "
                f"expected {expected_panels}, found {actual_panels}"
            )
        expected_results = [
            item["id"]
            for item in manifest["texts"]
            if item.get("figure_id") == figure_id
        ]
        actual_results = [
            card["id"] for card in parser.cards["texts"] if card["parent_figure"] == figure_id
        ]
        if actual_results != expected_results:
            errors.append(
                f"figures/{figure_id}: mapped Results order differs from manifest; "
                f"expected {expected_results}, found {actual_results}"
            )
        figure_card = card_by_kind["figures"].get(figure_id)
        if figure_card and figure_card["images"]:
            image_index = int(figure_card["images"][0].get("_index", "0"))
            child_indices = [
                card["start_index"]
                for kind in ("texts", "panels")
                for card in parser.cards[kind]
                if card["parent_figure"] == figure_id
            ]
            if child_indices and image_index >= min(child_indices):
                errors.append(
                    f"figures/{figure_id}: complete image must appear before Results/panel cards"
                )

        result_indices = [
            card["start_index"]
            for card in parser.cards["texts"]
            if card["parent_figure"] == figure_id
        ]
        panel_indices = [
            card["start_index"]
            for card in parser.cards["panels"]
            if card["parent_figure"] == figure_id
        ]
        if result_indices and panel_indices and max(result_indices) > min(panel_indices):
            errors.append(
                f"figures/{figure_id}: mapped Results original/translation must appear "
                "before all panel cards"
            )
    for kind, fields in UNIQUE_FIELDS.items():
        for field in fields:
            text_to_ids: dict[str, list[str]] = {}
            for item_id, card in card_by_kind[kind].items():
                if item_id not in manifest_by_kind[kind]:
                    continue
                value = card_text(card, field)
                if value:
                    text_to_ids.setdefault(value, []).append(item_id)
            for item_ids in text_to_ids.values():
                if len(item_ids) > 1:
                    errors.append(
                        f"{kind}/{field}: exact boilerplate reused by "
                        f"{', '.join(item_ids)}; individualize the field"
                    )

    for panel_id, card in card_by_kind["panels"].items():
        if panel_id not in manifest_by_kind["panels"]:
            continue
        for field in NO_REUSED_SENTENCE_FIELDS:
            value = card_text(card, field)
            for phrase in BANNED_PANEL_PHRASES:
                if phrase in value:
                    errors.append(
                        f"panels/{panel_id}/{field}: meta-reporting template phrase "
                        f"is forbidden: {phrase!r}"
                    )

    for field in NO_REUSED_SENTENCE_FIELDS:
        sentence_to_ids: dict[str, list[str]] = {}
        for panel_id, card in card_by_kind["panels"].items():
            if panel_id not in manifest_by_kind["panels"]:
                continue
            for sentence in set(split_sentences(card_text(card, field))):
                if len(sentence) >= MIN_REUSED_SENTENCE_LENGTH:
                    sentence_to_ids.setdefault(sentence, []).append(panel_id)
        for sentence, item_ids in sentence_to_ids.items():
            if len(item_ids) > 1:
                preview = sentence[:80] + ("..." if len(sentence) > 80 else "")
                errors.append(
                    f"panels/{field}: reused sentence in {', '.join(item_ids)}: "
                    f"{preview!r}; rewrite around each panel"
                )

    for field, limit in SIMILARITY_LIMITS.items():
        values = [
            (panel_id, card_text(card, field))
            for panel_id, card in card_by_kind["panels"].items()
            if panel_id in manifest_by_kind["panels"]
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


def resolve_local_image(src: str, html_dir: Path) -> Path | None:
    if src.startswith("data:"):
        return None
    parsed = urlparse(src)
    if parsed.scheme in {"http", "https"} or src.startswith("//"):
        return Path("__external_image_is_forbidden__")
    if parsed.scheme == "file":
        value = unquote(parsed.path)
        if re.match(r"^/[A-Za-z]:/", value):
            value = value[1:]
        return Path(value)
    if parsed.scheme:
        return Path("__unsupported_image_scheme__")
    return (html_dir / unquote(parsed.path)).resolve()


def validate_media_and_layout(
    parser: StructuredReportParser, html: str, html_path: Path
) -> list[str]:
    errors: list[str] = []
    if parser.images_outside_figures:
        errors.append(
            f"Images outside figure groups are forbidden; found {len(parser.images_outside_figures)}"
        )
    for item in parser.forbidden_media:
        errors.append(f"Alternative or CSS media is forbidden: {item}")
    if re.search(r"background-image\s*:|url\s*\(", html, re.I):
        errors.append("CSS url(...) or background-image media is forbidden")

    image_source_to_figures: dict[str, list[str]] = {}
    for card in parser.cards["figures"]:
        for image in card["images"]:
            src = image.get("src", "")
            if not src:
                continue
            image_source_to_figures.setdefault(src, []).append(card["id"])
            local = resolve_local_image(src, html_path.parent)
            if local is not None and not local.is_file():
                errors.append(
                    f"figures/{card['id']}: image source does not exist or is not local: {src}"
                )
    for figure_ids in image_source_to_figures.values():
        unique_ids = sorted(set(figure_ids))
        if len(unique_ids) > 1:
            errors.append(
                "The same whole-figure image source is reused by different figures: "
                + ", ".join(unique_ids)
            )

    css_source = re.sub(r"<!--.*?-->|/\*.*?\*/", "", html, flags=re.S)
    figure_rule = re.search(r"\.figure-reader\s*\{([^}]+)\}", css_source, re.I | re.S)
    if not figure_rule:
        errors.append("Missing required layout CSS: .figure-reader rule")
    else:
        declarations = figure_rule.group(1)
        if not re.search(r"display\s*:\s*grid", declarations, re.I):
            errors.append(".figure-reader must use display:grid")
        if not re.search(r"grid-template-columns\s*:", declarations, re.I):
            errors.append(".figure-reader must define grid-template-columns")

    bilingual_rule = re.search(r"\.bilingual-grid\s*\{([^}]+)\}", css_source, re.I | re.S)
    if not bilingual_rule or not re.search(
        r"grid-template-columns\s*:", bilingual_rule.group(1) if bilingual_rule else "", re.I
    ):
        errors.append(".bilingual-grid must define a two-column grid")

    visual_rule = re.search(
        r"\.figure-visual\s*\{([^}]+)\}", css_source, re.I | re.S
    )
    if not visual_rule or not re.search(
        r"position\s*:\s*sticky", visual_rule.group(1) if visual_rule else "", re.I
    ):
        errors.append(".figure-visual must use position:sticky on desktop")

    commentary_rule = re.search(
        r"\.figure-commentary\s*\{([^}]+)\}", css_source, re.I | re.S
    )
    if commentary_rule and re.search(
        r"(?:^|;)\s*(?:height|max-height)\s*:|overflow(?:-y)?\s*:\s*(?:auto|scroll)",
        commentary_rule.group(1),
        re.I,
    ):
        errors.append(
            ".figure-commentary must not use fixed heights or internal scrolling to force balance"
        )

    media_rule = re.search(r"@media\s*\([^)]*max-width[^)]*\)(.{0,800})", css_source, re.I | re.S)
    if not media_rule:
        errors.append("Missing responsive max-width @media rule")
    else:
        responsive = media_rule.group(1)
        if ".figure-reader" not in responsive or not re.search(
            r"grid-template-columns\s*:\s*1fr", responsive, re.I
        ):
            errors.append("Responsive CSS must stack .figure-reader to one column")
        if not re.search(r"\.figure-visual\s*\{[^}]*position\s*:\s*static", responsive, re.I | re.S):
            errors.append("Responsive CSS must reset .figure-visual to position:static")

    return errors


def validate_report(
    manifest_path: Path, html_path: Path, ledger_path: Path
) -> list[str]:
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
    errors.extend(validate_media_and_layout(parser, html, html_path.resolve()))
    errors.extend(validate_ledger(manifest, ledger_path))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate clinical whole-figure layout, bilingual text, and structured teaching cards."
    )
    parser.add_argument("manifest", type=Path, help="Temporary report manifest JSON")
    parser.add_argument("html", type=Path, help="Draft or final HTML report")
    parser.add_argument(
        "--ledger",
        required=True,
        type=Path,
        help="Markdown methods and workload ledger",
    )
    args = parser.parse_args()

    errors = validate_report(
        args.manifest.resolve(), args.html.resolve(), args.ledger.resolve()
    )
    if errors:
        print("Report validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    manifest = load_manifest(args.manifest.resolve())
    print(
        "Report validation passed: "
        f"{len(manifest['figures'])} figures, "
        f"{len(manifest['panels'])} panels, "
        f"{len(manifest['texts'])} bilingual text units, "
        f"{len(manifest['tables'])} tables, "
        f"{len(manifest['methods'])} methods"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
