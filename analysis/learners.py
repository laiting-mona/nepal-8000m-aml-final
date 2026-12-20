"""Candidate nuisance learners as scikit-learn pipelines: GAM, lasso logistic, random forest, extra trees, XGBoost and CatBoost.
Inputs are ordered continuous, binary, categorical, so the pipelines take plain arrays."""
from catboost import CatBoostClassifier
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegressionCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, SplineTransformer, StandardScaler
from xgboost import XGBClassifier

from config import SEED


def preprocess(n_cont, n_binary, spline=False):
    """Impute and scale continuous inputs (as B-splines for the GAM), pass binaries, one-hot the categoricals."""
    cont = [SimpleImputer(strategy="median"), StandardScaler()]
    if spline:
        cont.append(SplineTransformer(n_knots=5, include_bias=False))
    return ColumnTransformer(
        [
            ("cont", make_pipeline(*cont), slice(0, n_cont)),
            ("binary", "passthrough", slice(n_cont, n_cont + n_binary)),
            ("cat", OneHotEncoder(handle_unknown="ignore"), slice(n_cont + n_binary, None)),
        ],
        sparse_threshold=0,
    )


def make_learners(n_cont, n_binary):
    """Return the six learners for a matrix with the given numbers of continuous and binary columns."""
    cv = dict(Cs=10, cv=5, scoring="neg_log_loss", max_iter=2000, n_jobs=-1, use_legacy_attributes=False)
    forest = dict(n_estimators=300, min_samples_leaf=20, n_jobs=-1, random_state=SEED)
    plain = preprocess(n_cont, n_binary)
    return {
        "gam": make_pipeline(preprocess(n_cont, n_binary, spline=True), LogisticRegressionCV(l1_ratios=(0,), **cv)),
        "random_forest": make_pipeline(plain, RandomForestClassifier(**forest)),
        "extra_trees": make_pipeline(plain, ExtraTreesClassifier(**forest)),
        "xgboost": make_pipeline(plain, XGBClassifier(
            n_estimators=200, max_depth=2, learning_rate=0.03, min_child_weight=20, reg_lambda=5,
            subsample=0.8, colsample_bytree=0.8, n_jobs=-1, random_state=SEED)),
        "catboost": make_pipeline(plain, CatBoostClassifier(
            iterations=300, depth=4, learning_rate=0.03, l2_leaf_reg=20, random_strength=5,
            random_seed=SEED, verbose=0, allow_writing_files=False)),
        "lasso": make_pipeline(plain, LogisticRegressionCV(l1_ratios=(1,), solver="liblinear", **cv)),
    }
