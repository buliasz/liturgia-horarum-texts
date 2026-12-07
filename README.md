# Breviary Prayer Book (open texts)

Openly licensed Catholic texts in English, arranged like the Liturgy of the Hours, for the
[Liturgia Horarum](https://github.com/buliasz/liturgia-horarum-app) app, in the source format
(Markdown + YAML).

**Not the official Liturgy of the Hours.** For licensing reasons these texts are not the official
Liturgy of the Hours of the Church: they are a prayer book of Catholic texts arranged like the breviary
— public-domain texts, free translations and texts written for this repository. They are also an example
of how to prepare a repository of the official texts for the app. Conferences of bishops and religious
organizations are welcome to extend this common repository, if the licence of their texts allows it, or to
publish their texts in a private repository shared with the users by QR codes
([how to](https://github.com/buliasz/liturgia-horarum-app/blob/main/docs/TEXT_REPOSITORY.md)).

**Status: preview.** The repository gives a complete prayer for every hour of every day of the year:
the four-week psalter, the seasons (Advent, Christmas, Lent, Holy Week, Easter, Ordinary Time) and the
celebrations of the General Roman Calendar with the Commons of the saints. Where no free text of an
hour exists, a free text is repeated or a text was written for this repository; the CI checks that no
hour of the years 2026-2030 is incomplete. Texts are added only from sources whose licence allows it —
see [SOURCES.md](SOURCES.md).

**A template for your own texts.** Publishers, conferences of bishops, dioceses and congregations can
start a text repository of their own (public or private, shared with the users by a QR code) from this one:
see [Starting a text repository of your own](https://github.com/buliasz/liturgia-horarum-app/blob/main/docs/TEXT_REPOSITORY.md)
and the [text format](https://github.com/buliasz/liturgia-horarum-app/blob/main/docs/TEXT_FORMAT.md).

## Using the texts in the app

In the app open **Settings → Text source** and add the repository `buliasz/liturgia-horarum-texts`
(type it, or open `liturgiahorarum://source?repo=buliasz/liturgia-horarum-texts`). The app
downloads the newest package from GitHub Releases and checks for updates once a day.

## Building a package

In a checkout of the app repository:

```bash
./gradlew :content-tool:installDist
tools/content-tool/build/install/content-tool/bin/content-tool validate ../liturgia-horarum-texts
tools/content-tool/build/install/content-tool/bin/content-tool build ../liturgia-horarum-texts package.zip --version 2026.12.05
```

Every push runs the validation in CI. A tag `vYYYY.MM.DD` builds `package.zip` and publishes it
in GitHub Releases.

## Licence

The texts are licensed under [CC BY-SA 4.0](LICENSE) unless [SOURCES.md](SOURCES.md) says
otherwise for a file. The app code is licensed separately (GPL-3.0).
