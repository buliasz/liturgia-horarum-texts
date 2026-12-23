# SPDX-FileCopyrightText: 2026 Bartlomiej Uliasz
# SPDX-License-Identifier: CC-BY-SA-4.0
"""The seasons of the open texts (Advent, Christmas, Lent, Easter): the files of the season keys
(seasons/<key>/…), the celebrations of the seasons (sanctorale/<MM>/…) and rules.yaml, from the plans
seasons/advent-christmas.yaml, … (see the comments there). Called by generate_psalter.build, which
gives the Bible, the Fathers and the psalter it has made.

A season file is written for every psalter week and weekday its key has in the calendar
(calendar_keys.py): `day-<d>.md` when the key has one psalter week, `week-<p>-day-<d>.md` otherwise.
Each file has the propers of the season (hymns, invitatory antiphon, readings, responsories, antiphons
of the gospel canticles, intercessions, prayer); the psalms are those of the psalter, except in the
solemnities and feasts (`psalmody: sunday`: the psalms of Sunday of week 1, and Minor Hours of Sunday).

The Commons of the saints named in `commons` of seasons/saints.yaml are written to commons/, and a celebration
refers to them (`@common <id> <number>`) wherever its text is the same.
"""
import os
import re

import yaml

import calendar_keys
import propers

PLANS = ["seasons/advent-christmas.yaml", "seasons/lent.yaml", "seasons/easter.yaml", "seasons/ordinary.yaml",
         "seasons/saints.yaml"]
HOURS = ["invitatory", "office-of-readings", "morning-prayer", "terce", "sext", "none", "evening-prayer", "night-prayer"]
DAY_HOURS = HOURS[:6]
SHORT_HOURS = ["morning-prayer", "terce", "sext", "none", "evening-prayer"]
BIBLE = "world-english-bible-catholic"
CHOSEN = "written-for-this-repository"
TRANSLATED = "translations-from-the-latin"
INDEX_LONG = "catholic-resources-office-of-readings"
INDEX_SHORT = "catholic-resources-short-readings"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def load(root, path):
    return yaml.safe_load(open(os.path.join(root, path), encoding="utf-8"))


def hour_fields(text):
    """{hour: [(field, value)]} of a generated Markdown file."""
    out, hour = {}, None
    for block in re.split(r"\n(?=#{1,2} )", text.split("\n---\n", 1)[1]):
        block = block.strip("\n")
        if block.startswith("# "):
            hour = block[2:].strip()
            out[hour] = []
        elif block.startswith("## ") and hour:
            name, _, value = block[3:].partition("\n")
            out[hour].append((name.strip(), value))
    return out


def with_alleluia(text):
    """An antiphon in Eastertide, exactly as the app writes it (withAlleluia in LiturgyService.kt; the word is
    the label rubric.alleluia)."""
    if "allelu" in text.lower():
        return text
    body, stop, tail = re.fullmatch(r"(.*?)([.!?;:,]?)(\s*)", text, re.S).groups()
    return f"{body}, alleluia{'.' if stop in ('', ',', ';', ':') else stop}{tail}"


