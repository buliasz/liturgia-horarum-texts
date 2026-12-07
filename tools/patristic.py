# SPDX-FileCopyrightText: 2026 Bartlomiej Uliasz
# SPDX-License-Identifier: CC-BY-SA-4.0
"""Numbered sections of a work in the plain texts of the Ante-Nicene and the Nicene and Post-Nicene
Fathers of the Christian Classics Ethereal Library (anf01.txt, npnf101.txt, …), for the second
readings of the Office of Readings (seasons/fathers.yaml, `works`).

A work is found by its headings: `at` lists lines (whole lines, in order) leading to its start,
`until` the line that follows its end (footnote numbers [12] in the lines are not compared; a line
ending with "..." is matched by its start). Inside, the footnotes, the rules and the headings of chapters
are left out (with `summaries: true` also the paragraph that sums up a chapter under its heading),
and the text is divided into its numbered sections:
  number   the sections start with "12." or "[12.]" (at the start of a paragraph or of a sentence); text
           before the first number is section 1 when `first: 1`, otherwise it is left out;
  §, roman the sections are headed by a paragraph "§12. …" or "XII. …" (the heading is left out;
           numbers of subsections in the text are left out);
  roman-text the first paragraph of a section starts with its number "XII. " (the number is left out).
With `gutenberg: true` (a text of Project Gutenberg) the numbers of the notes "(1)", the list of the notes
and the underscores marking italics are left out. With `unquote: true` the single quotes that are not apostrophes are left out (in a transcription that
lost the opening ones).
"""
import re

HEADING = re.compile(r"(Chapter|Chap\.|Book|Lecture|Sermon|Homily|Letter|Tractate|Psalm|Part|Section)(?![A-Za-z])[^.]{0,12}\.")
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def roman(s):
    n = 0
    for a, b in zip(s, s[1:] + " "):
        n += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return n


def matches(line, anchor):
    line = re.sub(r"\s*\[\d+\]", "", line).strip()
    return line.startswith(anchor[:-3]) if anchor.endswith("...") else line == anchor


def find_lines(lines, at, start=0):
    for anchor in at:
        start = next((i for i in range(start, len(lines)) if matches(lines[i], anchor)), None)
        if start is None:
            raise SystemExit(f"heading not found: {anchor!r}")
        start += 1
    return start


def paragraphs(lines, summaries=False):
    out, cur = [], []
    for line in lines + [""]:
        if re.fullmatch(r"\s*_{5,}\s*", line):
            line = ""
        if line.strip():
            cur.append(line.strip())
        elif cur:
            out.append(re.sub(r"\s+", " ", " ".join(cur)))
            cur = []
    keep, after_heading = [], False
    for p in out:
        if not re.match(r"\[\d+\]", p):
            p = re.sub(r"\s*\[\d+\]", "", p)  # the number of a footnote in the text
        if re.match(r"\[\d+\]", p) or re.fullmatch(r"[_\-\s]+|\d+\.?|[A-Z][A-Z ,.]{0,40}|§§[\d,\s\-]+\.", p):
            continue  # a footnote, a rule, a page number, a title in capitals, §§ of an outline
        if (HEADING.match(p) or re.match(r"(?:[A-Za-z]|\d+)\.--", p)) and len(p) < 200 and not re.match(r"\d+\.\s", p):
            after_heading = True
            continue  # the heading of a chapter
        if summaries and after_heading and not re.match(r"\d+\.", p):
            continue  # the summary of a chapter, under its heading
        after_heading = False
        keep.append(p)
    return keep


def sections_by_number(paras, first):
    """{n: [paragraph, …]}: a section starts at "n." where n is the number expected next."""
    out, n, current = {}, 0, None
    if first:
        n, current = first, out.setdefault(first, [])
    for p in paras:
        p = re.sub(r"\[(\d+)\.\]", r"\1.", p)  # "[12.]" as some transcriptions number
        found, pos = [], 0
        m = re.match(r"(\d+)\.\s+", p)
        if m and (n < int(m.group(1)) <= n + 5 or n == 0):
            n = int(m.group(1)) - 1  # a number skipped in the text before, or the first of a chapter
        while m := re.compile(rf"(?:^|(?<=[.!?:;\"'\]\)] )){n + 1}\.\s+").search(p, pos):
            found.append(m)
            n, pos = n + 1, m.end()
        if not found:
            if current is not None:
                current.append(p)
            continue
        head = p[:found[0].start()].strip()
        if head and current is not None:
            current.append(head)
        for k, m in enumerate(found):
            end = found[k + 1].start() if k + 1 < len(found) else len(p)
            current = out.setdefault(n - len(found) + k + 1, [])
            current.append(p[m.end():end].strip())
    return out


