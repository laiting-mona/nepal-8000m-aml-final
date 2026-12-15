# -*- coding: utf-8 -*-
"""RQ1: does prior high-altitude experience make an 8000 m attempt safer? Dose-response and heterogeneity tests.

Sample: each non-hired climber's first Nepal-side 8000 m attempt within 2000-2025, reliable person link
(the same sample as the earlier RQ1 DML estimates).
Outputs (OUT directory):
  rq1_sample_summary.csv
  rq1_dose.csv     DML IRM (LightGBM) ATT of each experience level against "no summit of 6000 m or more",
                   and DML PLR slope per 1,000 m of the highest prior summit
  rq1_gates.csv    group effects of the 7000 m credential (DoubleML GATE) by pre-set groups and by
                   quartiles of an out-of-fold causal forest CATE, with equality tests
  rq1_blp.csv      best linear predictor test: does the out-of-fold CATE predict the effect?
  rq1_dose.png, rq1_gates.png
"""
import os, warnings
import numpy as np
import pandas as pd
import doubleml as dml
import lightgbm as lgb
from econml.dml import CausalForestDML
from common import load_panel, b, citizen_group, prior_max_summit, fill_with_flag

warnings.filterwarnings("ignore")
OUT = os.environ.get("OUT", "output/rq1"); os.makedirs(OUT, exist_ok=True)
SEED = 20261215
P = load_panel()

nh = P[~P["_hired_b"] & ~P["_weak_b"] & (P["HOST"] == 1) & (P["_pk_heightm"] >= 8000) & P["YEAR"].between(2000, 2025)].sort_values("_t")
s = nh.drop_duplicates("_person_id").copy()   # each person's first Nepal-side 8000 m attempt within 2000-2025
s["prior_max_any"] = prior_max_summit(P, s)
s["y_sev"] = b(s["_sev_event"]).astype(float); s["y_summit"] = b(s["MSUCCESS"]).astype(float)
s["cred"] = b(s["_cred_7000_np"]).astype(int)
s["n7np"] = s["_prior_7k_summit_np"].astype(float)
s["age"] = s["_age"].astype(float); s["female"] = s["SEX"].eq("F").astype(float)
s["leader"] = b(s["LEADER"]).astype(float)
s["std_route"] = b(s["STDRTE"]).astype(float); s["com_route"] = b(s["COMRTE"]).astype(float)
s["team_log"] = np.log(s["_team_size_total"].astype(float).clip(lower=1))
s["everest"] = s["PEAKID"].eq("EVER").astype(int)
s["cit"] = citizen_group(s["CITIZEN"])
flags = fill_with_flag(s, ["age"])
dums = pd.get_dummies(s[["cit", "PEAKID"]].astype(str), drop_first=True).astype(float)
X = pd.concat([s[["age", "female", "leader", "std_route", "com_route", "team_log", "YEAR", "SEASON"] + flags].astype(float), dums], axis=1)
X.columns = [f"x{i}" for i in range(X.shape[1])]
X.index = s.index

pd.DataFrame([{"persons": len(s), "credential_holders": int(s["cred"].sum()), "severe_events": int(s["y_sev"].sum()),
               "summits": int(s["y_summit"].sum())}]).to_csv(f"{OUT}/rq1_sample_summary.csv", index=False)


def reg():
    return lgb.LGBMRegressor(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=40, verbose=-1, random_state=SEED)


def clf():
    return lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=40, verbose=-1, random_state=SEED)


def irm(mask, d, y, score="ATTE", n_rep=3):
    df_ = pd.concat([X[mask].reset_index(drop=True), pd.DataFrame({"y": s.loc[mask, y].values, "d": d[mask].values})], axis=1)
    data = dml.DoubleMLData(df_, y_col="y", d_cols="d", x_cols=list(X.columns))
    np.random.seed(SEED)
    m = dml.DoubleMLIRM(data, ml_g=reg(), ml_m=clf(), n_folds=5, n_rep=n_rep, score=score, trimming_threshold=0.02)
    m.fit()
    return m, df_


# ---------------- dose-response
levels = pd.cut(s["prior_max_any"], [-1, 5999, 6999, 7999, 1e9],
                labels=["none >= 6000 m", "6000-6999 m", "7000-7999 m", "8000 m or more"])
