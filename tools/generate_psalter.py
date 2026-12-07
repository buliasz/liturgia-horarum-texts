#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Bartlomiej Uliasz
# SPDX-License-Identifier: CC-BY-SA-4.0
"""Generates the four-week psalter and the readings of Ordinary Time of the open texts from
psalter/plan.yaml, seasons/plan.yaml and the USFM files of the World English Bible (Catholic),
https://ebible.org/find/details.php?id=eng-web-c.

Writes psalter/week-<n>/day-<d>.md (hymns from psalter/hymns.yaml, psalms, canticles and short readings),
ordinary/psalms/invitatory/*.md, ordinary/psalms/complementary/*.md and the Office of Readings of
seasons/ordinary-week-<n>/day-<d>.md and seasons/ordinary-sunday-<n>/day-0.md: the biblical reading and,
on the days of seasons/fathers.yaml, a second reading from Lightfoot's translation of the Apostolic
Fathers (the transcription of the Christian Classics Ethereal Library, https://ccel.org/ccel/lightfoot/fathers)
or from the Ante-Nicene and the Nicene and Post-Nicene Fathers (the plain texts of the same library,
sections found by patristic.py) or from other plain texts (Project Gutenberg, the same library) or from printed editions transcribed in
seasons/moralia.yaml, seasons/augustine-psalms.yaml and seasons/transcriptions.yaml.

The Bible is quoted without changes: the generator selects verses and leaves out psalm titles,
footnotes and the musical note "Selah"; a short reading starts with a capital and ends with a full
stop, and a quotation cut by the selection gets its missing opening or closing quotation mark. In the
Fathers the generator also leaves out the marks of the transcription and puts back the words of the
printed edition where the transcription has a slip (FATHERS_CORRECTIONS).

Usage: tools/generate_psalter.py <directory with the WEBC .usfm files> <directory with the CCEL texts> [--check]
  The CCEL texts: fathers.txt (Lightfoot's Apostolic Fathers) and the volumes of the Ante-Nicene and
  the Nicene and Post-Nicene Fathers named in seasons/fathers.yaml (anf01.txt, npnf101.txt, …) and the
  other plain texts it names (imitation-benham.txt, catherine-dialog.txt, john-cross-canticle.txt).
  --check  compare with the files in the repository instead of writing them (exit 1 on a difference)
"""
import html
import os
import re
import sys

import yaml

import patristic
import propers
import seasons as season_files

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = ["world-english-bible-catholic", "catholic-resources-psalter"]
READING_SOURCES = ["catholic-resources-short-readings"]
HYMN_SOURCES = ["liber-hymnarius-index"]
# The intercessions written for this repository and the prayer of Night Prayer (ordinary/texts).
PROPER_SOURCES = ["written-for-this-repository", "traditional-english-prayers"]
SEASON_SOURCES = ["world-english-bible-catholic", "catholic-resources-office-of-readings"]
FATHERS_SOURCES = ["lightfoot-apostolic-fathers"]

# The works of the Apostolic Fathers (labels of the transcription of Lightfoot) and the title of a reading.
FATHERS_TITLES = {
    "1 Clem": "the letter to the Corinthians by Saint Clement, pope",
    "2 Clem": "a homily by an author of the second century",
    "IgnEph": "the letter to the Ephesians by Saint Ignatius of Antioch, bishop and martyr",
    "IgnMagn": "the letter to the Magnesians by Saint Ignatius of Antioch, bishop and martyr",
    "IgnTrall": "the letter to the Trallians by Saint Ignatius of Antioch, bishop and martyr",
    "IgnRom": "the letter to the Romans by Saint Ignatius of Antioch, bishop and martyr",
    "IgnPhld": "the letter to the Philadelphians by Saint Ignatius of Antioch, bishop and martyr",
    "IgnSmyrn": "the letter to the Smyrnaeans by Saint Ignatius of Antioch, bishop and martyr",
    "IgnPol": "the letter to Saint Polycarp by Saint Ignatius of Antioch, bishop and martyr",
    "PolPhil": "the letter to the Philippians by Saint Polycarp, bishop and martyr",
    "Did": "the Teaching of the Twelve Apostles",
    "Barn": "the letter attributed to Barnabas",
    "Diogn": "the letter to Diognetus",
}
# Where the verses start (indices of the paragraphs) in the chapters set as lines.
FATHERS_VERSES = {("Did", 9): [0, 1, 7, 13, 19], ("Did", 10): [0, 1, 8, 13, 16, 23, 28]}
# Where the transcription differs from the printed edition (Lightfoot and Harmer, 1891) by a slip:
# the words of the print. The American spelling of the transcription is kept.
FATHERS_CORRECTIONS = {
    "1 Clem": [
        ("layest low in the insolence of the proud, who settest",
         "layest low the insolence of the proud, who scatterest the imaginings of nations, who settest"),
        ("who scanest", "who scannest"), ("Thou art the God alone", "Thou art God alone"),
        ("rather than that at he should", "rather than that he should"),
        ("adorned Himself with worlds", "adorned Himself with works"),
        ("enter in thereby and preach the Lord", "enter in thereby and praise the Lord"),
        ("Mine anger and Mine wrath", "Mine anger and My wrath"),
        ("thus invite thus", "thus inviteth us"),
        ("Therefore let us not be double-minded, neither", "Wherefore let us not be double-minded, neither"),
        ("that we maybe shielded", "that we may be shielded"),
        ("being lowlyminded", "being lowly-minded"), ("all back biting", "all backbiting"),
        ("into it's reservoirs", "into its reservoirs"), ("in despair; The Creator", "in despair; the Creator"),
    ],
    "2 Clem": [
        ("which were perishing And He saved", "which were perishing. And He saved"),
        ("We who were maimed in our understanding", "We who were blinded in our understanding"),
        ("saith unto Me, Lord, shall be saved", "saith unto Me, Lord, Lord, shall be saved"),
        ("is also faithful in much", "is faithful also in much"),
        ("day after day and seen none", "day after day and have seen none"),
        ("First it sheds its leaves", "First it sheddeth its leaves"),
        ("If therefore we shalt have wrought", "If therefore we shall have wrought"),
        ("God, we shalt enter", "God, we shall enter"), ("nor eye seen, nor eye seen", "nor eye seen"),
        ("former sins, and let us not be found to be men pleasers",
         "former sins, and let us repent with our whole soul and be saved. And let us not be found men-pleasers"),
        ("when they here from us", "when they hear from us"),
        ("before the sun and the moon", "before the sun and moon"), ("Such and one", "Such an one"),
        ("any mean council", "any mean counsel"), ("a wondering and perishing soul", "a wandering and perishing soul"),
        ("Let is therefore abide", "Let us therefore abide"), ("with boldness as of God", "with boldness ask of God"),
        ("almsgiving better than both", "almsgiving than both"),
        ("I read unto you an exhortation", "I read to you an exhortation"),
        ("which are written, for that ye", "which are written, so that ye"),
        ("let is not be displeased", "let us not be displeased"), ("any one admonish us", "any one admonisheth us"),
        ("in heaven with our fathers", "in heaven with the fathers"),
        ("brothers and sisters. We are trained",
         "brothers and sisters. We are contending in the lists of a living God; and we are trained"),
        ("godly, but which is gainful", "godly, but that which is gainful"),
    ],
    "IgnEph": [("if so be I an worthy", "if so be I am worthy"), ("rob you o the life", "rob you of the life")],
    "IgnMagn": [("when He one, raised them", "when He came, raised them"),
                ("these two life and death--are", "these two--life and death--are")],
    "IgnRom": [("instructors of others And", "instructors of others. And"), ("unless Ye should", "unless ye should")],
    "IgnTrall": [("I exhort you therefore-yet", "I exhort you therefore--yet"),
                 ("Jesus Christ-take ye", "Jesus Christ--take ye")],
    "IgnSmyrn": [("[that we might be salved]", "that we might be saved")],
    "PolPhil": [("that your good works both", "that from your good works both"),
                ("name of the Lord be blasphemed", "name of the Lord is blasphemed")],
    "Did": [("Then as regarding the broken", "Then as regards the broken"), ("for I ama a great", "for I am a great")],
    "Barn": [("I Bid you greeting", "I bid you greeting"),
             ("wounded for your transgressions", "wounded for our transgressions"),
             ("led to slaughter, as a lamb is dumb", "led to the slaughter, and as a lamb is dumb"),
             ("those who walk the way of death", "those who walk in the way of death"),
             ("hasty with thine own tongue, for the mouth is the snare",
              "hasty with thy tongue, for the mouth is a snare")],
}
# Where the transcription joins verses in one paragraph: the words that start each of the others.
FATHERS_SPLITS = {
    ("IgnMagn", 5): ["for just as there are two coinages"],
    ("Barn", 1): ["But I, not as though I were a teacher"],
}

