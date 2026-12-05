# Contributing

- Add texts only from sources that allow it. Add each new source to [sources.yaml](sources.yaml)
  in the same pull request and name it in the header of every text file that uses it
  (`source: <id>`, or a list of ids); see [SOURCES.md](SOURCES.md).
- Never copy texts from copyrighted editions (for example official translations of the Liturgy
  of the Hours) unless their licence allows it.
- The file format is described in the app repository: [docs/TEXT_FORMAT.md](https://github.com/buliasz/liturgia-horarum-app/blob/main/docs/TEXT_FORMAT.md).
- Places: a celebration for a country, diocese, town, church or order names an area id in `place`.
  Each area in `places/areas.yaml` lists the dioceses (`dioceses` for the whole diocese, `local-in` for a
  local celebration) or congregations it belongs to, so the app knows who sees it.
- Run the validation before opening a pull request (see [README.md](README.md)). CI runs it too.
- By contributing you agree that your contribution is licensed under CC BY-SA 4.0.
