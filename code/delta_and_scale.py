"""Bổ sung: Δ từng chỉ số (bootstrap cặp) + KNN trên dữ liệu đã chuẩn hoá."""
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, brier_score_loss, f1_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")
rng = np.random.default_rng(42)

COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
        "exang", "oldpeak", "slope", "ca", "thal", "target"]
CAT = ["cp", "restecg", "slope", "thal"]
NUM = ["age", "trestbps", "chol", "thalach", "oldpeak", "RPP"]
THAL = [3.0, 6.0, 7.0]

df = pd.read_excel(r"D:\Tài liêu năm 3\PPTK Y Sinh\DoAn_TimMach\Book1.xlsx")
df.columns = COLS
df["target"] = (pd.to_numeric(df["target"], errors="coerce") > 0).astype(int)
df = df.replace("?", np.nan)
for c in COLS:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df = df.drop_duplicates().reset_index(drop=True)
y = df["target"]
X = df.drop(columns=["target"])
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)


class P(BaseEstimator, TransformerMixin):
    def __init__(self, pre_scale=False):
        self.pre_scale = pre_scale

    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy()
        self.c = list(X.columns)
        if self.pre_scale:
            self.mm = MinMaxScaler().fit(X)
            Z = self.mm.transform(X)
        else:
            Z = X
        self.imp = KNNImputer(n_neighbors=5).fit(Z)
        D = self._f(self._i(Z, training=True))
        self.fc = list(D.columns)
        self.nc = [c for c in NUM if c in D.columns]
        self.sc = StandardScaler().fit(D[self.nc])
        return self

    def _i(self, Z, training=False):
        if self.pre_scale:
            Z = pd.DataFrame(Z, columns=self.c)
            R = pd.DataFrame(self.mm.inverse_transform(Z), columns=self.c, index=Z.index)
        else:
            R = pd.DataFrame(Z, columns=self.c, index=getattr(Z, "index", None))
        D = pd.DataFrame(self.imp.transform(Z), columns=self.c, index=R.index)
        if self.pre_scale:
            D = pd.DataFrame(self.mm.inverse_transform(D), columns=self.c, index=D.index)
        D["ca"] = D["ca"].round()
        D["thal"] = D["thal"].round()
        D["thal"] = D["thal"].apply(lambda v: min(THAL, key=lambda k: abs(k - v)))
        return D

    def _f(self, D, cols=None):
        D = D.copy()
        D["RPP"] = D["trestbps"] * D["thalach"]
        D = pd.get_dummies(D, columns=CAT, drop_first=True, dtype=float)
        if cols is not None:
            D = D.reindex(columns=cols, fill_value=0.0)
        return D

    def transform(self, X):
        X = pd.DataFrame(X, columns=self.c).copy()
        Z = self.mm.transform(X) if self.pre_scale else X
        D = self._f(self._i(Z), self.fc)
        D[self.nc] = self.sc.transform(D[self.nc])
        return D.values


LRm = lambda: LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000)
XGBm = lambda: XGBClassifier(max_depth=1, n_estimators=50, learning_rate=0.1,
                             scale_pos_weight=1.1802, random_state=42,
                             eval_metric="logloss", verbosity=0)

lr = Pipeline([("p", P()), ("c", LRm())]).fit(Xtr, ytr)
xgb = Pipeline([("p", P()), ("c", XGBm())]).fit(Xtr, ytr)
plr = lr.predict_proba(Xte)[:, 1]
px = xgb.predict_proba(Xte)[:, 1]

# ---------- Δ từng chỉ số, bootstrap cặp ----------
def metrics(y, p, thr=0.5):
    pred = (p >= thr).astype(int)
    return {"Accuracy": accuracy_score(y, pred),
            "F1": f1_score(y, pred, zero_division=0),
            "ROC_AUC": roc_auc_score(y, p),
            "Brier": brier_score_loss(y, p)}


pos, neg = np.where(yte.values == 1)[0], np.where(yte.values == 0)[0]
d = {k: [] for k in ("Accuracy", "F1", "ROC_AUC", "Brier")}
for _ in range(1000):
    idx = np.concatenate([rng.choice(pos, len(pos), True), rng.choice(neg, len(neg), True)])
    a, b = metrics(yte.values[idx], plr[idx]), metrics(yte.values[idx], px[idx])
    for k in d:
        d[k].append(a[k] - b[k])

print("=== Delta (LR - XGB) tren tap kiem tra, bootstrap 1000 ===")
point_lr, point_xgb = metrics(yte.values, plr), metrics(yte.values, px)
for k in ("Accuracy", "F1", "ROC_AUC", "Brier"):
    arr = np.array(d[k])
    print(f"  {k:9s} chenh diem {point_lr[k]-point_xgb[k]:+.4f} | TB bootstrap {arr.mean():+.4f} "
          f"| CI 95% [{np.percentile(arr,2.5):+.4f}; {np.percentile(arr,97.5):+.4f}]")

# ---------- KNN trên dữ liệu đã chuẩn hoá ----------
print()
print("=== Do nhay: KNN tren du lieu da chuan hoa (MinMax) vs KNN thuong ===")


def cv_prep(pre_scale, mk):
    out = []
    for r in range(3):
        for tr, va in StratifiedKFold(5, shuffle=True, random_state=42 + r).split(Xtr, ytr):
            p = Pipeline([("p", P(pre_scale=pre_scale)), ("c", mk())])
            p.fit(Xtr.iloc[tr], ytr.iloc[tr])
            out.append(roc_auc_score(ytr.iloc[va], p.predict_proba(Xtr.iloc[va])[:, 1]))
    return np.array(out)


for mk, name in ((LRm, "LR"), (XGBm, "XGB")):
    a = cv_prep(False, mk)
    b = cv_prep(True, mk)
    print(f"  {name:3s} KNN thuong {a.mean():.4f}+-{a.std(ddof=1):.4f} | KNN sau MinMax {b.mean():.4f}+-{b.std(ddof=1):.4f} | chenh {b.mean()-a.mean():+.4f}")
    print(f"      Wilcoxon p = {stats.wilcoxon(b, a).pvalue:.4f}")
