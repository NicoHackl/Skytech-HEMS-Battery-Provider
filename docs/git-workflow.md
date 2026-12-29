# Git-Workflow

> Die Grundregel — Commit und Push ausschließlich im Arbeitsbranch `dev/dev`, nie direkt auf
> `dev/main` oder `main` — steht in [`AGENTS.md`](../AGENTS.md) (eiserne Regel 1). Hier steht der
> ausführliche Ablauf.

## Branch-Modell

| Branch | Zweck |
|---|---|
| `main` | Freigegebener Stand. **Kein direkter Commit** — nur der Repo-Besitzer übernimmt dorthin. |
| `dev/main` | Mit allen Tests grün geprüfter Stand. Dorthin schiebt nur Skytech X. |
| `dev/dev` | Arbeitsbranch für KI-Agenten und laufende Entwicklung. Hier wird committet; der Stand kann rot sein. |

```text
dev/dev ──push──▶ Skytech X: alle Tests grün? ──ja──▶ dev/main ──Freigabe──▶ main
                                                      (automatisch)        (Repo-Besitzer)
```

## Prüfung und Freigabe

GitHub Actions entscheidet nichts: Die Prüfung läuft auf dem Server von Skytech X und verbraucht kein
Kontingent.

1. Push auf `dev/dev`. Skytech X bemerkt neue Stände selbst, spätestens nach 15 Minuten; sofort
   geht es mit „Jetzt prüfen“ in Skytech X.
2. Skytech X führt `bash scripts/check.sh` aus — dieselbe Prüfung wie lokal (eiserne Regel 15,
   [test-strategie.md](test-strategie.md)).
3. Grün → der Stand kommt per Fast-Forward nach `dev/main`. Rot → `dev/main` bleibt stehen, der
   Repo-Besitzer bekommt eine Meldung, und der Fehler wird im Arbeitsbranch behoben.
4. **Der Repo-Besitzer gibt frei:** mit „Nach main übernehmen“ in Skytech X oder mit einem Merge von
   `dev/main` auf GitHub. Ein Agent tut das nie. Es entsteht ein **Merge-Commit** — nicht Squash, nicht
   Rebase —, damit die Historie des zweiten Elternteils erhalten bleibt (ein Release-Job liest daraus,
   was neu ist).
5. Danach zieht Skytech X `dev/dev` und `dev/main` auf den Stand von `main` nach, auch wenn ein
   Release-Job dort die Version erhöht hat. Lokale Klone holen den Stand mit `git pull --ff-only`.

### Eigener Inhalt auf main

Hat `main` Inhalte, die im Arbeitsbranch fehlen (Version, Changelog, Dependabot), prüft Skytech X das
zusammengeführte Ergebnis und übernimmt es bei Grün nach `dev/dev` und `dev/main`. Bei einem
Konflikt passiert nichts: `main` im Arbeitsbranch mergen, den Konflikt dort lösen, pushen; nie rebasen.
Von `main` gestempelte Werte (Version) bleiben dabei, wie `main` sie hat.

**Vorbeugen:** Zeilen neben Werten, die ein Release-Job ändert (z. B. Kommentare direkt über
`version:`), im Arbeitsbranch möglichst nicht anfassen.

### Workflows auf GitHub

`hacs.yml` und `hassfest.yml` bleiben: Beide Prüfungen gibt es nur auf GitHub, und in öffentlichen Repos
kosten sie nichts. Über `dev/main` entscheidet allein die Prüfung durch Skytech X.

## Commit-Format

[Conventional Commits](https://www.conventionalcommits.org/), Betreffzeile deutsch, max. 72 Zeichen:

```text
<typ>(<bereich>): <was sich ändert, Imperativ>

<optionaler Rumpf: warum, nicht was>
```

Typen: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `build`, `ci`.

```text
feat(planer): Vorschlagswerte je Gerät berechnen
fix(api): Zeitzone bei Tageswechsel korrigiert
docs(architektur): Datenfluss aktualisiert
```

Der Rumpf ist nur nötig, wenn das „warum" nicht aus der Betreffzeile hervorgeht.

## Ablauf je Arbeitspaket

1. Auf `dev/dev` wechseln — existiert er weder lokal noch remote, wird er neu angelegt:
   `git checkout dev/dev 2>/dev/null || git checkout -b dev/dev`
2. Existiert der Branch bereits, aktuellen Stand holen: `git pull --rebase`
3. Ändern und die vollständige Prüfung `bash scripts/check.sh` (Installation, Linting, Tests) grün
   bekommen
4. [CHANGELOG.md](../CHANGELOG.md) ergänzen
5. Betroffene `docs/`-Dateien aktualisieren
6. `git add` gezielt — **nie** `git add -A` ohne vorherige Prüfung von `git status`
7. Committen und pushen auf `dev/dev` — beim allerersten Push auf einen neuen Branch
   `git push -u origin dev/dev`, danach reicht `git push`

Ein Commit bildet **eine** abgeschlossene Änderung ab. Sammelcommits über mehrere unabhängige
Themen sind nicht zulässig — sie machen ein späteres `git revert` unmöglich.

## Versionierung

[Semantic Versioning](https://semver.org/lang/de/): `MAJOR.MINOR.PATCH`

| Teil | Wann erhöhen |
|---|---|
| `PATCH` | Fehlerbehebung, keine Schnittstellenänderung |
| `MINOR` | Neue Funktion, abwärtskompatibel |
| `MAJOR` | Bricht bestehende Schnittstellen oder Datenformate |

Versionsstand wird gepflegt in: `custom_components/battery_bridge/manifest.json` (Feld `version`)

## Release

1. Version in `custom_components/battery_bridge/manifest.json` (Feld `version`) anheben
2. `CHANGELOG.md`: Abschnitt `Unveröffentlicht` in die neue Versionsnummer mit Datum umbenennen
3. Commit `chore(release): Version X.Y.Z`
4. Tag setzen: `git tag -a vX.Y.Z -m "Version X.Y.Z"` und pushen: `git push --tags`

## Was nie passiert

- Kein `git push --force` auf gemeinsam genutzte Branches
- Kein Commit direkt auf `main`
- Keine Secrets im Commit — vor dem Commit `git diff --staged` prüfen
- Keine generierten Artefakte (`dist/`, `node_modules/`, `.venv/`, Caches) im Repo
