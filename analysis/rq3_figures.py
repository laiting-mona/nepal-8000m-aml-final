# -*- coding: utf-8 -*-
"""Figures for RQ3 from the CSVs that rq3_synth.py writes (OUT directory)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.environ.get("OUT", "output/rq3")
if "apply_figure_style" in globals():
    apply_figure_style(sizes=(9, 8, 7))
else:
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400, "savefig.bbox": "tight"})
GREY, LIGHT = "#6B6B6B", "#C8C8C8"
COL = {"EVER_N": "#d95f02", "CHOY_N": "#1f77b4"}
NAME = {"EVER_N": "Everest north", "CHOY_N": "Cho Oyu north"}

# Methods: rq3_synth.png
# 1. Clients on Nepal-side and Tibet-side 7000 m+ expeditions in the Himalayan Database, 2010-2025, grouped into peak-by-side yearly series.
# 2. Each north-side series is compared with a synthetic control: non-negative weights summing to one on eight Nepal-side 8000 m series, fitted to deviations from each series' own 2010-2019 mean.
# 3. Lines are treated minus synthetic; grey lines are the same gap for each Nepal-side series treated as a placebo; 2020-2023, when the north side was closed to foreigners, is left out of fitting and shaded.
G = pd.read_csv(f"{OUT}/rq3_synth_gaps.csv"); G["year"] = G["year"].astype(int)
PG = pd.read_csv(f"{OUT}/rq3_synth_placebo_gaps.csv"); PG["year"] = PG["year"].astype(int)
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7), gridspec_kw=dict(wspace=0.6))
for ax, oc, scale, ylab, ttl in [(axs[0], "share_prior_8k", 100, "Treated minus synthetic (pp)", "More clients with 8000 m experience"),
                                 (axs[1], "log_clients", 1, "Treated minus synthetic (log clients)", "Far fewer clients")]:
    ax.axvspan(2019.5, 2023.5, color="#EEEEEE", lw=0)
    for pu, g in PG[PG.outcome == oc].groupby("placebo_unit"):
        g = g.sort_values("year"); g = g[~g.year.between(2020, 2023)]
        ax.plot(g.year, g.gap * scale, color=LIGHT, lw=0.8)
    for t in ["EVER_N", "CHOY_N"]:
        g = G[(G.outcome == oc) & (G.treated == t)].sort_values("year"); g = g[~g.year.between(2020, 2023)]
        for seg in (g[g.year <= 2019], g[g.year >= 2024]):
            ax.plot(seg.year, seg.gap * scale, color=COL[t], lw=1.6, marker="o", ms=3)
        last = g[g.year == 2025]
        ax.annotate(NAME[t], (2025, float(last.gap.iloc[0]) * scale), xytext=(4, 0), textcoords="offset points",
                    color=COL[t], va="center", fontsize=7)
    ax.axhline(0, color=GREY, lw=0.7, ls="--")
    ax.set_xticks([2010, 2015, 2020, 2025]); ax.set_xlim(2009.5, 2030.5)
    ax.set_ylabel(ylab); ax.set_title(ttl, loc="left")
for i, ax in enumerate(axs):
    if "panel_letter" in globals():
        panel_letter(ax, "ab"[i], dx=-0.3)
fig.savefig(f"{OUT}/rq3_synth.png")
plt.close(fig)

# Methods: rq3_deferral_v2.png
# 1. Nepal-side Everest attempts 2016-2025 by non-hired members with a reliable person link, spring and autumn; each rule excludes those who would fail it.
# 2. A share of excluded climbers returns after the extra climbs the rule needs (one Nepal-side 8000 m summit also meets the 7000 m rule), taking those climbs' 2000-2025 severe-event rates and the RQ1 credential effect on Everest; the rest never climb.
# 3. Lines are net severe events averted; bands are 95% intervals from 2,000 bootstrap resamples of expeditions, each with a fresh draw of the credential effect.
C = pd.read_csv(f"{OUT}/rq3_deferral_curve_v2.csv")
sty = {"A: bill (Nepal-side 7000 m)": ("#d95f02", "-", "A bill", 0), "B: 7000 + 8000 m": ("#1f77b4", "--", "B 7000+8000", 6),
       "C: 7000 + 2x8000 m": ("#000000", ":", "C 7000+2x8000", 0), "China-style: any side 7,850 m": ("#7570b3", "-.", "China-style", -6)}
fig, ax = plt.subplots(figsize=(4.6, 3.0))
for rule, (col, ls, short, dy) in sty.items():
    g = C[C.rule == rule].sort_values("return_share")
    ax.fill_between(g.return_share, g.net_lo, g.net_hi, color=col, alpha=0.10, lw=0)
    ax.plot(g.return_share, g.net_sev, color=col, ls=ls, lw=1.4)
    ax.annotate(short, (1, float(g.net_sev.iloc[-1])), xytext=(4, dy), textcoords="offset points", color=col, va="center", fontsize=7)
ax.axhline(0, color=GREY, lw=0.7)
ax.set_xlim(0, 1); ax.set_xlabel("Share of excluded climbers who return"); ax.set_ylabel("Net severe events averted")
ax.set_title("Gains turn to losses as climbers return", loc="left")
fig.savefig(f"{OUT}/rq3_deferral_v2.png")
plt.close(fig)
print("figures written")
