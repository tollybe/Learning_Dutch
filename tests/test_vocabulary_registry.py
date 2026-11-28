"""Regression tests for the existing public vocabulary archive index."""
import unittest
from scripts.vocabulary_registry import build, key


class VocabularyRegistryTests(unittest.TestCase):
    def test_article_and_case_normalization(self):
        self.assertEqual(key("De omweg"), key("omweg"))
        self.assertEqual(key("HET overleg"), key("overleg"))

    def test_duplicate_numbered_word_rejected(self):
        text = """## Vocabulary archive
| 1 | **de omweg** | Noun | detour |
| 2 | **omweg** | Noun | detour |
## Weekly tables
"""
        with self.assertRaisesRegex(ValueError, "Duplicate numbered"):
            build(text)

    def test_weekly_review_does_not_add_to_unique_count(self):
        text = """## Vocabulary archive
| 1 | **blijkbaar** | Adverb | apparently |
## Weekly tables
### 1–7 November 2026
| Word | Type | Meaning |
|---|---|---|
| **blijkbaar** | Adverb | apparently |
| **gaandeweg** | Adverb | gradually |
"""
        result = build(text)
        self.assertEqual(result["unique_archive_count"], 1)
        self.assertEqual(len(result["weekly_archive"]), 2)
        self.assertEqual(result["weekly_items_not_in_numbered_archive"], ["gaandeweg"])

    def test_nonconsecutive_numbers_rejected(self):
        with self.assertRaisesRegex(ValueError, "consecutive"):
            build("## Vocabulary archive\n| 2 | **beschikbaar** | Adjective | available |\n## Weekly tables")


if __name__ == "__main__":
    unittest.main()
