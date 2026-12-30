"""Rechenkern: ein Punktwert, eine Schwelle, zwei Gruppen mit verschiedenem Spielraum. Alles exakt aus den Normalverteilungen, ohne Stichprobe.

Die Regel: Geprüft wird, wer die Schwelle t erreicht. Wer den Spielraum s hat und t <= x <= t + s erfüllt, ändert seine Angabe (landet knapp unter t),
zahlt (x - t) / s und wird nicht geprüft; bei Gleichstand (Kosten genau 1) wird geändert. Geprüft wird also genau, wer über t + s liegt.
Die Kosten sind in Einheiten des Nutzens gemessen: Der Prüfung zu entgehen ist 1 wert.

Die Funktionen mit „je Einwandfreie“ rechnen über die einwandfreien Lieferungen (Punktwert standardnormalverteilt)."""

import math

import numpy as np
from scipy.special import ndtr

import wtl_constants as C


def dichte(u):
    return math.exp(-0.5 * u * u) / math.sqrt(2.0 * math.pi)


def schwelle_ohne_anpassung(mu=C.MU, anteil=C.ANTEIL_FEHLERHAFT, preis_verpasst=C.PREIS_VERPASST, preis_unnoetig=C.PREIS_UNNOETIG) -> float:
    """Schwelle mit dem kleinsten Schaden, wenn niemand etwas ändert (die „naive“ Schwelle)."""
    return mu / 2.0 + math.log((1.0 - anteil) * preis_unnoetig / (anteil * preis_verpasst)) / mu


def anteil_unnoetig(t, spielraum):
    """Anteil der einwandfreien Lieferungen, der trotz Antwort geprüft wird."""
    return ndtr(-(np.asarray(t, dtype=float) + spielraum))


def anteil_durchgelassen(t, spielraum, mu=C.MU):
    """Anteil der fehlerhaften Lieferungen, der nicht geprüft wird."""
    return ndtr(np.asarray(t, dtype=float) + spielraum - mu)


def anteil_aendert(t, spielraum):
    """Anteil der einwandfreien Lieferungen, der seine Angabe ändert."""
    return ndtr(t + spielraum) - ndtr(t)


def aenderungskosten(t: float, spielraum: float) -> float:
    """Erwartete bezahlte Änderungskosten je einwandfreie Lieferung: (1 / s) · E[(x − t) 1{t <= x <= t + s}]."""
    if spielraum == 0.0:
        return 0.0
    return (dichte(t) - dichte(t + spielraum) - t * float(anteil_aendert(t, spielraum))) / spielraum


def last(t: float, spielraum: float) -> float:
    """Erwartete Last je einwandfreie Lieferung: Änderungskosten plus 1 je Prüfung."""
    return aenderungskosten(t, spielraum) + float(anteil_unnoetig(t, spielraum))


def mindestkosten(t: float, spielraum: float) -> float:
    """Mindestkosten, um nicht geprüft zu werden, je einwandfreie Lieferung (Milli u. a.): (1 / s) · E[max(0, x − t)], nicht bei 1 gekappt.

    Ohne Spielraum (s = 0) gibt es keinen Weg: unendlich."""
    if spielraum == 0.0:
        return math.inf
    return (dichte(t) - t * float(ndtr(-t))) / spielraum


def schaden_gruppe(t, spielraum, mu=C.MU, anteil=C.ANTEIL_FEHLERHAFT, preis_verpasst=C.PREIS_VERPASST, preis_unnoetig=C.PREIS_UNNOETIG):
    """Schaden je Lieferung einer Gruppe mit dem Spielraum s bei Schwelle t."""
    return (preis_verpasst * anteil * anteil_durchgelassen(t, spielraum, mu)
            + preis_unnoetig * (1.0 - anteil) * anteil_unnoetig(t, spielraum))


def schaden(t_a, t_b, spielraum_b, anteil_b=0.5, spielraum_a=C.SPIELRAUM_A, **beispiel):
    """Schaden je Lieferung beider Gruppen; Gruppe A prüft ab t_a, Gruppe B ab t_b."""
    return (1.0 - anteil_b) * schaden_gruppe(t_a, spielraum_a, **beispiel) + anteil_b * schaden_gruppe(t_b, spielraum_b, **beispiel)


def beste_gemeinsame_schwelle(spielraum_b, anteil_b=0.5, spielraum_a=C.SPIELRAUM_A, anteil=C.ANTEIL_FEHLERHAFT,
                              preis_verpasst=C.PREIS_VERPASST, preis_unnoetig=C.PREIS_UNNOETIG):
    """(Schwelle, Schaden) der gemeinsamen Schwelle mit dem kleinsten Schaden. Raster, dann drei feste Verfeinerungsschritte;
    bei mehreren gleich guten Schwellen die kleinste. „Alles“ und „nichts prüfen“ liegen über jedem gefundenen Minimum (Test)."""
    beispiel = dict(anteil=anteil, preis_verpasst=preis_verpasst, preis_unnoetig=preis_unnoetig)
    t0 = schwelle_ohne_anpassung(anteil=anteil, preis_verpasst=preis_verpasst, preis_unnoetig=preis_unnoetig)

    def werte(ts):
        return schaden(ts, ts, spielraum_b, anteil_b, spielraum_a, **beispiel)

    raster = np.arange(t0 - max(spielraum_a, spielraum_b) - 2.0, t0 + 2.0, 0.002)
    v = werte(raster)
    i = int(np.argmin(v))
    a, b = raster[i] - 0.002, raster[i] + 0.002
    for _ in range(3):
        fein = np.linspace(a, b, 101)
        vf = werte(fein)
        j = int(np.argmin(vf))
        a, b = fein[max(j - 1, 0)], fein[min(j + 1, 100)]
    return float(fein[j]), float(vf[j])


def antwort(x, t, spielraum):
    """Regel für einzelne Lieferungen: (ändert, wird geprüft, bezahlt)."""
    x = np.asarray(x, dtype=float)
    erreicht = x >= t
    if spielraum == 0:
        nichts = np.zeros(x.shape, dtype=bool)
        return nichts, erreicht, np.zeros(x.shape)
    aendert = erreicht & (x - t <= spielraum)
    bezahlt = np.where(aendert, (x - t) / spielraum, 0.0)
    return aendert, erreicht & ~aendert, bezahlt
