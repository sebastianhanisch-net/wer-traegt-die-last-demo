"""Kern gegen die Handrechnung mit vier Lieferungen je Gruppe und Eigenschaften der Formeln."""

import math

import numpy as np
import pytest

import wtl_constants as C
import wtl_model as M

SPIELRAUM = {"A": 2.0, "B": 1.0}


def bilanz(mini, gruppe, t):
    """(durchgelassene Werte, unnötig geprüfte Werte, bezahlt, Last, Mindestkosten, Schaden) der einen Gruppe bei Schwelle t."""
    x = np.array(mini[0])
    fehl = np.array(mini[1])
    s = SPIELRAUM[gruppe]
    _, geprueft, bezahlt = M.antwort(x, t, s)
    durch = [float(v) for v in x[fehl & ~geprueft]]
    unnoetig = [float(v) for v in x[~fehl & geprueft]]
    gezahlt = float(bezahlt[~fehl].sum())
    mindest = float(sum(max(0.0, v - t) / s for v in x[~fehl]))
    return durch, unnoetig, gezahlt, gezahlt + len(unnoetig), mindest, 3 * len(durch) + len(unnoetig)


def test_naive_schwelle_ohne_antwort_und_mit(mini):
    a, b = bilanz(mini, "A", 4.5), bilanz(mini, "B", 4.5)
    assert a[0] == [5.0, 6.0] and b[0] == [5.0] and a[1] == b[1] == []
    assert a[5] + b[5] == 9


def test_beste_gemeinsame_schwelle_hat_schaden_1(mini):
    werte = {t: bilanz(mini, "A", t)[5] + bilanz(mini, "B", t)[5] for t in np.arange(0.25, 9.0, 0.5)}
    assert min(werte.values()) == 1 and werte[2.25] == 1 and werte[2.75] == 1


def test_gemeinsame_schwelle_2_5_lasten_und_mindestkosten(mini):
    a, b = bilanz(mini, "A", 2.5), bilanz(mini, "B", 2.5)
    assert a[:2] == ([], []) and b[:2] == ([], [4.0])
    assert a[2] == pytest.approx(1.0) and b[2] == pytest.approx(0.5)
    assert a[3] == pytest.approx(1.0) and b[3] == pytest.approx(1.5)
    assert a[4] == pytest.approx(1.0) and b[4] == pytest.approx(2.0)


def test_eigene_schwellen_kehren_die_lasten_um(mini):
    a, b = bilanz(mini, "A", 2.5), bilanz(mini, "B", 3.5)
    assert a[5] == 0 and b[5] == 0 and a[3] == pytest.approx(1.0) and b[3] == pytest.approx(0.5)


def test_zu_hohe_gemeinsame_schwelle_nur_bei_a_durchgelassen(mini):
    a, b = bilanz(mini, "A", 3.5), bilanz(mini, "B", 3.5)
    assert a[0] == [5.0] and a[1] == [] and b[0] == [] and b[1] == []


@pytest.mark.parametrize("t", [2.25, 2.5, 2.75, 3.0, 3.25, 3.5])
def test_gespiegelte_fehlerrichtung_nach_hu(mini, t):
    assert bilanz(mini, "A", t)[1] == [] and bilanz(mini, "B", t)[0] == []


def test_gleichstand_wird_geaendert_und_ohne_spielraum_aendert_niemand():
    aendert, geprueft, bezahlt = M.antwort([3.0, 3.0 + 1e-9], 1.0, 2.0)
    assert list(aendert) == [True, False] and list(geprueft) == [False, True] and bezahlt[0] == pytest.approx(1.0)
    aendert, geprueft, bezahlt = M.antwort([1.0, 1.0 - 1e-9], 1.0, 0.0)
    assert not aendert.any() and list(geprueft) == [True, False] and not bezahlt.any()


def test_naive_schwelle_liegt_auf_dem_minimum_ohne_anpassung():
    t = np.linspace(-2, 4, 600001)
    werte = M.schaden_gruppe(t, 0.0)
    assert t[np.argmin(werte)] == pytest.approx(M.schwelle_ohne_anpassung(), abs=2e-5)


def test_ohne_spielraum_keine_aenderungskosten_und_keine_mindestkosten():
    assert M.aenderungskosten(0.5, 0.0) == 0.0 and math.isinf(M.mindestkosten(0.5, 0.0))
    assert M.last(0.5, 0.0) == pytest.approx(float(M.anteil_unnoetig(0.5, 0.0)))


@pytest.mark.parametrize("s_b", [C.SPIELRAUM_B[k] for k in C.STUFEN_SCHLUESSEL])
def test_beste_gemeinsame_liegt_zwischen_den_eigenen_und_ist_das_minimum(s_b):
    t, wert = M.beste_gemeinsame_schwelle(s_b)
    t0 = M.schwelle_ohne_anpassung()
    assert t0 - 1.0 - 1e-6 <= t <= t0 - s_b + 1e-6
    fein = np.linspace(-6, 6, 240001)
    assert wert == pytest.approx(float(M.schaden(fein, fein, s_b).min()), abs=1e-9)
    assert wert < min(0.8, 0.6)                       # „alles prüfen“ und „nichts prüfen“ sind schlechter


def test_gleicher_spielraum_gibt_die_schwelle_des_gemeinsamen_falls():
    t, _ = M.beste_gemeinsame_schwelle(1.0)
    assert t == pytest.approx(M.schwelle_ohne_anpassung() - 1.0, abs=1e-6)


@pytest.mark.parametrize("s_b", [0.8, 0.5, 1 / 3, 0.2, 0.0])
def test_bei_gemeinsamer_schwelle_prueft_b_nie_weniger_und_laesst_nie_mehr_durch(s_b):
    t = np.linspace(-3, 3, 601)
    assert np.all(M.anteil_unnoetig(t, s_b) >= M.anteil_unnoetig(t, 1.0))
    assert np.all(M.anteil_durchgelassen(t, s_b) <= M.anteil_durchgelassen(t, 1.0))


@pytest.mark.parametrize("s_b", [0.8, 0.5, 1 / 3, 0.0])
def test_verhaeltnis_der_pruefquoten_faellt_beim_senken(s_b):
    t = np.arange(-5.0, 5.001, 0.01)
    verhaeltnis = M.anteil_unnoetig(t, s_b) / M.anteil_unnoetig(t, 1.0)
    assert np.all(np.diff(verhaeltnis) > 0)
    abstand = M.anteil_unnoetig(t, s_b) - M.anteil_unnoetig(t, 1.0)
    assert t[np.argmax(abstand)] == pytest.approx(-(1 + s_b) / 2, abs=0.006)
