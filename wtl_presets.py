"""Permalink (Begrenzen und Einrasten) und Presets."""

import math
from dataclasses import dataclass
from typing import Callable

import streamlit as st

import wtl_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object


def stufe_aus(wert) -> str:
    """Regler-Schlüssel aus der Adresszeile: genau ein Schlüssel oder eine Zahl, die auf die nächste Stufe gesetzt wird."""
    text = str(wert).strip()
    if text in C.STUFEN_SCHLUESSEL:
        return text
    zahl = float(text)
    if not math.isfinite(zahl):
        raise ValueError(text)
    return min(C.STUFEN_SCHLUESSEL, key=lambda s: abs(C.SPIELRAUM_B[s] - zahl))


def schalter_aus(wert) -> bool:
    text = str(wert).strip().lower()
    if text in ("1", "true"):
        return True
    if text in ("0", "false"):
        return False
    raise ValueError(text)


SETTING_SPECS = {
    "spielraum_b_wahl": SettingSpec("b", stufe_aus, C.STANDARD_STUFE),
    "eigene_wahl": SettingSpec("eigene", schalter_aus, C.STANDARD_EIGENE),
}
PRESET_KEYS = {"b": "spielraum_b_wahl", "eigene": "eigene_wahl"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                st.session_state[state_key] = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            text = ("1" if value else "0") if isinstance(value, bool) else str(value)
            st.query_params[SETTING_SPECS[state_key].url_param] = text
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )
