"""Verdikt an von Hand gesetzten Werten: jeder Zweig und jede Zahl im Text (DEMO-PLAYBOOK §12); dazu die Reglerstufen."""

import dataclasses

import pytest

import wtl_constants as C
import wtl_evaluation as ev


def gruppe(**neu):
    basis = dict(schwelle=0.5, spielraum=1.0, unnoetig=10.0, durchgelassen=30.0, bezahlt=0.1, last=0.2, mindest=0.3)
    basis.update(neu)
    return ev.Gruppe(**basis)


def analyse(spielraum_b=1 / 3, eigene=False, naiv=None, repariert=None):
    naiv = naiv or ev.Regel(gruppe(unnoetig=2.0), gruppe(unnoetig=8.0), 0.3)
    repariert = repariert or ev.Regel(gruppe(unnoetig=7.0, durchgelassen=19.6, last=0.268), gruppe(unnoetig=21.0, durchgelassen=19.6, last=0.165), 0.2)
    return ev.Analysis(stufe="0.33", spielraum_b=spielraum_b, eigene=eigene, t0=1.1, naiv=naiv, gemeinsam=repariert, repariert=repariert)


def test_gleiche_gruppen():
    for eigene in (False, True):
        art, text = ev.verdict_abstand(analyse(spielraum_b=1.0, eigene=eigene))
        assert art == "info" and text.startswith("**Die Gruppen sind gleich.**")


def test_gemeinsame_schwelle_nennt_beide_masse():
    art, text = ev.verdict_abstand(analyse())
    assert art == "warning"
    assert "Der Abstand wächst von 6,0 auf 14,0 je 100" in text and "Verhältnis sinkt von 4,00 auf 3,00" in text
    assert "entscheidet also das Maß" in text


def test_eigene_schwellen_nennen_die_umkehr():
    art, text = ev.verdict_abstand(analyse(eigene=True, repariert=ev.Regel(
        gruppe(unnoetig=12.6, durchgelassen=19.6, last=0.268), gruppe(unnoetig=12.6, durchgelassen=19.6, last=0.165), 0.219)))
    assert art == "info" and "die höhere Last hat jetzt Gruppe A" in text
    assert "12,6 von 100 einwandfreien" in text and "19,6 von 100 fehlerhaften" in text and "A 0,268, bei B 0,165" in text
    assert "verwendet werden darf" in text


@pytest.mark.parametrize("stufe", [s for s in C.STUFEN_SCHLUESSEL if s != "1"])
def test_an_jeder_stufe_waechst_der_abstand_und_sinkt_das_verhaeltnis(stufe):
    a = ev.analyse(stufe, False)
    assert a.repariert.abstand > a.naiv.abstand > 0
    assert 1 < a.repariert.verhaeltnis < a.naiv.verhaeltnis
    assert ev.verdict_abstand(a)[0] == "warning"


@pytest.mark.parametrize("stufe", [s for s in C.STUFEN_SCHLUESSEL if s != "1"])
def test_eigene_schwellen_an_jeder_stufe_gleiche_quoten_und_umkehr(stufe):
    r = ev.analyse(stufe, True).repariert
    assert r.a.unnoetig == pytest.approx(r.b.unnoetig, abs=1e-9) and r.a.durchgelassen == pytest.approx(r.b.durchgelassen, abs=1e-9)
    assert r.abstand == pytest.approx(0.0, abs=1e-9) and r.a.last > r.b.last and r.a.bezahlt > r.b.bezahlt


def test_dezimalkomma_minuszeichen_und_delta():
    assert ev.komma(-0.856) == "−0,86" and ev.komma(-0.0001) == "0,00"
    assert ev.delta_text(0.0, 1) is None and ev.delta_text(0.04, 1) is None
    assert ev.delta_text(8.26, 1) == "+8,3 gegen naiv"
    assert ev.delta_text(-1.338, 2) == "-1,34 gegen naiv"            # ASCII-Minus: daran erkennt Streamlit die Richtung
    for wert, stellen in ((20.0, 1), (-7.9, 2), (-0.999, 3)):
        assert len(ev.delta_text(wert, stellen)) <= 25
