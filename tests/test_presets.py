"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen."""

import wtl_constants as C
import wtl_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_slider_steps():
    for preset in C.PRESETS.values():
        assert preset["b"] in C.STUFEN_SCHLUESSEL and isinstance(preset["eigene"], bool)


def test_default_preset_equals_the_default_settings():
    assert C.PRESETS[C.STANDARD_PRESET] == {"b": C.STANDARD_STUFE, "eigene": C.STANDARD_EIGENE}


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_stufen_sind_die_kostenfaktoren_aus_der_messung():
    faktoren = [1, 1.25, 1.5, 2, 3, 5, 10]
    for stufe, faktor in zip(C.STUFEN_SCHLUESSEL, faktoren):
        assert C.SPIELRAUM_B[stufe] * faktor == 1.0 or abs(C.SPIELRAUM_B[stufe] * faktor - 1.0) < 1e-12
    assert C.SPIELRAUM_B[C.STUFEN_SCHLUESSEL[-1]] == 0.0
    assert list(C.STUFEN_NAME.values()) == ["1", "0,8", "⅔", "½", "⅓", "0,2", "0,1", "0"]
