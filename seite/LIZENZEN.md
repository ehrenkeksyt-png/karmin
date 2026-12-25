# Lizenzen

| Was | Von | Lizenz |
|---|---|---|
| Stockfish 11 (Desktop-Engine) | T. Romstad, M. Costalba, J. Kiiski, G. Linscott u. a. | GPL-3.0. Quelltext und Lizenztext: `drittanbieter/stockfish-11` |
| stockfish.js 10 (Browser-Engine) | N. Fiekas, D. Dugovic, Stockfish-Team | GPL-3.0. Quelltext: https://github.com/niklasf/stockfish.js |
| Godot Engine | Godot-Mitwirkende | MIT, https://godotengine.org/license |
| Aufgaben | Lichess-Datenbank | CC0 |
| Eröffnungsnamen | lichess-org/chess-openings | CC0 |
| Figuren „Karmin“ (umgefärbt aus „Celtic“), „Fantasy“ | Maurizio Monge | MIT |
| Figuren „Merida“ | Armando Hernandez Marroquin | GPL-2.0+ |
| Figuren „Classic“ (cburnett) | Colin M. L. Burnett | GPL-2.0+ |
| Figuren „Chessnut“ | Alexis Luengas | Apache-2.0 |
| Figuren „Minimal“ (kiwen-suwi) | neverRare | CC BY 4.0 |
| Porträts „Notionists“ | Zoish, über DiceBear | CC0 |
| Trainerstimmen, künstlich erzeugt mit Supertonic 3 (`tools/build_stimmen.py`) | Supertone Inc. | OpenRAIL-M (Modell); das Modell selbst ist nicht Teil der App |
| 3D-Bilder, selbst gerendert (`tools/render_scenes.py`) | Modell „Chess Set“ von Riley Queen und HDRI „Studio Small 09“, Poly Haven | CC0 |
| Musik (`tools/build_music.py`) | eigens für Karmin erzeugt, keine fremden Aufnahmen | frei |
| Symbole | Lucide | ISC |
| Google-Anmeldung im Browser (`web/fb/`) | Firebase JavaScript SDK 13.5.1, Google | Apache 2.0 |
| Schrift Barlow | The Barlow Project Authors | OFL-1.1 |

Stockfish läuft als eigenes Programm neben der App. Es wurde unverändert gebaut:
`make build ARCH=x86-64-modern COMP=gcc` (Linux) und `COMP=mingw EXTRALDFLAGS=-static` (Windows).

**Wichtig bei einer Veröffentlichung:** GPL-Teile (Stockfish, Merida, Classic) dürfen auch verkauft werden, der Quelltext von Stockfish muss aber mitgeliefert oder angeboten werden, und die Lizenztexte gehören dazu. Wer das bei den Figuren vermeiden will, löscht `assets/pieces/merida` und `assets/pieces/cburnett` und die beiden Einträge in `scripts/app.gd`.