# Liturgical references → USFM book codes of WEBC.
BOOKS = {
    "Lev": "LEV", "Ps": "PSA", "Exod": "EXO", "Deut": "DEU", "1 Sam": "1SA", "1 Kgs": "1KI",
    "1 Chr": "1CH", "Tob": "TOB", "Jdt": "JDT", "Est": "ESG", "Job": "JOB", "Prov": "PRO",
    "Song": "SNG", "Wis": "WIS", "Sir": "SIR", "Isa": "ISA", "Jer": "JER", "Bar": "BAR", "Ezek": "EZK",
    "Dan": "DAG", "Amos": "AMO", "Mic": "MIC", "Hab": "HAB", "Rom": "ROM", "1 Cor": "1CO",
    "2 Cor": "2CO", "Gal": "GAL", "Eph": "EPH", "Phil": "PHP", "Col": "COL", "1 Thess": "1TH",
    "2 Thess": "2TH", "2 Tim": "2TI", "Heb": "HEB", "Jas": "JAS", "1 Pet": "1PE", "2 Pet": "2PE",
    "1 John": "1JN", "Rev": "REV", "2 Sam": "2SA", "2 Kgs": "2KI", "2 Chr": "2CH", "Josh": "JOS",
    "Judg": "JDG", "1 Macc": "1MA", "2 Macc": "2MA", "Eccl": "ECC", "Hos": "HOS", "Joel": "JOL",
    "Zech": "ZEC", "Mal": "MAL", "Hag": "HAG", "Zeph": "ZEP", "Lam": "LAM", "1 Tim": "1TI", "Jude": "JUD",
    "Gen": "GEN", "Num": "NUM", "Ruth": "RUT", "Ezra": "EZR", "Neh": "NEH", "Jonah": "JON", "Nah": "NAM",
    "Obad": "OBA", "Matt": "MAT", "Mark": "MRK", "Luke": "LUK", "John": "JHN", "Acts": "ACT", "Titus": "TIT",
    "Phlm": "PHM", "2 John": "2JN", "3 John": "3JN",
}

# Books of one chapter, referred to by verse numbers only (Jude 3).
ONE_CHAPTER = {"Obad", "Phlm", "2 John", "3 John", "Jude"}

# Titles of the biblical readings of the Office of Readings ("From the book of …").
BOOK_TITLES = {
    "Deut": "the book of Deuteronomy", "Josh": "the book of Joshua", "Judg": "the book of Judges",
    "1 Sam": "the first book of Samuel", "2 Sam": "the second book of Samuel",
    "1 Kgs": "the first book of Kings", "2 Kgs": "the second book of Kings",
    "1 Chr": "the first book of Chronicles", "2 Chr": "the second book of Chronicles",
    "Est": "the book of Esther", "1 Macc": "the first book of Maccabees", "2 Macc": "the second book of Maccabees",
    "Job": "the book of Job", "Prov": "the book of Proverbs", "Eccl": "the book of Ecclesiastes",
    "Wis": "the book of Wisdom", "Sir": "the book of Sirach", "Isa": "the book of the prophet Isaiah",
    "Jer": "the book of the prophet Jeremiah", "Lam": "the book of Lamentations",
    "Bar": "the book of the prophet Baruch", "Ezek": "the book of the prophet Ezekiel",
    "Dan": "the book of the prophet Daniel", "Hos": "the book of the prophet Hosea",
    "Joel": "the book of the prophet Joel", "Amos": "the book of the prophet Amos",
    "Mic": "the book of the prophet Micah", "Hab": "the book of the prophet Habakkuk",
    "Zeph": "the book of the prophet Zephaniah", "Hag": "the book of the prophet Haggai",
    "Zech": "the book of the prophet Zechariah", "Mal": "the book of the prophet Malachi",
    "2 Cor": "the second letter of Saint Paul to the Corinthians", "Gal": "the letter of Saint Paul to the Galatians",
    "Phil": "the letter of Saint Paul to the Philippians",
    "1 Thess": "the first letter of Saint Paul to the Thessalonians",
    "2 Thess": "the second letter of Saint Paul to the Thessalonians",
    "1 Tim": "the first letter of Saint Paul to Timothy", "2 Pet": "the second letter of Saint Peter",
    "Jude": "the letter of Saint Jude",
    "Gen": "the book of Genesis", "Exod": "the book of Exodus", "Lev": "the book of Leviticus",
    "Num": "the book of Numbers", "Ruth": "the book of Ruth", "Ezra": "the book of Ezra",
    "Neh": "the book of Nehemiah", "Tob": "the book of Tobit", "Jdt": "the book of Judith",
    "Song": "the Song of Songs", "Jonah": "the book of the prophet Jonah", "Nah": "the book of the prophet Nahum",
    "Obad": "the book of the prophet Obadiah", "Rom": "the letter of Saint Paul to the Romans",
    "1 Cor": "the first letter of Saint Paul to the Corinthians", "Eph": "the letter of Saint Paul to the Ephesians",
    "Col": "the letter of Saint Paul to the Colossians", "2 Tim": "the second letter of Saint Paul to Timothy",
    "Titus": "the letter of Saint Paul to Titus", "Phlm": "the letter of Saint Paul to Philemon",
    "Heb": "the letter to the Hebrews", "Jas": "the letter of Saint James",
    "1 Pet": "the first letter of Saint Peter", "1 John": "the first letter of Saint John",
    "2 John": "the second letter of Saint John", "3 John": "the third letter of Saint John",
    "Acts": "the Acts of the Apostles", "Rev": "the book of Revelation",
    "Matt": "the holy gospel according to Matthew", "Mark": "the holy gospel according to Mark",
    "Luke": "the holy gospel according to Luke", "John": "the holy gospel according to John",
}

