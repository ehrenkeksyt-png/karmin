# Lizenzen

| Was | Von | Lizenz |
|---|---|---|
| Stockfish 11 (Desktop-Engine) | T. Romstad, M. Costalba, J. Kiiski, G. Linscott u. a. | GPL-3.0. Quelltext und Lizenztext: `drittanbieter/stockfish-11` |
| stockfish.js 10 (Browser-Engine) | N. Fiekas, D. Dugovic, Stockfish-Team | GPL-3.0. Quelltext: https://github.com/niklasf/stockfish.js |
| Godot Engine (Web-Fassung eigens und schlanker gebaut) | Godot-Mitwirkende | MIT, https://godotengine.org/license |
| Aufgaben | Lichess-Datenbank | CC0 |
| Eröffnungsnamen | lichess-org/chess-openings | CC0 |
| Figuren „Karmin“ (umgefärbt aus „Celtic“), „Fantasy“ | Maurizio Monge | MIT |
| Figuren „Merida“ | Armando Hernandez Marroquin | GPL-2.0+ |
| Figuren „Classic“ (cburnett) | Colin M. L. Burnett | GPL-2.0+ |
| Figuren „Chessnut“ | Alexis Luengas | Apache-2.0 |
| Figuren „Minimal“ (kiwen-suwi) | neverRare | CC BY 4.0 |
| Figuren „Modern“, „Holz“, „Eis“, „Smaragd“, „Nacht“, „Rubin“, „Gold“, „Kupfer“, „Saphir“, „Rosé“, „Koralle“ (umgefärbt) | RhosGFX | CC0 |
| Porträts „Notionists“ | Zoish, über DiceBear | CC0 |
| Trainerstimmen, künstlich erzeugt mit Supertonic 3 (`tools/build_stimmen.py`) | Supertone Inc. | OpenRAIL-M (Modell); das Modell selbst ist nicht Teil der App |
| Musik (`tools/build_music.py`) | eigens für Karmin erzeugt, keine fremden Aufnahmen | frei |
| Symbole | Phosphor Icons | MIT, Text unten |
| Google-Anmeldung im Browser (`web/fb/`) | Firebase JavaScript SDK 13.5.1, Google | Apache 2.0 |
| Schrift Montserrat | The Montserrat Project Authors | OFL-1.1 |
| Schrift Open Sans | The Open Sans Project Authors | OFL-1.1, https://openfontlicense.org |

Stockfish läuft als eigenes Programm neben der App. Es wurde unverändert gebaut:
`make build ARCH=x86-64-modern COMP=gcc` (Linux) und `COMP=mingw EXTRALDFLAGS=-static` (Windows).

**Wichtig bei einer Veröffentlichung:** GPL-Teile (Stockfish, Merida, Classic) dürfen auch verkauft werden, der Quelltext von Stockfish muss aber mitgeliefert oder angeboten werden, und die Lizenztexte gehören dazu. Wer das bei den Figuren vermeiden will, löscht `assets/pieces/merida` und `assets/pieces/cburnett` und die beiden Einträge in `scripts/app.gd`.

## Phosphor Icons

MIT License

Copyright (c) 2023 Phosphor Icons

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
