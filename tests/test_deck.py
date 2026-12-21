import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wortwerk.vocabulary import Word, anki_tsv, merge_decks, parse_csv_text

CSV = """word,article,plural,meaning,level,example
Prüfung,die,Prüfungen,exam,B1,Die Prüfung ist im Januar.
Heft,das,Hefte,notebook,A1,Das Heft liegt auf dem Tisch.
"""


class CsvImportTests(unittest.TestCase):
    def test_parse_csv(self):
        words = parse_csv_text(CSV)
        self.assertEqual(len(words), 2)
        self.assertEqual(words[0].word, "Prüfung")
        self.assertEqual(words[0].article, "die")
        self.assertEqual(words[1].level, "A1")

    def test_missing_column_is_an_error(self):
        with self.assertRaises(ValueError):
            parse_csv_text("word,article\nHaus,das\n")

    def test_invalid_article_reports_line(self):
        bad = CSV.replace("Prüfung,die", "Prüfung,den")
        with self.assertRaises(ValueError) as ctx:
            parse_csv_text(bad)
        self.assertIn("line 2", str(ctx.exception))

    def test_blank_lines_are_skipped(self):
        words = parse_csv_text(CSV + "\n\n")
        self.assertEqual(len(words), 2)


class AnkiExportTests(unittest.TestCase):
    def test_tsv_format(self):
        word = Word("Haus", "das", "Häuser", "house", "A1", "Das Haus ist groß.")
        text = anki_tsv([word])
        lines = text.strip().split("\n")
        self.assertEqual(len(lines), 1)
        front, back, tags = lines[0].split("\t")
        self.assertIn("das Haus", front)
        self.assertIn("Häuser", front)
        self.assertIn("house", back)
        self.assertIn("Das Haus ist groß.", back)
        self.assertIn("a1", tags)

    def test_tabs_in_fields_are_sanitised(self):
        word = Word("Haus", "das", "Häuser", "hou\tse", "A1", "")
        self.assertEqual(anki_tsv([word]).strip().count("\t"), 2)


class MergeTests(unittest.TestCase):
    def test_custom_word_replaces_builtin(self):
        base = [Word("Haus", "das", "Häuser", "house", "A1", "")]
        custom = [Word("Haus", "das", "Häuser", "home", "A1", "")]
        merged = merge_decks(base, custom)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0].meaning, "home")


if __name__ == "__main__":
    unittest.main()
