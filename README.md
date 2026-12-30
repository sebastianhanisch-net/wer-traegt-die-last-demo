# Wer trägt die Last? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-wer-traegt-die-last-demo.streamlit.app/)**

Wareneingangsprüfung mit zwei Gruppen von Lieferanten: Eine Lieferung wird geprüft, wenn ihr **Punktwert** die **Schwelle** erreicht; die Lieferanten ändern ihre
Unterlagen, wenn sie so der Prüfung entgehen. Gruppe B zahlt für jede Änderung mindestens so viel wie Gruppe A. Gezeigt wird, was die **reparierte** Schwelle, die diese Antworten
einrechnet, mit den beiden Gruppen macht. Alle Zahlen stammen aus einem Beispiel mit Kunstdaten und sind exakt aus zwei Normalverteilungen gerechnet. Teil der
Konzepte-Demos für die Website „Sebastian Hanisch – Operations Research und Machine Learning“.

## Kernfrage

Macht die reparierte Regel die Gruppen ungleicher?

Mit einer gemeinsamen Schwelle prüft die reparierte Regel in beiden Gruppen mehr einwandfreie Lieferungen als die naive; die Gruppe mit weniger Spielraum wird dabei
öfter geprüft als die andere. Im Beispiel
(Spielraum von B ein Drittel) wächst deren Abstand von 5,4 auf 13,6 je 100, während das Verhältnis von 4,36 auf 3,02 sinkt: Ob es ungleicher wird, entscheidet das
Maß. Voraussetzungen: zwei gleich große Gruppen mit **gleicher** Verteilung der Angaben, sie unterscheiden sich nur in den Änderungskosten; eine gemeinsame, bekannte
Schwelle mit dem kleinsten Schaden; Einwandfreie ändern genauso wie Fehlerhafte; nur die Angabe ändert sich; Anteil fehlerhaft 0,2; Fehlerpreise 3 : 1.

## Modell

- Punktwert einwandfreier Lieferungen normalverteilt um 0, fehlerhafter um 2, beide mit Streuung 1. Anteil fehlerhaft 0,2.
- Eine durchgelassene fehlerhafte Lieferung kostet 3, eine unnötig geprüfte einwandfreie 1. Der **Schaden** ist der Mittelwert dieser Kosten je Lieferung.
- **Spielraum** s: So weit kann ein Lieferant seinen Punktwert höchstens nach unten ändern; Ändern kostet je Punkt 1/s, der Prüfung zu entgehen ist 1 wert.
  Gruppe A hat 1, Gruppe B eine Stufe zwischen 1 und 0 (0 heißt, sie kann nicht ändern). Bei Gleichstand wird geändert.
- **Naive Schwelle:** die beste, wenn niemand etwas ändert (1,14). **Reparierte Schwelle:** die gemeinsame Schwelle mit dem kleinsten Schaden, alle Antworten
  eingerechnet (bei Spielraum ⅓ von B: 0,49). Wahlweise bekommt jede Gruppe ihre eigene Schwelle (naive Schwelle minus ihr Spielraum).
- **Last** je einwandfreie Lieferung: bezahlte Änderungskosten plus 1 je Prüfung. Die 1 je Prüfung ist eine Setzung aus dem Modell.
- Formeln im Abschnitt „Mathematische Formulierung“ der App.

## Befunde

Alle Zahlen dieser README werden in `tests/test_claims.py` neu gerechnet.

**Spielraum der Gruppe B ein Drittel.** Prüfquoten je 100 Lieferungen der Gruppe, Kosten und Last je einwandfreie Lieferung, jeweils Gruppe A / B:

| Je Gruppe A / B | naive Regel | reparierte, gemeinsame Schwelle | eigene Schwelle je Gruppe |
|---|---|---|---|
| Schwelle | 1,14 / 1,14 | 0,49 / 0,49 | 0,14 / 0,81 |
| Einwandfreie unnötig geprüft | 1,6 / 7,0 | 6,8 / 20,4 | 12,6 / 12,6 |
| Abstand B − A | 5,4 | 13,6 | 0,0 |
| Verhältnis B : A | 4,36 | 3,02 | 1,00 |
| Fehlerhafte durchgelassen | 55,7 / 30,1 | 30,7 / 12,1 | 19,6 / 19,6 |
| Änderungskosten | 0,041 / 0,026 | 0,102 / 0,051 | 0,142 / 0,039 |
| Last | 0,057 / 0,096 | 0,170 / 0,255 | 0,268 / 0,165 |
| Mindestkosten nach Milli u. a. | 0,063 / 0,189 | 0,200 / 0,599 | 0,331 / 0,354 |
| Schaden je Lieferung (beide Gruppen) | 0,292 | 0,237 | 0,219 |

