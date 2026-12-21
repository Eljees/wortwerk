"""Vocabulary data model, built-in deck, and deck loading/validation."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Optional

ARTICLES = ("der", "die", "das")
LEVELS = ("A1", "A2", "B1")


@dataclass(frozen=True)
class Word:
    word: str
    article: str
    plural: str
    meaning: str
    level: str
    example: str

    @property
    def with_article(self) -> str:
        return f"{self.article} {self.word}"

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: object) -> "Word":
        if not isinstance(data, dict):
            raise ValueError("each word entry must be an object")
        try:
            word = cls(
                word=str(data["word"]).strip(),
                article=str(data["article"]).strip().lower(),
                plural=str(data["plural"]).strip(),
                meaning=str(data["meaning"]).strip(),
                level=str(data["level"]).strip().upper(),
                example=str(data.get("example", "")).strip(),
            )
        except KeyError as exc:
            raise ValueError(f"word entry is missing field {exc.args[0]!r}") from exc
        validate_word(word)
        return word


def validate_word(word: Word) -> None:
    if not word.word:
        raise ValueError("word must not be empty")
    if word.article not in ARTICLES:
        raise ValueError(f"{word.word}: article must be one of {ARTICLES}, got {word.article!r}")
    if word.level not in LEVELS:
        raise ValueError(f"{word.word}: level must be one of {LEVELS}, got {word.level!r}")
    if not word.plural:
        raise ValueError(f"{word.word}: plural must not be empty")
    if not word.meaning:
        raise ValueError(f"{word.word}: meaning must not be empty")


def validate_deck(words: Iterable[Word]) -> list[Word]:
    deck = list(words)
    seen: set[str] = set()
    for word in deck:
        validate_word(word)
        key = word.word.lower()
        if key in seen:
            raise ValueError(f"duplicate word in deck: {word.word}")
        seen.add(key)
    return deck


def _w(word, article, plural, meaning, level, example) -> Word:
    return Word(word=word, article=article, plural=plural, meaning=meaning, level=level, example=example)


# Built-in starter deck: everyday nouns for A1-B1 learners. Articles and
# plurals follow standard dictionary forms; a few nouns are usually
# uncountable and keep the same form in the plural.
BUILTIN_WORDS: tuple[Word, ...] = (
    # --- A1 ---
    _w("Haus", "das", "Häuser", "house", "A1", "Das Haus ist groß und hell."),
    _w("Mann", "der", "Männer", "man", "A1", "Der Mann liest eine Zeitung."),
    _w("Frau", "die", "Frauen", "woman", "A1", "Die Frau arbeitet in Heilbronn."),
    _w("Kind", "das", "Kinder", "child", "A1", "Das Kind spielt im Garten."),
    _w("Tag", "der", "Tage", "day", "A1", "Heute ist ein schöner Tag."),
    _w("Wasser", "das", "Wasser", "water", "A1", "Ich trinke ein Glas Wasser."),
    _w("Brot", "das", "Brote", "bread", "A1", "Das Brot ist noch frisch."),
    _w("Stadt", "die", "Städte", "city", "A1", "Heilbronn ist eine Stadt in Baden-Württemberg."),
    _w("Schule", "die", "Schulen", "school", "A1", "Die Schule beginnt um acht Uhr."),
    _w("Buch", "das", "Bücher", "book", "A1", "Ich lese ein interessantes Buch."),
    _w("Tisch", "der", "Tische", "table", "A1", "Das Buch liegt auf dem Tisch."),
    _w("Stuhl", "der", "Stühle", "chair", "A1", "Der Stuhl steht am Fenster."),
    _w("Tür", "die", "Türen", "door", "A1", "Bitte schließen Sie die Tür."),
    _w("Fenster", "das", "Fenster", "window", "A1", "Das Fenster ist offen."),
    _w("Auto", "das", "Autos", "car", "A1", "Das Auto steht vor dem Haus."),
    _w("Zug", "der", "Züge", "train", "A1", "Der Zug fährt um neun Uhr ab."),
    _w("Bahnhof", "der", "Bahnhöfe", "train station", "A1", "Der Bahnhof ist nicht weit von hier."),
    _w("Freund", "der", "Freunde", "friend", "A1", "Mein Freund kommt heute zu Besuch."),
    _w("Freundin", "die", "Freundinnen", "friend", "A1", "Meine Freundin lernt auch Deutsch."),
    _w("Zeit", "die", "Zeiten", "time", "A1", "Ich habe heute keine Zeit."),
    _w("Woche", "die", "Wochen", "week", "A1", "Nächste Woche habe ich einen Termin."),
    _w("Jahr", "das", "Jahre", "year", "A1", "Sie wohnt seit einem Jahr in Deutschland."),
    _w("Name", "der", "Namen", "name", "A1", "Wie ist Ihr Name?"),
    _w("Frage", "die", "Fragen", "question", "A1", "Ich habe eine Frage zum Kurs."),
    _w("Apfel", "der", "Äpfel", "apple", "A1", "Ich esse einen Apfel zum Frühstück."),
    _w("Kaffee", "der", "Kaffees", "coffee", "A1", "Möchten Sie einen Kaffee?"),
    _w("Computer", "der", "Computer", "computer", "A1", "Mein Computer ist neu."),
    _w("Schlüssel", "der", "Schlüssel", "key", "A1", "Wo ist mein Schlüssel?"),
    _w("Garten", "der", "Gärten", "garden", "A1", "Im Garten wachsen viele Blumen."),
    _w("Bruder", "der", "Brüder", "brother", "A1", "Mein Bruder wohnt in Berlin."),
    _w("Vater", "der", "Väter", "father", "A1", "Mein Vater arbeitet als Lehrer."),
    _w("Bus", "der", "Busse", "bus", "A1", "Der Bus kommt in fünf Minuten."),
    _w("Mutter", "die", "Mütter", "mother", "A1", "Meine Mutter kocht sehr gut."),
    _w("Schwester", "die", "Schwestern", "sister", "A1", "Meine Schwester lernt Englisch."),
    _w("Tochter", "die", "Töchter", "daughter", "A1", "Ihre Tochter ist zehn Jahre alt."),
    _w("Lampe", "die", "Lampen", "lamp", "A1", "Die Lampe steht auf dem Tisch."),
    _w("Tasche", "die", "Taschen", "bag", "A1", "Meine Tasche ist schwer."),
    _w("Uhr", "die", "Uhren", "clock / watch", "A1", "Die Uhr hängt an der Wand."),
    _w("Blume", "die", "Blumen", "flower", "A1", "Die Blume ist rot."),
    _w("Hand", "die", "Hände", "hand", "A1", "Meine Hand tut weh."),
    _w("Zimmer", "das", "Zimmer", "room", "A1", "Das Zimmer ist hell und ruhig."),
    _w("Bett", "das", "Betten", "bed", "A1", "Das Bett ist bequem."),
    _w("Handy", "das", "Handys", "mobile phone", "A1", "Ich suche mein Handy."),
    _w("Essen", "das", "Essen", "food / meal", "A1", "Das Essen schmeckt gut."),
    _w("Geld", "das", "Gelder", "money", "A1", "Ich habe kein Geld dabei."),
    _w("Mädchen", "das", "Mädchen", "girl", "A1", "Das Mädchen trägt ein rotes Kleid."),
    _w("Ei", "das", "Eier", "egg", "A1", "Zum Frühstück esse ich ein Ei."),
    _w("Glas", "das", "Gläser", "glass", "A1", "Ein Glas Wasser, bitte."),
    _w("Fahrrad", "das", "Fahrräder", "bicycle", "A1", "Ich fahre mit dem Fahrrad zur Arbeit."),
    # --- A2 ---
    _w("Arbeit", "die", "Arbeiten", "work / job", "A2", "Meine Arbeit beginnt um acht Uhr."),
    _w("Beruf", "der", "Berufe", "profession", "A2", "Was ist Ihr Beruf?"),
    _w("Wohnung", "die", "Wohnungen", "apartment", "A2", "Die Wohnung hat drei Zimmer."),
    _w("Küche", "die", "Küchen", "kitchen", "A2", "Wir kochen zusammen in der Küche."),
    _w("Arzt", "der", "Ärzte", "doctor", "A2", "Der Arzt hat heute viele Patienten."),
    _w("Termin", "der", "Termine", "appointment", "A2", "Ich habe morgen einen Termin beim Arzt."),
    _w("Reise", "die", "Reisen", "trip / journey", "A2", "Die Reise nach Berlin war sehr schön."),
    _w("Flugzeug", "das", "Flugzeuge", "airplane", "A2", "Das Flugzeug landet um zehn Uhr."),
    _w("Wetter", "das", "Wetter", "weather", "A2", "Das Wetter ist heute kalt und windig."),
    _w("Regen", "der", "Regen", "rain", "A2", "Bei Regen bleibe ich zu Hause."),
    _w("Sommer", "der", "Sommer", "summer", "A2", "Im Sommer fahre ich ans Meer."),
    _w("Winter", "der", "Winter", "winter", "A2", "Im Winter ist es früh dunkel."),
    _w("Frühling", "der", "Frühlinge", "spring", "A2", "Im Frühling blühen die Bäume."),
    _w("Herbst", "der", "Herbste", "autumn / fall", "A2", "Im Herbst fallen die Blätter."),
    _w("Einkauf", "der", "Einkäufe", "purchase / shopping", "A2", "Der Einkauf war heute ziemlich teuer."),
    _w("Preis", "der", "Preise", "price", "A2", "Der Preis ist mir zu hoch."),
    _w("Geschäft", "das", "Geschäfte", "shop / business", "A2", "Das Geschäft schließt um acht Uhr."),
    _w("Markt", "der", "Märkte", "market", "A2", "Am Samstag gehen wir auf den Markt."),
    _w("Straße", "die", "Straßen", "street", "A2", "Die Straße ist sehr breit."),
    _w("Brücke", "die", "Brücken", "bridge", "A2", "Die Brücke führt über den Fluss."),
    _w("Fluss", "der", "Flüsse", "river", "A2", "Der Fluss fließt durch die Stadt."),
    _w("Berg", "der", "Berge", "mountain", "A2", "Von dem Berg sieht man die ganze Stadt."),
    _w("Wald", "der", "Wälder", "forest", "A2", "Wir machen einen Spaziergang im Wald."),
    _w("Tier", "das", "Tiere", "animal", "A2", "Das Tier ist klein und schnell."),
    _w("Hund", "der", "Hunde", "dog", "A2", "Der Hund wartet vor der Tür."),
    _w("Katze", "die", "Katzen", "cat", "A2", "Die Katze schläft auf dem Sofa."),
    # --- B1 ---
    _w("Umwelt", "die", "Umwelten", "environment", "B1", "Wir müssen die Umwelt schützen."),
    _w("Erfahrung", "die", "Erfahrungen", "experience", "B1", "Sie hat viel Erfahrung in diesem Beruf."),
    _w("Entscheidung", "die", "Entscheidungen", "decision", "B1", "Das war eine schwierige Entscheidung."),
    _w("Möglichkeit", "die", "Möglichkeiten", "possibility", "B1", "Es gibt noch eine andere Möglichkeit."),
    _w("Gesellschaft", "die", "Gesellschaften", "society", "B1", "Die Gesellschaft verändert sich schnell."),
    _w("Regierung", "die", "Regierungen", "government", "B1", "Die Regierung plant neue Gesetze."),
    _w("Entwicklung", "die", "Entwicklungen", "development", "B1", "Die Entwicklung der Technik geht weiter."),
    _w("Ausbildung", "die", "Ausbildungen", "training / education", "B1", "Nach der Ausbildung sucht er eine Stelle."),
    _w("Zukunft", "die", "Zukünfte", "future", "B1", "In der Zukunft möchte ich in Deutschland arbeiten."),
    _w("Vergangenheit", "die", "Vergangenheiten", "past", "B1", "In der Vergangenheit war das anders."),
    _w("Verantwortung", "die", "Verantwortungen", "responsibility", "B1", "Sie übernimmt Verantwortung für das Projekt."),
    _w("Beziehung", "die", "Beziehungen", "relationship", "B1", "Eine gute Beziehung braucht Vertrauen."),
    _w("Meinung", "die", "Meinungen", "opinion", "B1", "Meiner Meinung nach ist das richtig."),
    _w("Vorschlag", "der", "Vorschläge", "suggestion / proposal", "B1", "Das ist ein guter Vorschlag."),
    _w("Ergebnis", "das", "Ergebnisse", "result", "B1", "Das Ergebnis des Tests war gut."),
    _w("Unterschied", "der", "Unterschiede", "difference", "B1", "Es gibt einen großen Unterschied."),
    _w("Vorteil", "der", "Vorteile", "advantage", "B1", "Ein Vorteil ist die kurze Fahrtzeit."),
    _w("Nachteil", "der", "Nachteile", "disadvantage", "B1", "Ein Nachteil ist der hohe Preis."),
    _w("Gelegenheit", "die", "Gelegenheiten", "opportunity", "B1", "Das ist eine gute Gelegenheit zum Üben."),
    _w("Veranstaltung", "die", "Veranstaltungen", "event", "B1", "Die Veranstaltung beginnt um sieben Uhr."),
    _w("Bewerbung", "die", "Bewerbungen", "application", "B1", "Ich schreibe eine Bewerbung für die Stelle."),
    _w("Vorstellungsgespräch", "das", "Vorstellungsgespräche", "job interview", "B1", "Das Vorstellungsgespräch ist am Montag."),
    _w("Fortschritt", "der", "Fortschritte", "progress", "B1", "Er macht große Fortschritte im Deutschen."),
    _w("Fähigkeit", "die", "Fähigkeiten", "ability / skill", "B1", "Teamarbeit ist eine wichtige Fähigkeit."),
    _w("Herausforderung", "die", "Herausforderungen", "challenge", "B1", "Die neue Aufgabe ist eine Herausforderung."),
    _w("Ziel", "das", "Ziele", "goal", "B1", "Mein Ziel ist das B1-Zertifikat."),
)


def builtin_words(level: Optional[str] = None) -> list[Word]:
    words = list(BUILTIN_WORDS)
    if level:
        wanted = level.upper()
        words = [word for word in words if word.level == wanted]
    return words


def filter_words(
    words: Iterable[Word],
    level: Optional[str] = None,
    article: Optional[str] = None,
    search: Optional[str] = None,
) -> list[Word]:
    result = list(words)
    if level:
        result = [w for w in result if w.level == level.upper()]
    if article:
        result = [w for w in result if w.article == article.lower()]
    if search:
        needle = search.lower()
        result = [
            w
            for w in result
            if needle in w.word.lower()
            or needle in w.meaning.lower()
            or needle in w.example.lower()
        ]
    return result


def load_deck_file(path: Path) -> list[Word]:
    """Load a custom deck JSON file (a list of word objects)."""

    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("deck file must contain a JSON list of word objects")
    return validate_deck(Word.from_dict(item) for item in data)


def save_deck_file(path: Path, words: Iterable[Word]) -> None:
    deck = validate_deck(words)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([word.to_dict() for word in deck], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def merge_decks(base: Iterable[Word], extra: Iterable[Word]) -> list[Word]:
    """Merge decks; custom words replace built-ins with the same spelling."""

    merged = {word.word.lower(): word for word in base}
    for word in extra:
        merged[word.word.lower()] = word
    return validate_deck(merged.values())


CSV_FIELDS = ("word", "article", "plural", "meaning", "level", "example")


def parse_csv_text(text: str) -> list[Word]:
    """Parse CSV text with header word,article,plural,meaning,level,example."""

    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValueError("CSV file is empty")
    headers = [name.strip().lower() for name in reader.fieldnames if name]
    missing = [name for name in CSV_FIELDS[:-1] if name not in headers]
    if missing:
        raise ValueError(f"CSV is missing required column(s): {', '.join(missing)}")
    words: list[Word] = []
    for line_number, row in enumerate(reader, start=2):
        cleaned = {
            (key or "").strip().lower(): (value or "").strip()
            for key, value in row.items()
            if key
        }
        if not any(cleaned.values()):
            continue
        try:
            words.append(Word.from_dict({name: cleaned.get(name, "") for name in CSV_FIELDS}))
        except ValueError as exc:
            raise ValueError(f"CSV line {line_number}: {exc}") from exc
    return validate_deck(words)


def anki_tsv(words: Iterable[Word]) -> str:
    """Render words as Anki-importable TSV: front, back, tags."""

    lines = []
    for word in words:
        front = f"{word.with_article} (Plural: die {word.plural})"
        back = word.meaning
        if word.example:
            back = f"{back}<br><i>{word.example}</i>"
        tags = f"wortwerk {word.level.lower()} {word.article}"
        row = [field.replace("\t", " ").replace("\r", " ").replace("\n", " ") for field in (front, back, tags)]
        lines.append("\t".join(row))
    return "\n".join(lines) + ("\n" if lines else "")
