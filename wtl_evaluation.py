"""Kennzahlen und Verdikte. Jedes Verdikt ist eine reine Funktion (Art, Text); die App ruft st.<Art>(Text).

Prüfquoten gelten je 100 einwandfreie bzw. fehlerhafte Lieferungen der jeweiligen Gruppe, Änderungskosten und Last je einwandfreie Lieferung
in Einheiten des Nutzens (der Prüfung entgehen ist 1 wert)."""

from dataclasses import dataclass

import wtl_constants as C
import wtl_model as M


@dataclass(frozen=True)
class Gruppe:
    schwelle: float
    spielraum: float
    unnoetig: float            # einwandfreie geprüft, je 100
    durchgelassen: float       # fehlerhafte nicht geprüft, je 100
    bezahlt: float             # Änderungskosten je einwandfreie Lieferung
    last: float                # Änderungskosten plus 1 je Prüfung, je einwandfreie Lieferung
    mindest: float             # Mindestkosten nach Milli u. a. (unendlich ohne Spielraum)


@dataclass(frozen=True)
class Regel:
    a: Gruppe
    b: Gruppe
    schaden: float             # je Lieferung, beide Gruppen

    @property
    def abstand(self) -> float:
        """Unnötig geprüft: B minus A, je 100."""
        return self.b.unnoetig - self.a.unnoetig

    @property
    def verhaeltnis(self) -> float:
        """Unnötig geprüft: B durch A."""
        return self.b.unnoetig / self.a.unnoetig


@dataclass(frozen=True)
class Analysis:
    stufe: str                 # Spielraum der Gruppe B als Regler-Schlüssel
    spielraum_b: float
    eigene: bool               # eigene Schwelle je Gruppe
    t0: float                  # naive Schwelle
    naiv: Regel
    gemeinsam: Regel           # reparierte gemeinsame Schwelle
    repariert: Regel           # gemeinsam oder je Gruppe, je nach Schalter


def komma(wert: float, stellen: int = 2) -> str:
    """Zahl mit Dezimalkomma und echtem Minuszeichen."""
    text = f"{wert:.{stellen}f}"
    if text.startswith("-") and float(text) == 0.0:
        text = text[1:]
    return text.replace("-", "−").replace(".", ",")


def delta_text(differenz: float, stellen: int) -> str | None:
    """Delta gegen die naive Regel. Das Minuszeichen bleibt ein ASCII-Zeichen: daran erkennt Streamlit die Richtung."""
    if abs(differenz) < 0.5 * 10 ** -stellen:
        return None
    return f"{differenz:+.{stellen}f} gegen naiv".replace(".", ",")


def gruppe(t: float, spielraum: float) -> Gruppe:
    return Gruppe(
        schwelle=t,
        spielraum=spielraum,
        unnoetig=float(100 * M.anteil_unnoetig(t, spielraum)),
        durchgelassen=float(100 * M.anteil_durchgelassen(t, spielraum)),
        bezahlt=M.aenderungskosten(t, spielraum),
        last=M.last(t, spielraum),
        mindest=M.mindestkosten(t, spielraum),
    )


def regel(t_a: float, t_b: float, spielraum_b: float) -> Regel:
    return Regel(a=gruppe(t_a, C.SPIELRAUM_A), b=gruppe(t_b, spielraum_b), schaden=float(M.schaden(t_a, t_b, spielraum_b)))


def analyse(stufe: str, eigene: bool) -> Analysis:
    s_b = C.SPIELRAUM_B[stufe]
    t0 = M.schwelle_ohne_anpassung()
    t_gemeinsam, _ = M.beste_gemeinsame_schwelle(s_b)
    naiv = regel(t0, t0, s_b)
    gemeinsam = regel(t_gemeinsam, t_gemeinsam, s_b)
    repariert = regel(t0 - C.SPIELRAUM_A, t0 - s_b, s_b) if eigene else gemeinsam
    return Analysis(stufe=stufe, spielraum_b=s_b, eigene=eigene, t0=t0, naiv=naiv, gemeinsam=gemeinsam, repariert=repariert)


def gleiche_gruppen(a: Analysis) -> bool:
    return a.spielraum_b == C.SPIELRAUM_A


def verdict_abstand(a: Analysis) -> tuple[str, str]:
    """Verdikt zur Frage „Macht die reparierte Regel die Gruppen ungleicher?“. Drei Fälle, alle mit den Reglern erreichbar."""
    if gleiche_gruppen(a):
        return "info", "**Die Gruppen sind gleich.** Beide haben denselben Spielraum; keine der hier gezeigten Regeln behandelt sie verschieden."
    if a.eigene:
        r = a.repariert
        return "info", (
            "**Die Prüfquoten sind gleich, die höhere Last hat jetzt Gruppe A.** Mit eigener Schwelle je Gruppe werden in beiden "
            f"Gruppen {komma(r.a.unnoetig, 1)} von 100 einwandfreien unnötig geprüft und {komma(r.a.durchgelassen, 1)} von 100 fehlerhaften "
            f"durchgelassen; die Last je einwandfreie Lieferung ist bei A {komma(r.a.last, 3)}, bei B {komma(r.b.last, 3)}. "
            "Das setzt voraus, dass die Gruppe bekannt ist und verwendet werden darf.")
    return "warning", (
        f"**Der Abstand wächst von {komma(a.naiv.abstand, 1)} auf {komma(a.repariert.abstand, 1)} je 100 einwandfreie, "
        f"das Verhältnis sinkt von {komma(a.naiv.verhaeltnis)} auf {komma(a.repariert.verhaeltnis)}.** "
        "Ob es mit der reparierten Regel ungleicher wird, entscheidet also das Maß.")
