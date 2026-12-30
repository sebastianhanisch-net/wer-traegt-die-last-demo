"""Randfälle: alle Stufen, jedes Preset mit erwarteter Verdikt-Zeile, Eingaben aus der Adresszeile, Bild."""

import math

import pytest

import wtl_constants as C
import wtl_evaluation as ev
import wtl_presets as P
import wtl_visualization as vis


@pytest.mark.parametrize("stufe", C.STUFEN_SCHLUESSEL)
@pytest.mark.parametrize("eigene", [False, True])
def test_alle_stufen_bleiben_in_den_achsen(stufe, eigene):
    a = ev.analyse(stufe, eigene)
    for regel in (a.naiv, a.repariert, a.gemeinsam):
        for g in (regel.a, regel.b):
            assert C.X_BEREICH[0] < g.schwelle < C.X_BEREICH[1]
            assert 0 <= g.unnoetig <= C.Y_UNNOETIG_MAX and 0 <= g.durchgelassen <= 100
            assert g.bezahlt >= 0 and g.last >= g.bezahlt
            assert g.mindest > 0 and (math.isinf(g.mindest) == (g.spielraum == 0))


def test_ohne_spielraum_b_keine_aenderungskosten():
    a = ev.analyse("0", False)
    assert a.repariert.b.bezahlt == 0.0 and math.isinf(a.repariert.b.mindest)


def test_gleiche_gruppen_haben_gleiche_zahlen():
    a = ev.analyse("1", False)
    for regel in (a.naiv, a.repariert):
        assert regel.a == regel.b and regel.abstand == 0 and regel.verhaeltnis == 1


@pytest.mark.parametrize("name,art,anfang", [
    ("Gleicher Spielraum", "info", "**Die Gruppen sind gleich.**"),
    ("B hat ein Drittel", "warning", "**Der Abstand wächst"),
    ("Eigene Schwellen", "info", "**Die Prüfquoten sind gleich"),
])
def test_jedes_preset_hat_seine_verdikt_zeile(name, art, anfang):
    preset = C.PRESETS[name]
    got, text = ev.verdict_abstand(ev.analyse(preset["b"], preset["eigene"]))
    assert got == art and text.startswith(anfang)


def test_werte_aus_der_adresszeile():
    assert P.stufe_aus("0.33") == "0.33" and P.stufe_aus("0.3") == "0.33" and P.stufe_aus("0.7") == "0.67"
    assert P.stufe_aus("99") == "1" and P.stufe_aus("-5") == "0"
    assert P.schalter_aus("1") is True and P.schalter_aus("False") is False
    for kaputt in ("abc", "nan", "inf", ""):
        with pytest.raises(ValueError):
            P.stufe_aus(kaputt)
    with pytest.raises(ValueError):
        P.schalter_aus("ja")


def test_bild_zeigt_die_schwellen_und_den_abstand():
    a = ev.analyse("0.33", False)
    namen = {t.name: t for t in vis.figur_quoten(a).data}
    assert set(namen) == {"Gruppe A", "Gruppe B", "naive Schwelle", "reparierte Schwelle", "Abstand naiv", "Abstand repariert"}
    assert list(namen["reparierte Schwelle"].x) == [a.repariert.a.schwelle] * 2
    assert list(namen["Abstand repariert"].y) == [a.repariert.a.unnoetig, a.repariert.b.unnoetig]


def test_bild_bei_eigenen_schwellen_hat_zwei_schwellen_und_waagerechten_abstand():
    a = ev.analyse("0.33", True)
    namen = {t.name: t for t in vis.figur_quoten(a).data}
    assert "Schwelle A" in namen and "Schwelle B" in namen and "reparierte Schwelle" not in namen
    y = namen["Abstand repariert"].y
    assert y[0] == pytest.approx(y[1], abs=1e-9)


def test_alle_achsen_sind_fest():
    fig = vis.figur_quoten(ev.analyse("0", False))
    achsen = [fig.layout[k] for k in fig.layout.to_plotly_json() if k.startswith(("xaxis", "yaxis"))]
    assert achsen and all(x.fixedrange for x in achsen)
