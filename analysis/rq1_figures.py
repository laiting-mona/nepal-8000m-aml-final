# -*- coding: utf-8 -*-
"""Figures for RQ1 from the CSVs that rq1_dose.py writes (OUT directory)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.environ.get("OUT", "output/rq1")
if "apply_figure_style" in globals():
    apply_figure_style(sizes=(9, 8, 7))
else:
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400, "savefig.bbox": "tight"})
BLUE, ORANGE, GREY = "#1f77b4", "#d95f02", "#6B6B6B"

# Methods: rq1_dose.png
# 1. Sample: each non-hired climber's first Nepal-side 8000 m attempt within 2000-2025, with a reliable person link.
# 2. Each level of prior experience is compared with climbers who had no summit of 6000 m or more (height bins) or no Nepal-side summit of 7000 m or more (counts), by a doubly robust DML model (LightGBM, 5 folds x 3 repeats) for the effect on those at that level, with age, sex, leader role, route, team size, year, season, citizenship and peak as controls.
# 3. Points are effects in percentage points; bars are 95% intervals.
D = pd.read_csv(f"{OUT}/rq1_dose.csv")
D = D[D.level != "slope"].copy()
D["lab"] = np.where(D.dose.str.startswith("highest"), "Highest summit " + D.level, "Nepal 7000 m+ summits: " + D.level)
order = ["Highest summit 6000-6999 m", "Highest summit 7000-7999 m", "Highest summit 8000 m or more",
         "Nepal 7000 m+ summits: 1", "Nepal 7000 m+ summits: 2+"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6), sharey=True, gridspec_kw=dict(wspace=0.12))
for ax, y, col, mk, ttl in [(axs[0], "y_summit", BLUE, "o", "Summit rises with experience"),
                            (axs[1], "y_sev", ORANGE, "s", "Severe events show no dose pattern")]:
    d = D[D.outcome == y].set_index("lab").loc[order]
    ys = np.arange(len(order))[::-1]
    ax.axvline(0, color=GREY, lw=0.7, ls="--")
    ax.errorbar(d.estimate * 100, ys, xerr=[(d.estimate - d.ci_low) * 100, (d.ci_high - d.estimate) * 100], fmt=mk, color=col, ms=4, lw=1, capsize=0)
    ax.set_title(ttl, loc="left"); ax.set_xlabel("Effect vs no such experience (pp)")
    ax.margins(y=0.08)
axs[0].set_yticks(np.arange(len(order))[::-1], [f"{o} (n={int(D[(D.outcome == 'y_sev') & (D.lab == o)].n_level.iloc[0])})" for o in order])
for i, ax in enumerate(axs):
    if "panel_letter" in globals():
        panel_letter(ax, "ab"[i], dx=-0.12 if i else -0.18)
fig.savefig(f"{OUT}/rq1_dose.png")
plt.close(fig)

# Methods: rq1_gates.png
# 1. Same sample; treatment is the bill's credential (a prior Nepal-side summit of 7000 m or more).
# 2. Group average treatment effects from a doubly robust DML model (LightGBM, 5 folds), for pre-set groups and for quartiles of a causal forest's predicted effect estimated out of fold (two folds).
# 3. Points are group effects in percentage points with 95% intervals; the p value in each row label tests whether the groups' effects are equal.
G = pd.read_csv(f"{OUT}/rq1_gates.csv")
groupings = ["Everest vs other 8000 m", "Age", "Sex", "Out-of-fold CATE quartile"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True, gridspec_kw=dict(wspace=0.12))
for ax, y, col, mk, ttl in [(axs[0], "y_summit", BLUE, "o", "Credential effect on summit by group"),
                            (axs[1], "y_sev", ORANGE, "s", "Credential effect on severe events by group")]:
    d = G[G.outcome == y]
    labels, ests, los, his = [], [], [], []
    for gname in groupings:
        gg = d[d.grouping == gname]
        p = gg.equality_p.iloc[0]
        for r in gg.itertuples():
            labels.append(f"{gname}: {r.group}" if gname != "Out-of-fold CATE quartile" else f"CATE {r.group}")
            ests.append(r.estimate); los.append(r.ci_low); his.append(r.ci_high)
    ys = np.arange(len(labels))[::-1]
    ests, los, his = np.array(ests) * 100, np.array(los) * 100, np.array(his) * 100
    ax.axvline(0, color=GREY, lw=0.7, ls="--")
    ax.errorbar(ests, ys, xerr=[ests - los, his - ests], fmt=mk, color=col, ms=3.5, lw=1, capsize=0)
    ax.set_title(ttl, loc="left"); ax.set_xlabel("Group effect (pp)")
    ax.margins(y=0.03)
axs[0].set_yticks(ys, labels)
for i, ax in enumerate(axs):
    if "panel_letter" in globals():
        panel_letter(ax, "ab"[i], dx=-0.12 if i else -0.18)
fig.savefig(f"{OUT}/rq1_gates.png")
plt.close(fig)
print("figures written")
