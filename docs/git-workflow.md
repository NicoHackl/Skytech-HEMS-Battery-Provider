# Git-Workflow

> Die Grundregel — Commit und Push ausschließlich im Arbeitsbranch `agent/main`, nie direkt auf
> `dev/main` oder `main` — steht in [`AGENTS.md`](../AGENTS.md) (eiserne Regel 1). Hier steht der
> ausführliche Ablauf.

## Branch-Modell

| Branch | Zweck |
|---|---|
| `main` | Freigegebener Stand. **Kein direkter Commit** — nur über den Pull Request `dev/main` → `main`, den ausschließlich der User als Merge-Commit freigibt. |
| `dev/main` | Geprüfter Zwischenstand. Wird nur von der CI bzw. dem [lokalen CI-Fallback](#lokaler-ci-fallback) per Fast-Forward aus `agent/main` befüllt — nie direkt committet. |
| `agent/main` | Arbeitsbranch für KI-Agenten und laufende Entwicklung. Hier wird committet. |
| `feature/<kurzname>` | Optional für größere, klar abgegrenzte Vorhaben |

```text
agent/main ──push──▶ CI: Tests grün? ──ja──▶ dev/main ──Pull Request──▶ main
                                             (Fast-Forward)          (Freigabe durch
                                                                      den User, Merge-Commit)
```

Die Richtung ist **einseitig**: von `agent/main` nach `dev/main`, nie zurück. Kein Agent merged
nach `main`.

> **Übergang:** Die CI-Zusammenführung `agent/main` → `dev/main` und der automatische Pull Request
> `dev/main` → `main` sind in diesem Repo **noch nicht eingerichtet** (eigener Auftrag, siehe D-023
> in [design-entscheidungen.md](design-entscheidungen.md)). Bis dahin wird `agent/main`
> **manuell auf Zuruf** nach `main` gemergt, nie automatisch durch einen Agenten, und der lokale
> CI-Fallback wird nicht verwendet.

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

1. Auf `agent/main` wechseln — existiert er weder lokal noch remote, wird er neu angelegt:
   `git checkout agent/main 2>/dev/null || git checkout -b agent/main`
2. Existiert der Branch bereits, aktuellen Stand holen: `git pull --rebase`
3. Ändern und die vollständige Prüfung `bash scripts/check.sh` (Installation, Linting, Tests) grün
   bekommen
4. [CHANGELOG.md](../CHANGELOG.md) ergänzen
5. Betroffene `docs/`-Dateien aktualisieren
6. `git add` gezielt — **nie** `git add -A` ohne vorherige Prüfung von `git status`
7. Committen und pushen auf `agent/main` — beim allerersten Push auf einen neuen Branch
   `git push -u origin agent/main`, danach reicht `git push`

Ein Commit bildet **eine** abgeschlossene Änderung ab. Sammelcommits über mehrere unabhängige
Themen sind nicht zulässig — sie machen ein späteres `git revert` unmöglich.

## Lokaler CI-Fallback

> **Übergang:** Der Fallback wird erst verwendet, wenn `dev/main` und die CI-Zusammenführung
> eingerichtet sind (siehe Branch-Modell). Vorher würde er `dev/main` anlegen und einen Pull
> Request öffnen, ohne dass der reguläre Ablauf existiert.

Bei aufgebrauchtem Actions-Kontingent oder einer bestätigten Actions-Störung darf nach dem Commit
und Push auf `agent/main` der lokale Fallback verwendet werden:

```bash
scripts/ci-fallback.sh --reason "Actions-Kontingent aufgebraucht"
```

Mit `--dry-run` läuft dieselbe lokale Prüfung, ohne `dev/main` oder einen Pull Request zu verändern.
Voraussetzung sind Git, eine angemeldete GitHub CLI (`gh`), ein sauberer Arbeitsbaum und alle
Voraussetzungen des lokalen Prüfbefehls aus der [Teststrategie](test-strategie.md).

Der Fallback prüft den veröffentlichten Arbeitsstand vollständig über `scripts/check.sh`, liest
anschließend die Remote-Stände erneut und übernimmt genau den geprüften Commit per Fast-Forward nach
`dev/main`. Er erstellt keinen Merge-Commit und erzwingt keinen Push. Weicht die Historie ab, ändert
sich der Arbeitsstand oder schlägt die Prüfung fehl, bricht er ab. Danach öffnet er höchstens einen
Pull Request `dev/main` → `main` und weist ihn dem Repo-Besitzer zu; ein bestehender bekommt einen
aktualisierten Prüfnachweis (Grund, Zeitpunkt, Prüfbefehl, Commit). Der Nachweis gilt nur für die
lokal ausgeführten Prüfungen — die CI-Jobs `hassfest` und `HACS` werden damit nicht bestätigt. Ein
grüner GitHub-Status wird nicht vorgetäuscht.

**Reguläre Testfehler sind kein Ausfallgrund.** Fehlende lokale Werkzeuge, fehlgeschlagene Tests
oder zusätzliche verpflichtende Prüfungen werden behoben, nicht übergangen. Der Fallback ändert keine
Schutzregeln; den Pull Request nach `main` gibt weiterhin nur der User als Merge-Commit frei.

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
