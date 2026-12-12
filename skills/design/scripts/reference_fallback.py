#!/usr/bin/env python3
"""Process DesignLib's legacy page responses without making network requests."""

import argparse
import json
import re
import sys
from urllib.parse import urlsplit


PREFERENCE_FIELDS = {
    "appearance": ("appearance", 3),
    "industry": ("industry", 4),
    "density": ("density", 2),
    "mood": ("mood", 1),
    "keyword": ("keywords", 2),
    "signature": ("visual_signatures", 1),
    "style_family": ("style_family", 1),
    "good_for_product_type": ("good_for_product_types", 4),
}
FACETS_WITH_MULTIPLE_VALUES = {
    "mood", "keywords", "visual_signatures", "good_for_product_types",
}
# Keep the legacy resolver's structural signals aligned with DesignLib's
# recommendation service when the server cannot do the ranking itself.
COMPOSITION = re.compile(
    r"\b(?:split|grid|cards?|table|comparison|calculator|stacked|columns?|sidebar|"
    r"full bleed|full width|timeline|accordion|tabs?|toggle|slider|sticky|carousel|"
    r"scroll|modal|expand|filter|search|stepper)\b"
)


def advance_page(response, offset, seen_ids, scan_limit, expected_total=None):
    """Advance by the received length and label a stopped, incomplete scan."""
    stopped = {"items": [], "next_offset": None, "status": "incomplete"}
    if not isinstance(response, dict):
        return stopped
    items = response.get("items")
    total = response.get("total_count")
    meta = response.get("meta")
    if (
        not isinstance(items, list)
        or not isinstance(meta, dict)
        or type(total) is not int
        or total < 0
        or response.get("offset") != offset
        or any(
            not isinstance(item, dict)
            or not isinstance(item.get("id"), str)
            or not item["id"].strip()
            for item in items
        )
    ):
        return stopped

    seen = set(seen_ids)
    fresh = []
    for item in items:
        if item["id"] not in seen:
            fresh.append(item)
            seen.add(item["id"])
    next_offset = offset + len(items)
    result = {**stopped, "items": fresh, "total_count": total}
    if expected_total is not None and total != expected_total:
        return result
    if total < next_offset or next_offset > scan_limit:
        return result
    if not items and (offset != total or meta.get("truncated")):
        return result
    if not fresh and items:
        return result
    if next_offset == total and len(seen) == next_offset:
        return {**result, "status": "complete"}
    if next_offset < total and next_offset < scan_limit:
        return {**result, "next_offset": next_offset, "status": "more"}
    return result


def _preference_matches(record, key, expected):
    field, _ = PREFERENCE_FIELDS[key]
    value = record.get(field)
    if key == "keyword":
        expected = expected.strip().lower()
    if field in FACETS_WITH_MULTIPLE_VALUES:
        return isinstance(value, list) and expected in value
    return value == expected


def _normalize(value):
    return re.sub(r"[\W_]+", " ", value.casefold()).strip()


def _structure(record):
    sections = record.get("sections") or []
    if not isinstance(sections, list):
        sections = []
    order = record.get("section_order") or []
    if not isinstance(order, list):
        order = []
    order = tuple(_normalize(label) for label in order if isinstance(label, str) and label.strip())
    compositions = []
    for index, section in enumerate(sections):
        if not isinstance(section, dict):
            continue
        values = [section.get(key) for key in ("layout", "composition", "structure", "type")]
        text = " ".join(_normalize(value) for value in values if isinstance(value, str))
        features = tuple(sorted(set(COMPOSITION.findall(text))))
        if features:
            compositions.append((index, features))
    cue_text = _normalize(json.dumps(record.get("interaction_cues") or [], ensure_ascii=False))
    interactions = tuple(sorted(set(COMPOSITION.findall(cue_text))))
    return (order, tuple(compositions), interactions)


def _media(record):
    path = record.get("screenshot_path")
    path = path.strip() if isinstance(path, str) else ""
    preview_url = None
    try:
        parsed = urlsplit(path)
        if (
            parsed.scheme in {"https", "http"} and parsed.hostname and parsed.username is None
            and parsed.password is None and not any(
                char.isspace() or ord(char) < 32 or char == "\\" for char in path
            )
        ):
            _ = parsed.port
            preview_url = path
    except ValueError:
        pass
    status = "missing"
    if preview_url:
        status = "unverified"
    elif path and not re.match(r"^(?:[a-zA-Z][\w+.-]*:|[/\\])", path):
        status = "server_local"
    return {
        "source_url": None,
        "source_url_guess": record.get("url_guess"),
        "preview_url": preview_url,
        "preview_status": status,
    }


def select_references(records, preferences, limit):
    """Rank records already constrained by an exact list query."""
    if type(limit) is not int or not 1 <= limit <= 3:
        raise ValueError("limit must be an integer from 1 to 3")
    if not isinstance(preferences, dict) or any(
        key not in PREFERENCE_FIELDS or not isinstance(value, str) or not value.strip()
        for key, value in preferences.items()
    ):
        raise ValueError("unsupported reference preference")

    ranked = []
    for record in records:
        if not isinstance(record, dict) or not isinstance(record.get("id"), str):
            continue
        if not record["id"] or record.get("error_code"):
            continue
        matched = [key for key, value in preferences.items()
                   if _preference_matches(record, key, value)]
        score = sum(PREFERENCE_FIELDS[key][1] for key in matched)
        ranked.append((score, _structure(record), record["id"], matched, record))

    selected = []
    used_ids = set()
    used_structures = set()
    for score, structure, page_id, matched, record in sorted(
        ranked, key=lambda row: (-row[0], not any(row[1]), row[2])
    ):
        if page_id in used_ids or structure in used_structures:
            continue
        selected.append({
            "id": page_id,
            "score": score,
            "matched_preferences": matched,
            "structure_known": any(structure),
            "media": _media(record),
        })
        used_ids.add(page_id)
        used_structures.add(structure)
        if len(selected) == limit:
            break
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("advance", "select"))
    action = parser.parse_args().action
    payload = json.load(sys.stdin)
    function = advance_page if action == "advance" else select_references
    try:
        result = function(**payload)
    except (TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