# Verses that the Hebrew Bible (and the liturgical references) numbers differently from WEBC, as
# "English = Hebrew" ranges; from the English versification of Paratext/SIL (eng.vrs, see TITLE_VERSES).
# Daniel 4 is numbered as in the Vulgate and the liturgical books (4:1-3 of WEBC are 3:98-100 there).
HEBREW_VERSES = """
GEN 31:55 = GEN 32:1; GEN 32:1-32 = GEN 32:2-33; EXO 8:1-4 = EXO 7:26-29; EXO 8:5-32 = EXO 8:1-28;
EXO 22:1 = EXO 21:37; EXO 22:2-31 = EXO 22:1-30; LEV 6:1-7 = LEV 5:20-26; LEV 6:8-30 = LEV 6:1-23;
NUM 16:36-50 = NUM 17:1-15; NUM 17:1-13 = NUM 17:16-28; NUM 29:40 = NUM 30:1; NUM 30:1-16 = NUM 30:2-17;
DEU 12:32 = DEU 13:1; DEU 13:1-18 = DEU 13:2-19; DEU 22:30 = DEU 23:1; DEU 23:1-25 = DEU 23:2-26;
DEU 29:1 = DEU 28:69; DEU 29:2-29 = DEU 29:1-28; 1SA 20:42 = 1SA 21:1; 1SA 21:1-15 = 1SA 21:2-16;
1SA 23:29 = 1SA 24:1; 1SA 24:1-22 = 1SA 24:2-23; 2SA 18:33 = 2SA 19:1; 2SA 19:1-43 = 2SA 19:2-44;
1KI 4:21-34 = 1KI 5:1-14; 1KI 5:1-18 = 1KI 5:15-32; 1KI 22:43-53 = 1KI 22:44-54; 2KI 11:21 = 2KI 12:1;
2KI 12:1-21 = 2KI 12:2-22; 1CH 6:1-15 = 1CH 5:27-41; 1CH 6:16-81 = 1CH 6:1-66; 1CH 12:4-40 = 1CH 12:5-41;
2CH 2:1 = 2CH 1:18; 2CH 2:2-18 = 2CH 2:1-17; 2CH 14:1 = 2CH 13:23; 2CH 14:2-15 = 2CH 14:1-14;
NEH 4:1-6 = NEH 3:33-38; NEH 4:7-23 = NEH 4:1-17; NEH 7:69-73 = NEH 7:68-72; NEH 9:38 = NEH 10:1;
NEH 10:1-39 = NEH 10:2-40; JOB 41:1-8 = JOB 40:25-32; JOB 41:9-34 = JOB 41:1-26; ECC 5:1 = ECC 4:17;
ECC 5:2-20 = ECC 5:1-19; SNG 6:13 = SNG 7:1; SNG 7:1-13 = SNG 7:2-14; ISA 9:1 = ISA 8:23;
ISA 9:2-21 = ISA 9:1-20; ISA 64:2-12 = ISA 64:1-11; JER 9:1 = JER 8:23; JER 9:2-26 = JER 9:1-25;
EZK 20:45-46 = EZK 21:1-2; EZK 20:47 = EZK 21:3; EZK 20:48-49 = EZK 21:4-5; EZK 21:1-32 = EZK 21:6-37;
HOS 1:10-11 = HOS 2:1-2; HOS 2:1-23 = HOS 2:3-25; HOS 11:12 = HOS 12:1; HOS 12:1-14 = HOS 12:2-15;
HOS 13:16 = HOS 14:1; HOS 14:1-9 = HOS 14:2-10; JOL 2:28-32 = JOL 3:1-5; JOL 3:1-21 = JOL 4:1-21;
JON 1:17 = JON 2:1; JON 2:1-10 = JON 2:2-11; MIC 5:1 = MIC 4:14; MIC 5:2-15 = MIC 5:1-14;
NAM 1:15 = NAM 2:1; NAM 2:1-13 = NAM 2:2-14; ZEC 1:18-21 = ZEC 2:1-4; ZEC 2:1-13 = ZEC 2:5-17;
MAL 4:1-6 = MAL 3:19-24; DAG 4:1-3 = DAG 3:98-100; DAG 4:4-37 = DAG 4:1-34
"""


def hebrew_to_english():
    """{book code: {(Hebrew chapter, verse): (English chapter, verse)}}."""
    out = {}
    for m in re.finditer(r"(\w+) (\d+):(\d+)(?:-(\d+))? = \w+ (\d+):(\d+)(?:-(\d+))?", HEBREW_VERSES):
        code, ec, ev1, ev2, hc, hv1, hv2 = m.groups()
        ev1, hv1 = int(ev1), int(hv1)
        count = int(ev2) - ev1 + 1 if ev2 else 1
        for i in range(count):
            out.setdefault(code, {})[(int(hc), hv1 + i)] = (int(ec), ev1 + i)
    return out


HEBREW_TO_ENGLISH = hebrew_to_english()

# Psalms whose title the Hebrew (liturgical) numbering counts as verse 1 (or verses 1-2), so that
# liturgical verse n is English verse n - offset. From the English versification mapping of
# Paratext/SIL (eng.vrs, https://github.com/sillsdev/libpalaso, MIT licence).
TITLE_VERSES = {p: 1 for p in (
    3, 4, 5, 6, 7, 8, 9, 12, 13, 18, 19, 20, 21, 22, 30, 31, 34, 36, 38, 39, 40, 41, 42, 44, 45, 46,
    47, 48, 49, 53, 55, 56, 57, 58, 59, 61, 62, 63, 64, 65, 67, 68, 69, 70, 75, 76, 77, 80, 81, 83,
    84, 85, 88, 89, 92, 102, 108, 140, 142)}
TITLE_VERSES.update({51: 2, 52: 2, 54: 2, 60: 2})

PSALM_119_LETTERS = [
    "Aleph", "Beth", "Gimel", "Daleth", "He", "Waw", "Zayin", "Heth", "Teth", "Yodh", "Kaph",
    "Lamedh", "Mem", "Nun", "Samekh", "Ayin", "Pe", "Tsadhe", "Qoph", "Resh", "Shin", "Taw"]

HOUR_FIELDS = ["office-of-readings", "morning-prayer", "terce", "sext", "none", "evening-prayer", "night-prayer"]


class Segment:
    """One line of a verse: [indent] 0 or 1, [stanza] true when a stanza or paragraph break comes
    before it, [line] true for a line of poetry (or of a list), false for prose."""

    def __init__(self, indent, stanza, verse=None, line=False):
        self.indent, self.stanza, self.text, self.verse, self.line = indent, stanza, "", verse, line


