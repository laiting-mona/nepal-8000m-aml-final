# -*- coding: utf-8 -*-
"""Shared loading and helpers for the RQ1-RQ3 analyses on members_panel.parquet."""
import os
import numpy as np
import pandas as pd

PANEL = os.environ.get("PANEL", "members_panel.parquet")


def b(s):
    """Nullable boolean, 0-1 or 'True'/'False' text column -> plain bool."""
    if s.dtype == object or str(s.dtype).startswith("string"):
        return s.astype(str).str.strip().str.lower().isin(["true", "1", "1.0", "yes", "y", "t"])
    return s.astype("boolean").fillna(False).astype(bool)


def load_panel(path=PANEL):
    P = pd.read_parquet(path)
    P["_t"] = P["YEAR"].astype(float) * 10 + P["SEASON"].astype(float)
    P["_hired_b"] = b(P["HIRED"])
    P["_weak_b"] = b(P["_person_link_weak"])
    return P


def prior_max_summit(P, rows, host=None):
    """Highest peak (m) each row's person summited in strictly earlier seasons (0 if none); host=1 keeps Nepal side only."""
    sm = P[b(P["MSUCCESS"])]
    if host is not None:
        sm = sm[sm["HOST"] == host]
    g = (sm.groupby(["_person_id", "_t"])["_pk_heightm"].max().reset_index().sort_values(["_person_id", "_t"]))
    g["cum"] = g.groupby("_person_id")["_pk_heightm"].cummax()
    a = rows[["_person_id", "_t"]].reset_index().sort_values("_t")
    out = pd.merge_asof(a, g.sort_values("_t")[["_person_id", "_t", "cum"]].rename(columns={"_t": "_ts"}),
                        left_on="_t", right_on="_ts", by="_person_id", direction="backward", allow_exact_matches=False)
    return out.set_index("index")["cum"].reindex(rows.index).fillna(0).astype(float)


def citizen_group(s, k=15):
    top = s.value_counts().index[:k]
    return np.where(s.isin(top), s, "Other")


def day_in_season(dates, season):
    """Days from 1 March (spring) or 1 August (autumn) to a date; NaN otherwise."""
    d = pd.to_datetime(dates, errors="coerce")
    start = pd.to_datetime(np.where(season == 1, d.dt.year.astype("Int64").astype(str) + "-03-01",
                                    d.dt.year.astype("Int64").astype(str) + "-08-01"), errors="coerce")
    out = (d - start).dt.days.astype(float)
    return out.where(season.isin([1, 3]))


def fill_with_flag(df, cols):
    """Median-fill numeric columns and add <col>_miss indicators; returns list of new indicator names."""
    flags = []
    for c in cols:
        m = df[c].isna()
        if m.any():
            df[c + "_miss"] = m.astype(float)
            flags.append(c + "_miss")
        df[c] = df[c].astype(float).fillna(float(df[c].median()))
    return flags
