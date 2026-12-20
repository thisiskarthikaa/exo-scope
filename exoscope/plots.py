"""Plotly figures. Every figure is drawn from an AnalysisResult; nothing is hard-coded."""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from . import preprocessing as pp, transit_model as tm
from .pipeline import AnalysisResult

INK, DIM, RULE = "#e6ebff", "#8b97c7", "#1b2652"
STAR, BLUE, VIOLET, WARN = "rgba(205,216,255,0.35)", "#4f7dff", "#9b72ff", "#e0a458"
FONT = "Public Sans, system-ui, sans-serif"


def _style(fig: go.Figure, height=420, x=None, y=None, legend=True) -> go.Figure:
    fig.update_layout(
        height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=INK, size=13), margin=dict(l=60, r=20, t=30, b=50),
        showlegend=legend, legend=dict(orientation="h", y=1.08, x=0, font=dict(color=DIM)),
        hoverlabel=dict(bgcolor="#0b1230", bordercolor=RULE, font=dict(family=FONT)),
    )
    fig.update_xaxes(gridcolor=RULE, zerolinecolor=RULE, linecolor=RULE, title=x, title_font=dict(color=DIM))
    fig.update_yaxes(gridcolor=RULE, zerolinecolor=RULE, linecolor=RULE, title=y, title_font=dict(color=DIM))
    return fig


def _points(x, y, name, color=STAR, size=2.5):
    return go.Scattergl(x=x, y=y, mode="markers", name=name, marker=dict(size=size, color=color))


def _folded(result: AnalysisResult):
    p = result.fit.parameters
    final = result.final
    offset = tm.phase_offset(final["time"], p["period"].value, p["t_ref"].value)
    return offset, final["flat"].to_numpy()


def phase_folded(result: AnalysisResult, hours: float | None = None, height=440, bin_minutes=10.0) -> go.Figure:
    offset_d, flux = _folded(result)
    duration = result.fit.value("duration")
    half = (hours / 24) if hours else min(0.5 * result.fit.value("period"), 4 * duration)
    sel = np.abs(offset_d) < half
    order = np.argsort(offset_d[sel])
    x, y = 24 * offset_d[sel][order], flux[sel][order]
    bx, by, be = pp.bin_light_curve(x / 24, y, bin_minutes)
    bx = 24 * bx
    grid = np.linspace(-half, half, 1500)
    model = tm.trapezoid_model(grid, 0.0, result.fit.value("period"), result.fit.value("depth"),
                               duration, result.fit.value("ingress_fraction"))
    fig = go.Figure([
        _points(x, y, "2-minute cadences"),
        go.Scatter(x=bx, y=by, mode="markers", name=f"{bin_minutes:g}-minute bins",
                   marker=dict(size=6, color=BLUE), error_y=dict(type="data", array=be, color=BLUE, thickness=1)),
        go.Scatter(x=24 * grid, y=model, mode="lines", name="Trapezoid fit", line=dict(color=VIOLET, width=3)),
    ])
    return _style(fig, height, "Hours from mid-transit", "Normalised flux")


def coverage(result_frame, bitmask: int) -> go.Figure:
    frame = result_frame
    status = np.where(~np.isfinite(frame["pdcsap_flux"]), "No flux",
                      np.where((frame["quality"] & bitmask) > 0, "Flagged", "Kept"))
    colors = {"Kept": BLUE, "Flagged": WARN, "No flux": "#ff6b8a"}
    fig = go.Figure()
    for label in ("Kept", "Flagged", "No flux"):
        sel = status == label
        if sel.any():
            fig.add_trace(go.Scattergl(x=frame["time"][sel], y=frame["sector"][sel].astype(str), mode="markers",
                                       name=label, marker=dict(size=6, symbol="line-ns-open", color=colors[label])))
    fig.update_yaxes(type="category")
    return _style(fig, 260, "Time (BTJD = BJD − 2457000)", "Sector")


def flag_bars(flags) -> go.Figure:
    shown = flags[flags["cadences"] > 0].sort_values("cadences")
    fig = go.Figure(go.Bar(
        x=shown["cadences"], y=shown["flag"], orientation="h",
        marker_color=np.where(shown["rejected"], WARN, BLUE),
        hovertemplate="%{y}: %{x} cadences<extra></extra>"))
    return _style(fig, max(220, 44 * len(shown) + 90), "Cadences with this flag (amber: rejected by the quality mask)", None, False)


