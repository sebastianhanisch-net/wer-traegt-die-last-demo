"""Orakel: andere Rechenwege als die geschlossenen Formeln der Demo.

(1) Quoten, bezahlte Kosten und Mindestkosten per numerischer Integration (scipy.integrate.quad).
(2) 200 000 SplitMix64-Lieferungen, je Lieferung beide Möglichkeiten (ändern oder nicht) nach ihrem Nutzen verglichen (Band von 4 Standardfehlern).
(3) Beste gemeinsame Schwelle durch Auszählen auf einem groben Gitter über den ganzen Bereich."""

import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import ndtri

import wtl_constants as C
import wtl_model as M
from wtl_rng import SplitMix64

N = 200_000


def _stichprobe():
    rng = SplitMix64(7401)
    u = np.array([rng.random() for _ in range(3 * N)]).reshape(3, N)
    fehlerhaft = u[0] < C.ANTEIL_FEHLERHAFT
    x = ndtri(np.maximum(u[1], 1e-12)) + C.MU * fehlerhaft
    gruppe_b = u[2] >= 0.5
    return x, fehlerhaft, gruppe_b


X, FEHLERHAFT, GRUPPE_B = _stichprobe()


def beste_antwort(x, t, spielraum):
    """Je Lieferung: Ändern bringt 1 (Prüfung vermieden) und kostet (x − t) / s; nichts tun bringt 0. Bei Gleichstand wird geändert."""
    erreicht = x >= t
    if spielraum == 0:
        return erreicht, np.zeros(len(x))
    nutzen_aendern = 1.0 - (x - t) / spielraum
    aendert = erreicht & (nutzen_aendern >= 0.0)
    return erreicht & ~aendert, np.where(aendert, (x - t) / spielraum, 0.0)


def test_orakel_am_handbeispiel():
    geprueft, bezahlt = beste_antwort(np.array([3.0, 4.0, 5.0, 6.0]), 4.5, 1.0)
    assert list(geprueft) == [False, False, False, True] and list(bezahlt) == [0.0, 0.0, 0.5, 0.0]


def _phi(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def test_formeln_gegen_numerische_integration_auf_zufaelligen_beispielen():
    rng = SplitMix64(17)
    for _ in range(80):
        s = 0.05 + 0.95 * rng.random()
        t = -2.0 + 4.0 * rng.random()
        unnoetig = quad(_phi, t + s, 14, epsabs=1e-12)[0]
        durch = quad(_phi, -14, t + s - C.MU, epsabs=1e-12)[0]
        bezahlt = quad(lambda x: (x - t) / s * _phi(x), t, t + s, epsabs=1e-13)[0]
        mindest = quad(lambda x: (x - t) / s * _phi(x), t, 14, epsabs=1e-13)[0]
        assert float(M.anteil_unnoetig(t, s)) == pytest.approx(unnoetig, abs=1e-10)
        assert float(M.anteil_durchgelassen(t, s)) == pytest.approx(durch, abs=1e-10)
        assert M.aenderungskosten(t, s) == pytest.approx(bezahlt, abs=1e-9)
        assert M.mindestkosten(t, s) == pytest.approx(mindest, abs=1e-9)
        assert M.last(t, s) == pytest.approx(bezahlt + unnoetig, abs=1e-9)


@pytest.mark.parametrize("stufe", ["0.8", "0.33", "0"])
def test_stichprobe_je_lieferung_gegen_die_exakten_werte(stufe):
    s_b = C.SPIELRAUM_B[stufe]
    t, _ = M.beste_gemeinsame_schwelle(s_b)
    for maske, s in ((~GRUPPE_B, 1.0), (GRUPPE_B, s_b)):
        einw = maske & ~FEHLERHAFT
        fehl = maske & FEHLERHAFT
        geprueft_e, bezahlt = beste_antwort(X[einw], t, s)
        geprueft_f, _ = beste_antwort(X[fehl], t, s)
        for gemessen, formel, n in ((geprueft_e.mean(), float(M.anteil_unnoetig(t, s)), einw.sum()),
                                    ((~geprueft_f).mean(), float(M.anteil_durchgelassen(t, s)), fehl.sum())):
            assert abs(gemessen - formel) <= 4 * math.sqrt(formel * (1 - formel) / n)
        assert abs(bezahlt.mean() - M.aenderungskosten(t, s)) <= 4 * bezahlt.std() / math.sqrt(einw.sum()) + 1e-4


def test_beste_gemeinsame_schwelle_durch_auszaehlen():
    schwellen = np.arange(-4.0, 3.0, 0.005)
    for stufe in C.STUFEN_SCHLUESSEL:
        s_b = C.SPIELRAUM_B[stufe]
        grob = []
        for t in schwellen:
            unn = 0.5 * (M.anteil_unnoetig(t, 1.0) + M.anteil_unnoetig(t, s_b))
            durch = 0.5 * (M.anteil_durchgelassen(t, 1.0) + M.anteil_durchgelassen(t, s_b))
            grob.append(3 * 0.2 * durch + 0.8 * unn)
        i = int(np.argmin(grob))
        t, wert = M.beste_gemeinsame_schwelle(s_b)
        assert abs(t - schwellen[i]) <= 0.006 and wert <= grob[i] + 1e-9