# --- USFM -------------------------------------------------------------------------------------------

def load_book(usfm_dir, code):
    name = next((f for f in os.listdir(usfm_dir) if f.endswith(".usfm") and code in f[:8]), None)
    if name is None:
        sys.exit(f"No USFM file for {code} in {usfm_dir}")
    text = open(os.path.join(usfm_dir, name), encoding="utf-8").read()
    text = re.sub(r"\\f .*?\\f\*", "", text, flags=re.S)
    text = re.sub(r"\\x .*?\\x\*", "", text, flags=re.S)
    text = re.sub(r"\\qs .*?\\qs\*", "", text, flags=re.S)
    text = re.sub(r"\\\+?w ([^|\\]*)\|[^\\]*?\\\+?w\*", r"\1", text)
    text = re.sub(r"\\\+?w ([^\\]*?)\\\+?w\*", r"\1", text)
    text = re.sub(r"\\\+?wj(?:\*| )", "", text)  # words of Jesus

    verses = {}  # (chapter, verse) → [Segment]
    chapter, current, indent, stanza, poetic = 0, None, 0, False, False
    skip = {"id", "ide", "h", "toc1", "toc2", "toc3", "mt1", "mt2", "mt3", "ms1", "ms2", "cl", "d", "qa", "s1", "s2", "r", "ip", "is1", "sp"}
    for line in text.split("\n"):
        m = re.match(r"\\(\w+)\s*(.*)", line.strip())
        if not m:
            if current is not None and line.strip():
                current[-1].text += " " + line.strip()
            continue
        marker, rest = m.group(1), m.group(2)
        if marker in skip:
            continue
        if marker == "c":
            chapter, current, stanza = int(rest.split()[0]), None, True
            continue
        if marker == "b":
            stanza = True
            continue
        if marker in ("q", "q1", "q2", "q3", "p", "m", "mi", "pi", "pi1", "li", "li1", "nb", "pmo", "pc"):
            indent = 1 if marker in ("q2", "q3") else 0
            poetic = marker.startswith(("q", "li"))
            if marker in ("p", "m", "pi", "pi1"):
                stanza = True
            if current is not None and rest and not rest.startswith("\\v "):
                current.append(Segment(indent, stanza, current[0].verse, poetic))
                stanza = False
        elif marker == "v":
            rest = "\\v " + rest
        else:
            sys.exit(f"{code} {chapter}: unexpected marker \\{marker}")
        for part in re.split(r"(?=\\v \d)", rest):
            vm = re.match(r"\\v (\d+)\s*(.*)", part)
            if vm:
                current = [Segment(indent, stanza, (chapter, int(vm.group(1))), poetic)]
                stanza = False
                verses[(chapter, int(vm.group(1)))] = current
                part = vm.group(2)
            if current is not None and part.strip():
                if current[-1].text:
                    current[-1].text += " "
                current[-1].text += part.strip()
    for segs in verses.values():
        for s in segs:
            s.text = re.sub(r"\s+", " ", s.text).strip()
        segs[:] = [s for s in segs if s.text]
    return verses


# --- references --------------------------------------------------------------------------------------

def parse_ref(ref):
    """'Ps 35:1-2, 3c, 9-12' → (book, [(chapter, verse or None, part from, part to)…]) in order."""
    m = re.match(r"((?:\d )?[A-Za-z]+) (.*)", ref.strip())
    book, rest = m.group(1), m.group(2)
    items = []
    if book in ONE_CHAPTER and ":" not in rest:
        rest = "1:" + rest
    for group in rest.split(";"):
        group = group.strip()
        if ":" not in group:
            items.append((int(group), None, None, None))
            continue
        chapter, verses = group.split(":", 1)
        chapter = int(chapter)
        for piece in verses.split(","):
            vm = re.fullmatch(r"\s*(\d+)([a-e]?)(?:-(?:(\d+):)?(\d+)([a-e]?))?\s*", piece)
            if not vm:
                sys.exit(f"Bad reference: {ref}")
            v1, l1, c2, v2, l2 = vm.groups()
            v1 = int(v1)
            if v2 is None:
                items.append((chapter, v1, l1 or None, l1 or None))
            else:
                c2 = int(c2) if c2 else chapter
                items.append(("range", (chapter, v1, l1 or None), (c2, int(v2), l2 or None)))
                chapter = c2
    return book, items


def expand(items, verses):
    """Reference items → list of (chapter, verse, part from, part to) for verses present in WEBC."""
    out = []
    for item in items:
        if item[0] == "range":
            (c1, v1, l1), (c2, v2, l2) = item[1], item[2]
            keys = sorted(k for k in verses if (c1, v1) <= k <= (c2, v2))
            for k in keys:
                out.append((k[0], k[1], l1 if k == (c1, v1) else None, l2 if k == (c2, v2) else None))
        elif item[1] is None:
            out.extend((k[0], k[1], None, None) for k in sorted(verses) if k[0] == item[0])
        else:
            out.append(item)
    return out


def to_english(book, items):
    """Liturgical verses → English verse numbers of WEBC (psalm titles, Hebrew numbering)."""
    if book != "Ps":
        table = HEBREW_TO_ENGLISH.get(BOOKS[book], {})

        def conv(c, v):
            return table.get((c, v), (c, v)) if v is not None else (c, v)
        out = []
        for item in items:
            if item[0] == "range":
                (c1, v1, l1), (c2, v2, l2) = item[1], item[2]
                out.append(("range", conv(c1, v1) + (l1,), conv(c2, v2) + (l2,)))
            else:
                out.append(conv(item[0], item[1]) + item[2:])
        return out
    out = []
    for item in items:
        if item[0] == "range":
            (c1, v1, l1), (c2, v2, l2) = item[1], item[2]
            out.append(("range", (c1, max(1, v1 - TITLE_VERSES.get(c1, 0)), l1), (c2, v2 - TITLE_VERSES.get(c2, 0), l2)))
        elif item[1] is None:
            out.append(item)
        else:
            out.append((item[0], item[1] - TITLE_VERSES.get(item[0], 0), item[2], item[3]))
    return out


def letter(lt):
    return ord(lt) - ord("a")


