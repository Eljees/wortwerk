import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wortwerk.answers import check_article, check_translation, check_word, normalize


class NormalizeTests(unittest.TestCase):
    def test_case_and_whitespace(self):
        self.assertEqual(normalize("  Das   HAUS "), "das haus")

    def test_umlaut_transliteration(self):
        self.assertEqual(normalize("Straße"), "strasse")
        self.assertEqual(normalize("STRASSE"), normalize("Straße"))
        self.assertEqual(normalize("schön"), "schoen")
        self.assertEqual(normalize("Tür"), "tuer")


class ArticleTests(unittest.TestCase):
    def test_correct_article(self):
        self.assertTrue(check_article("das", "das"))
        self.assertTrue(check_article(" Der ", "der"))

    def test_wrong_or_missing_article(self):
        self.assertFalse(check_article("die", "das"))
        self.assertFalse(check_article("", "das"))
        self.assertFalse(check_article("haus", "das"))


class TranslationTests(unittest.TestCase):
    def test_exact_and_case_insensitive(self):
        self.assertTrue(check_translation("House", "house"))

    def test_alternatives(self):
        self.assertTrue(check_translation("job", "work / job"))
        self.assertTrue(check_translation("autumn", "autumn / fall"))
        self.assertTrue(check_translation("fall", "autumn / fall"))

    def test_wrong_answer(self):
        self.assertFalse(check_translation("car", "house"))
        self.assertFalse(check_translation("", "house"))


class WordTests(unittest.TestCase):
    def test_umlaut_spellings_accepted(self):
        self.assertTrue(check_word("Strasse", "Straße"))
        self.assertTrue(check_word("die Straße", "Straße"))

    def test_wrong_word(self):
        self.assertFalse(check_word("Strassen", "Straße"))


if __name__ == "__main__":
    unittest.main()
