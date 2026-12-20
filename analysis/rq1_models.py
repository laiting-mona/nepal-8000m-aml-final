"""Candidate risk models as scikit-learn pipelines: logistic, lasso (L1-penalised logistic), GAM, GLMM and LightGBM.
Inputs are ordered continuous, binary, categorical, so the pipelines also accept the arrays DoubleML and EconML pass."""
import numpy as np
import statsmodels.api as sm
from lightgbm import LGBMClassifier
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, SplineTransformer, StandardScaler
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

from config import SEED


class GLMM(ClassifierMixin, BaseEstimator):
    """Logit with expedition random intercepts, fitted by variational Bayes; predicts for a new expedition."""

    def fit(self, X, y, groups):
        self.classes_ = np.unique(y)
        membership = OneHotEncoder().fit_transform(np.asarray(groups).reshape(-1, 1))
        model = BinomialBayesMixedGLM(
            np.asarray(y), sm.add_constant(X, has_constant="add"), membership, np.zeros(membership.shape[1], dtype=int)
        )
        result = model.fit_vb(fit_method="L-BFGS-B")
        self.coef_ = result.fe_mean
        # Logit-normal approximation to the population-averaged probability
        self.shrink_ = np.sqrt(1 + 0.346 * np.exp(result.vcp_mean[0]) ** 2)
        return self

    def predict_proba(self, X):
        p = expit(sm.add_constant(X, has_constant="add") @ self.coef_ / self.shrink_)
        return np.column_stack([1 - p, p])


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


def make_models(n_cont, n_binary):
    """Return the five models for a matrix with the given numbers of continuous and binary columns."""
    cv = dict(Cs=10, cv=5, scoring="neg_log_loss", max_iter=2000, n_jobs=-1, use_legacy_attributes=False)
    boosting = dict(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=40,
                    subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=SEED, verbose=-1)
    return {
        "logistic": make_pipeline(preprocess(n_cont, n_binary), LogisticRegression(C=np.inf, max_iter=2000)),
        "lasso": make_pipeline(preprocess(n_cont, n_binary),
                               LogisticRegressionCV(l1_ratios=(1,), solver="liblinear", **cv)),
        "gam": make_pipeline(preprocess(n_cont, n_binary, spline=True), LogisticRegressionCV(l1_ratios=(0,), **cv)),
        "glmm": make_pipeline(preprocess(n_cont, n_binary), GLMM()),
        "lightgbm": make_pipeline(preprocess(n_cont, n_binary), LGBMClassifier(**boosting)),
    }