def select(entry, books, usfm_dir, log, reading=False, chunks=None):
    """[chunks]: if given, gets the index in the returned segments where each continuous piece of text
    begins (a new piece after a gap in the verses or a part of a verse)."""
    ref = entry["ref"] if isinstance(entry, dict) else entry
    book, items = parse_ref(ref)
    if isinstance(entry, dict) and "webc" in entry:
        code_m = re.match(r"(\w+) (.*)", entry["webc"])
        code = code_m.group(1)
        _, items = parse_ref("X " + code_m.group(2))
    else:
        code = BOOKS[book]
        items = to_english(book, items)
    if code not in books:
        books[code] = load_book(usfm_dir, code)
    verses = books[code]
    segments, previous = [], None
    for chapter, verse, part_from, part_to in expand(items, verses):
        if chunks is not None:
            follows = previous is not None and not previous[2] and not part_from and (
                (chapter == previous[0] and verse == previous[1] + 1) or (chapter == previous[0] + 1 and verse == 1))
            if not follows:
                chunks.append(len(segments))
            previous = (chapter, verse, part_to)
        segs = verses.get((chapter, verse))
        if segs is None:
            sys.exit(f"{ref}: no verse {code} {chapter}:{verse} in WEBC")
        phrases = entry.get("parts", {}) if isinstance(entry, dict) else {}
        cut_from = phrases.get(f"{chapter}:{verse}{part_from}") if part_from else None
        cut_to = phrases.get(f"{chapter}:{verse}{part_to}") if part_to else None
        if part_from and part_from == part_to:
            # One part of a verse: its phrase ends part a and begins any later part.
            if part_from == "a":
                cut_from = None
            else:
                cut_to = None
        if cut_from or cut_to:
            # A cut at a line boundary keeps the lines; otherwise the verse becomes one line.
            first = next((i for i, x in enumerate(segs) if x.text.startswith(cut_from)), None) if cut_from else 0
            last = next((i for i, x in enumerate(segs) if x.text.endswith(cut_to)), None) if cut_to else len(segs) - 1
            if first is not None and last is not None and first <= last:
                chosen = [copy(x) for x in segs[first:last + 1]]
                if cut_to:
                    chosen[-1].text = full_stop(chosen[-1].text)
                log.append(f"{ref}: {code} {chapter}:{verse} = " + " / ".join(x.text for x in chosen))
                segments.extend(chosen)
                continue
            whole = Segment(segs[0].indent, segs[0].stanza, segs[0].verse)
            whole.text = " ".join(s.text for s in segs)
            for phrase in filter(None, (cut_from, cut_to)):
                if whole.text.count(phrase) != 1:
                    sys.exit(f"{ref}: '{phrase}' does not occur exactly once in {code} {chapter}:{verse}")
            if cut_from:
                whole.text = capitalize(whole.text[whole.text.index(cut_from):])
            if cut_to:
                whole.text = full_stop(whole.text[:whole.text.index(cut_to) + len(cut_to)])
            log.append(f"{ref}: {code} {chapter}:{verse} = {whole.text}")
            segments.append(whole)
            continue
        start = letter(part_from) if part_from else 0
        end = letter(part_to) + 1 if part_to else len(segs)
        if (part_from or part_to) and (len(segs) < 2 or end > len(segs)):
            sys.exit(f"{ref}: {code} {chapter}:{verse} has {len(segs)} line(s), cannot take part "
                     f"{part_from or ''}-{part_to or ''}")
        chosen = segs[start:end]
        if reading and part_to and end < len(segs):
            chosen = chosen[:-1] + [copy(chosen[-1])]
            chosen[-1].text = full_stop(chosen[-1].text)
        if part_from or part_to:
            log.append(f"{ref}: {code} {chapter}:{verse}{part_from or ''}{'-' + part_to if part_to and part_to != part_from else ''}"
                       f" = " + " / ".join(s.text for s in chosen))
        segments.extend(chosen)
    return book, ref, segments


def copy(segment):
    out = Segment(segment.indent, segment.stanza, segment.verse, segment.line)
    out.text = segment.text
    return out


def full_stop(text):
    """A part of a verse cut after a comma, semicolon or colon (or a word) ends with a full stop."""
    text = text.rstrip()
    if text[-1] in ",;:":
        return text[:-1] + "."
    return text + "." if text[-1].isalnum() else text


OPENING = {"”": "“", "’": "‘"}
CLOSING = {v: k for k, v in OPENING.items()}


def closes_single(text, i, stack):
    """Whether the ’ at [i] closes a single quotation (otherwise it is an apostrophe): after
    punctuation, or not followed by a letter while a single quotation is open."""
    if i > 0 and text[i - 1] in ",.!?;:—":
        return True
    return "‘" in stack and (i + 1 == len(text) or not text[i + 1].isalpha())


def complete_quotes(text):
    """Adds the quotation marks a piece of text cut out of a quotation lacks: the opening ones at the
    start (the piece begins inside a quotation), the closing ones at the end (it ends inside one).
    A ’ is a closing single quotation mark as closes_single says (otherwise an apostrophe)."""
    stack, unopened = [], []
    for i, ch in enumerate(text):
        if ch in CLOSING:
            stack.append(ch)
        elif ch == "”" or (ch == "’" and closes_single(text, i, stack)):
            if OPENING[ch] in stack:
                while stack.pop() != OPENING[ch]:
                    pass
            else:
                unopened.append(ch)
    prefix = "".join(OPENING[ch] for ch in reversed(unopened))
    suffix = "".join(CLOSING[ch] for ch in reversed(stack))
    return prefix + text + suffix


def reading_text(segments, chunks):
    """A short reading: one paragraph, with a capital at the start and a full stop at the end; each
    continuous piece gets the quotation marks it lacks (complete_quotes)."""
    pieces = []
    for n, start in enumerate(chunks):
        end = chunks[n + 1] if n + 1 < len(chunks) else len(segments)
        text = re.sub(r"\s+", " ", " ".join(s.text for s in segments[start:end])).strip()
        if end == len(segments):
            text = re.sub(r"[,;:—]$", ".", text)
        pieces.append(complete_quotes(text))
    return capitalize(" ".join(pieces))


def missing_quotes(paragraphs):
    """complete_quotes for a piece of several paragraphs: (opening marks it lacks at the start, closing
    marks it lacks at the end). A quotation that goes on into the next paragraph is not closed there,
    and the next paragraph opens it again (all the quotations open there, outermost first); those
    opening marks continue the quotations."""
    stack, unopened = [], []
    for para in paragraphs:
        lead = len(para) - len(para.lstrip("“‘"))
        repeated = lead if lead <= len(stack) and list(para[:lead]) == stack[:lead] else 0
        for i, ch in enumerate(para):
            if ch in CLOSING:
                if i < repeated:
                    continue
                stack.append(ch)
            elif ch == "”" or (ch == "’" and closes_single(para, i, stack)):
                if OPENING[ch] in stack:
                    while stack.pop() != OPENING[ch]:
                        pass
                else:
                    unopened.append(ch)
    return "".join(OPENING[ch] for ch in reversed(unopened)), "".join(CLOSING[ch] for ch in reversed(stack))


def long_reading_text(segments, chunks):
    """A reading of the Office of Readings: the paragraphs and stanzas of WEBC separated by a blank
    line, the lines of poetry by a line break (\\); a gap in the verses starts a new paragraph. Each
    continuous piece starts with a capital, gets the quotation marks it lacks (missing_quotes) and,
    if it ends inside a sentence, a full stop. The square brackets of WEBC
    are left out."""
    pieces = []
    for n, start in enumerate(chunks):
        end = chunks[n + 1] if n + 1 < len(chunks) else len(segments)
        paras = []
        for i, s in enumerate(segments[start:end]):
            text = s.text.strip()
            if i == 0 or s.stanza:
                paras.append(text)
            elif s.line or segments[start + i - 1].line:
                paras[-1] += "\\\n" + text
            else:
                paras[-1] += " " + text
        paras[0] = capitalize(paras[0])
        paras[-1] = re.sub(r"[,;:—]$", ".", paras[-1])
        if paras[-1][-1].isalnum():
            paras[-1] += "."
        prefix, suffix = missing_quotes(paras)
        paras[0] = prefix + paras[0]
        paras[-1] += suffix
        pieces.extend(paras)
    # WEBC marks the Greek additions (Esther, Daniel) with square brackets; a reading leaves them out.
    return re.sub(r"[\[\]]", "", "\n\n".join(pieces))