class Builder:
    def __init__(self, g, root, books, usfm_dir, texts_dir, log, files):
        self.g, self.root, self.books, self.usfm_dir, self.texts_dir, self.log = g, root, books, usfm_dir, texts_dir, log
        self.files = files
        self.collects = load(root, "seasons/collects.yaml")
        self.intercessions = load(root, "seasons/intercessions.yaml")
        self.hymns = dict(load(root, "psalter/hymns.yaml"))
        self.hymns.update(load(root, "seasons/hymns.yaml"))
        fathers = load(root, "seasons/fathers.yaml")
        self.works = dict(fathers.get("works", {}))
        self.chapters = g.load_fathers(os.path.join(texts_dir, "fathers.txt"))
        self.occurrences = calendar_keys.occurrences()
        sunday = hour_fields(files["psalter/week-1/day-0.md"])
        saturday = hour_fields(files["psalter/week-1/day-6.md"])
        psalms = lambda fields: [(n, v) for n, v in fields if n.startswith("psalm_")]
        self.sunday_psalms = {h: psalms(sunday.get(h, [])) for h in ("office-of-readings", "morning-prayer", "evening-prayer")}
        self.sunday_psalms["evening-prayer-1"] = psalms(saturday.get("evening-prayer", []))
        self.rules = []
        self.seasons = {}
        self.alleluia = False
        self.saint = None  # the name said in a prayer of a Common ({name})
        self.credits = {}  # field as written → the sources of its text
        self.commons = {}  # Common of the plan → (its id, {hour: [fields]})

    # --- texts ---------------------------------------------------------------------------------------

    def credited(self, sources, make):
        """The fields `make(sources)` gives; their sources are also kept field by field (credits)."""
        own = set()
        fields = make(own)
        for field in fields:
            self.credits[field] = own
        sources.update(own)
        return fields

    def segments(self, entry):
        e, lines = propers.entry_ref(entry)
        return self.g.select(e, self.books, self.usfm_dir, self.log)[2], lines

    def antiphon(self, entry, sources):
        """An antiphon; in Eastertide (`alleluia` of the season) it ends with Alleluia."""
        if "antiphon" in entry:
            sources.add(TRANSLATED)
            text = self.collects["antiphons"][entry["antiphon"]]["text"]
        else:
            sources.update([BIBLE, CHOSEN])
            text = propers.quote(*self.segments(entry))
        return f"{text} Alleluia." if self.alleluia and not text.endswith("lleluia.") else text

    def short_reading(self, ref, sources):
        """A short reading: a part of a verse given by a letter is read whole where WEBC does not divide
        the verse into lines."""
        ref = re.sub(r"\s*\(.*?\)", "", str(ref))
        chunks = []
        try:
            _, shown, segs = self.g.select(ref, self.books, self.usfm_dir, self.log, reading=True, chunks=chunks)
        except SystemExit:
            chunks = []
            whole = re.sub(r"(\d)[a-c]\b", r"\1", ref)
            _, _, segs = self.g.select(whole, self.books, self.usfm_dir, self.log, reading=True, chunks=chunks)
            shown = ref
        sources.update([BIBLE, INDEX_SHORT])
        return [f"## reading_address\n{shown}", f"## reading\n{self.g.reading_text(segs, chunks)}"]

    def prayer(self, collect_id, sources):
        sources.add(TRANSLATED)
        c = self.collects["collects"][collect_id]
        text = c["text"]
        if "{name}" in text:
            if not self.saint:
                raise SystemExit(f"{collect_id}: the prayer of a Common needs the name of the saint")
            text = text.replace("{name}", self.saint)
        return f"{text} {self.collects['endings'][c['ending']]}"

    def hymn(self, hymn_id, sources):
        h = self.hymns[hymn_id]
        sources.add(h["source"])
        return h["text"].rstrip()

    def readable(self, ref):
        """A reference as given, or without the letters of its parts where WEBC does not divide those
        verses into lines (the verse is read whole)."""
        try:
            self.g.select(ref, self.books, self.usfm_dir, [], reading=True, chunks=[])
            return ref
        except SystemExit:
            return re.sub(r"(\d)[a-c]\b", r"\1", ref)

    def readings(self, spec, sources):
        first = spec["first"]
        first = [self.readable(r) for r in first] if isinstance(first, list) else self.readable(first)
        fields, source = self.g.office_of_readings(first, spec.get("second"), self.works, self.chapters,
                                                   self.texts_dir, self.books, self.usfm_dir, self.log)
        sources.update(source)
        sources.add(INDEX_LONG)
        return fields

    def reading_responsories(self, season, spec, weekday, sources):
        sources.update([BIBLE, CHOSEN])
        chosen = spec.get("responsories") or [season["oor-responsories"][n][weekday % len(season["oor-responsories"][n])]
                                              for n in (1, 2)]
        return [f"## big_reading_{n}.responsory\n{propers.reading_responsory(*self.segments(e))}"
                for n, e in enumerate(chosen, 1)]

    # --- plans ---------------------------------------------------------------------------------------

    def season(self, plan, name):
        """A season of this plan or of a plan read before."""
        s = dict(self.seasons[name])
        if "like" in s:
            base = self.season(plan, s.pop("like"))
            base.update(s)
            s = base
        return s

    def short_readings(self, season, *choices):
        """The short readings of the hours: the first choice given (a table of the season by its name or
        weekday, or the readings themselves)."""
        for choice in choices:
            if choice is None:
                continue
            if isinstance(choice, dict):
                return choice
            return season["short-readings"][choice]
        return {}

    def day(self, season, spec, collect, readings, weekday, daytime, evening, first_vespers, psalmody, hymns=None):
        """{hour: [fields]} and the sources of one day (or of its daytime or evening part)."""
        sources, out = set(), {}
        self.alleluia = season.get("alleluia", False)
        hymns = dict(season["hymns"], **(hymns or {}))
        collects = collect if isinstance(collect, dict) else {"default": collect}
        credited = lambda make: self.credited(sources, make)
        hymn = lambda hour: credited(lambda s: [f"## hymn\n{self.hymn(hymns[hour], s)}"])

        def psalms(hour):
            fields = [f"## {n}\n{v}" for n, v in self.sunday_psalms[hour]]
            self.credits.update((field, {BIBLE}) for field in fields)
            return fields

        prayer = lambda hour: credited(lambda s: [f"## prayer\n{self.prayer(collects.get(hour, collects['default']), s)}"])
        if daytime:
            out["invitatory"] = credited(lambda s: [f"## antiphon\n{self.antiphon(season['invitatory'], s)}"])
            oor = hymn("office-of-readings")
            if psalmody:
                oor += psalms("office-of-readings")
            oor += credited(lambda s: self.readings(spec, s))
            oor += credited(lambda s: self.reading_responsories(season, spec, weekday or 0, s))
            oor += prayer("office-of-readings")
            out["office-of-readings"] = oor
            mp = hymn("morning-prayer")
            if psalmody:
                mp += psalms("morning-prayer")
            mp += credited(lambda s: self.short_reading(readings["morning-prayer"], s))
            mp += self.propers("morning-prayer", season, spec.get("morning-prayer"), weekday, sources)
            mp += prayer("morning-prayer")
            out["morning-prayer"] = mp
            for hour in ("terce", "sext", "none"):
                out[hour] = credited(lambda s: self.short_reading(readings[hour], s)) + prayer(hour)
        if evening:
            ep = hymn("evening-prayer")
            if psalmody:
                ep += psalms("evening-prayer-1" if first_vespers else "evening-prayer")
            ep += credited(lambda s: self.short_reading(evening["reading"], s))
            ep += self.propers("evening-prayer", season, evening.get("antiphon"), weekday, sources)
            ep += credited(lambda s: [f"## prayer\n{self.prayer(evening.get('collect') or collects['default'], s)}"])
            out["evening-prayer"] = ep
        return out, sources

    def propers(self, hour, season, antiphon, weekday, sources):
        def responsory(s):
            s.update([BIBLE, CHOSEN])
            return [f"## responsory\n{propers.responsory(*self.segments(season['responsories'][hour]))}"]

        def canticle_antiphons(s):
            text = self.antiphon(antiphon, s)
            return [f"## opening_canticle_antiphon\n{text}", f"## closing_canticle_antiphon\n{text}"]

        def intercessions(s):
            s.add(CHOSEN)
            sets = season["intercessions"][hour]
            return ["## intercessions\n" + propers.intercessions(self.intercessions[sets[(weekday or 0) % len(sets)]])]

        return self.credited(sources, responsory) + (self.credited(sources, canticle_antiphons) if antiphon else []) \
            + self.credited(sources, intercessions)

    # --- Commons of the saints -----------------------------------------------------------------------

    def common_files(self, plan):
        """commons/: the Commons of `commons` of the plan, in its order, with the parts a celebration may
        take from a Common. In Eastertide they differ by the alleluia of the antiphons only."""
        for order, (name, common) in enumerate(plan["saints"]["commons"].items(), 1):
            season = self.season(plan, name)
            readings = season["short-readings"]["feast"]
            sources, hours = set(), {}
            hymn = lambda hour: self.credited(sources, lambda s: [f"## hymn\n{self.hymn(season['hymns'][hour], s)}"])
            hours["invitatory"] = self.credited(sources, lambda s: [f"## antiphon\n{self.antiphon(season['invitatory'], s)}"])
            hours["office-of-readings"] = hymn("office-of-readings")
            for hour in ("morning-prayer", "evening-prayer"):
                hours[hour] = hymn(hour) + self.credited(sources, lambda s: self.short_reading(readings[hour], s)) \
                    + self.propers(hour, season, season["antiphons"][hour], 0, sources)
            self.commons[name] = common["id"], hours
            path = f"commons/{order:02d}-{common['id']}"
            self.write(f"{path}.md", [("common", common["id"]), ("name", common["name"]), ("order", order)], hours, sources)
            easter, sources = {}, set()
            for hour, fields in hours.items():
                for field in fields:
                    title, _, text = field.partition("\n")
                    if title.endswith("antiphon"):
                        easter.setdefault(hour, []).append(f"{title}\n{with_alleluia(text)}")
                        sources |= self.credits[field]
            self.write(f"{path}-easter.md", [("common", common["id"]), ("season", "easter")], easter, sources)

    def refer(self, name, hours):
        """The hours of a celebration with references in place of the texts that are the same in its Common `name`;
        the id of the Common (None without a reference) and the sources of the texts that stay. The same text
        of the year is also the same in Eastertide: the app adds the alleluia as with_alleluia does."""
        common, texts = self.commons[name]
        out, used, sources = {}, None, set()
        for hour, fields in hours.items():
            out[hour] = []
            for field in fields:
                if field in texts.get(hour, []):
                    used = common
                    field = f"{field.partition(chr(10))[0]}\n@common {common} 1"
                else:
                    sources |= self.credits[field]
                out[hour].append(field)
        return out, used, sources

    # --- files ---------------------------------------------------------------------------------------

    def write(self, path, meta, hours, sources):
        body = [self.g.front_matter(meta + [("source", sorted(sources))])]
        for hour in HOURS:
            if hour in hours:
                body.append(f"# {hour}")
                body.extend(hours[hour])
        self.files[path] = "\n\n".join(body) + "\n"

    def season_keys(self, plan):
        for key, k in plan.get("keys", {}).items():
            seen = sorted(self.occurrences[key])
            weeks = sorted({p for p, _, _ in seen})
            for p in weeks:
                for weekday in range(7):
                    daytime = (p, weekday, False) in seen
                    evening_seen = (p, weekday, True) in seen
                    if not daytime and not evening_seen:
                        continue
                    spec = k["days"].get(weekday)
                    if spec is None:
                        raise SystemExit(f"{key}: no texts for weekday {weekday}")
                    season = self.season(plan, spec.get("season", k["season"]))
                    sunday_key = "sunday" in key or key == "baptism-of-the-lord"
                    first_vespers = weekday == 6 and (sunday_key or "evening-short-reading" in spec)
                    readings = self.short_readings(season, spec.get("short-readings"), k.get("short-readings"), weekday)
                    evening = None
                    if evening_seen:
                        if first_vespers:
                            sunday_readings = self.short_readings(season, k["days"][0].get("short-readings"),
                                                                  k.get("short-readings"), 0)
                            reading = spec.get("evening-short-reading") or sunday_readings.get("evening-prayer-1") \
                                or season["short-readings"].get(0, {}).get("evening-prayer-1")
                            if not reading:
                                raise SystemExit(f"{key}: no short reading of Evening Prayer I")
                        else:
                            reading = readings["evening-prayer"]
                        evening = {"reading": reading, "antiphon": spec.get("evening-prayer"),
                                   "collect": spec.get("evening-collect")}
                    collect = spec.get("collect", k["collect"])
                    hours, sources = self.day(season, spec, collect, readings, weekday, daytime and "first" in spec,
                                              evening, first_vespers,
                                              psalmody=spec.get("psalmody", k.get("psalmody")) == "sunday")
                    if daytime and "first" not in spec:
                        raise SystemExit(f"{key}: no readings for weekday {weekday}")
                    if p == "":
                        hours = self.with_psalter(hours, sources, k, weekday, daytime, evening_seen)
                    name = f"day-{weekday}.md" if len(weeks) == 1 else f"week-{p}-day-{weekday}.md"
                    meta = [("season-week", key), ("psalter-week", p or '""'), ("weekday", weekday)]
                    self.write(f"seasons/{key}/{name}", meta, hours, sources)

    def with_psalter(self, hours, sources, k, weekday, daytime, evening):
        """The days without a psalter week (the Paschal Triduum, Easter Sunday, Pentecost: the app does not
        fall back on the psalter there): what the season does not give is taken from the psalter day
        `psalter` names for the weekday ("<week>-<day>"), Night Prayer from the psalter day `night-prayer`
        names (in week 1)."""
        def merge(base, own):
            own = {f[3:].partition("\n")[0]: f for f in own}
            out = [own.pop(n) if n in own else f"## {n}\n{v}" for n, v in base]
            return out + list(own.values())

        def psalter_day(week, day):
            text = self.files[f"psalter/week-{week}/day-{day}.md"]
            sources.update(yaml.safe_load(text.split("\n---\n", 1)[0].lstrip("-\n"))["source"])
            return hour_fields(text)

        week, day = str(k["psalter"][weekday]).split("-")
        base = psalter_day(week, day)
        wanted = (DAY_HOURS if daytime else []) + (["evening-prayer"] if evening else [])
        out = {hour: merge(base.get(hour, []), hours.get(hour, [])) for hour in wanted}
        if evening:
            out["night-prayer"] = merge(psalter_day(1, k["night-prayer"][weekday])["night-prayer"], [])
        return out

    def write_celebration(self, path, meta, hours, sources, c):
        """The file of the celebration `c`, with references to its Common (`common`) if that is in commons/."""
        if c.get("common") in self.commons:
            hours, common, kept = self.refer(c["common"], hours)
            if common:
                meta, sources = meta + [("commons", [common])], kept
        self.write(path, meta, hours, sources)

    def celebrations(self, plan):
        for c in plan.get("celebrations", []):
            season = self.season(plan, c["season"])
            self.saint = c.get("saint")
            month, day = (int(x) for x in c["date"].split("-"))
            slug = re.sub(r"[^a-z0-9]+", "-", c["name"].lower()).strip("-")
            rank = c.get("rank", "")
            psalmody = c.get("psalmody") == "sunday" or rank in ("solemnity", "feast")
            readings = self.short_readings(season, c.get("short-readings"))
            wanted = c.get("hours", HOURS[:7])
            evening = None
            if "evening-prayer" in wanted:
                evening = {"reading": c.get("evening-short-reading") or readings["evening-prayer"], "antiphon": c.get("evening-prayer"),
                           "collect": c.get("evening-collect")}
            hours, sources = self.day(season, c, c["collect"], readings, day % 7, True, evening, False, psalmody,
                                      c.get("hymns"))
            hours = {h: f for h, f in hours.items() if h in wanted}
            if c.get("memorial"):  # the first reading is that of the weekday
                hours["office-of-readings"] = [f for f in hours["office-of-readings"]
                                               if not f.startswith("## big_reading_1.")]
            meta = [("date", f'"{c["date"]}"'), ("order", c.get("order", 1)), ("name", c["name"]), ("rank", rank or '""')]
            self.write_celebration(f"sanctorale/{month:02d}/{c['date']}-{slug}.md", meta, hours, sources, c)
            if c.get("rule"):
                # replaces-feria is looked up by the name alone
                rule = {"name": c["name"], "rule": c["rule"]} if c["rule"] == "replaces-feria" else \
                    {"name": c["name"], "date": c["date"], "rule": c["rule"]}
                if "arg" in c:
                    rule["arg"] = c["arg"]
                self.rules.append(rule)
            if psalmody and rank == "solemnity":
                self.rules.append({"name": c["name"], "date": c["date"], "rule": "minor-hours-sunday-psalms"})
            if "eve" in c:
                eve = c["eve"]
                d = calendar_keys.date(2001, month, day) - calendar_keys.timedelta(days=1)  # not a leap year
                eve_date = f"{d.month:02d}-{d.day:02d}"
                if c.get("rule") == "easter-offset":
                    self.rules.append({"name": c["name"], "date": eve_date, "rule": "easter-offset",
                                       "arg": str(int(c["arg"]) - 1)})
                hours, sources = self.day(season, c, c["collect"], readings, day % 7, False,
                                          {"reading": eve["short-reading"], "antiphon": eve.get("evening-prayer"),
                                           "collect": None}, True, psalmody, c.get("hymns"))
                meta = [("date", f'"{eve_date}"'), ("order", c.get("order", 1)), ("name", c["name"]), ("rank", rank)]
                self.write_celebration(f"sanctorale/{d.month:02d}/{eve_date}-{slug}.md", meta, hours, sources, c)

    def saints(self, plan):
        """The Proper of Saints (`saints` of seasons/saints.yaml): each celebration of `calendar` takes from
        its Common (`common`, or the season `season`) what it does not give: the first reading of the Office
        of Readings, the short readings (`feast` of the Common), the antiphons of the gospel canticles and,
        in turn, a second reading of `readings` of the Common. The solemnities and feasts (and `full`) are
        whole offices; a memorial gives the invitatory, the Office of Readings without its first reading,
        Morning and Evening Prayer. `order` follows the order of the calendar on each date."""
        s = plan.get("saints")
        if not s:
            return
        turn, order, out = {}, {}, []
        for e in s["calendar"]:
            c = dict(e)
            season = self.season(plan, c.setdefault("season", c["common"]))
            if "first" not in c:
                c["first"] = season["first"]
            if "second" not in c:
                pool = s["readings"][c["common"]]
                n = turn.get(c["common"], 0)
                turn[c["common"]] = n + 1
                c["second"] = pool[n % len(pool)]
            c["short-readings"] = dict(season["short-readings"].get("feast", {}), **c.get("short-readings", {}))
            for hour in ("morning-prayer", "evening-prayer"):
                if hour not in c:
                    c[hour] = season["antiphons"][hour]
            order[c["date"]] = c["order"] = order.get(c["date"], 0) + 1
            if c["rank"] not in ("solemnity", "feast") and not c.pop("full", False):
                c["memorial"] = True
                c["hours"] = ["invitatory", "office-of-readings", "morning-prayer", "evening-prayer"]
            out.append(c)
        self.celebrations({"celebrations": out})

    def ordinary(self, plan):
        """Ordinary Time (`ordinary` of seasons/ordinary.yaml): the files of the Office of Readings written by
        generate_psalter get the responsories and the prayer of the week, said also at the other hours;
        each Sunday gets Evening Prayer I (its prayer) under weekday 6."""
        o = plan["ordinary"]
        for path in sorted(self.files):
            m = re.fullmatch(r"seasons/(ordinary-(?:week|sunday)-(\d+))/day-(\d)\.md", path)
            if not m or m.group(1) in plan["keys"]:
                continue
            week, weekday = int(m.group(2)), int(m.group(3))
            head = yaml.safe_load(self.files[path].split("\n---\n", 1)[0].lstrip("-\n"))
            sources = set(head["source"])
            hours = {h: [f"## {n}\n{v}" for n, v in f] for h, f in hour_fields(self.files[path]).items()}
            season = {"oor-responsories": o["oor-responsories"]["odd" if week % 2 else "even"]}
            prayer = f"## prayer\n{self.prayer(o['collects'][week], sources)}"
            hours["office-of-readings"] += self.reading_responsories(season, {}, weekday, sources) + [prayer]
            for hour in SHORT_HOURS:
                hours[hour] = [prayer]
            meta = [("season-week", head["season-week"]), ("psalter-week", head["psalter-week"]), ("weekday", weekday)]
            self.write(path, meta, hours, sources)
        for key, seen in self.occurrences.items():
            m = re.fullmatch(r"ordinary-sunday-(\d+)", key)
            if not m or key in plan["keys"]:
                continue
            for p, weekday, evening in seen:
                if weekday == 6 and evening:
                    sources = set()
                    hours = {"evening-prayer": [f"## prayer\n{self.prayer(o['collects'][int(m.group(1))], sources)}"]}
                    meta = [("season-week", key), ("psalter-week", p), ("weekday", 6)]
                    self.write(f"seasons/{key}/day-6.md", meta, hours, sources)

    def rules_file(self):
        header = ("# Calendar rules (docs/TEXT_FORMAT.md of the app), written by tools/seasons.py from the plans\n"
                  "# of the seasons (seasons/advent-christmas.yaml, …). Do not edit by hand.\n")
        self.files["rules.yaml"] = header + yaml.safe_dump(self.rules, allow_unicode=True, sort_keys=False, width=1000)


def build(g, root, books, usfm_dir, texts_dir, log, files):
    b = Builder(g, root, books, usfm_dir, texts_dir, log, files)
    saints = load(root, "seasons/saints.yaml")
    b.seasons.update(saints["seasons"])
    b.common_files(saints)  # before the celebrations, which refer to them
    for path in PLANS:
        plan = load(root, path)
        b.works.update(plan.get("works", {}))
        b.seasons.update(plan.get("seasons", {}))
        b.season_keys(plan)
        b.celebrations(plan)
        b.saints(plan)
        if "ordinary" in plan:
            b.ordinary(plan)
    b.rules_file()