* Unter der gemeinsamen reparierten Schwelle zahlt **Gruppe A mehr für Änderungen** (0,102 gegen 0,051 je einwandfreie Lieferung), weil sie öfter ändert; Gruppe B
  wird dafür öfter geprüft. Wer die Last trägt, hat also je nach Posten verschiedene Antworten.
* Der Abstand der Last wächst von 0,039 auf 0,085, ihr Verhältnis B : A sinkt von 1,68 auf 1,50.
* Das Verhältnis „einwandfrei und nicht geprüft“ A : B steigt von 1,06 auf 1,17.
* Eigene Schwellen geben gleiche Fehlerquoten in beiden Gruppen; die höhere Last hat dann Gruppe A.

**Nach dem Spielraum der Gruppe B** (naive → reparierte gemeinsame Schwelle):

| Spielraum B | Kostenfaktor | reparierte Schwelle | Abstand je 100 | Verhältnis B : A |
|---|---|---|---|---|
| 1 | 1 | 0,14 | 0,0 → 0,0 | 1,00 → 1,00 |
| 0,8 | 1,25 | 0,25 | 1,0 → 4,1 | 1,62 → 1,39 |
| ⅔ | 1,5 | 0,31 | 1,9 → 6,9 | 2,19 → 1,73 |
| ½ | 2 | 0,40 | 3,4 → 10,3 | 3,13 → 2,28 |
| ⅓ | 3 | 0,49 | 5,4 → 13,6 | 4,36 → 3,02 |
| 0,2 | 5 | 0,57 | 7,3 → 16,3 | 5,59 → 3,79 |
| 0,1 | 10 | 0,63 | 9,1 → 18,2 | 6,66 → 4,51 |
| 0 | – | 0,69 | 11,0 → 20,0 | 7,89 → 5,37 |

An allen sieben Stufen unter 1 wächst der Abstand und sinkt das Verhältnis.

**Wann der Abstand schrumpft.** Raster mit 140 Fällen (Preisverhältnis 1, 3, 10, 30; Anteil fehlerhaft 0,05, 0,1, 0,2, 0,35, 0,5; sieben Stufen von B unter 1; gleich
große Gruppen):

* Der Abstand in je 100 wächst in 127 Fällen und schrumpft in 13; die 13 haben alle ein Preisverhältnis ab 10 : 1 und einen Anteil fehlerhafter Lieferungen ab 0,35.
* Das Verhältnis B : A sinkt in allen 140. Bei normalverteilten Angaben ist das zwangsläufig (wachsende Ausfallrate), kein Messbefund.
* Der Abstand der Last wächst in 117 Fällen.
* Der Abstand ist am größten bei der Schwelle −(Spielraum A + Spielraum B)/2. Liegt die reparierte Schwelle darüber, wächst er beim Senken (110 der 140 Fälle, ohne
  Ausnahme).

**Größe der Gruppe B** (Spielraum ⅓, Preise 3 : 1, Anteil fehlerhaft 0,2): Bei einem Anteil der Gruppe B von 0,1, 0,2, 0,5 und 0,8 ist der Abstand mit der
reparierten Schwelle 18,0, 17,0, 13,6 und 10,7 je 100 (naiv jeweils 5,4).

## Ehrliche Grenzen

* Ausgedachte, normalverteilte Daten; ein Merkmal; die Zahlen gelten für dieses Beispiel. Kein Schluss auf wirkliche Personengruppen.
* Die Gruppen unterscheiden sich **nur** in den Änderungskosten. Verschiedene Verteilungen der Angaben je Gruppe sind nicht gerechnet.
* Alle, für die es sich lohnt, ändern, auch Einwandfreie. Wer nie ändert, ist eine andere Annahme.
* „Gemeinsame Schwelle mit dem kleinsten Schaden“ rechnet die Last der Lieferanten nicht ins Ziel.
* Die Last addiert Geld und Prüfungen in Einheiten des Nutzens; das ist eine Setzung. Mit anderem Gewicht der Prüfung ändert sich die Summe.
* Dass robuste Regeln die Last erhöhen und ungleich verteilen (Milli u. a.) und dass ungleiche Änderungskosten die Fehler ungleich verteilen (Hu u. a.), ist bekannt; hier ist nur die Größe an einem kleinen Beispiel gemessen.