def load_fathers(path):
    """The transcription of Lightfoot's Apostolic Fathers: {(work, chapter): [verse, …]}, chapter 0 the
    greeting; a verse is a list of paragraphs (lines, in the chapters of FATHERS_VERSES)."""
    text = html.unescape(open(path, encoding="utf-8").read())
    parts = re.split(r"\n([0-9A-Za-z ]+)\. (Prologue|\d+)\n", text)
    chapters = {}
    for i in range(1, len(parts) - 2, 3):
        body = re.split(r"\n\s*(?:_{10,}|[A-Z][A-Z ,]{10,})\s*\n", parts[i + 2])[0]
        paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        key = (parts[i], 0 if parts[i + 1] == "Prologue" else int(parts[i + 1]))
        for words in FATHERS_SPLITS.get(key, []):
            n = next(n for n, p in enumerate(paras) if words in p)
            at = paras[n].index(words)
            paras[n:n + 1] = [paras[n][:at].rstrip(), paras[n][at:]]
        starts = FATHERS_VERSES.get(key, range(len(paras)))
        chapters[key] = [paras[a:b] for a, b in zip(starts, list(starts[1:]) + [len(paras)])]
    for work, pairs in FATHERS_CORRECTIONS.items():
        for wrong, right in pairs:
            found = [(key, v, n) for key, verses in chapters.items() if key[0] == work
                     for v, verse in enumerate(verses) for n, para in enumerate(verse) if wrong in para]
            if len(found) != 1:
                raise SystemExit(f"{work}: {wrong!r} found {len(found)} times")
            key, v, n = found[0]
            chapters[key][v][n] = chapters[key][v][n].replace(wrong, right)
    return chapters


def fathers_text(text):
    """The transcription's marks left out: footnote numbers [1], the brackets and the angle brackets of
    the editor, the asterisks; straight quotation marks made typographic, -- a dash (joined to the next
    verse without a space)."""
    text = re.sub(r"\s*\[\d+\]", "", text)
    text = re.sub(r"(?<=\w) +(?=[.,;:!?])", "", text)
    text = re.sub(r"[\[\]<>*]", "", text).replace("-- ", "--").replace("--", "—")
    text = re.sub(r"(?<=\w)'|'(?=\s|$|[,.;:!?])", "’", text).replace("'", "‘")
    text = re.sub(r'"(?=\w)', "“", text).replace('"', "”")
    return text


def fathers_ref(ref):
    """'59:2-60:4; 61:3', '31-33', '19:1-3, 5-7' → pieces, each a list of (chapter, first verse, last
    chapter, last verse); a verse None is the start or the end of the chapter."""
    pieces = []
    for piece in ref.split("; "):
        out, chapter = [], None
        for item in piece.split(", "):
            if ":" not in item and chapter is None:
                a, _, b = item.partition("-")
                out.append((int(a), None, int(b or a), None))
                continue
            if ":" in item:
                chapter, item = item.split(":", 1)
                chapter = int(chapter)
            a, _, b = item.partition("-")
            if ":" in b:
                c2, v2 = b.split(":")
                out.append((chapter, int(a), int(c2), int(v2)))
                chapter = int(c2)
            else:
                out.append((chapter, int(a), chapter, int(b or a)))
        pieces.append(out)
    return pieces


def works_reading(entry, works, texts_dir):
    """A second reading from a work of the Ante-Nicene or the Nicene and Post-Nicene Fathers
    (patristic.py): the sections of `sections`, or the parts of `parts` (each a work and its sections).
    A gap in the sections starts a new piece; `trim` gives, piece by piece, the words where the
    Liturgy of the Hours starts and ends it inside its sections ([from, to], null for the whole).
    Each piece starts with a capital and ends with a full stop."""
    pieces = []
    for part in entry.get("parts", [entry]):
        work = works[part["work"]]
        if "transcription" in work:  # transcribed here from the scans of the print (seasons/moralia.yaml, …)
            path = os.path.join(ROOT, "seasons", work["transcription"])
            if path not in WORK_TEXTS:
                WORK_TEXTS[path] = yaml.safe_load(open(path, encoding="utf-8"))
            sections = patristic.transcribed_sections(WORK_TEXTS[path][work["book"]])
        else:
            path = os.path.join(texts_dir, work["file"] + ".txt")
            if path not in WORK_TEXTS:
                WORK_TEXTS[path] = patristic.corrected(work["file"], open(path, encoding="utf-8").read())
            sections = patristic.load_work(WORK_TEXTS[path], work)
        pieces.extend(patristic.reading(sections, work, part["sections"]))
    trims = entry.get("trim", [])
    if len(trims) > len(pieces):
        raise SystemExit(f"{entry}: {len(trims)} trims for {len(pieces)} pieces")
    paragraphs = []
    for piece, trim in zip(pieces, trims + [None] * (len(pieces) - len(trims))):
        if trim:
            piece = trimmed(piece, *trim)
        piece[0] = capitalize(piece[0])
        piece[-1] = re.sub(r"(?:[,;:]|--)+([\"'’”]?)$", r".\1", piece[-1].rstrip())
        if piece[-1][-1].isalnum() or piece[-1][-1] == ")":
            piece[-1] += "."
        paragraphs.extend(piece)
    return re.sub(r"(?<=\S) {2,}(?=\S)", " ", cut(entry, paragraphs))


def trimmed(paragraphs, start, end):
    """The paragraphs from the words `start` (in the first paragraph that has them) to the words `end`
    (in the last one that has them); None keeps that end."""
    paragraphs = list(paragraphs)
    if start:
        found = [n for n, p in enumerate(paragraphs) if start in p]
        if not found:
            raise SystemExit(f"not found: {start!r}")
        paragraphs = paragraphs[found[0]:]
        paragraphs[0] = paragraphs[0][paragraphs[0].index(start):]
    if end:
        found = [n for n, p in enumerate(paragraphs) if end in p]
        if not found:
            raise SystemExit(f"not found: {end!r}")
        paragraphs = paragraphs[:found[-1] + 1]
        paragraphs[-1] = paragraphs[-1][:paragraphs[-1].rindex(end) + len(end)]
    return paragraphs


WORK_TEXTS = {}


def cut(entry, paragraphs):
    """The reading from the words `from` to the words `to`, where given (trimmed)."""
    return fathers_text("\n\n".join(trimmed(paragraphs, entry.get("from"), entry.get("to"))))


