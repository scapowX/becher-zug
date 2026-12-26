# Becher-Zug 🚂💧

Eine kleine Web-App (HTML + three.js), die Kinder zum Wassertrinken motiviert.

- **Startseite:** ein 3D-Glas Wasser auf einer Insel mit Spielzeugzug. Antippen = getrunken (mit Gluck-Gluck-Sound), danach füllt sich das Glas wieder.
- **Tagesziel:** 7 Becher pro Tag (in den Einstellungen änderbar). Der Zug fährt oben von Station zu Station. Um Mitternacht beginnt der Tageszähler neu.
- **Zug-Karten:** alle 3 Becher gibt es eine neue Karte. Bei Becher 1 und 2 werden schon Puzzleteile der nächsten Karte aufgedeckt. Becher, die nicht für eine Karte gereicht haben, zählen am nächsten Tag weiter.
- **Galerie:** alle Karten mit Höchstgeschwindigkeit, Land, Baujahr und einem Fun-Fact (🔊 liest die Karte vor). Sortierbar nach Nummer oder Geschwindigkeit.
- **Einstellungen (⚙️):** Wochenübersicht, Tagesziel, Ton, letzten Becher zurücknehmen, alles zurücksetzen, Bildnachweise.

Alle Daten werden nur lokal auf dem Gerät gespeichert (`localStorage`).

## Lokal starten

```powershell
python -m http.server 8123
# dann http://localhost:8123 öffnen
```

## Deployment (GitHub Pages)

1. Neues Repo auf GitHub anlegen (z. B. `becher-zug`), dann:
   ```powershell
   git remote add origin https://github.com/<user>/becher-zug.git
   git push -u origin main
   ```
2. GitHub → Settings → Pages → *Deploy from a branch* → `main` / `(root)`.
3. Auf dem Handy die Seite öffnen und **„Zum Home-Bildschirm“** hinzufügen. Dann läuft sie wie eine App im Vollbild und funktioniert auch offline.

Nach Änderungen in `sw.js` die `VERSION` hochzählen, damit Handys die neue Version laden.

## Karten erweitern

1. Neuen Eintrag in `TRAINS` in `tools/fetch_images.py` ergänzen (Wikipedia-Artikel oder konkrete Commons-Datei).
2. `python tools/fetch_images.py <id>` lädt das Bild nach `images/` und schreibt Lizenz/Urheber in `images/credits.json`.
3. Den Zug in `TRAINS` in `index.html` ergänzen (Name, Geschwindigkeit, Land, Jahr, Fact).

## Bildnachweise

Alle Zugfotos stammen von Wikimedia Commons, Urheber und Lizenz stehen in `images/credits.json`
und in der App unter ⚙️ → Bildnachweise bzw. auf jeder Karte.

App-Icons: `tools/make_icons.ps1`.
