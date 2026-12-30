"""Feste Annahmen des Beispiels, Regler-Stufen, Farben und Presets."""

# Beispiel (Kunstdaten): Punktwert einwandfreier Lieferungen normalverteilt um 0, fehlerhafter um MU, beide mit Streuung 1.
MU = 2.0
ANTEIL_FEHLERHAFT = 0.2
PREIS_VERPASST = 3.0       # eine fehlerhafte Lieferung wird durchgelassen
PREIS_UNNOETIG = 1.0       # eine einwandfreie Lieferung wird geprüft

SPIELRAUM_A = 1.0

# Regler „Spielraum der Gruppe B“: (Schlüssel, Spielraum, Anzeige). Die Kehrwerte sind die Kostenfaktoren 1; 1,25; 1,5; 2; 3; 5; 10; unendlich.
STUFEN = (
    ("1", 1.0, "1"),
    ("0.8", 0.8, "0,8"),
    ("0.67", 2.0 / 3.0, "⅔"),
    ("0.5", 0.5, "½"),
    ("0.33", 1.0 / 3.0, "⅓"),
    ("0.2", 0.2, "0,2"),
    ("0.1", 0.1, "0,1"),
    ("0", 0.0, "0"),
)
STUFEN_SCHLUESSEL = tuple(s for s, _, _ in STUFEN)
SPIELRAUM_B = {s: wert for s, wert, _ in STUFEN}
STUFEN_NAME = {s: name for s, _, name in STUFEN}
STANDARD_STUFE = "0.33"
STANDARD_EIGENE = False

X_BEREICH = (-0.5, 2.5)          # feste Achse des Bilds (Schwelle); alle gezeigten Schwellen liegen darin
Y_UNNOETIG_MAX = 75.0

FARBE_A = "#3b7fc4"
FARBE_B = "#d9730d"
FARBE_SCHWELLE_ALT = "#8a8a8a"
FARBE_SCHWELLE = "#2f9c8f"

PRESETS = {
    "Gleicher Spielraum": {"b": "1", "eigene": False},
    "B hat ein Drittel": {"b": STANDARD_STUFE, "eigene": False},
    "Eigene Schwellen": {"b": STANDARD_STUFE, "eigene": True},
}
STANDARD_PRESET = "B hat ein Drittel"
PRESET_HELP = {
    "Gleicher Spielraum": "Beide Gruppen haben Spielraum 1: Keine Regel behandelt sie verschieden.",
    "B hat ein Drittel": "Gemeinsame Schwelle: Der Abstand wächst von 5,4 auf 13,6 je 100 einwandfreie, das Verhältnis sinkt von 4,36 auf 3,02.",
    "Eigene Schwellen": "Eigene Schwelle je Gruppe: Die Prüfquoten sind gleich, die höhere Last hat Gruppe A.",
}

# Feste Zählung für „Wann der Abstand schrumpft“ (halbe/halbe): Preisverhältnis, Anteil fehlerhaft, Spielraum B
RASTER_PREISE = (1.0, 3.0, 10.0, 30.0)
RASTER_ANTEILE = (0.05, 0.1, 0.2, 0.35, 0.5)
RASTER_SPIELRAUM_B = (0.8, 2.0 / 3.0, 0.5, 1.0 / 3.0, 0.2, 0.1, 0.0)