def fathers_reading(entry, chapters):
    """The paragraphs of a reading: a chapter (or the greeting) is a paragraph, its verses joined;
    in the chapters set as lines each verse is a paragraph, its lines separated by a line break. Each
    continuous piece starts with a capital and ends with a full stop. `from` and `to` cut the first and
    the last verse at the words given (the reading starts with the first, ends with the last)."""
    work = entry["work"]
    paragraphs = []
    if entry.get("greeting"):
        paragraphs.append(" ".join(p for v in chapters[(work, 0)] for p in v))
    for piece in fathers_ref(entry["ref"]):
        for c1, v1, c2, v2 in piece:
            paras = []
            for c in range(c1, c2 + 1):
                verses = chapters[(work, c)]
                first = (v1 if c == c1 and v1 else 1) - 1
                last = v2 if c == c2 and v2 else len(verses)
                if not 0 <= first < last <= len(verses):
                    raise SystemExit(f"{work} {entry['ref']}: chapter {c} has {len(verses)} verses")
                if (work, c) in FATHERS_VERSES:
                    paras.extend("\\\n".join(v) for v in verses[first:last])
                else:
                    paras.append(" ".join(p for v in verses[first:last] for p in v))
            paras[0] = capitalize(paras[0])
            paras[-1] = re.sub(r"(?:[,;:]|--)+$", ".", paras[-1])
            if paras[-1][-1].isalnum():
                paras[-1] += "."
            paragraphs.extend(paras)
    return cut(entry, paragraphs)


def office_of_readings(entry, second, works, chapters, texts_dir, books, usfm_dir, log):
    """The fields of the readings of the Office of Readings and their sources: the biblical reading
    `entry` (a reference or a list of them) and the second reading `second` (seasons/fathers.yaml: a
    chapter of the Apostolic Fathers, or a work of `works`), if any."""
    entries = entry if isinstance(entry, list) else [entry]
    refs, titles, paragraphs = [], [], []
    for e in entries:
        chunks = []
        book, ref, segs = select(e, books, usfm_dir, log, reading=True, chunks=chunks)
        refs.append(ref)
        titles.append(BOOK_TITLES[book])
        paragraphs.append(long_reading_text(segs, chunks))
    title = titles[0]
    if len(titles) == 2:
        m1, m2 = (re.fullmatch(r"the (\w+) book of (.+)", t) for t in titles)
        title = f"the {m1.group(1)} and {m2.group(1)} books of {m1.group(2)}"
    fields = [f"## big_reading_1.title\nFrom {title}", f"## big_reading_1.address\n{'; '.join(refs)}",
              "## big_reading_1.text\n" + "\n\n".join(paragraphs)]
    source = SEASON_SOURCES
    if second and second.get("work") in FATHERS_TITLES:
        source = SEASON_SOURCES + FATHERS_SOURCES
        fields += [f"## big_reading_2.title\nFrom {FATHERS_TITLES[second['work']]}",
                   f"## big_reading_2.address\n{second.get('address', second['ref'])}",
                   "## big_reading_2.text\n" + fathers_reading(second, chapters)]
    elif second:
        work = works[second.get("parts", [second])[0]["work"]]
        source = SEASON_SOURCES + [work["source"]]
        fields += [f"## big_reading_2.title\nFrom {work['title']}",
                   f"## big_reading_2.address\n{second['address']}",
                   "## big_reading_2.text\n" + works_reading(second, works, texts_dir)]
    return fields, source


def capitalize(text):
    i = next(i for i, ch in enumerate(text) if ch.isalpha())
    return text[:i] + text[i].upper() + text[i + 1:]


def psalm_name(book, ref):
    if book != "Ps":
        return f"Canticle ({ref})"
    name = "Psalm " + ref[3:]
    m = re.fullmatch(r"119:(\d+)-(\d+)", ref[3:])
    if m and (int(m.group(1)) - 1) % 8 == 0 and int(m.group(2)) - int(m.group(1)) == 7:
        n = (int(m.group(1)) - 1) // 8
        name += f" ({roman(n + 1)} {PSALM_119_LETTERS[n]})"
    return name


def roman(n):
    out = ""
    for value, sym in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= value:
            out, n = out + sym, n - value
    return out


def verse_text(segments):
    lines = []
    for i, s in enumerate(segments):
        if s.stanza and i > 0 and lines and lines[-1] != "":
            lines.append("")
        lines.append(("  " if s.indent else "") + s.text)
    return "\n".join(lines)


def invitatory_text(segments, stanza_verses):
    """Invitatory psalm: stanzas in <div>, the antiphon ([ANT]) before and after each stanza.
    [stanza_verses]: (chapter, English verse) where a stanza begins."""
    stanzas, current, seen = [], [], set()
    for s in segments:
        starts = s.verse in stanza_verses and s.verse not in seen
        seen.add(s.verse)
        if (s.stanza or starts) and current:
            stanzas.append(current)
            current = []
        current.append(s.text)
    if current:
        stanzas.append(current)
    out = ["[ANT]"]
    for st in stanzas:
        out.append("<div>")
        out.extend(line + "\\" for line in st[:-1])
        out.append(st[-1] + "\\\\")
        out.append("</div>")
        out.append("[ANT]")
    return "\n".join(out)


# --- output ------------------------------------------------------------------------------------------

def front_matter(pairs):
    lines = ["---"]
    for k, v in pairs:
        if isinstance(v, list):
            lines.append(f"{k}:")
            lines.extend(f"  - {x}" for x in v)
        else:
            lines.append(f"{k}: {v}")
    lines.append("---")
    return "\n".join(lines)


def psalm_fields(n, name, text):
    return [f"## psalm_{n}.psalm_name\n{name}", f"## psalm_{n}.psalm_text\n{text}"]


def compline_prayer():
    """The prayer of Night Prayer (Visita, quaesumus) of ordinary/texts/compline-solemnity-prayer.md."""
    text = open(os.path.join(ROOT, "ordinary/texts/compline-solemnity-prayer.md"), encoding="utf-8").read()
    body = re.search(r"```surowy\n(.*?)\n```", text, re.S).group(1)
    return re.sub(r"</?div[^>]*>", "", body.split("\n")[-1]).strip()


