"""Jede Zahl aus README, App-Texten, Hilfetexten und Preset-Texten, neu gerechnet.

Die Rechnung hier ist bewusst eigenständig (math.erfc statt scipy, eigene Formeln, eigene Suche), damit sie nicht nur den Code der Demo wiederholt.
Verglichen wird die gerundete Anzeige."""

import math
import os
import re
from functools import lru_cache
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import wtl_constants as C

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def Phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def Q(x):
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def dichte(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def naiv_t(anteil=0.2, preis=3.0):
    return 1.0 + math.log((1 - anteil) / (anteil * preis)) / 2.0


T0 = naiv_t()
STUFE = {"1": 1.0, "0,8": 0.8, "⅔": 2 / 3, "½": 0.5, "⅓": 1 / 3, "0,2": 0.2, "0,1": 0.1, "0": 0.0}


def g(t, s, anteil=0.2, preis=3.0):
    """Kennzahlen einer Gruppe mit Spielraum s bei Schwelle t (Anteile, Kosten je einwandfreie Lieferung)."""
    unn, durch = Q(t + s), Phi(t + s - 2)
    bez = 0.0 if s == 0 else (dichte(t) - dichte(t + s) - t * (Phi(t + s) - Phi(t))) / s
    mind = math.inf if s == 0 else (dichte(t) - t * Q(t)) / s
    return dict(unn=unn, durch=durch, bez=bez, last=bez + unn, mind=mind, schaden=preis * anteil * durch + (1 - anteil) * unn)


@lru_cache(maxsize=None)
def beste(s_b, anteil=0.2, preis=3.0, q_b=0.5):
    """(Schwelle, Schaden): grobes Raster, dann goldener Schnitt. Ein einziges lokales Minimum wird mitgeprüft."""
    def v(t):
        return (1 - q_b) * g(t, 1.0, anteil, preis)["schaden"] + q_b * g(t, s_b, anteil, preis)["schaden"]

    t0 = naiv_t(anteil, preis)
    raster = [t0 - 3.0 + 0.05 * i for i in range(101)]
    werte = [v(t) for t in raster]
    lokal = [i for i in range(1, 100) if werte[i] < werte[i - 1] and werte[i] <= werte[i + 1]]
    assert len(lokal) == 1, (s_b, anteil, preis, q_b)
    u, o = raster[lokal[0] - 1], raster[lokal[0] + 1]
    gr = (math.sqrt(5) - 1) / 2
    for _ in range(45):
        x1, x2 = o - gr * (o - u), u + gr * (o - u)
        if v(x1) < v(x2):
            o = x2
        else:
            u = x1
    t = (u + o) / 2
    return t, v(t)


def regeln(s_b):
    t, _ = beste(s_b)
    return {
        "naiv": (T0, T0, g(T0, 1.0), g(T0, s_b)),
        "gemeinsam": (t, t, g(t, 1.0), g(t, s_b)),
        "eigen": (T0 - 1, T0 - s_b, g(T0 - 1, 1.0), g(T0 - s_b, s_b)),
    }


def komma(x, stellen=1):
    text = f"{x:.{stellen}f}"
    if float(text) == 0.0:
        text = text.lstrip("-")
    return text.replace(".", ",").replace("-", "−")


def zahl(text):
    return float(text.strip().replace("−", "-").replace(",", "."))


def tabelle(kopfzeile_beginnt):
    zeilen = README.splitlines()
    start = next(i for i, z in enumerate(zeilen) if z.startswith(kopfzeile_beginnt))
    daten = []
    for z in zeilen[start + 2:]:
        if not z.startswith("|"):
            break
        daten.append([zelle.strip() for zelle in z.strip("|").split("|")])
    return daten


def zeile_der_tabelle(r):
    """Eine Regel als die Zellen der README-Tabelle (Reihenfolge der Zeilen)."""
    ta, tb, a, b = r
    return [
        f"{komma(ta, 2)} / {komma(tb, 2)}",
        f"{komma(100 * a['unn'])} / {komma(100 * b['unn'])}",
        komma(100 * (b["unn"] - a["unn"])),
        komma(b["unn"] / a["unn"], 2),
        f"{komma(100 * a['durch'])} / {komma(100 * b['durch'])}",
        f"{komma(a['bez'], 3)} / {komma(b['bez'], 3)}",
        f"{komma(a['last'], 3)} / {komma(b['last'], 3)}",
        f"{komma(a['mind'], 3)} / {komma(b['mind'], 3)}",
        komma(0.5 * (a["schaden"] + b["schaden"]), 3),
    ]


def test_tabelle_ein_drittel():
    daten = tabelle("| Je Gruppe A / B | naive Regel")
    r = regeln(1 / 3)
    for spalte, name in ((1, "naiv"), (2, "gemeinsam"), (3, "eigen")):
        assert [z[spalte] for z in daten] == zeile_der_tabelle(r[name]), name


def test_tabelle_nach_spielraum_und_an_jeder_stufe_waechst_der_abstand():
    daten = tabelle("| Spielraum B | Kostenfaktor")
    assert [z[0] for z in daten] == list(STUFE)
    faktoren = ["1", "1,25", "1,5", "2", "3", "5", "10", "–"]
    for (name, faktor, schwelle, abstand, verh), erwartet_faktor in zip(daten, faktoren):
        s = STUFE[name]
        r = regeln(s)
        _, _, na, nb = r["naiv"]
        t, _, ga, gb = r["gemeinsam"]
        assert faktor == erwartet_faktor and schwelle == komma(t, 2)
        assert abstand == f"{komma(100 * (nb['unn'] - na['unn']))} → {komma(100 * (gb['unn'] - ga['unn']))}"
        assert verh == f"{komma(nb['unn'] / na['unn'], 2)} → {komma(gb['unn'] / ga['unn'], 2)}"
        if s < 1:
            assert gb["unn"] - ga["unn"] > nb["unn"] - na["unn"] and gb["unn"] / ga["unn"] < nb["unn"] / na["unn"]
    assert "An allen sieben Stufen unter 1 wächst der Abstand und sinkt das Verhältnis." in README


def test_saetze_zu_den_lasten():
    r = regeln(1 / 3)
    _, _, na, nb = r["naiv"]
    _, _, ga, gb = r["gemeinsam"]
    assert f"({komma(ga['bez'], 3)} gegen {komma(gb['bez'], 3)} je einwandfreie Lieferung)" in README
    assert ga["bez"] > gb["bez"]
    assert f"wächst von {komma(nb['last'] - na['last'], 3)} auf {komma(gb['last'] - ga['last'], 3)}" in README
    assert f"sinkt von {komma(nb['last'] / na['last'], 2)} auf {komma(gb['last'] / ga['last'], 2)}" in README
    nicht = lambda a, b: (1 - a["unn"]) / (1 - b["unn"])       # noqa: E731
    assert f"steigt von {komma(nicht(na, nb), 2)} auf {komma(nicht(ga, gb), 2)}" in README
    _, _, ea, eb = r["eigen"]
    assert ea["unn"] == pytest.approx(eb["unn"]) and ea["durch"] == pytest.approx(eb["durch"]) and ea["last"] > eb["last"]


@pytest.fixture(scope="module")
def raster():
    """Alle 140 Fälle: je Fall (Preis, Anteil, s_B, Abstand wächst, Verhältnis sinkt, Last wächst, über der Grenze)."""
    faelle = []
    for preis in (1.0, 3.0, 10.0, 30.0):
        for anteil in (0.05, 0.1, 0.2, 0.35, 0.5):
            for s in (0.8, 2 / 3, 0.5, 1 / 3, 0.2, 0.1, 0.0):
                t0 = naiv_t(anteil, preis)
                t, _ = beste(s, anteil, preis)
                na, nb = g(t0, 1.0, anteil, preis), g(t0, s, anteil, preis)
                ga, gb = g(t, 1.0, anteil, preis), g(t, s, anteil, preis)
                faelle.append((preis, anteil, s, gb["unn"] - ga["unn"] > nb["unn"] - na["unn"], gb["unn"] / ga["unn"] < nb["unn"] / na["unn"],
                               gb["last"] - ga["last"] > nb["last"] - na["last"], t >= -(1 + s) / 2))
    return faelle


def test_zaehlung_wann_der_abstand_schrumpft(raster):
    n = len(raster)
    waechst = sum(f[3] for f in raster)
    schrumpft = [f for f in raster if not f[3]]
    ueber = [f for f in raster if f[6]]
    assert (n, waechst, len(schrumpft)) == (140, 127, 13)
    assert all(f[0] >= 10 and f[1] >= 0.35 for f in schrumpft)
    assert sum(f[4] for f in raster) == 140
    assert sum(f[5] for f in raster) == 117
    assert len(ueber) == 110 and all(f[3] for f in ueber)
    for satz in ["Raster mit 140 Fällen", "wächst in 127 Fällen und schrumpft in 13", "Preisverhältnis ab 10 : 1", "ab 0,35",
                 "sinkt in allen 140", "wächst in 117 Fällen", "(110 der 140 Fälle, ohne\n  Ausnahme)"]:
        assert satz in README, satz


def test_raster_der_konstanten_ist_das_hier_gerechnete():
    assert C.RASTER_PREISE == (1.0, 3.0, 10.0, 30.0) and C.RASTER_ANTEILE == (0.05, 0.1, 0.2, 0.35, 0.5)
    assert C.RASTER_SPIELRAUM_B == (0.8, 2 / 3, 0.5, 1 / 3, 0.2, 0.1, 0.0)


def abstand_bei_anteil_b(q_b):
    t, _ = beste(1 / 3, q_b=q_b)
    return 100 * (g(t, 1 / 3)["unn"] - g(t, 1.0)["unn"])


def test_groesse_der_gruppe_b():
    werte = [komma(abstand_bei_anteil_b(q)) for q in (0.1, 0.2, 0.5, 0.8)]
    naiv = 100 * (g(T0, 1 / 3)["unn"] - g(T0, 1.0)["unn"])
    satz = f"{werte[0]}, {werte[1]}, {werte[2]} und {werte[3]} je 100 (naiv jeweils {komma(naiv)})"
    assert satz in README.replace("\n", " ")


def test_saetze_der_readme():
    t, _ = beste(1 / 3)
    for satz in [
        "einwandfreier Lieferungen normalverteilt um 0, fehlerhafter um 2, beide mit Streuung 1",
        "Eine durchgelassene fehlerhafte Lieferung kostet 3, eine unnötig geprüfte einwandfreie 1",
        "Anteil fehlerhaft 0,2",
        f"die beste, wenn niemand etwas ändert ({komma(T0, 2)})",
        f"(bei Spielraum ⅓ von B: {komma(t, 2)})",
    ]:
        assert satz in README, satz
    r = regeln(1 / 3)
    _, _, na, nb = r["naiv"]
    _, _, ga, gb = r["gemeinsam"]
    satz = (f"deren Abstand von {komma(100 * (nb['unn'] - na['unn']))} auf {komma(100 * (gb['unn'] - ga['unn']))} je 100, während das Verhältnis "
            f"von {komma(nb['unn'] / na['unn'], 2)} auf {komma(gb['unn'] / ga['unn'], 2)} sinkt")
    assert satz in README.replace("\n", " ")


def _app(**params):
    at = AppTest.from_file(str(ROOT / "app.py"))
    for k, v in params.items():
        at.query_params[k] = v
    at.run(timeout=int(os.environ.get("APPTEST_TIMEOUT", "300")))
    assert not at.exception
    return at


def _texte(at) -> str:
    return "\n".join([m.value for m in at.markdown] + [c.value for c in at.caption] + [e.value for art in (at.success, at.info, at.warning) for e in art])


def test_zahlen_im_festen_app_text():
    text = _texte(_app())
    werte = [komma(abstand_bei_anteil_b(q)) for q in (0.1, 0.2, 0.5, 0.8)]
    naiv = komma(100 * (g(T0, 1 / 3)["unn"] - g(T0, 1.0)["unn"]))
    for satz in [
        "Von 100 Lieferungen sind im Mittel 20 fehlerhaft",
        "Gruppe A hat 1",
        "durchgelassen fehlerhaft kostet 3, unnötig geprüft 1",
        "Ein festes Raster mit 140 Fällen",
        "in **127** Fällen und schrumpft in **13**",
        "110 der 140 Fälle",
        f"Abstand mit der reparierten Schwelle {werte[0]}, {werte[1]}, {werte[2]} und {werte[3]} je 100 (naiv jeweils {naiv})",
        r"$\mu = 2$", r"$\pi = 0{,}2$", r"$c_F = 3$, $c_E = 1$",
    ]:
        assert satz in " ".join(text.split()), satz


def test_zahlen_in_hilfetexten_und_presets():
    at = _app()
    assert "dreimal so viel" in at.sidebar.select_slider(key="spielraum_b_wahl").proto.help
    r = regeln(1 / 3)
    _, _, na, nb = r["naiv"]
    _, _, ga, gb = r["gemeinsam"]
    h = C.PRESET_HELP
    assert (f"von {komma(100 * (nb['unn'] - na['unn']))} auf {komma(100 * (gb['unn'] - ga['unn']))} je 100" in h["B hat ein Drittel"]
            and f"von {komma(nb['unn'] / na['unn'], 2)} auf {komma(gb['unn'] / ga['unn'], 2)}" in h["B hat ein Drittel"])
    assert "Spielraum 1" in h["Gleicher Spielraum"]


@pytest.mark.parametrize("b,eigene", [("0.33", False), ("0.33", True), ("0.8", False), ("0", False), ("0", True), ("1", False)])
def test_kennzahlen_und_tabelle_der_app(b, eigene):
    at = _app(b=b, eigene="1" if eigene else "0")
    s = C.SPIELRAUM_B[b]
    r = regeln(s)
    _, _, na, nb = r["naiv"]
    ta, tb, a, bb = r["eigen" if eigene else "gemeinsam"]
    werte = {m.label: m.value for m in at.metric}
    assert werte == {
        "Abstand B − A, je 100": komma(100 * (bb["unn"] - a["unn"])),
        "Verhältnis B : A": komma(bb["unn"] / a["unn"], 2),
        "Schaden je Lieferung": komma(0.5 * (a["schaden"] + bb["schaden"]), 3),
    }
    text = _texte(at)
    for zeile in (
        f"| Schwelle | {komma(T0, 2)} / {komma(T0, 2)} | {komma(ta, 2)} / {komma(tb, 2)} |",
        f"| Änderungskosten je Einwandfreie | {komma(na['bez'], 3)} / {komma(nb['bez'], 3)} | {komma(a['bez'], 3)} / {komma(bb['bez'], 3)} |",
        f"| Last je Einwandfreie | {komma(na['last'], 3)} / {komma(nb['last'], 3)} | {komma(a['last'], 3)} / {komma(bb['last'], 3)} |",
        f"| Fehlerhafte durchgelassen, je 100 | {komma(100 * na['durch'])} / {komma(100 * nb['durch'])} | {komma(100 * a['durch'])} / {komma(100 * bb['durch'])} |",
    ):
        assert zeile in text, zeile
    _, _, ga, gb = r["gemeinsam"]
    if s > 0:
        assert f"| Gruppe A / B | {komma(na['mind'], 3)} / {komma(nb['mind'], 3)} | {komma(ga['mind'], 3)} / {komma(gb['mind'], 3)} |" in text
        assert gb["mind"] / ga["mind"] == pytest.approx(1 / s)           # Verhältnis = Kostenfaktor von B
        assert f"| Verhältnis B : A | {komma(nb['mind'] / na['mind'], 2)} | {komma(1 / s, 2)} |" in text
    else:
        assert "nicht definiert" in text and f"Für Gruppe A: {komma(na['mind'], 3)} unter der naiven" in text
    assert not re.search(r"\d\.\d+ (je|gegen)", text), "Dezimalpunkt im sichtbaren Text"