def background(frame) -> go.Figure:
    fig = go.Figure(_points(frame["time"], frame["sap_bkg"], "Background", BLUE, 2))
    return _style(fig, 300, "Time (BTJD)", "SAP background flux (e⁻/s)", False)


def flux_with_trend(result: AnalysisResult, sector: int | None = None, trend=None) -> go.Figure:
    good = result.good if sector is None else result.good[result.good["sector"] == sector]
    trend = good["trend"] if trend is None else trend
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        subplot_titles=("Raw aperture photometry (SAP)", "Systematics-corrected (PDCSAP) and fitted trend"))
    fig.add_trace(_points(good["time"], good["sap_norm"], "SAP"), 1, 1)
    fig.add_trace(_points(good["time"], good["flux"], "PDCSAP"), 2, 1)
    fig.add_trace(go.Scattergl(x=good["time"], y=trend, mode="lines", name="Trend",
                               line=dict(color=VIOLET, width=2)), 2, 1)
    fig.update_annotations(font=dict(color=DIM, size=13), x=0, xanchor="left")
    fig = _style(fig, 560, None, None)
    fig.update_xaxes(title="Time (BTJD)", row=2, col=1)
    fig.update_yaxes(title="Normalised flux", row=1, col=1)
    fig.update_yaxes(title="Normalised flux", row=2, col=1)
    return fig


def flattened(result: AnalysisResult, sector: int | None = None, flat=None, highlight=True) -> go.Figure:
    good = result.good if sector is None else result.good[result.good["sector"] == sector]
    flat = good["flat"] if flat is None else flat
    keep = good["keep"].to_numpy()
    fig = go.Figure([
        _points(good["time"][keep], np.asarray(flat)[keep], "Detrended flux"),
        _points(good["time"][~keep], np.asarray(flat)[~keep], "Rejected upward outliers", WARN, 5),
    ])
    if highlight:
        _add_transit_windows(fig, result, good["time"].min(), good["time"].max())
    return _style(fig, 400, "Time (BTJD)", "Normalised flux")


def _add_transit_windows(fig, result, start, stop):
    p = {k: v.value for k, v in result.fit.parameters.items()}
    first = int(np.ceil((start - p["t_ref"]) / p["period"]))
    last = int(np.floor((stop - p["t_ref"]) / p["period"]))
    for n in range(first, last + 1):
        c = p["t_ref"] + n * p["period"]
        fig.add_vrect(x0=c - p["duration"] / 2, x1=c + p["duration"] / 2, fillcolor=VIOLET, opacity=0.18,
                      line_width=0, layer="below")


def detrend_comparison(result: AnalysisResult) -> go.Figure:
    table = result.detrend_comparison
    labels = [m if not masked else f"{m}, transits masked" for m, masked in zip(table["method"], table["transits_masked"])]
    labels = [l if i else "normalised only" for i, l in enumerate(labels)]
    colors = [VIOLET if m else BLUE for m in table["transits_masked"]]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Measured transit depth (ppm)", "Out-of-transit scatter (ppm)"),
                        horizontal_spacing=0.28)
    fig.add_trace(go.Bar(y=labels, x=table["depth_ppm"], orientation="h", marker_color=colors,
                         hovertemplate="%{y}: %{x:.0f} ppm<extra></extra>"), 1, 1)
    fig.add_trace(go.Bar(y=labels, x=table["scatter_ppm"], orientation="h", marker_color=colors,
                         hovertemplate="%{y}: %{x:.0f} ppm<extra></extra>"), 1, 2)
    fig.add_vline(x=result.fit.depth_ppm, line=dict(color=INK, dash="dot", width=1), row=1, col=1)
    fig.update_yaxes(autorange="reversed")
    fig.update_annotations(font=dict(color=DIM, size=13))
    return _style(fig, 340, None, None, False)