def build(usfm_dir, texts_dir):
    plan = yaml.safe_load(open(os.path.join(ROOT, "psalter/plan.yaml"), encoding="utf-8"))
    books, log, files = {}, [], {}

    proper_plan = yaml.safe_load(open(os.path.join(ROOT, "psalter/propers.yaml"), encoding="utf-8"))

    def psalms(entries):
        out = []
        for i, entry in enumerate(entries, 1):
            book, ref, segs = select(entry, books, usfm_dir, log)
            override = proper_plan.get("antiphons", {}).get(ref)
            antiphon = propers.quote(*chosen(override)) if override else propers.psalm_antiphon(segs)
            out.append(f"## psalm_{i}.opening_antiphon\n{antiphon}")
            out.extend(psalm_fields(i, psalm_name(book, ref), verse_text(segs)))
            out.append(f"## psalm_{i}.closing_antiphon\n{antiphon}")
        return out

    def chosen(entry):
        e, lines = propers.entry_ref(entry)
        return select(e, books, usfm_dir, log)[2], lines

    prayers_of_intercession = yaml.safe_load(open(os.path.join(ROOT, "psalter/intercessions.yaml"), encoding="utf-8"))
    night_prayer_prayer = compline_prayer()

    def day_propers(weekday):
        """{hour: [fields]} of the psalter propers of a weekday."""
        out = {"invitatory": [f"## antiphon\n{propers.quote(*chosen(proper_plan['invitatory'][weekday]))}"]}
        for hour in ("morning-prayer", "evening-prayer"):
            ant = propers.quote(*chosen(proper_plan["canticle-antiphons"][hour][weekday]))
            out[hour] = [f"## responsory\n{propers.responsory(*chosen(proper_plan['responsories'][hour][weekday]))}",
                         f"## opening_canticle_antiphon\n{ant}", f"## closing_canticle_antiphon\n{ant}",
                         "## intercessions\n" + propers.intercessions(
                             prayers_of_intercession[proper_plan["intercessions"][hour][weekday]])]
        for hour in ("office-of-readings", "terce", "sext", "none"):
            out[hour] = [f"## verset\n{propers.verse(*chosen(proper_plan['verses'][hour][weekday]))}"]
        out["night-prayer"] = [f"## prayer\n{night_prayer_prayer}"]
        return out

    def reading(entry):
        chunks = []
        _, ref, segs = select(entry, books, usfm_dir, log, reading=True, chunks=chunks)
        return [f"## reading_address\n{ref}", f"## reading\n{reading_text(segs, chunks)}"]

    hymn_texts = yaml.safe_load(open(os.path.join(ROOT, "psalter/hymns.yaml"), encoding="utf-8"))

    def hymns(week, weekday):
        """{hour: hymn id} of a day: weeks 2 and 4 take what they lack from weeks 1 and 3."""
        h = plan["hymns"]
        out = {hour: h["daytime"][hour] for hour in ("terce", "sext", "none")}
        out["night-prayer"] = h["night-prayer"]
        out.update(h["weeks-1-3"][weekday])
        if week % 2 == 0:
            out.update(h["weeks-2-4"].get(weekday, {}))
        return out

    night = {int(d): psalms(e) + reading(plan["night-prayer-readings"][d]) for d, e in plan["night-prayer"].items()}
    for week, days in plan["weeks"].items():
        for weekday, hours in days.items():
            sections = {}
            for hour, entries in hours.items():
                if hour == "daytime":
                    fields = psalms(entries)
                    for h in ("terce", "sext", "none"):
                        sections[h] = fields
                else:
                    sections[hour] = psalms(entries)
            for hour, entry in plan["readings"][week][weekday].items():
                sections[hour] = sections.get(hour, []) + reading(entry)
            sections["night-prayer"] = list(night[int(weekday)])
            for hour, fields in day_propers(int(weekday)).items():
                sections[hour] = sections.get(hour, []) + fields
            day_hymns = hymns(int(week), int(weekday))
            for hour, hymn in day_hymns.items():
                sections[hour] = [f"## hymn\n{hymn_texts[hymn]['text'].rstrip()}"] + sections.get(hour, [])
            hymn_sources = sorted({hymn_texts[h]["source"] for h in day_hymns.values()})
            source = SOURCES + READING_SOURCES + HYMN_SOURCES + hymn_sources + PROPER_SOURCES
            body = [front_matter([("psalter-week", week), ("weekday", weekday), ("source", source)])]
            # The invitatory psalms are in ordinary/psalms; the psalter gives the antiphon.
            for hour in ["invitatory"] + HOUR_FIELDS:
                if hour in sections:
                    body.append(f"# {hour}")
                    body.extend(sections[hour])
            files[f"psalter/week-{week}/day-{weekday}.md"] = "\n\n".join(body) + "\n"

    seasons = yaml.safe_load(open(os.path.join(ROOT, "seasons/plan.yaml"), encoding="utf-8"))
    fathers_plan = yaml.safe_load(open(os.path.join(ROOT, "seasons/fathers.yaml"), encoding="utf-8"))
    fathers, works = fathers_plan["office-of-readings"], fathers_plan.get("works", {})
    # seasons/ordinary.yaml: the passages read where the index has no open translation
    ordinary_plan = yaml.safe_load(open(os.path.join(ROOT, "seasons/ordinary.yaml"), encoding="utf-8"))
    works = dict(works, **ordinary_plan.get("works", {}))
    substitutes = ordinary_plan["ordinary"]["second-readings"]
    chapters = load_fathers(os.path.join(texts_dir, "fathers.txt"))
    for week, days in seasons["office-of-readings"].items():
        for weekday, entry in days.items():
            kind = "sunday" if weekday == 0 else "week"
            second = fathers.get(week, {}).get(weekday) or substitutes.get(week, {}).get(weekday)
            fields, source = office_of_readings(entry, second, works, chapters, texts_dir, books, usfm_dir, log)
            meta = [("season-week", f"ordinary-{kind}-{week}"), ("psalter-week", (week - 1) % 4 + 1),
                    ("weekday", weekday), ("source", source)]
            files[f"seasons/ordinary-{kind}-{week}/day-{weekday}.md"] = "\n\n".join(
                [front_matter(meta), "# office-of-readings"] + fields) + "\n"

    for position, entry in enumerate(plan["invitatory"], 1):
        book, ref, segs = select(entry, books, usfm_dir, log)
        number = ref.split()[1].split(":")[0]
        meta = [("role", "invitatory"), ("position", position), ("name", psalm_name(book, ref)),
                ("summary", '""'), ("verset", '""'), ("verset-address", '""'), ("source", SOURCES)]
        chapter = int(number)
        starts = {(chapter, v - TITLE_VERSES.get(chapter, 0)) for v in entry.get("stanzas", [])}
        files[f"ordinary/psalms/invitatory/psalm-{number}.md"] = front_matter(meta) + "\n\n" + invitatory_text(segs, starts) + "\n"

    position = 0
    for hour in ("terce", "sext", "none"):
        for entry in plan["complementary"][hour]:
            position += 1
            book, ref, segs = select(entry, books, usfm_dir, log)
            number = ref.split()[1].split(":")[0]
            meta = [("role", "complementary"), ("position", position), ("name", psalm_name(book, ref)),
                    ("summary", '""'), ("verset", '""'), ("verset-address", '""'), ("source", SOURCES)]
            files[f"ordinary/psalms/complementary/psalm-{number}.md"] = front_matter(meta) + "\n\n" + verse_text(segs) + "\n"
    season_files.build(sys.modules[__name__], ROOT, books, usfm_dir, texts_dir, log, files)
    return files, log


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    files, log = build(*args)
    if "--log" in sys.argv:
        print("\n".join(log))
    if "--check" in sys.argv:
        stale = [p for p, t in files.items()
                 if not os.path.exists(os.path.join(ROOT, p)) or open(os.path.join(ROOT, p), encoding="utf-8").read() != t]
        for p in stale:
            print(f"differs: {p}")
        sys.exit(1 if stale else 0)
    for path, text in files.items():
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)
    print(f"Wrote {len(files)} files.")


if __name__ == "__main__":
    main()
