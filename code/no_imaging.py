"""Cấu hình không dùng đặc trưng hình ảnh (bỏ ca, thal)."""
import warnings

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, brier_score_loss, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
        "exang", "oldpeak", "slope", "ca", "thal", "target"]
NUM_BASE = ["age", "trestbps", "chol", "thalach", "oldpeak"]

df = pd.read_excel(r"D:\Tài liêu năm 3\YT Sinh\DoAn_TimMach\Book1.xlsx") if False else \
    pd.read_excel(r"D:\Tài liêu năm 3\PPTK Y Sinh\DoAn_TimMach\Book1.xlsx")
df.columns = COLS
df["target"] = (pd.to_numeric(df["target"], errors="coerce") > 0).astype(int)
df = df.replace("?", np.nan)
for c in COLS:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df = df.drop_duplicates().reset_index(drop=True)
y = df["target"]
X = df.drop(columns=["target"])
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)


class Prep(BaseEstimator, TransformerMixin):
    def __init__(self, no_imaging=False, rpp_mode="full"):
        self.no_imaging = no_imaging
        self.rpp_mode = rpp_mode

    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy()
        self.cols = list(X.columns)
        self.cat = [c for c in ("cp", "restecg", "slope", "thal") if c in X.columns]
        self.imp = KNNImputer(n_neighbors=5).fit(X)
        D = self._f(self._i(X))
        self.fc = list(D.columns)
        self.nc = [c for c in (NUM_BASE + ["RPP"]) if c in D.columns]
        self.sc = StandardScaler().fit(D[self.nc])
        return self

    def _i(self, X):
        Z = pd.DataFrame(self.imp.transform(X), columns=self.cols, index=X.index)
        for c in ("ca", "thal"):
            if c in Z.columns:
                Z[c] = Z[c].round()
        if "thal" in Z.columns:
            Z["thal"] = Z["thal"].apply(lambda v: min([3, 6, 7], key=lambda k: abs(k - v)))
        return Z

    def _f(self, D, cols=None):
        D = D.copy()
        D["RPP"] = D["trestbps"] * D["thalach"]
        if self.rpp_mode == "drop_rpp":
            D = D.drop(columns=["RPP"])
        elif self.rpp_mode == "only_rpp":
            D = D.drop(columns=["trestbps", "thalach"])
        D = pd.get_dummies(D, columns=self.cat, drop_first=True, dtype=float)
        if cols is not None:
            D = D.reindex(columns=cols, fill_value=0.0)
        return D

    def transform(self, X):
        X = pd.DataFrame(X, columns=self.cols).copy()
        D = self._f(self._i(X), self.fc)
        D[self.nc] = self.sc.transform(D[self.nc])
        return D.values


def build(no_imaging, rpp_mode="full"):
    Xi = Xtr.drop(columns=["ca", "thal"]) if no_imaging else Xtr
    Xe = Xte.drop(columns=["ca", "thal"]) if no_imaging else Xte
    return Xi, Xe


def run(no_imaging):
    Xi, Xe = build(no_imaging)
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    out = {}
    lr = GridSearchCV(Pipeline([("p", Prep(no_imaging)), ("c", LogisticRegression(penalty="l2", solver="liblinear", max_iter=1000))]),
                      {"c__C": [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]},
                      scoring="roc_auc", cv=cv, n_jobs=1).fit(Xi, ytr)
    spw = (ytr == 0).sum() / (ytr == 1).sum()
    xgb = GridSearchCV(Pipeline([("p", Prep(no_imaging)), ("c", XGBClassifier(scale_pos_weight=spw, random_state=42, eval_metric="logloss", verbosity=0))]),
                       {"c__max_depth": [1, 2, 3], "c__n_estimators": [25, 50, 100, 300],
                        "c__learning_rate": [0.01, 0.03, 0.1, 0.2]},
                       scoring="roc_auc", cv=cv, n_jobs=1).fit(Xi, ytr)
    for name, m in (("LR", lr), ("XGB", xgb)):
        p = m.predict_proba(Xe)[:, 1]
        pred = (p >= .5).astype(int)
        tn, fp, fn, tp = confusion_matrix(yte, pred, labels=[0, 1]).ravel()
        out[name] = dict(params=m.best_params_, cv_auc=m.best_score_,
                         acc=accuracy_score(yte, pred), prec=precision_score(yte, pred, zero_division=0),
                         rec=recall_score(yte, pred), spec=tn / (tn + fp), f1=f1_score(yte, pred),
                         auc=roc_auc_score(yte, p), brier=brier_score_loss(yte, p),
                         n_feat=m.best_estimator_.named_steps["p"].transform(Xi).shape[1])
    return out


print("=" * 78)
print("A) DAY DU dac trung (co ca, thal)")
print("=" * 78)
full = run(False)
for k, v in full.items():
    print(f"  {k:4s} {v['n_feat']:2d} dac trung | CV AUC {v['cv_auc']:.4f} | Acc {v['acc']:.4f} "
          f"Rec {v['rec']:.4f} Spec {v['spec']:.4f} AUC {v['auc']:.4f} Brier {v['brier']:.4f}")
print("D" if False else "  tham so:", {k: v["params"] for k, v in full.items()})

print()
print("=" * 78)
print("B) KHONG DUNG DAC TRUNG HINH ANH (bo ca, thal)")
print("=" * 78)
noimg = run(True)
for k, v in noimg.items():
    print(f"  {k:4s} {v['n_feat']:2d} dac trung | CV AUC {v['cv_auc']:.4f} | Acc {v['acc']:.4f} "
          f"Rec {v['rec']:.4f} Spec {v['spec']:.4f} AUC {v['auc']:.4f} Brier {v['brier']:.4f}")
print("  tham so:", {k: v["params"] for k, v in noimg.items()})

print()
print("=" * 78)
print("C) VAI TRO RPP TREN BO KHONG HINH ANH (CV 5-fold x 3, tham so co dinh)")
print("=" * 78)
from sklearn.model_selection import StratifiedKFold as SKF


def cv_fixed(no_imaging, rpp_mode, mk):
    Xi, _ = build(no_imaging)
    out = []
    for r in range(3):
        for tr, va in SKF(5, shuffle=True, random_state=42 + r).split(Xi, ytr):
            p = Pipeline([("p", Prep(no_imaging, rpp_mode)), ("c", mk())])
            p.fit(Xi.iloc[tr], ytr.iloc[tr])
            out.append(roc_auc_score(ytr.iloc[va], p.predict_proba(Xi.iloc[va])[:, 1]))
    return np.array(out)


LRm = lambda: LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000)
XGBm = lambda: XGBClassifier(max_depth=1, n_estimators=50, learning_rate=0.1,
                             scale_pos_weight=1.1802, random_state=42,
                             eval_metric="logloss", verbosity=0)
for noimg_flag, label in ((False, "co hinh anh"), (True, "khong hinh anh")):
    for mk, nm in ((LRm, "LR"), (XGBm, "XGB")):
        a = cv_fixed(noimg_flag, "full", mk)
        b = cv_fixed(noimg_flag, "drop_rpp", mk)
        c = cv_fixed(noimg_flag, "only_rpp", mk)
        print(f"  {label:14s} {nm:3s} day du {a.mean():.4f} | bo RPP {b.mean():.4f} ({b.mean()-a.mean():+.4f}) "
              f"| chi RPP {c.mean():.4f} ({c.mean()-a.mean():+.4f})")