s["level"] = levels
cnt = s["n7np"].clip(upper=2).map({0.0: "0", 1.0: "1", 2.0: "2+"})
rows = []
for y in ["y_sev", "y_summit"]:
    for lab in ["6000-6999 m", "7000-7999 m", "8000 m or more"]:
        mask = s["level"].isin(["none >= 6000 m", lab])
        d = (s["level"] == lab).astype(int)
        m, df_ = irm(mask, d, y)
        lo, hi = m.confint().iloc[0]
        rows.append(dict(outcome=y, dose="highest prior summit (any side)", level=lab, reference="none >= 6000 m",
                         n_level=int(d[mask].sum()), n=len(df_), estimate=float(m.coef[0]), se=float(m.se[0]), ci_low=lo, ci_high=hi, p=float(m.pval[0])))
    for lab in ["1", "2+"]:
        mask = cnt.isin(["0", lab])
        d = (cnt == lab).astype(int)
        m, df_ = irm(mask, d, y)
        lo, hi = m.confint().iloc[0]
        rows.append(dict(outcome=y, dose="Nepal-side summits of 7000 m+", level=lab, reference="0",
                         n_level=int(d[mask].sum()), n=len(df_), estimate=float(m.coef[0]), se=float(m.se[0]), ci_low=lo, ci_high=hi, p=float(m.pval[0])))
    # continuous slope per 1,000 m among those with a 6000 m+ prior summit
    mask = s["prior_max_any"] >= 6000
    df_ = pd.concat([X[mask].reset_index(drop=True), pd.DataFrame({"y": s.loc[mask, y].values, "d": (s.loc[mask, "prior_max_any"] / 1000).values})], axis=1)
    data = dml.DoubleMLData(df_, y_col="y", d_cols="d", x_cols=list(X.columns))
    np.random.seed(SEED)
    m = dml.DoubleMLPLR(data, ml_l=reg(), ml_m=reg(), n_folds=5, n_rep=3); m.fit()
    lo, hi = m.confint().iloc[0]
    rows.append(dict(outcome=y, dose="highest prior summit, per 1,000 m (DML PLR)", level="slope", reference="among 6000 m+",
                     n_level=int(mask.sum()), n=len(df_), estimate=float(m.coef[0]), se=float(m.se[0]), ci_low=lo, ci_high=hi, p=float(m.pval[0])))
DOSE = pd.DataFrame(rows); DOSE.to_csv(f"{OUT}/rq1_dose.csv", index=False)

# ---------------- heterogeneity of the credential effect
allmask = pd.Series(True, index=s.index)
grow, brow = [], []
for y in ["y_sev", "y_summit"]:
    m, df_ = irm(allmask, s["cred"], y, score="ATE", n_rep=1)
    # out-of-fold causal forest CATE (2 folds) as the score that GATES and BLP test
    rng = np.random.default_rng(SEED); fold = rng.integers(0, 2, len(s))
    cate = np.zeros(len(s))
    Xa, Ya, Ta = X.values, s[y].values, s["cred"].values
    for k in (0, 1):
        tr, te = fold != k, fold == k
        cf = CausalForestDML(model_y=reg(), model_t=clf(), discrete_treatment=True, n_estimators=400, min_samples_leaf=40,
                             cv=3, random_state=SEED)
        cf.fit(Ya[tr], Ta[tr], X=Xa[tr])
        cate[te] = cf.effect(Xa[te])
    q = pd.qcut(pd.Series(cate).rank(method="first"), 4, labels=["Q1 (lowest)", "Q2", "Q3", "Q4 (highest)"])
    age = s["_age"].astype(float)
    groupsets = {
        "Everest vs other 8000 m": pd.DataFrame({"Everest": s["everest"].values == 1, "other 8000 m": s["everest"].values == 0}),
        "Age": pd.DataFrame({"<35": (age < 35).values, "35-44": age.between(35, 44.99).values, "45-54": age.between(45, 54.99).values,
                             "55+": (age >= 55).values, "age unknown": age.isna().values}),
        "Sex": pd.DataFrame({"male": s["female"].values == 0, "female": s["female"].values == 1}),
        "Out-of-fold CATE quartile": pd.get_dummies(q).astype(bool).reset_index(drop=True),
    }
    for gname, G in groupsets.items():
        G = G.loc[:, G.sum() >= 30]   # groups with fewer than 30 people are left out
        gt = m.gate(groups=G.reset_index(drop=True))
        sm = gt.summary
        fm = gt.blp_model[0] if isinstance(gt.blp_model, list) else gt.blp_model
        names = list(fm.params.index)
        R = np.zeros((len(names) - 1, len(names)))
        for i in range(len(names) - 1):
            R[i, 0] = 1; R[i, i + 1] = -1
        ft = fm.f_test(R) if len(names) > 1 else None
        for gi, gn in enumerate(sm.index):
            grow.append(dict(outcome=y, grouping=gname, group=str(gn), n=int(G.iloc[:, gi].sum()), estimate=float(sm.iloc[gi]["coef"]),
                             se=float(sm.iloc[gi]["std err"]), ci_low=float(sm.iloc[gi]["[0.025"]), ci_high=float(sm.iloc[gi]["0.975]"]),
                             equality_F=float(ft.fvalue) if ft is not None else np.nan, equality_p=float(ft.pvalue) if ft is not None else np.nan))
    basis = pd.DataFrame({"const": 1.0, "cate_centered": cate - cate.mean()})
    bl = m.cate(basis=basis).summary
    for term in bl.index:
        brow.append(dict(outcome=y, term=term, estimate=float(bl.loc[term, "coef"]), se=float(bl.loc[term, "std err"]),
                         p=float(bl.loc[term, "P>|t|"]), cate_sd=float(cate.std())))
GA = pd.DataFrame(grow); GA.to_csv(f"{OUT}/rq1_gates.csv", index=False)
BL = pd.DataFrame(brow); BL.to_csv(f"{OUT}/rq1_blp.csv", index=False)
print(DOSE.round(4).to_string(index=False)); print(GA.round(4).to_string(index=False)); print(BL.round(4).to_string(index=False))
