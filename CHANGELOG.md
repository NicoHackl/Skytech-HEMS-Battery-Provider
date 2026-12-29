# Changelog

Alle nennenswerten Änderungen an Skytech HEMS Battery Provider.
Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
Versionierung nach [Semantic Versioning](https://semver.org/lang/de/).

Kategorien: `Hinzugefügt`, `Geändert`, `Veraltet`, `Entfernt`, `Behoben`, `Sicherheit`.

Einträge werden aus **Nutzersicht** formuliert — was sich für den Anwender ändert, nicht welche
Datei angefasst wurde.

## Unveröffentlicht

### Geändert — 29.12.2026

- `skytech-product.json` beschreibt das Produkt für die Überwachung durch Skytech X: Update-Entität, geprüfte Entitäten und Protokollfilter.
- Skytech X prüft jeden Stand und schiebt grüne nach `dev/main`; nach `main` übernimmt sie nur der Repo-Besitzer. Arbeitsbranch ist `dev/dev`. Der Workflow für die Tests und `scripts/ci-fallback.sh` entfallen, HACS und hassfest prüfen weiter auf GitHub.

### Hinzugefügt — 05.11.2026

- **Der Marstek lässt sich jetzt auch über Modbus anbinden.** Bei der Einrichtung stehen „Marstek
  (UDP)“ und „Marstek (Modbus)“ zur Wahl. Entitäten und HEMS-Anbindung sind dieselben, bestehende
  Einträge laufen unverändert weiter. An der Anlage noch nicht abgenommen.
- Beim Beenden von Home Assistant und beim Entladen des Eintrags geht ein über Modbus gesteuerter
  Marstek auf Standby. Er würde seinen Sollwert sonst unbegrenzt halten.

### Behoben — 04.11.2026

- **Kurze Aussetzer des Marstek seit Firmware V150 unterbrechen die Ladung nicht mehr.** Antwortet
  der Speicher einige Sekunden nicht, wartet die Anbindung bis zu 9 s, bevor er als nicht verfügbar
  gilt. Ein echter Ausfall wird dadurch etwas später angezeigt.
- **Nach einem Aussetzer bekommt der Marstek seinen Sollwert sofort wieder.** Bisher konnte er bis zu
  60 s selbst regeln und zum Beispiel trotz Standby Leistung abgeben. Die Ursache der längeren
  Aussetzer im Gerät behebt das nicht.

### Geändert — 04.11.2026

- Solange der Marstek nicht antwortet, prüft die Anbindung alle 10 s statt alle 30 s und sendet dabei
  weniger Pakete. Das Info-Log zeigt jetzt langsame Antworten und die Dauer von Aussetzern.

## [0.7.1] — 23.10.2026

### Behoben — 23.10.2026

- **Marstek verliert nach etwa zwei Tagen nicht mehr dauerhaft die Verbindung.** Bisher blieb der
  Speicher nach rund 65 000 Abfragen „nicht verfügbar", bis die Integration neu geladen wurde.
  Die Anbindung läuft jetzt ohne Neuladen weiter.

### Dokumentation — 21.10.2026

- Dokumentation und HEMS-Vertragskopie für additive Watt-Ladeziele abgeglichen.
  Laufzeit unverändert; gemeinsames Arbeitspaket EVMS-P0/P1.

### Dokumentation — 20.10.2026

- Grundsatz der Skytech-Projekte in `contract/README.md` ergänzt: Jede Einheit, die anderen über
  Home Assistant etwas mitteilt, veröffentlicht dafür genau eine Entität
  `sensor.<einheit>_schnittstelle`. Liste aller Schnittstellen-Entitäten und der dokumentierten Ausnahmen nachgetragen; am Austausch mit SkytechHEMS ändert sich nichts.

## [0.7.0] — 20.10.2026

### Geändert — 20.10.2026

- **Eine Schnittstelle statt einem Sensor je Speicher.** Für SkytechHEMS gibt es jetzt genau einen
  Sensor „Battery-Provider-Schnittstelle“ (`sensor.battery_provider_schnittstelle`). Er nennt alle
  Speicher mit HEMS-Anbindung und für jeden, ob Laden und Entladen gerade erlaubt sind und warum
  nicht. Ein nicht erreichbarer Speicher gilt als gesperrt. Der bisherige Sensor
  „HEMS-Schnittstelle“ je Speicher entfällt und wird automatisch entfernt.
- Das Lebenszeichen von SkytechHEMS kommt jetzt aus dessen Sensor `sensor.hems_schnittstelle`.
- Die Erkennung „Marstek reagiert nicht“ rechnet jetzt mit den schnelleren Messwerten von
  SkytechHEMS. Liefert SkytechHEMS keine Messwerte, pausiert die Erkennung.
- **SkytechHEMS ab 3.0.0 und diese Integration müssen zusammen aktualisiert werden** — sonst sieht
  der Speicher kein Lebenszeichen und bleibt auf 0 W.

## [0.6.0] — 19.10.2026

### Hinzugefügt — 19.10.2026

- **Marstek: Erkennung, wenn der Speicher nicht reagiert.** Der Marstek meldet eine eigene
  Entladesperre nicht. Die Integration vergleicht deshalb jetzt den gesendeten Sollwert mit der
  tatsächlichen Leistung. Setzt der Speicher Laden oder Entladen 30 Sekunden lang nicht um, wird
  die Richtung gesperrt. Der Sensor „HEMS-Schnittstelle“ zeigt dann z. B. „Entladen gesperrt“,
  und SkytechHEMS kann den nächsten Speicher einspringen lassen. Sobald sich der Ladezustand um
  1 % bewegt hat, wird es erneut versucht.
- In den Einstellungen des Marstek lassen sich Erkennungszeit, Mindest-Sollwert und die Grenze für
  „keine Reaktion“ ändern; Erkennungszeit 0 schaltet die Prüfung ab.

## [0.5.0] — 18.10.2026

### Hinzugefügt — 18.10.2026

- **Neuer Sensor „HEMS-Schnittstelle"** (nur mit SkytechHEMS-Anbindung). Er zeigt auf einen Blick,
  ob der Speicher bereit ist, ob das Gerät Laden oder Entladen gerade selbst sperrt oder ob die
  Verbindung fehlt. In seinen Attributen steht alles, was zwischen SkytechHEMS und Speicher
  ausgetauscht wird: Ladezustand, Ist-Leistungen, Freigaben, die Anforderung des HEMS und der
  zuletzt gesendete Sollwert. SkytechHEMS kann den Speicher künftig über diesen einen Sensor
  einbinden und erfährt so, wenn das Gerät eine Richtung sperrt.
- Die Integration liest die Lade- und Entladefreigabe direkt am Gerät: beim Marstek die
  Freigaben des Akkus, beim E3DC Lade-/Entladesperre, Sperrzeiten und Notstromreserve.
  Abgefragt wird höchstens alle 15 Sekunden.

### Dokumentation — 12.10.2026

- Stand des E3DC-Adapters nachgetragen: An der Referenzanlage ist der E3DC als Speicher
  eingerichtet und wird von SkytechHEMS gesteuert (dort D-063). Die Abnahmepunkte des Adapters
  bleiben offen, bis sie bestätigt sind. Hinweis ergänzt, dass die Automation „E3DC Manuelle
  Leistung“ noch eingeschaltet ist.

### Hinzugefügt — 07.10.2026

- **Speicher stoppt, wenn SkytechHEMS ausfällt.** Mit SkytechHEMS-Anbindung setzt die Integration
  dessen Sollwerte nur noch um, solange das HEMS regelmäßig ein Lebenszeichen schickt. Bleibt es
  länger als das Dreifache der HEMS-Zykluszeit aus, geht der Speicher auf 0 W und übernimmt beim
  nächsten HEMS-Zyklus wieder von selbst. Die Frist lässt sich in den Einstellungen des Geräts
  ändern (Faktor 2–10).
- **Neuer Sensor „HEMS-Lebenszeichen"** zeigt, ob das HEMS gerade steuert.

### Geändert — 07.10.2026

- Nach einem Neustart von Home Assistant oder der Integration bleibt der Speicher auf 0 W, bis das
  HEMS einen neuen Zyklus gerechnet hat — ein alter Sollwert startet keine Ladung mehr.

### Dokumentation — 06.10.2026

- Gemeinsame Contract-Ablage mit einem Ordner je Projektpaar und aktualisierten Verweisen.
- Aktueller Austausch mit HEMS einschließlich bestehender Kompatibilitäts- und Betriebsgrenzen dokumentiert.
- Vertrag Version 1.1: Das HEMS-Lebenszeichen `sensor.skytech_hems_status` ist als Entwurf beschrieben
  (Speicher stoppt bei ausbleibendem Lebenszeichen). Es ist noch nicht umgesetzt; Umsetzungsreihenfolge:
  `umsetzungsplan.md` im Repo Skytech-HEMS-Wallbox-Provider.
- Regel zur Pflege projektübergreifender Verträge in `AGENTS.md` verankert, damit KI-Assistenten sie automatisch beachten.


### Hinzugefügt

- E3DC-Hauskraftwerke als zweiter Speicher: Beim Einrichten lässt sich jetzt „E3DC" als Hersteller
  wählen. Nach Eingabe von IP-Adresse, E3DC-Benutzername, Passwort und RSCP-Schlüssel erscheinen
  dieselben Entities wie beim Marstek-Speicher — Ladezustand, Ist-/Soll-Lade- und
  Entladeleistung, HEMS-Sollwerte und der Schalter „HEMS-Steuerung". Unter HEMS-Steuerung wird
  der Sollwert alle 5 Sekunden erneut gesendet, auch bei 0 W, weil E3DC sonst nach rund 10
  Sekunden selbst wieder regelt. Laden nutzt dabei bei Bedarf auch Netzstrom, 0 W hält den
  Speicher im Leerlauf. Falsche Zugangsdaten werden beim Einrichten eigens gemeldet.

- Abfrageintervall pro Speicher einstellbar: Beim Einrichten lässt sich jetzt festlegen, wie oft
  ein Speicher abgefragt wird (1–60 Sekunden). Über die Optionen des Geräts (Zahnrad-Symbol) lässt
  sich der Wert später jederzeit ändern, ohne den Speicher neu einzurichten — die Änderung wirkt
  sofort, ohne Neustart von Home Assistant.

- Markenicon hinterlegt: Die Integration erscheint jetzt mit eigenem Icon statt Platzhalter, u. a.
  bei Geräten & Diensten und im HACS-Store.

- Lizenz festgelegt: MIT.

### Geändert

- Abfrageintervall standardmäßig jetzt 5 Sekunden statt fix 1 Sekunde: Der bisherige
  Sekundentakt führte zu Aussetzern am Speicher. Bereits eingerichtete Speicher übernehmen mit
  diesem Update automatisch den neuen Standardwert, sofern kein eigener Wert gesetzt wird — bei
  Bedarf über die Optionen des Geräts anpassbar.

### Behoben

- Verbindung zum Speicher riss ab und kam nur durch Neuladen der Integration zurück: Fiel die
  Verbindung einmal aus, blieben alle Entities dauerhaft auf „nicht verfügbar" und es ging kein
  Sollwert mehr an den Speicher — am 10.09.2026 volle 96 Minuten lang, obwohl das Gerät die ganze
  Zeit erreichbar war. Die Integration baut die Verbindung jetzt selbst neu auf, sobald sie
  unbrauchbar geworden ist oder der Speicher mehrfach hintereinander nicht antwortet. Antwortet
  der Speicher gerade nicht, wird er außerdem seltener abgefragt, statt weiter im Sekundentakt.

- Ein Ausfall der HEMS-Anbindung war nicht zu erkennen: HEMS-Soll-Ladeleistung und
  HEMS-Soll-Entladeleistung zeigten weiterhin den zuletzt erfolgreich gesendeten Wert, auch wenn
  seit Stunden kein Sollwert mehr am Speicher ankam. Beide Sensoren stehen jetzt auf „nicht
  verfügbar", solange die Sollwerte den Speicher nicht erreichen. Im Protokoll erscheint nur noch
  der Beginn einer Störung als Fehler und ihr Ende als Hinweis, statt derselben Meldung im
  Minutentakt.

- HEMS-Anbindung konnte den Speicher unbemerkt aus dem Sollwert fallen lassen: Blieb die
  HEMS-Anforderung mehrere Minuten unverändert (z. B. konstant 2500 W), sendete die Integration
  nichts mehr nach — der Speicher fiel nach 5 Minuten aus eigener Sicherheitslogik zurück in
  seinen vorherigen Modus und lud/entlud nicht mehr, obwohl die Anzeige weiterhin den zuletzt
  gesendeten Sollwert zeigte. Aus-/Einschalten der HEMS-Steuerung half jeweils nur vorübergehend.
  Die HEMS-Anbindung sendet den aktuellen Sollwert jetzt zusätzlich alle 60 Sekunden erneut, auch
  ohne Änderung der HEMS-Anforderung — siehe [docs/bekannte-luecken.md](docs/bekannte-luecken.md).

## [0.4.0] — 04.09.2026

### Hinzugefügt

- Neuer Schalter je Speicher mit aktiver HEMS-Anbindung: „HEMS-Steuerung" pausiert/setzt die
  automatischen Schreibvorgänge der HEMS-Anbindung fort. Ausgeschaltet lassen sich
  Soll-Ladeleistung und Soll-Entladeleistung wieder von Hand setzen, ohne dass der nächste
  HEMS-Zyklus sie sofort überschreibt. Eingeschaltet übernimmt die HEMS-Anbindung sofort wieder
  den aktuellen Sollwert, statt erst auf die nächste Änderung der HEMS-Vorgabe zu warten. Der
  Schalter steht nach jedem Neustart von Home Assistant oder Neuladen der Integration wieder auf
  EIN — eine Pause übersteht das bewusst nicht. Nur sichtbar, wenn für den Speicher ein
  SkytechHEMS-Präfix eingerichtet ist.

## [0.3.0] — 04.09.2026

### Geändert

- Der in Home Assistant und HACS angezeigte Name lautet jetzt „Skytech HEMS Battery Provider"
  statt „Battery Bridge" — nur der Anzeigename ändert sich, bestehende Speicher, Entities und
  Einstellungen bleiben unverändert erhalten.

### Hinzugefügt

- Zwei neue Sensoren je Speicher mit aktiver HEMS-Anbindung: HEMS-Soll-Ladeleistung und
  HEMS-Soll-Entladeleistung zeigen den Sollwert, den die Integration zuletzt tatsächlich an den
  Speicher gesendet hat. Bisher ließ sich das nirgends ablesen, weil die HEMS-Anbindung direkt am
  Adapter vorbei schreibt, ohne die bestehenden Soll-Leistungs-Entities zu berühren — siehe
  [docs/bekannte-luecken.md](docs/bekannte-luecken.md). Nur sichtbar, wenn für den Speicher ein
  SkytechHEMS-Präfix eingerichtet ist.

## [0.2.1] — 03.09.2026

### Behoben

- Speicher „sprang" ständig auf 0 W und wieder zurück, solange die HEMS-Anbindung aktiv war —
  jede Anpassung der Soll-Leistung hat die inaktive Richtung unnötig auf 0 gesetzt, bevor die
  eigentlich gewünschte Richtung geschrieben wurde. Beide Befehle landen bei diesem Speicher auf
  demselben Gerätewert, dadurch kam der Zwischenschritt am Gerät als kurzer Sprung an. Die
  inaktive Richtung wird jetzt nur noch beim tatsächlichen Wechsel zwischen Laden/Entladen/
  Standby einmal zurückgesetzt.
- Ist-Ladeleistung/Ist-Entladeleistung zeigten auf manchen Anlagen dauerhaft „nicht verfügbar",
  weil der Speicher den erwarteten Leistungswert nicht mitliefert. Die Integration weicht in
  diesem Fall auf einen Ersatzwert aus einem anderen, vom Speicher gelieferten Feld aus — siehe
  [docs/bekannte-luecken.md](docs/bekannte-luecken.md) für Details und Einschränkungen.

## [0.2.0] — 03.09.2026

### Hinzugefügt

- Projektgerüst mit Doku- und Agentenstruktur angelegt
- Projektdoku (`docs/`) mit der konkreten Architektur aus `plan.md` gefüllt: Komponenten,
  Verzeichnisstruktur, Entities, Adapter-Vertrag, offene Fragen vor der Marstek-Implementierung

- Batteriespeicher lassen sich über **Einstellungen → Geräte & Dienste → Integration hinzufügen**
  einrichten: Hersteller Marstek wählen, IP-Adresse und Port eingeben, Verbindung wird vor dem
  Anlegen getestet
- Drei Sensoren je eingerichtetem Speicher: Ladezustand, Ist-Ladeleistung, Ist-Entladeleistung —
  aktualisieren sich automatisch alle 5 Sekunden, zeigen „nicht verfügbar", wenn der Speicher
  gerade nicht antwortet
- Soll-Ladeleistung und Soll-Entladeleistung lassen sich je Speicher setzen
- Optionale HEMS-Anbindung: beim Einrichten eines Speichers lässt sich ein SkytechHEMS-Präfix
  hinterlegen (z. B. `acspeicher1`) — ab dann übersetzt die Integration die
  HEMS-Anforderungshelfer selbst laufend in Soll-Lade-/Entladeleistung, ohne dass dafür eine
  eigene Home-Assistant-Automation nötig ist. Leer lassen, wenn der Speicher nicht von
  SkytechHEMS gesteuert wird

  Erster Praxistest an einer echten Venus E 3.0: Ladezustand liest korrekt, Ist-Ladeleistung/
  Ist-Entladeleistung zeigen noch `unknown` (Ursache offen), siehe
  [docs/bekannte-luecken.md](docs/bekannte-luecken.md)

### Geändert

- Frontend-Vorlage entfernt — diese Integration hat keine eigene Web-Oberfläche, Entities laufen
  über die Home-Assistant-Standard-UI

### Behoben

- Schlug das Setzen einer Soll-Lade-/Entladeleistung fehl, zeigte die Meldung bisher technische
  Details (Geräteadresse, interne Protokoll-Angaben). Jetzt ein verständlicher, allgemeiner
  Hinweis; die technischen Details stehen weiterhin vollständig im Log.
- Setzte die HEMS-Anbindung (oder ein manuelles Setzen der Soll-Lade-/Entladeleistung) fast
  immer den Sollwert nicht am Speicher, weil sich ein laufender Lesevorgang (alle 5 Sekunden)
  und ein gleichzeitiger Schreibvorgang der HEMS-Anbindung gegenseitig die Geräteantwort
  wegschnappen konnten — beide teilten sich dieselbe Warteschlange ohne Absicherung. Anfragen
  an den Speicher laufen jetzt nacheinander ab, nie mehr gleichzeitig.

## [0.1.0] — 02.09.2026

### Hinzugefügt

- Erste Version
