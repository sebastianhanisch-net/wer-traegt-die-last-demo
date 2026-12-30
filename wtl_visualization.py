"""Plotly-Abbildung: Anteil unnötig geprüfter Einwandfreier je Gruppe über der Schwelle, mit den Schwellen und dem Abstand als Strecke. Feste Achsen."""

import numpy as np
import plotly.graph_objects as go

import wtl_constants as C
import wtl_model as M


def _rahmen(fig, hoehe):
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="rgba(0,0,0,0)", hovermode=False, separators=",.")
    fig.update_xaxes(fixedrange=True, zeroline=False)
    fig.update_yaxes(fixedrange=True, zeroline=False)
    return fig


def figur_quoten(a, hoehe=440):
    """`a`: wtl_evaluation.Analysis. Zwei Kurven; gestrichelt die naive Schwelle, durchgezogen die reparierte (je Gruppe bei eigenen Schwellen)."""
    fig = go.Figure()
    ts = np.linspace(*C.X_BEREICH, 301)
    for name, s, farbe in (("Gruppe A", C.SPIELRAUM_A, C.FARBE_A), ("Gruppe B", a.spielraum_b, C.FARBE_B)):
        fig.add_trace(go.Scatter(x=ts, y=100 * M.anteil_unnoetig(ts, s), mode="lines", name=name, line=dict(color=farbe, width=3)))

    def senkrechte(name, x, farbe, strich, breite):
        fig.add_trace(go.Scatter(x=[x, x], y=[0, C.Y_UNNOETIG_MAX], mode="lines", name=name, line=dict(color=farbe, width=breite, dash=strich)))

    senkrechte("naive Schwelle", a.t0, C.FARBE_SCHWELLE_ALT, "dash", 2)
    r = a.repariert
    if r.a.schwelle == r.b.schwelle:
        senkrechte("reparierte Schwelle", r.a.schwelle, C.FARBE_SCHWELLE, "solid", 3)
    else:
        senkrechte("Schwelle A", r.a.schwelle, C.FARBE_A, "solid", 2)
        senkrechte("Schwelle B", r.b.schwelle, C.FARBE_B, "solid", 2)

    # Der Abstand als Strecke zwischen den beiden Punkten (bei eigenen Schwellen waagerecht: gleiche Höhe)
    for name, regel in (("Abstand naiv", a.naiv), ("Abstand repariert", r)):
        fig.add_trace(go.Scatter(x=[regel.a.schwelle, regel.b.schwelle], y=[regel.a.unnoetig, regel.b.unnoetig], mode="lines+markers",
                                 name=name, showlegend=False, line=dict(color="rgba(128,128,128,0.9)", width=5, dash="dot"),
                                 marker=dict(size=10, color=[C.FARBE_A, C.FARBE_B])))
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(title_text="Schwelle", range=list(C.X_BEREICH), dtick=0.5)
    fig.update_yaxes(title_text="unnötig geprüft, je 100 einwandfreie", range=[0, C.Y_UNNOETIG_MAX])
    return _rahmen(fig, hoehe)