## Literatur

Beide Arbeiten lassen die Bewerteten **angenommen** werden wollen; hier wollen sie **nicht geprüft** werden. Gespiegelt heißt: „angenommen“ wird zu „nicht geprüft“,
„Schwelle anheben“ zu „Schwelle senken“.

* S. Milli, J. Miller, A. D. Dragan, M. Hardt: *The Social Cost of Strategic Classification*, arXiv 1808.08460v2. Gelesen in Teilen: Definition 2.1, Theorem 3.1,
  Definition 4.3, Theorem 4.2 und Abschnitt 7. Ihr Maß, die soziale Last, sind die Mindestkosten, die Berechtigte bräuchten, um angenommen zu werden, ob sie handeln
  oder nicht. Ist eine Gruppe bei gleicher Merkmalsverteilung der Berechtigten um einen Faktor teurer, ist der Abstand der Lasten nicht negativ und wird mit strengerer
  Schwelle nicht kleiner. In Abschnitt 7: Misst man stattdessen den Nutzen der Berechtigten, muss der Abstand nicht wachsen.
* L. Hu, N. Immorlica, J. Wortman Vaughan: *The Disparate Effects of Strategic Manipulation*, arXiv 1808.08646v4. Gelesen in Teilen: Bedingung (1), Abschnitt zur
  gemeinsamen Regel, Proposition 1 und 2. Folgt die wahre Klasse ohne Überlappung aus den echten Angaben und liegt die wahre Grenze für beide Gruppen gleich, macht jede nicht unterlegene gemeinsame Schwelle bei der
  begünstigten Gruppe nur die eine Fehlerart, bei der benachteiligten nur die andere. Bei überlappenden Verteilungen wie hier treten in beiden Gruppen beide
  Fehler auf.

## Verwandte Demos

* [`schwelle-mit-antwort-demo`](https://github.com/sebastianhanisch-net/schwelle-mit-antwort-demo): derselbe Aufbau mit einem gemeinsamen Spielraum.
* [`ungleich-viel-spielraum-demo`](https://github.com/sebastianhanisch-net/ungleich-viel-spielraum-demo): Spielräume, die man nicht erkennen kann, mit derselben Rechnung für zwei Hälften.
* [`welche-merkmale-zaehlen-demo`](https://github.com/sebastianhanisch-net/welche-merkmale-zaehlen-demo), [`schummeln-oder-bessern-demo`](https://github.com/sebastianhanisch-net/schummeln-oder-bessern-demo), [`nachtrainieren-mit-antwort-demo`](https://github.com/sebastianhanisch-net/nachtrainieren-mit-antwort-demo): weitere Demos zur Antwort der Bewerteten.

## Bewusst nicht umgesetzt

* Kein Regler für die Größe der Gruppe B: Die Demo hat zwei Eingaben, die Zahlen zu anderen Anteilen stehen oben.
* Keine verschiedenen Verteilungen je Gruppe.
* Keine Stichprobe im Bild: Kurven und Kennzahlen sind exakt, ein Zufalls-Seed ist nicht nötig.

## Tests

154 Tests. `tests/test_algorithm.py` rechnet das Handbeispiel mit vier Lieferungen je Gruppe nach, `tests/test_oracle_wer_traegt_die_last.py` prüft mit anderen
Rechenwegen (numerische Integration; 200 000 Zufallslieferungen, je Lieferung beide Möglichkeiten durchprobiert; Auszählen aller Schwellen),
`tests/test_claims.py` die Zahlen dieser README und der App-Texte. Dazu Verdikte, Randfälle, Presets, AppTest, Layout, Footer, Laufzeit-Importe und `modul_frisch`.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `wtl_model.py` | Regel, exakte Formeln, beste gemeinsame Schwelle |
| `wtl_evaluation.py` | Kennzahlen und Verdikt |
| `wtl_constants.py`, `wtl_presets.py` | Beispiel, Regler-Stufen, Presets, Permalink |
| `wtl_visualization.py`, `wtl_layout.py`, `wtl_pdf_export.py` | Abbildung, fester Kopf, PDF |
| `wtl_rng.py` | SplitMix64, nur für die Stichprobe der Tests |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit- und Testbibliotheken |
| `.streamlit/config.toml`, `.github/workflows/tests.yml`, `.gitignore` | Einstellungen und CI |
| `tests/` | siehe oben |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy, SciPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
