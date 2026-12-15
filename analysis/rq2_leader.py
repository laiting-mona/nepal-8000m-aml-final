# -*- coding: utf-8 -*-
"""RQ2: who holds the risk? Leader learning curve and a side-by-side comparison of levers.

Sample: clients (role = client) on Nepal-side 8000 m expeditions, 2000-2025, reliable person link,
with an identified non-hired expedition leader.
Outputs (OUT directory):
  rq2_sample_summary.csv   sample sizes
  rq2_learning_curve.csv   leader's prior times-led (log1p) on client outcomes: OLS with leader FE, and DML within leader
  rq2_learning_bins.csv    binned learning curve, leader FE
  rq2_factors.csv          DML (partially linear, LightGBM) effect per SD of each lever, all others controlled
  rq2_learning_curve.png, rq2_factors.png
"""
import os, warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import doubleml as dml
import lightgbm as lgb
from common import load_panel, b, citizen_group, day_in_season, fill_with_flag

warnings.filterwarnings("ignore")
OUT = os.environ.get("OUT", "output/rq2"); os.makedirs(OUT, exist_ok=True)
SEED = 20261215
P = load_panel()

# crowding: everyone listed on the same peak in the same season (all roles)
crowd = P.groupby(["PEAKID", "YEAR", "SEASON"])["_person_id"].transform("size")
P["crowd_peak_season"] = np.log(crowd.astype(float))

c = P[(P["_role"] == "client") & (P["HOST"] == 1) & (P["_pk_heightm"] >= 8000) & P["YEAR"].between(2000, 2025)
      & ~P["_weak_b"] & P["_team_leader_pid"].notna() & ~b(P["_team_leader_is_self"])].copy()
c["y_sev"] = b(c["_sev_event"]).astype(float); c["y_summit"] = b(c["MSUCCESS"]).astype(float); c["y_death"] = b(c["DEATH"]).astype(float)
c["leader"] = c["_team_leader_pid"].astype(int).astype(str)
c["led"] = c["_team_leader_prior_led"].astype(float)
c["leader_led_log"] = np.log1p(c["led"])
c["leader_exps_log"] = np.log1p(c["_team_leader_prior_exps"].astype(float))
c["client_cred"] = b(c["_cred_7000_np"]).astype(float)
c["client_exps_log"] = np.log1p(c["_prior_exps"].astype(float))
c["age"] = c["_age"].astype(float)
c["female"] = c["SEX"].eq("F").astype(float)
c["cit"] = citizen_group(c["CITIZEN"])
c["hired_per_member"] = c["_team_hired_per_member"].astype(float).clip(upper=5)
c["team_size_log"] = np.log(c["_team_size_total"].astype(float).clip(lower=1))
c["com_route"] = b(c["COMRTE"]).astype(float); c["std_route"] = b(c["STDRTE"]).astype(float)
c["wx_window_precip"] = c["_wx_win_tp_mm"].astype(float)
c["wx_window_cloud"] = c["_wx_win_tcc_mean"].astype(float)
c["bc_day_in_season"] = day_in_season(c["BCDATE"], c["SEASON"].astype(int))
c["YEAR"] = c["YEAR"].astype(int); c["SEASON"] = c["SEASON"].astype(int); c["PEAKID"] = c["PEAKID"].astype(str)
c["EXPKEY"] = c["_EXPKEY"].astype(str)
flags = fill_with_flag(c, ["age", "hired_per_member", "wx_window_precip", "wx_window_cloud", "bc_day_in_season"])

nl = c.groupby("leader")["EXPKEY"].nunique()
pd.DataFrame([{"client_rows": len(c), "clients": c["_person_id"].nunique(), "expeditions": c["EXPKEY"].nunique(),
               "leaders": c["leader"].nunique(), "leaders_2plus_expeditions": int((nl >= 2).sum()),
               "severe_events": int(c["y_sev"].sum()), "deaths": int(c["y_death"].sum()),
               "weather_window_missing_share": float(c.get("wx_window_precip_miss", pd.Series(0.0)).mean())}]
             ).to_csv(f"{OUT}/rq2_sample_summary.csv", index=False)

CLIENT = "client_cred + client_exps_log + age + I(age**2) + female + C(cit)" + "".join(f" + {f}" for f in flags if f.startswith("age"))
TEAM = "hired_per_member + team_size_log + com_route + std_route" + "".join(f" + {f}" for f in flags if f.startswith("hired"))
ENV = ("wx_window_precip + wx_window_cloud + bc_day_in_season + crowd_peak_season"
       + "".join(f" + {f}" for f in flags if f.startswith(("wx_", "bc_"))))
FE = "C(PEAKID) + C(YEAR) + C(SEASON)"

# ---------------- (a) learning curve: leader FE, total vs net of team / weather / timing
rows = []
for y in ["y_sev", "y_summit"]:
    for spec, rhs in [("total: client controls + FE", f"{CLIENT} + {FE}"),
                      ("+ team staffing and size", f"{CLIENT} + {TEAM} + {FE}"),
                      ("+ team + weather, timing, crowding", f"{CLIENT} + {TEAM} + {ENV} + {FE}")]:
        r = smf.ols(f"{y} ~ leader_led_log + {rhs} + C(leader)", data=c).fit(
            cov_type="cluster", cov_kwds={"groups": pd.factorize(c["leader"])[0]})
        rows.append(dict(outcome=y, method="OLS, leader FE, clustered by leader", spec=spec, term="log(1 + leader's prior times led)",
                         estimate=r.params["leader_led_log"], se=r.bse["leader_led_log"], p=r.pvalues["leader_led_log"], n=int(r.nobs)))
    r = smf.ols(f"{y} ~ leader_led_log + {CLIENT} + {TEAM} + {ENV} + {FE}", data=c).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(c["EXPKEY"])[0]})
    rows.append(dict(outcome=y, method="OLS, no leader FE, clustered by expedition", spec="+ team + weather, timing, crowding",
                     term="log(1 + leader's prior times led)", estimate=r.params["leader_led_log"], se=r.bse["leader_led_log"],
                     p=r.pvalues["leader_led_log"], n=int(r.nobs)))