def sections_by_heading(paras, kind):
    out, current = {}, None
    for p in paras:
        if kind == "roman-text":
            m = re.match(r"([IVXLC]+)\.\s+", p)
            if m and roman(m.group(1)) == len(out) + 1:
                current = out.setdefault(len(out) + 1, [])
                p = p[m.end():]
            if current is not None:
                current.append(p)
            continue
        m = re.match(r"§\s*(\d+)\." if kind == "§" else r"()([IVXLC]+)\.\s", p)
        if m and (kind == "§" or len(p) < 400):  # a § heading sums up its section, however long
            current = out.setdefault(int(m.group(1)) if m.group(1) else roman(m.group(2)), [])
            continue
        if current is not None:
            current.append(re.sub(r"(?:^|(?<=[.!?:;\"'\]\)] ))\d+\.\s+", "", p))
    return out


# Slips of the transcriptions, by file: (wrong, right), each wrong text found once in the file.
CORRECTIONS = {
    "npnf210": [("   49. Now consider whether", "   48. Now consider whether")],
}


def corrected(name, text):
    for wrong, right in CORRECTIONS.get(name, []):
        if text.count(wrong) != 1:
            raise SystemExit(f"{name}: {wrong!r} found {text.count(wrong)} times")
        text = text.replace(wrong, right)
    return text


def load_work(text, work):
    lines = text.split("\n")
    start = find_lines(lines, work["at"])
    end = find_lines(lines, [work["until"]], start) - 1
    paras = paragraphs(lines[start:end], work.get("summaries", False))
    if work.get("gutenberg"):  # a text of Project Gutenberg: notes "(1)" and their list, _italics_
        paras = [re.sub(r"\(\d+\)|_", "", p) for p in paras if not re.match(r"\(\d+\)", p)]
    paras = paras[work.get("skip", 0):]  # leading paragraphs that are no reading, as a chapter title
    if work.get("unquote"):  # the opening quotes are lost in the transcription: the closing ones go too
        paras = [re.sub(r"(?<![A-Za-z])'|'(?![A-Za-z])", "", p) for p in paras]
    if work.get("sections", "number") in ("§", "roman", "roman-text"):
        return sections_by_heading(paras, work["sections"])
    return sections_by_number(paras, work.get("first"))


def section_numbers(ref):
    """'4-6', '18, 22', '1-2, 7' → [4, 5, 6] …; a ';' between numbers (written '5; 6') is kept
    as None: a new piece starts there although the numbers go on."""
    out = []
    for group in str(ref).split("; "):
        if out:
            out.append(None)
        for item in group.split(", "):
            a, _, b = item.partition("-")
            out.extend(range(int(a), int(b or a) + 1))
    return out


def transcribed_sections(book):
    """{n: [paragraph, …]} of a book of a transcription (seasons/moralia.yaml): the verse printed
    before a section (`lemma`, ending with a full stop) is its first paragraph."""
    out = {}
    for n, section in book.items():
        paras = [re.sub(r"[,;:]$", ".", section["lemma"])] if "lemma" in section else []
        out[n] = paras + [p.strip() for p in section["text"].split("\n") if p.strip()]
    return out


def reading(sections, work, ref):
    """The paragraphs of the sections of `ref` ({n: [paragraph, …]}, load_work or
    transcribed_sections); a gap in the numbers starts a new piece."""
    numbers = section_numbers(ref)
    pieces, last = [], None
    for n in numbers:
        if n is None:
            last = None
            continue
        if n not in sections:
            raise SystemExit(f"{work.get('at', work.get('book'))}: no section {n} (sections {min(sections)}-{max(sections)})")
        if last is None or n != last + 1:
            pieces.append([])
        pieces[-1].extend(sections[n])
        last = n
    return pieces
