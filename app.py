"""Wer trägt die Last? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Wareneingangsprüfung mit zwei Gruppen von Lieferanten, die sich nur in den Änderungskosten unterscheiden. Macht die reparierte Schwelle, die die Antwort der
Lieferanten einrechnet, die Gruppen ungleicher? Alles ist exakt aus zwei Normalverteilungen gerechnet.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import math
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import: gleiche Rundung auf jedem Rechner
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import wtl_constants as C
import wtl_evaluation as ev
from wtl_layout import dunkles_design, kopf_css
from wtl_pdf_export import bericht
from wtl_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from wtl_visualization import figur_quoten

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Wer trägt die Last? – Sebastian Hanisch", layout="wide")

komma = ev.komma

# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in wtl_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("⚖️ Wer trägt die Last?")
st.markdown(
    """
Zwei Gruppen von Lieferanten liefern **dieselbe Qualität**, aber das **Ändern der Unterlagen** kann für die eine teurer sein als für die andere. Setzt der Prüfer die
**reparierte Schwelle**, die die Antwort beider Gruppen einrechnet: **Macht das die Gruppen ungleicher?**

Weiter unten: die **Kernfrage**, zwei Zusatzfragen, **Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert die Prüfung mit zwei Gruppen", expanded=True):
    st.markdown(
        """
1. Jede Lieferung hat einen **Punktwert**. Sie wird **geprüft**, wenn der Punktwert die **Schwelle** erreicht. Von 100 Lieferungen sind im Mittel 20 fehlerhaft
   (Kunstdaten); beide Gruppen sind gleich groß und haben **dieselbe Verteilung** der Punktwerte.
2. Ein Lieferant ändert seine Unterlagen, wenn er damit unter die Schwelle kommt und es ihn höchstens so viel kostet, wie das Entgehen wert ist. Sein
   **Spielraum** ist, wie weit er dafür gehen kann: Gruppe A hat 1, Gruppe B höchstens so viel. Einwandfreie ändern genauso wie fehlerhafte.
3. Die **naive Schwelle** ist die beste, wenn niemand etwas ändert. Die **reparierte Schwelle** ist die eine gemeinsame Schwelle mit dem kleinsten Schaden
   (durchgelassen fehlerhaft kostet 3, unnötig geprüft 1), alle Antworten eingerechnet. Wahlweise bekommt jede Gruppe ihre eigene.
4. **Last** je einwandfreie Lieferung: bezahlte Änderungskosten plus 1 je Prüfung. Die 1 je Prüfung ist eine Setzung: Der Prüfung zu entgehen ist 1 wert.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    stufe = st.select_slider("Spielraum der Gruppe B (A: 1)", options=list(C.STUFEN_SCHLUESSEL), format_func=C.STUFEN_NAME.get, key="spielraum_b_wahl",
                             help="⅓ heißt, Ändern kostet Gruppe B dreimal so viel wie Gruppe A; 0 heißt, sie kann nicht ändern.")
    eigene = st.toggle("Eigene Schwelle je Gruppe", key="eigene_wahl",
                       help="Jede Gruppe bekommt die um ihren Spielraum gesenkte naive Schwelle. Dafür muss die Gruppe bekannt sein und verwendet werden dürfen.")

sync_query_params({"spielraum_b_wahl": stufe, "eigene_wahl": eigene})

a = ev.analyse(stufe, eigene)
art_verdikt, text_verdikt = ev.verdict_abstand(a)
naiv, rep = a.naiv, a.repariert

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
schwellen = (f"Eigene Schwellen: Gruppe A **{komma(rep.a.schwelle)}**, Gruppe B **{komma(rep.b.schwelle)}**." if a.eigene
             else f"Reparierte gemeinsame Schwelle **{komma(rep.a.schwelle)}**.")
st.markdown(f"Spielraum: Gruppe A **1**, Gruppe B **{C.STUFEN_NAME[a.stufe]}**. Naive Schwelle **{komma(a.t0)}**. {schwellen}")
m1, m2, m3 = st.columns(3)
# Delta immer als „mein Wert minus Referenz“ (naive Regel). Bei Abstand und Verhältnis ohne Farbe: ob mehr schlechter ist, entscheidet das Maß.
m1.metric("Abstand B − A, je 100", komma(rep.abstand, 1), delta=ev.delta_text(rep.abstand - naiv.abstand, 1), delta_color="off",
          help="Unnötig geprüfte einwandfreie Lieferungen je 100: Gruppe B minus Gruppe A.")
m2.metric("Verhältnis B : A", komma(rep.verhaeltnis, 2), delta=ev.delta_text(rep.verhaeltnis - naiv.verhaeltnis, 2), delta_color="off",
          help="Unnötig geprüfte einwandfreie Lieferungen: Gruppe B geteilt durch Gruppe A.")
m3.metric("Schaden je Lieferung", komma(rep.schaden, 3), delta=ev.delta_text(rep.schaden - naiv.schaden, 3), delta_color="inverse",
          help="Fehler beider Gruppen, gewichtet 3 zu 1. Die Änderungskosten der Lieferanten zählen nicht dazu.")

st.plotly_chart(figur_quoten(a), width="stretch", key="bild_quoten")
st.caption(
    "Anteil unnötig geprüfter Einwandfreier über der Schwelle. Die gepunkteten Strecken verbinden die beiden Gruppen an der naiven und an der reparierten "
    "Schwelle; ihre senkrechte Höhe ist der Abstand B − A."
    + (" Bei eigenen Schwellen liegen die zwei Punkte der reparierten Regel gleich hoch." if a.eigene and not ev.gleiche_gruppen(a) else "")
)

ueberschrift = "Eigene Schwelle je Gruppe" if a.eigene else "Reparierte Regel"
st.markdown(
    f"""
| Je Gruppe A / B | Naive Regel | {ueberschrift} |
|---|---|---|
| Schwelle | {komma(naiv.a.schwelle)} / {komma(naiv.b.schwelle)} | {komma(rep.a.schwelle)} / {komma(rep.b.schwelle)} |
| Einwandfreie unnötig geprüft, je 100 | {komma(naiv.a.unnoetig, 1)} / {komma(naiv.b.unnoetig, 1)} | {komma(rep.a.unnoetig, 1)} / {komma(rep.b.unnoetig, 1)} |
| Abstand B − A, je 100 | {komma(naiv.abstand, 1)} | {komma(rep.abstand, 1)} |
| Verhältnis B : A | {komma(naiv.verhaeltnis)} | {komma(rep.verhaeltnis)} |
| Fehlerhafte durchgelassen, je 100 | {komma(naiv.a.durchgelassen, 1)} / {komma(naiv.b.durchgelassen, 1)} | {komma(rep.a.durchgelassen, 1)} / {komma(rep.b.durchgelassen, 1)} |
| Änderungskosten je Einwandfreie | {komma(naiv.a.bezahlt, 3)} / {komma(naiv.b.bezahlt, 3)} | {komma(rep.a.bezahlt, 3)} / {komma(rep.b.bezahlt, 3)} |
| Last je Einwandfreie | {komma(naiv.a.last, 3)} / {komma(naiv.b.last, 3)} | {komma(rep.a.last, 3)} / {komma(rep.b.last, 3)} |
"""
)

stand = (a.stufe, a.eigene)
if st.button("📄 PDF erstellen", key="pdf_knopf"):
    zeilen = [("Spielraum Gruppe A / B", f"1 / {C.STUFEN_NAME[a.stufe]}"), ("Naive Schwelle", komma(a.t0)),
              ("Schwelle A / B", f"{komma(rep.a.schwelle)} / {komma(rep.b.schwelle)}"),
              ("Einwandfreie unnötig geprüft, je 100, A / B", f"{komma(rep.a.unnoetig, 1)} / {komma(rep.b.unnoetig, 1)}"),
              ("Abstand B - A, je 100 (naiv / repariert)", f"{komma(naiv.abstand, 1)} / {komma(rep.abstand, 1)}"),
              ("Verhältnis B : A (naiv / repariert)", f"{komma(naiv.verhaeltnis)} / {komma(rep.verhaeltnis)}"),
              ("Änderungskosten je Einwandfreie, A / B", f"{komma(rep.a.bezahlt, 3)} / {komma(rep.b.bezahlt, 3)}"),
              ("Last je Einwandfreie, A / B", f"{komma(rep.a.last, 3)} / {komma(rep.b.last, 3)}"), ("Schaden je Lieferung", komma(rep.schaden, 3))]
    st.session_state["pdf"] = (bericht("Wer trägt die Last?", zeilen, [text_verdikt]), stand)
if st.session_state.get("pdf", (None, None))[1] == stand:
    st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="wer-traegt-die-last.pdf", mime="application/pdf", key="pdf_laden")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.markdown("## ❓ Kernfrage: Macht die reparierte Regel die Gruppen ungleicher?")
getattr(st, art_verdikt)(text_verdikt)

# --- Zusatzfragen --------------------------------------------------------------------------------------------------------------------------

gem = a.gemeinsam
with st.expander("Noch ein Maß: Mindestkosten, um nicht geprüft zu werden"):
    if a.spielraum_b == 0.0:
        st.markdown(
            f"""
Milli u. a. messen die **soziale Last**: die Kosten, die eine einwandfreie Lieferung mindestens aufbringen müsste, um nicht geprüft zu werden, ob sie handelt oder nicht
(nicht bei 1 gekappt). Gruppe B kann bei Spielraum 0 nichts ändern: Dieses Maß ist für sie **nicht definiert**. Für Gruppe A: {komma(naiv.a.mindest, 3)} unter der naiven,
{komma(gem.a.mindest, 3)} unter der gemeinsamen reparierten Schwelle.
            """
        )
    else:
        st.markdown(
            f"""
Milli u. a. messen die **soziale Last**: die Kosten, die eine einwandfreie Lieferung mindestens aufbringen müsste, um nicht geprüft zu werden, ob sie handelt oder nicht
(nicht bei 1 gekappt). Hier je Einwandfreie, **naive** gegen **gemeinsame** reparierte Schwelle (unabhängig vom Schalter):

| | Naiv | Repariert |
|---|---|---|
| Gruppe A / B | {komma(naiv.a.mindest, 3)} / {komma(naiv.b.mindest, 3)} | {komma(gem.a.mindest, 3)} / {komma(gem.b.mindest, 3)} |
| Abstand B − A | {komma(naiv.b.mindest - naiv.a.mindest, 3)} | {komma(gem.b.mindest - gem.a.mindest, 3)} |
| Verhältnis B : A | {komma(naiv.b.mindest / naiv.a.mindest)} | {komma(gem.b.mindest / gem.a.mindest)} |

Bei gemeinsamer Schwelle ist das Verhältnis genau der Kostenfaktor von B; bei ungleichen Gruppen wächst der Abstand, wenn die Schwelle sinkt.
            """
        )

with st.expander("Wann der Abstand schrumpft"):
    st.markdown(
        """
Ein festes Raster mit 140 Fällen (Preisverhältnis 1, 3, 10, 30; Anteil fehlerhaft 0,05, 0,1, 0,2, 0,35, 0,5; sieben Stufen von B unter 1; gleich große Gruppen; nachgerechnet in `tests/test_claims.py`):

* Der Abstand in je 100 wächst beim Wechsel zur reparierten Schwelle in **127** Fällen und schrumpft in **13**. Die 13 haben alle ein Preisverhältnis ab 10 : 1
  und einen Anteil fehlerhafter Lieferungen ab 0,35.
* Das Verhältnis B : A sinkt in allen 140. Bei normalverteilten Angaben ist das zwangsläufig.
* Der Abstand ist am größten bei der Schwelle −(Spielraum A + Spielraum B) / 2. Liegt die reparierte Schwelle darüber, wächst er beim Senken: 110 der 140 Fälle,
  ohne Ausnahme.

**Größe der Gruppe B** (Spielraum ⅓, Preise 3 : 1, Anteil fehlerhaft 0,2): Bei einem Anteil der Gruppe B von 0,1, 0,2, 0,5 und 0,8 ist der Abstand mit der
reparierten Schwelle 18,0, 17,0, 13,6 und 10,7 je 100 (naiv jeweils 5,4). Je kleiner die teure Gruppe, desto weiter folgt die gemeinsame Schwelle der anderen.
        """
    )

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie nicht gilt | Dazu |
|---|---|---|
| **Die Gruppen unterscheiden sich nur in den Änderungskosten** | Verschiedene Verteilungen der Punktwerte je Gruppe sind nicht gerechnet. | – |
| **Alle, für die es sich lohnt, ändern, auch Einwandfreie** | Wer nie ändert, ist eine andere Annahme. | – |
| **Die Schwelle minimiert den Schaden des Prüfers** | Die Last der Lieferanten steht nicht im Ziel. | – |
| **Die Last zählt 1 je Prüfung** | Das ist eine Setzung in Einheiten des Nutzens; mit einem anderen Gewicht der Prüfung ändert sich die Summe. | – |
| **Ein Punktwert, normalverteilte Klassen** | Die Zahlen gelten für dieses Beispiel mit Kunstdaten. Es folgt nichts über wirkliche Personengruppen. | – |
| **Nur die Angabe ändert sich, nicht die Ware** | Wird eine Lieferung durch den Aufwand wirklich besser, ist das eine andere Rechnung. | [Schummeln oder wirklich besser werden](https://sebastianhanisch-schummeln-oder-bessern-demo.streamlit.app) |
| **Eigene Schwellen setzen voraus, dass die Gruppe bekannt ist und verwendet werden darf** | Ist nicht erkennbar, wer wie viel Spielraum hat, bleibt eine gemeinsame Schwelle; wie viel Schaden dabei übrig bleibt, rechnet eine eigene Demo. | [Nicht alle haben gleich viel Spielraum](https://sebastianhanisch-ungleich-viel-spielraum-demo.streamlit.app) |

Dass robuste Regeln die Last der Bewerteten erhöhen und ungleich verteilen (Milli u. a.) und dass ungleiche Änderungskosten die Fehler ungleich verteilen (Hu u. a.), ist bekannt. Hier ist nur die Größe an einem kleinen Beispiel gemessen.
    """
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind die Verteilung des Punktwerts je Klasse, der Anteil fehlerhafter Lieferungen, zwei Fehlerpreise und der Spielraum je Gruppe. Gesucht ist die Schwelle mit dem kleinsten Schaden; dazu werden die Größen je Gruppe verglichen.

| Symbol | Bedeutung |
|---|---|
| $x$ | Punktwert einer Lieferung; einwandfrei $x \sim N(0,1)$, fehlerhaft $x \sim N(\mu,1)$ |
| $t$, $t_0$ | Schwelle; naive Schwelle (beste ohne Anpassung) |
| $g$ | Gruppe, A oder B; je die Hälfte |
| $s_g$ | Spielraum der Gruppe; Ändern kostet $(x-t)/s_g$ ($s_A = 1$, $s_B \le 1$) |
| $\mu = 2$ | mittlerer Punktwert fehlerhafter Lieferungen |
| $\pi = 0{,}2$ | Anteil fehlerhafter Lieferungen |
| $c_F = 3$, $c_E = 1$ | Preis „fehlerhaft durchgelassen“ und „unnötig geprüft“ |
| $\varphi$, $\Phi$ | Dichte und Verteilungsfunktion der Standardnormalverteilung |

Wer $t \le x \le t + s_g$ hat, ändert (Gleichstand: es wird geändert; bei stetigen Verteilungen ohne Einfluss). Geprüft wird, wer über $t + s_g$ liegt.

Einwandfreie unnötig geprüft $1 - \Phi(t + s_g)$, fehlerhafte durchgelassen $\Phi(t + s_g - \mu)$. Bezahlte Änderungskosten je Einwandfreie:

$$K_g(t) = \frac{1}{s_g}\Bigl[\varphi(t) - \varphi(t+s_g) - t\,\bigl(\Phi(t+s_g) - \Phi(t)\bigr)\Bigr] \quad (s_g > 0), \qquad \text{Last}_g = K_g + 1 - \Phi(t+s_g)$$

Mindestkosten nach Milli u. a.: $\frac{1}{s_g}\bigl[\varphi(t) - t\,(1-\Phi(t))\bigr]$. Schaden je Lieferung:

$$\text{Schaden}(t) = \tfrac12\sum_{g\in\{A,B\}}\Bigl[c_F\,\pi\,\Phi(t+s_g-\mu) + c_E\,(1-\pi)\,\bigl(1-\Phi(t+s_g)\bigr)\Bigr]$$

Die **reparierte** Schwelle ist sein Minimum über $t$ (Raster, dann feste Verfeinerung). **Eigene Schwellen:** $t_g = t_0 - s_g$; dann sind die Quoten beider Gruppen gleich den Quoten ohne Anpassung, und die Gruppe mit dem größeren Spielraum zahlt mehr.

**Warum das Verhältnis sinkt.** Für $s_B < 1$ wächst $(1-\Phi(t+s_B))/(1-\Phi(t+1))$ mit $t$, weil die Ausfallrate $\varphi/(1-\Phi)$ der Normalverteilung wächst; eine tiefere Schwelle macht das Verhältnis also kleiner. Der Abstand ist der Anteil der Standardnormalverteilung zwischen $t+s_B$ und $t+1$; er ist am größten bei $t = -(1+s_B)/2$.

**Literatur.** S. Milli, J. Miller, A. D. Dragan, M. Hardt, *The Social Cost of Strategic Classification*, arXiv 1808.08460v2: soziale Last; ist bei gleicher Merkmalsverteilung der Berechtigten eine Gruppe um einen Faktor teurer, wird der Abstand mit strengerer Schwelle nicht kleiner (Theorem 4.2). L. Hu, N. Immorlica, J. Wortman Vaughan, *The Disparate Effects of Strategic Manipulation*, arXiv 1808.08646v4: Bei Klassen ohne Überlappung und gleicher wahrer Grenze für beide Gruppen macht jede nicht unterlegene gemeinsame Schwelle bei der begünstigten Gruppe nur die eine, bei der benachteiligten nur die andere Fehlerart. Beide Arbeiten betrachten Bewertete, die angenommen werden wollen; hier wollen sie nicht geprüft werden.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