# DML within leader: demean outcome, treatment and controls by leader, then partially linear DML with LightGBM
num_ctrl = ["client_cred", "client_exps_log", "age", "female", "hired_per_member", "team_size_log", "com_route", "std_route",
            "wx_window_precip", "wx_window_cloud", "bc_day_in_season", "crowd_peak_season", "YEAR"] + flags
dums = pd.get_dummies(c[["cit", "PEAKID", "SEASON"]].astype(str), drop_first=True).astype(float)
Xw = pd.concat([c[num_ctrl].astype(float), dums], axis=1)
Xw = Xw - Xw.groupby(c["leader"]).transform("mean")
Xw.columns = [f"x{i}" for i in range(Xw.shape[1])]


def ml():
    return lgb.LGBMRegressor(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=50, verbose=-1, random_state=SEED)


for y in ["y_sev", "y_summit"]:
    yw = c[y] - c.groupby("leader")[y].transform("mean")
    dw = c["leader_led_log"] - c.groupby("leader")["leader_led_log"].transform("mean")
    df_ = pd.concat([Xw.reset_index(drop=True), pd.DataFrame({"y": yw.values, "d": dw.values, "g": pd.factorize(c["leader"])[0]})], axis=1)
    data = dml.DoubleMLClusterData(df_, y_col="y", d_cols="d", cluster_cols="g", x_cols=list(Xw.columns))
    np.random.seed(SEED)
    m = dml.DoubleMLPLR(data, ml_l=ml(), ml_m=ml(), n_folds=5, n_rep=3); m.fit()
    rows.append(dict(outcome=y, method="DML PLR within leader (LightGBM, 5 folds x 3), clustered by leader",
                     spec="+ team + weather, timing, crowding", term="log(1 + leader's prior times led)",
                     estimate=float(m.coef[0]), se=float(m.se[0]), p=float(m.pval[0]), n=len(df_)))
LC = pd.DataFrame(rows); LC.to_csv(f"{OUT}/rq2_learning_curve.csv", index=False)

# binned learning curve (leader FE, full controls)
c["led_bin"] = pd.cut(c["led"], [-0.5, 0.5, 2.5, 5.5, 10.5, 20.5, 1e9], labels=["0", "1-2", "3-5", "6-10", "11-20", ">20"])
brow = []
for y in ["y_sev", "y_summit"]:
    r = smf.ols(f"{y} ~ C(led_bin, Treatment('0')) + {CLIENT} + {TEAM} + {ENV} + {FE} + C(leader)", data=c).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(c["leader"])[0]})
    for lab in ["0", "1-2", "3-5", "6-10", "11-20", ">20"]:
        k = f"C(led_bin, Treatment('0'))[T.{lab}]"
        brow.append(dict(outcome=y, led_bin=lab, n=int((c["led_bin"] == lab).sum()),
                         estimate=0.0 if lab == "0" else r.params[k], se=0.0 if lab == "0" else r.bse[k]))
LB = pd.DataFrame(brow); LB.to_csv(f"{OUT}/rq2_learning_bins.csv", index=False)

# ---------------- (b) levers side by side: DML partially linear, per SD, all other levers + client controls + FE as X
LEVERS = {"client_cred": "Client holds the 7000 m credential", "client_exps_log": "Client's prior expeditions (log)",
          "leader_led_log": "Leader's prior times led (log)", "hired_per_member": "Hired staff per member",
          "team_size_log": "Team size (log)", "wx_window_precip": "Precipitation during the expedition",
          "wx_window_cloud": "Cloud cover during the expedition", "bc_day_in_season": "Base-camp arrival, days into season",
          "crowd_peak_season": "Climbers on the peak that season (log)"}
base_x = ["age", "female", "com_route", "std_route", "YEAR"] + flags
dums2 = pd.get_dummies(c[["cit", "PEAKID", "SEASON"]].astype(str), drop_first=True).astype(float)
frow = []
for y in ["y_sev", "y_summit"]:
    for d, lab in LEVERS.items():
        others = [k for k in LEVERS if k != d]
        Z = pd.concat([c[others + base_x].astype(float), dums2], axis=1)
        Z.columns = [f"z{i}" for i in range(Z.shape[1])]
        sd = c[d].astype(float).std()
        df_ = pd.concat([Z.reset_index(drop=True), pd.DataFrame({"y": c[y].values, "d": (c[d].astype(float) / sd).values,
                                                                 "g": pd.factorize(c["EXPKEY"])[0]})], axis=1)
        data = dml.DoubleMLClusterData(df_, y_col="y", d_cols="d", cluster_cols="g", x_cols=list(Z.columns))
        np.random.seed(SEED)
        m = dml.DoubleMLPLR(data, ml_l=ml(), ml_m=ml(), n_folds=5, n_rep=1); m.fit()
        lo, hi = m.confint().iloc[0]
        frow.append(dict(outcome=y, lever=d, label=lab, sd=sd, estimate_per_sd=float(m.coef[0]), se=float(m.se[0]),
                         ci_low=lo, ci_high=hi, p=float(m.pval[0]), n=len(df_)))
FA = pd.DataFrame(frow); FA.to_csv(f"{OUT}/rq2_factors.csv", index=False)
print(LC.round(4).to_string(index=False)); print(LB.round(4).to_string(index=False)); print(FA.round(4).to_string(index=False))
