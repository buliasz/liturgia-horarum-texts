# Sources

Every text in this repository must come from a source that allows publishing it under
CC BY-SA 4.0 (or a compatible licence), or be written for this repository.

Sources are listed in [sources.yaml](sources.yaml) (id, title, author, licence, link, notes), and every
text file names its sources in its header: `source: <id>` or a list of ids. The validation (CI) rejects
a text file without a source or with an unknown id, so the origin of each text can be checked.

| Files | Source | Licence |
|-------|--------|---------|
| `labels.yaml`, `places/*.yaml`, `manifest.yaml` | Written for this repository | CC BY-SA 4.0 |
| Psalms, canticles and other biblical texts (`source: world-english-bible-catholic`) | [World English Bible (Catholic)](https://ebible.org/find/details.php?id=eng-web-c), eBible.org; quoted without changes to the words (see `sources.yaml`) | Public domain |
| Order of the psalms in `psalter/` and `ordinary/psalms/` (`source: catholic-resources-psalter`) | Psalm and verse numbers from [The Four-Week Psalter](https://catholic-resources.org/LoH/Psalter-Hours.html), Felix Just, S.J. (facts only, no text) | — |
| Short readings in `psalter/` (`source: catholic-resources-short-readings`) | References from the [Index of Short Biblical Readings](https://catholic-resources.org/LoH/Short_Biblical_Readings_Index.html), Felix Just, S.J. (facts only, no text) | — |
| Biblical readings of the Office of Readings in `seasons/` (`source: catholic-resources-office-of-readings`) | References from [Office of Readings: Biblical Readings](https://catholic-resources.org/LoH/OfficeOfReadings-Biblical.html), Felix Just, S.J. (facts only, no text) | — |
| Second readings of the Office of Readings in `seasons/` from the Apostolic Fathers (`source: lightfoot-apostolic-fathers`) | J. B. Lightfoot and J. R. Harmer, [The Apostolic Fathers](https://ccel.org/ccel/lightfoot/fathers) (1891), the transcription of the Christian Classics Ethereal Library checked against [the 1891 edition](https://archive.org/details/a590752000clemuoft) | Public domain |
| Second readings of the Office of Readings in `seasons/` from other Fathers (`source: ante-nicene-fathers`, `nicene-post-nicene-fathers`) | The Ante-Nicene Fathers (1885–1896) and the Nicene and Post-Nicene Fathers (1886–1900), the plain texts of the [Christian Classics Ethereal Library](https://ccel.org/fathers); the sections and the sentences that the Liturgy of the Hours reads (see `sources.yaml`) | Public domain |
| Second readings of the Office of Readings in `seasons/` from the Morals of Gregory the Great (`source: library-of-the-fathers-moralia`) | Morals on the Book of Job, translated by J. Bliss (A Library of Fathers, 1844–1850), the sections the Liturgy of the Hours reads, transcribed in `seasons/moralia.yaml` from the scans of the print ([volume 1](https://archive.org/details/moralsonbookofjo01greguoft), [volume 3](https://archive.org/details/p1moralsonbookof03greguoft)) | Public domain |
| Second readings of the Office of Readings in `seasons/` from the Expositions on the Psalms of Augustine not in the abridged Nicene and Post-Nicene Fathers (`source: library-of-the-fathers-expositions`) | Expositions on the Book of Psalms (A Library of Fathers, 1847), the sections the Liturgy of the Hours reads, transcribed in `seasons/augustine-psalms.yaml` from the scans of the print ([volume 1](https://archive.org/details/expositionsonboo01auguuoft)) | Public domain |
| Second readings of the Office of Readings in `seasons/` from later spiritual writers (`source: imitation-of-christ-benham`, `catherine-dialogue-thorold`, `john-cross-canticle-lewis`) | The Imitation of Christ, translated by W. Benham ([Project Gutenberg #1653](https://www.gutenberg.org/ebooks/1653)); the Dialogue of Catherine of Siena, translated by A. Thorold, and the Spiritual Canticle of John of the Cross, translated by D. Lewis (1909), the plain texts of the [Christian Classics Ethereal Library](https://ccel.org/ccel/catherine/dialog) ([canticle](https://ccel.org/ccel/john_cross/canticle)) | Public domain |
| Second readings of the Office of Readings in `seasons/` transcribed in `seasons/transcriptions.yaml` (`source: teresa-way-of-perfection-stanbrook`, `bernard-song-of-songs-eales`, `library-of-the-fathers-ambrose-letters`, `macarius-homilies-mason`) | The sections the Liturgy of the Hours reads, transcribed from the scans of the print: Teresa of Jesus, [The Way of Perfection](https://archive.org/details/wayofperfection00tereuoft) (1919); Bernard, [Sermons on the Song of Songs](https://archive.org/details/LifeAndWorksOfSaintBernardV4), translated by S. J. Eales (1896); [The Letters of S. Ambrose](https://archive.org/details/lettersofsambros00ambrrich) (A Library of Fathers, 1881); [Fifty Spiritual Homilies](https://archive.org/details/fiftyspiritualho00pseuuoft) of Macarius, translated by A. J. Mason (1921) | Public domain |
| Hymns in `psalter/hymns.yaml` and `seasons/hymns.yaml` (`source: lyra-catholica-1849`) | Edward Caswall, [Lyra Catholica](https://archive.org/details/LyraCatholica) (1849), transcribed from the scan | Public domain |
| Prayers (collects) of the seasons, the saints and the Commons, and the "O" antiphons, `seasons/collects.yaml` (`source: translations-from-the-latin`) | Translated for this repository from the Latin of the Roman Missal and the Roman Breviary before 1962, as transcribed by the [Divinum Officium](https://www.divinumofficium.com/) project (see `sources.yaml`) | CC BY-SA 4.0 (translations) |
| Intercessions, the choice of the verses of the antiphons and responsories, and of the second readings of the Commons (`source: written-for-this-repository`) | Written for this repository; the biblical words quoted from the World English Bible (Catholic) | CC BY-SA 4.0 |
| Dates, ranks and names of the celebrations of the General Roman Calendar in `seasons/saints.yaml` | [romcal](https://github.com/romcal/romcal), the General Roman Calendar (facts and names only, no text of the Liturgy of the Hours) | MIT |
| Fixed texts in `ordinary/texts/` not quoted from the Bible (`source: traditional-english-prayers`) | Traditional English prayers (Our Father, Glory to the Father, Te Deum, Hail, Holy Queen…) and translations from the Latin made for this repository (see `sources.yaml`) | Public domain; CC BY-SA 4.0 (translations) |
| Hymn "Creator of the earth and sky" (`source: english-hymnal-1906`) | Charles Bigg, [The English Hymnal](https://archive.org/details/theenglishhymnal00milfuoft) (1906), hymn 49 | Public domain |
| Which hymn each hour sings (`source: liber-hymnarius-index`) | The first lines of the Latin hymns of the Liber Hymnarius, from an [index of its hymns](https://github.com/birdylanfern/Liber-Hymnarius) (facts only, no text) | — |

## Psalter

`psalter/week-<n>/day-<d>.md`, `ordinary/psalms/` and `seasons/ordinary-*/` are generated: `psalter/plan.yaml` lists
the hymns, psalms, canticles and short readings of each hour, `seasons/plan.yaml` the biblical readings of the Office
of Readings in Ordinary Time, `seasons/fathers.yaml` the second readings taken from the Fathers, and
`tools/generate_psalter.py` fills in the text of the World English Bible (Catholic), of Lightfoot's translation of the
Apostolic Fathers, of the Ante-Nicene and the Nicene and Post-Nicene Fathers (`tools/patristic.py` finds the sections),
of the Imitation of Christ, Catherine of Siena and John of the Cross, of the Morals of Gregory the Great, the
Expositions on the Psalms of Augustine and other works (transcribed in `seasons/moralia.yaml`,
`seasons/augustine-psalms.yaml` and `seasons/transcriptions.yaml`) and the hymns of `psalter/hymns.yaml`. Change the plans, the hymns or the generator, not the generated files:

```bash
python3 tools/generate_psalter.py <directory with the eng-web-c .usfm files> <directory with the CCEL texts>
```

The USFM files are in `eng-web-c_usfm.zip` on the [eBible.org page](https://ebible.org/find/details.php?id=eng-web-c);
The CCEL directory holds `fathers.txt`, the plain text of [The Apostolic Fathers](https://ccel.org/ccel/lightfoot/fathers)
from the Christian Classics Ethereal Library, and the plain texts of the volumes of the Ante-Nicene and the Nicene and
Post-Nicene Fathers named in `seasons/fathers.yaml` (`anf01.txt`, `npnf101.txt`, …) from the same library, and the
other plain texts that `seasons/fathers.yaml` names (`imitation-benham.txt` from Project Gutenberg, `catherine-dialog.txt`
and `john-cross-canticle.txt` from the same library).
`--check` reports generated files that differ from the plan.

The psalter has the hymns, psalms, canticles and short readings (those of Ordinary Time) only. The hymns
are 19th-century translations of the Latin hymns (see the header of `psalter/hymns.yaml`); where none was found,
an hour repeats a hymn of another week (see `psalter/plan.yaml`). The Office of Readings of Ordinary Time has
its biblical reading (`seasons/`) and, on 121 days, a second reading from the Fathers and other writers (40 from the Apostolic
Fathers, 64 from the Ante-Nicene and the Nicene and Post-Nicene Fathers, 9 from the Library of Fathers: 7 from the
Morals of Gregory the Great, 1 from Augustine's Expositions on the Psalms, 1 from the Letters of Ambrose; 3 from the
Imitation of Christ, 1 from Catherine of Siena, 1 from John of the Cross, 1 from Teresa of Jesus, 1 from Bernard, 1 from
Macarius).

## Seasons and saints

`seasons/<key>/…`, `sanctorale/`, `commons/` and `rules.yaml` are generated by `tools/seasons.py` (called by
`tools/generate_psalter.py`) from the plans `seasons/advent-christmas.yaml`, `seasons/lent.yaml`,
`seasons/easter.yaml`, `seasons/ordinary.yaml` and `seasons/saints.yaml`, with the hymns of `seasons/hymns.yaml`, the
prayers of `seasons/collects.yaml` and the intercessions of `seasons/intercessions.yaml`; the header of each plan says
where its texts come from. The memorials of the saints give their own parts only (the rest is that of the weekday);
the solemnities and feasts are whole offices. The Commons of the saints (`commons` of `seasons/saints.yaml`) are
generated in `commons/`: a celebration refers to them (`@common <id> <number>`) wherever it has the same text, and
names only the sources of the texts it keeps. Where no free text of an hour exists, a free text is repeated: for
example the Commons give the memorials of the saints their readings in turn.
