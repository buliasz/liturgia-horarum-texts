# SPDX-FileCopyrightText: 2026 Bartlomiej Uliasz
# SPDX-License-Identifier: CC-BY-SA-4.0
"""Antiphons, responsories, verses, intercessions and prayers of the open texts.

The biblical parts are quoted from the World English Bible (Catholic) by reference, without changing the
words: a part of a verse cut after a comma or a semicolon ends with a full stop, the first word gets a
capital, and a quotation mark that the cut leaves without its pair is left out. What is chosen (which
verse for which hour) is recorded in the plans (psalter/propers.yaml, seasons/…); the texts written for
this repository (intercessions) and the translations of the prayers are kept in YAML files next to them.
"""
import re

GLORY = "Glory to the Father, and to the Son, and to the Holy Spirit."

QUOTES = "“”‘"


def clean(text):
    """A quotation cut out of a longer text: unpaired quotation marks left out, a capital at the start,
    a full stop at the end."""
    text = text.strip()
    if text.count("“") != text.count("”"):
        text = text.replace("“", "").replace("”", "")
    if text.startswith("‘") and "’ " not in text and not text.endswith("’"):
        text = text[1:]
    text = text.strip()
    if text.endswith(("’", "”")) and text.count("‘") < text.count("’") and text[-1] == "’":
        text = text[:-1]
    text = text[0].upper() + text[1:]
    if text[-1] in ",;:":
        text = text[:-1] + "."
    elif text[-1].isalnum() or text[-1] in "’)":
        text += "."
    return text


def lines_of(segments, wanted=None):
    """The texts of the chosen lines (1-based numbers) of the selected segments."""
    texts = [s.text for s in segments]
    if wanted is None:
        return texts
    if max(wanted) > len(texts):
        raise SystemExit(f"Only {len(texts)} line(s), cannot take {wanted}: " + " / ".join(texts))
    return [texts[i - 1] for i in wanted]


NARRATIVE = re.compile(r"\b(said|says|saying|prayed|sang this song to the LORD, and said)[,:.]?\s*$")


def psalm_antiphon(segments):
    """The antiphon of a psalm from its first line, as in the ferial antiphons of the older Roman
    breviary (the opening words of the psalm). A line that only introduces the words of a canticle
    ("Judith said,") is passed over, and so are the words before the opening quotation mark of a line;
    a very short line takes the next line of its verse, a long one is cut at a comma or a semicolon."""
    i = 0
    while i < len(segments) - 1 and NARRATIVE.search(segments[i].text):
        i += 1
    text = segments[i].text
    m = re.search(r"(?:said|says|saying)[,:]? “", text)
    if m:
        text = text[m.end() - 1:]
    if len(text) < 30 and i + 1 < len(segments) and segments[i + 1].verse == segments[i].verse:
        text = text + " " + segments[i + 1].text
    if len(text) > 100:
        cuts = [m.end() for m in re.finditer(r"[,;:!?.]", text[:100]) if m.end() >= 30]
        if cuts:
            text = text[:cuts[-1]]
    return clean(text)


def quote(segments, wanted=None):
    """A one-line antiphon from the chosen lines, joined as they stand."""
    return clean(" ".join(lines_of(segments, wanted)))


def responsory(segments, wanted=None):
    """A short responsory from three lines a, b, c: the response a * b, the verse c, and b again."""
    a, b, c = lines_of(segments, wanted or [1, 2, 3])
    a = clean(a)[:-1] + a.strip()[-1] if a.strip()[-1] in ",;:" else clean(a)
    b_end = clean(b)
    b_mid = b_end if b[0].isupper() else b_end[0].lower() + b_end[1:]
    return "\n".join([
        f"{{V.}} {a} {{*}} {b_mid}\\",
        f"{{R.}} {a} {{/}} {b_mid}\\",
        f"{{V.}} {clean(c)}\\",
        f"{{R.}} {b_end}\\",
        f"{{V.}} {GLORY}\\",
        f"{{R.}} {a} {{/}} {b_mid}",
    ])


def reading_responsory(segments, wanted=None):
    """The responsory after a reading of the Office of Readings, from three lines a, b, c: the response
    a * b, the verse c, and b again."""
    a, b, c = lines_of(segments, wanted or [1, 2, 3])
    a = clean(a)[:-1] + a.strip()[-1] if a.strip()[-1] in ",;:" else clean(a)
    b_end = clean(b)
    b_mid = b_end if b[0].isupper() else b_end[0].lower() + b_end[1:]
    c = clean(c)
    c = c[:-1] if c.endswith(".") else c
    return "\n".join([f"{{R.}} {a} {{*}} {b_mid}\\", f"{{V.}} {c} {{*}} {b_mid}"])


def verse(segments, wanted=None):
    """A verse and its response (two lines)."""
    v, r = (clean(x) for x in lines_of(segments, wanted or [1, 2]))
    return f"<div>{{V.}} {v}\\</div>\n<div>{{R.}} {r}\\\\</div>"


def intercessions(entry):
    """Intercessions written for this repository: an introduction, the response, petitions of two
    halves (the second half after a dash), and an optional last petition."""
    out = [f"{entry['intro']}\\", f"//{entry['response']}//\\\\"]
    for petition in entry["petitions"]:
        first, second = (x.strip() for x in petition.split("|"))
        out += ["", f"{first}\\", f"{{**-**}} {second}\\\\"]
    return "\n".join(out)


def entry_ref(entry):
    """(reference entry for generate_psalter.select, chosen lines)"""
    if isinstance(entry, dict):
        lines = entry.get("lines")
        if isinstance(lines, str):
            a, _, b = lines.partition("-")
            lines = list(range(int(a), int(b or a) + 1))
        return entry, lines
    return entry, None
