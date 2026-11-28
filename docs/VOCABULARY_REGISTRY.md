# Vocabulary registry and novelty policy

The existing numbered **README.md Vocabulary archive** remains the public source of truth. `progress/vocabulary-registry.json` is generated from that archive plus its weekly tables by `python scripts/vocabulary_registry.py`. Do not manually edit the JSON.

**What the index means:** words/expressions already present in the public archive, and weekly items previously documented. It does **not** mean the learner opened, read, recognised, remembered, or mastered any word. No private learning event belongs here.

## Selecting a morning word

1. Fetch `progress/vocabulary-registry.json` before choosing the featured item. Inspect both `entries[].key` and `weekly_archive[].key`, and check recent accessible lesson history for words not yet archived.
2. **Default to a genuinely new B1/B2 lexical item**. Aim for six new featured words/collocations per seven days; at most one can be an explicitly marked review. Use different practical domains rather than the same household example every day.
3. Compare canonical headwords, not surface word forms: `meevallen`, `valt mee` and `viel mee` are the same lexical item; `ergens tegenop zien` and `ik zie ertegenop` are the same expression. The generated key handles articles, case and spacing; the tutor must still check inflections, separable verbs and synonyms manually.
4. Use **evening recall and the optional exercise** for spaced repetition; a review does not need to displace the morning's new word.
5. Never promise novelty when the registry or recent lessons are inaccessible. Be explicit when a word is a review, and avoid a narrow fallback pool of repeatedly recycled expressions.

## After actually delivering a lesson

The Sunday Weekly Dutch Archive task updates README with **verifiable** delivered items, tagging repeated items as reviews in the weekly table if known. It must not invent inaccessible lessons and must not add duplicates to the numbered archive. After changing README, regenerate the JSON in the same change, or CI will fail. If the task cannot commit both files, it must report that the registry was not synchronized and avoid claiming it was updated.

The public index is **archive-level novelty protection**, not a real-time delivery ledger. True immediate cross-chat deduplication requires a reliable, consented lesson-delivery write; scheduled messages alone do not guarantee that. In case of missing archive records, consult available recent lesson history and avoid overstating certainty.

## Maintainer commands

```bash
python scripts/vocabulary_registry.py
python scripts/vocabulary_registry.py --check
python -m unittest discover -s tests -v
```

Checks reject duplicate numbered words and nonconsecutive numbering. Repetition in weekly tables is permitted because it may represent deliberate retrieval.
