import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wortwerk.vocabulary import ARTICLES, LEVELS, builtin_words, validate_deck


class BuiltinDeckTests(unittest.TestCase):
    def setUp(self):
        self.words = builtin_words()

    def test_at_least_72_words(self):
        self.assertGreaterEqual(len(self.words), 72)

    def test_words_are_unique(self):
        names = [word.word.lower() for word in self.words]
        self.assertEqual(len(names), len(set(names)))

    def test_articles_and_levels_are_valid(self):
        for word in self.words:
            self.assertIn(word.article, ARTICLES, word.word)
            self.assertIn(word.level, LEVELS, word.word)

    def test_every_level_is_represented(self):
        counts = Counter(word.level for word in self.words)
        for level in LEVELS:
            self.assertGreaterEqual(counts[level], 20, level)

    def test_all_fields_filled(self):
        for word in self.words:
            self.assertTrue(word.plural, word.word)
            self.assertTrue(word.meaning, word.word)
            self.assertTrue(word.example, word.word)

    def test_deck_validates(self):
        self.assertEqual(len(validate_deck(self.words)), len(self.words))

    def test_level_filter(self):
        for level in LEVELS:
            self.assertTrue(all(w.level == level for w in builtin_words(level)))


if __name__ == "__main__":
    unittest.main()