def periodogram(result: AnalysisResult) -> go.Figure:
    b = result.bls
    fig = go.Figure(go.Scatter(x=b.periods, y=b.power, mode="lines", line=dict(color=BLUE, width=1.2),
                               hovertemplate="P = %{x:.5f} d<br>power %{y:.0f}<extra></extra>", name="BLS power"))
    for factor, label in ((0.5, "P/2"), (1, "P"), (2, "2P")):
        x = factor * b.period
        if b.periods.min() <= x <= b.periods.max():
            fig.add_vline(x=x, line=dict(color=VIOLET if factor == 1 else DIM, dash="dot", width=1),
                          annotation_text=label, annotation_font_color=DIM)
    fig.update_xaxes(type="log")
    return _style(fig, 380, "Trial period (days)", "BLS log-likelihood", False)


def highlighted_transits(result: AnalysisResult, sector: int) -> go.Figure:
    return flattened(result, sector, highlight=True)


def transit_gallery(result: AnalysisResult, n=6) -> go.Figure:
    p = {k: v.value for k, v in result.fit.parameters.items()}
    final = result.final
    times = result.transit_times.copy()
    if times.empty:
        return _style(go.Figure(), 200)
    times = times.sort_values("n_points", ascending=False).head(n).sort_values("epoch")
    fig = make_subplots(rows=2, cols=3, shared_yaxes=True, vertical_spacing=0.16,
                        subplot_titles=[f"Epoch {int(e)}  (BTJD {t:.3f})" for e, t in zip(times["epoch"], times["t_mid"])])
    for i, row in enumerate(times.itertuples()):
        r, c = divmod(i, 3)
        centre = p["t_ref"] + row.epoch * p["period"]
        win = np.abs(final["time"] - centre) < 2 * p["duration"]
        x = 24 * (final["time"][win] - centre)
        grid = np.linspace(x.min(), x.max(), 400) / 24
        fig.add_trace(go.Scattergl(x=x, y=final["flat"][win], mode="markers", marker=dict(size=3, color=STAR)), r + 1, c + 1)
        fig.add_trace(go.Scatter(x=24 * grid, y=tm.trapezoid_model(grid, 0, p["period"], p["depth"], p["duration"],
                                 p["ingress_fraction"]), mode="lines", line=dict(color=VIOLET, width=2)), r + 1, c + 1)
    fig.update_annotations(font=dict(color=DIM, size=12))
    fig = _style(fig, 470, None, None, False)
    fig.update_xaxes(title_text="Hours from predicted mid-time", row=2)
    return fig


def observed_minus_calculated(result: AnalysisResult) -> go.Figure:
    t, eph = result.transit_times, result.ephemeris
    model = eph.t0 + eph.period * t["epoch"]
    resid = 1440 * (t["t_mid"] - model)
    fig = go.Figure(go.Scatter(x=t["epoch"], y=resid, mode="markers", marker=dict(color=BLUE, size=7),
                               error_y=dict(type="data", array=1440 * t["t_err"], color=BLUE, thickness=1),
                               hovertemplate="epoch %{x}<br>O−C %{y:.2f} min<extra></extra>"))
    fig.add_hline(y=0, line=dict(color=VIOLET, dash="dot"))
    return _style(fig, 340, "Transit epoch", "Observed − calculated (minutes)", False)


def permutation_histogram(result: AnalysisResult) -> go.Figure:
    v = result.validation
    fig = go.Figure(go.Histogram(x=v["null_sde"], marker_color=BLUE, nbinsx=20, name="Shuffled data"))
    fig.add_vline(x=v["sde_coarse_grid"], line=dict(color=VIOLET, width=3),
                  annotation_text="Real data", annotation_font_color=INK)
    return _style(fig, 300, f"Highest SDE found in each of {v['n_permutations']} shuffled light curves", "Count", False)


def odd_even(result: AnalysisResult) -> go.Figure:
    v = result.validation
    fig = go.Figure(go.Bar(
        x=["Odd transits", "Even transits", "Phase 0.5 (secondary)"],
        y=[v["odd_depth_ppm"], v["even_depth_ppm"], v["secondary_depth_ppm"]],
        error_y=dict(type="data", array=[v["odd_err_ppm"], v["even_err_ppm"], v["secondary_err_ppm"]], color=INK),
        marker_color=[BLUE, BLUE, VIOLET]))
    return _style(fig, 320, None, "Depth (ppm)", False)
