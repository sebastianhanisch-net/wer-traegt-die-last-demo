"""AppTest: Standard, jedes Preset, jede Stufe, Schalter, Permalink, PDF."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import wtl_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**params) -> AppTest:
    at = AppTest.from_file(APP_PATH)
    for key, value in params.items():
        at.query_params[key] = value
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _kennzahlen(at) -> dict:
    return {m.label: m.value for m in at.metric}


def test_standard_zeigt_ein_drittel():
    at = _fresh_app()
    assert _kennzahlen(at) == {"Abstand B − A, je 100": "13,6", "Verhältnis B : A": "3,02", "Schaden je Lieferung": "0,237"}
    assert [m.delta for m in at.metric] == ["+8,3 gegen naiv", "-1,34 gegen naiv", "-0,055 gegen naiv"]
    assert len(at.warning) == 1 and "Der Abstand wächst" in at.warning[0].value
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"


@pytest.mark.parametrize("name,abstand,verhaeltnis,schaden", [("Gleicher Spielraum", "0,0", "1,00", "0,219"),
                                                             ("B hat ein Drittel", "13,6", "3,02", "0,237"),
                                                             ("Eigene Schwellen", "0,0", "1,00", "0,219")])
def test_jedes_preset(name, abstand, verhaeltnis, schaden):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
    assert not at.exception
    k = _kennzahlen(at)
    assert (k["Abstand B − A, je 100"], k["Verhältnis B : A"], k["Schaden je Lieferung"]) == (abstand, verhaeltnis, schaden)


@pytest.mark.parametrize("stufe", C.STUFEN_SCHLUESSEL)
def test_jede_stufe_und_der_schalter(stufe):
    at = _fresh_app()
    at.sidebar.select_slider(key="spielraum_b_wahl").set_value(stufe).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    at.sidebar.toggle(key="eigene_wahl").set_value(True).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]


def test_ohne_spielraum_meldet_die_mindestkosten_als_nicht_definiert():
    at = _fresh_app(b="0")
    texte = " ".join(m.value for m in at.markdown)
    assert "nicht definiert" in texte and "**inf**" not in texte and "inf /" not in texte


def test_permalink_wird_uebernommen_und_eingerastet():
    at = _fresh_app(b="0.5", eigene="1")
    assert at.sidebar.select_slider(key="spielraum_b_wahl").value == "0.5"
    assert at.sidebar.toggle(key="eigene_wahl").value is True
    at = _fresh_app(b="0.21")
    assert at.sidebar.select_slider(key="spielraum_b_wahl").value == "0.2"


@pytest.mark.parametrize("kaputt", ["abc", "nan", "inf", "-7", "1e99"])
def test_kaputte_adresszeile_bricht_nichts(kaputt):
    at = _fresh_app(b=kaputt, eigene=kaputt)
    assert at.sidebar.select_slider(key="spielraum_b_wahl").value in C.STUFEN_SCHLUESSEL


def test_adresszeile_spiegelt_die_einstellung():
    at = _fresh_app()
    at.sidebar.toggle(key="eigene_wahl").set_value(True).run(timeout=TIMEOUT)
    assert at.query_params["eigene"] in ("1", ["1"]) and at.query_params["b"] in ("0.33", ["0.33"])


def test_pdf_wird_auf_klick_erzeugt():
    at = _fresh_app()
    assert not at.get("download_button")
    at.button(key="pdf_knopf").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert at.get("download_button")
    assert at.session_state["pdf"][0].startswith(b"%PDF")
    at.sidebar.select_slider(key="spielraum_b_wahl").set_value("0.5").run(timeout=TIMEOUT)
    assert not at.get("download_button")          # ein alter Bericht wird nicht zur neuen Einstellung angeboten


def test_kurze_beschriftungen():
    for params in ({}, {"b": "0", "eigene": "1"}, {"b": "0.8"}):
        at = _fresh_app(**params)
        for m in at.metric:
            assert len(m.label) <= 25 and len(m.delta) <= 25
