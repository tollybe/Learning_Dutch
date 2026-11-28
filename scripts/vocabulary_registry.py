#!/usr/bin/env python3
"""Generate a public vocabulary index from the existing README archive.

README is the canonical historical list; the JSON is a derived planning aid,
not evidence of learner exposure, recognition or mastery.
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
REGISTRY = ROOT / "progress" / "vocabulary-registry.json"
NUMBERED = re.compile(r"^\|\s*(\d+)\s*\|\s*\*\*(.*?)\*\*\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$")
WEEKLY_HEADER = re.compile(r"^###\s+(\d{1,2})[–-](\d{1,2})\s+(\w+)\s+(\d{4})$")
WEEKLY_ROW = re.compile(r"^\|\s*\*\*(.*?)\*\*\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$")
ARTICLES = re.compile(r"^(de|het|een)\s+", re.I)


def key(value):
    """Stable comparison key; retain distinct lexical entries, strip articles."""
    value = unicodedata.normalize("NFKC", value).casefold()
    value = value.replace("’", "'").replace("…", "...")
    value = re.sub(r"\s+", " ", value).strip()
    return ARTICLES.sub("", value)


def build(readme):
    if "## Vocabulary archive" not in readme:
        raise ValueError("README vocabulary archive is missing")
    numbered_text = readme.split("## Vocabulary archive", 1)[1].split("## Weekly tables", 1)[0]
    entries = []
    seen = set()
    for line in numbered_text.splitlines():
        match = NUMBERED.match(line.strip())
        if not match:
            continue
        num, term, word_type, meaning = match.groups()
        identity = key(term)
        if identity in seen:
            raise ValueError(f"Duplicate numbered vocabulary entry: {term}")
        seen.add(identity)
        entries.append({"number": int(num), "term": term, "key": identity, "type": word_type, "meaning": meaning})
    if not entries or [e["number"] for e in entries] != list(range(1, len(entries) + 1)):
        raise ValueError("Numbered vocabulary entries must start at 1 and be consecutive")
    # The weekly table is evidence that an entry was archived, not that it was read.
    # It may contain reviews and must never increment the unique vocabulary count.
    weekly = []
    in_weekly = False
    week_label = None
    for line in readme.splitlines():
        if line.strip() == "## Weekly tables":
            in_weekly = True
            continue
        if not in_weekly:
            continue
        if line.startswith("### "):
            week_label = line[4:].strip()
        match = WEEKLY_ROW.match(line.strip())
        if match and week_label:
            term, word_type, meaning = match.groups()
            weekly.append({"week": week_label, "term": term, "key": key(term), "type": word_type, "meaning": meaning})
    archived_keys = {e["key"] for e in entries}
    unnumbered = sorted({w["term"] for w in weekly if w["key"] not in archived_keys})
    return {"schema_version": "1.0.0", "source": "README.md", "usage": "Novelty avoidance only; not a learner progress or mastery record",
            "unique_archive_count": len(entries), "entries": entries,
            "weekly_archive": weekly, "weekly_items_not_in_numbered_archive": unnumbered}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = json.dumps(build(README.read_text(encoding="utf-8")), ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not REGISTRY.exists() or REGISTRY.read_text(encoding="utf-8") != result:
            raise SystemExit("Vocabulary registry is stale; run python scripts/vocabulary_registry.py")
        print("Vocabulary registry matches the README.")
    else:
        REGISTRY.parent.mkdir(parents=True, exist_ok=True)
        REGISTRY.write_text(result, encoding="utf-8")
        print(f"Indexed {len(build(README.read_text(encoding='utf-8'))['entries'])} unique archived entries.")

if __name__ == "__main__":
    main()
