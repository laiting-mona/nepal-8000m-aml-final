# -*- coding: utf-8 -*-
"""Figures for RQ2 from the CSVs that rq2_leader.py writes (OUT directory)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.environ.get("OUT", "output/rq2")
if "apply_figure_style" in globals():
    apply_figure_style(sizes=(9, 8, 7))
else:
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400, "savefig.bbox": "tight"})
BLUE, ORANGE, GREY = "#1f77b4", "#d95f02", "#6B6B6B"

# ---- learning curve, within leader
# Methods: rq2_learning_curve.png
# 1. Sample: clients on Nepal-side 8000 m expeditions, 2000-2025, with a reliable person link and an identified non-hired leader.
# 2. Linear probability models of each client outcome on bins of the leader's prior times led (reference: first time leading), with leader fixed effects, client, team, weather, timing and crowding controls, and peak, year and season fixed effects.
# 3. Points are differences from the reference bin; bars are 95% intervals from standard errors clustered by leader.
LB = pd.read_csv(f"{OUT}/rq2_learning_bins.csv")
order = ["0", "1-2", "3-5", "6-10", "11-20", ">20"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6), sharex=True, gridspec_kw=dict(wspace=0.35))
for ax, y, col, mk, ttl in [(axs[0], "y_summit", BLUE, "o", "Summit rate rises with leader experience"),
                            (axs[1], "y_sev", ORANGE, "s", "Severe events do not fall")]:
    d = LB[LB.outcome == y].set_index("led_bin").loc[order]
    xs = np.arange(len(order))
    ax.axhline(0, color=GREY, lw=0.7, ls="--")
    ax.errorbar(xs, d.estimate * 100, yerr=1.96 * d.se * 100, fmt=mk, color=col, ms=4, lw=1, capsize=0)
    ax.set_xticks(xs, order); ax.set_xlabel("Leader's prior times led")
    ax.set_title(ttl, loc="left"); ax.margins(x=0.06)
axs[0].set_ylabel("Change vs first time leading\n(percentage points)")
for i, ax in enumerate(axs):
    if "panel_letter" in globals():
        panel_letter(ax, "ab"[i])
fig.savefig(f"{OUT}/rq2_learning_curve.png")
plt.close(fig)

# ---- levers side by side
# Methods: rq2_factors.png
# 1. Same client sample as the learning curve.
# 2. For each lever, a partially linear double machine learning model (LightGBM nuisances, 5 folds) with the lever standardised to one standard deviation and every other lever, client characteristics, citizenship, route and peak, year and season fixed effects as controls.
# 3. Points are effects per standard deviation in percentage points; bars are 95% intervals with standard errors clustered by expedition.
FA = pd.read_csv(f"{OUT}/rq2_factors.csv")
labs = list(FA[FA.outcome == "y_sev"].sort_values("estimate_per_sd").label)
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True, gridspec_kw=dict(wspace=0.25))
for ax, y, col, mk, ttl in [(axs[0], "y_sev", ORANGE, "s", "Severe events: staffing and team size"),
                            (axs[1], "y_summit", BLUE, "o", "Summit: many levers")]:
    d = FA[FA.outcome == y].set_index("label").loc[labs]
    ys = np.arange(len(labs))
    ax.axvline(0, color=GREY, lw=0.7, ls="--")
    ax.errorbar(d.estimate_per_sd * 100, ys, xerr=[(d.estimate_per_sd - d.ci_low) * 100, (d.ci_high - d.estimate_per_sd) * 100],
                fmt=mk, color=col, ms=4, lw=1, capsize=0)
    ax.set_title(ttl, loc="left")
    ax.set_xlabel("Effect per SD (percentage points)")
    ax.margins(y=0.05)
axs[0].set_yticks(np.arange(len(labs)), labs)
for i, ax in enumerate(axs):
    if "panel_letter" in globals():
        panel_letter(ax, "ab"[i])
fig.savefig(f"{OUT}/rq2_factors.png")
plt.close(fig)
print("figures written")
