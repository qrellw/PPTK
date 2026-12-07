"""Độ nhạy phép nội suy — tính trên tập huấn luyện (242 dòng)."""
import warnings

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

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


class Pv(BaseEstimator, TransformerMixin):
    def __init__(self, imputer="knn"):
        self.imputer = imputer

    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy()
        self.c = list(X.columns)
        self.imp = (KNNImputer(n_neighbors=5).fit(X) if self.imputer == "knn"
                    else SimpleImputer(strategy="median").fit(X))
        D = self._f(self._i(X))
        self.fc = list(D.columns)
        self.nc = [c for c in NUM if c in D.columns]
        self.sc = StandardScaler().fit(D[self.nc])
        return self

    def _i(self, X):
        X = pd.DataFrame(X, columns=self.c, index=X.index)
        D = pd.DataFrame(self.imp.transform(X), columns=self.c, index=X.index)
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
        D = self._f(self._i(pd.DataFrame(X, columns=self.c)), self.fc)
        D[self.nc] = self.sc.transform(D[self.nc])
        return D.values


LRm = lambda: LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000)
XGBm = lambda: XGBClassifier(max_depth=1, n_estimators=50, learning_rate=0.1,
                             scale_pos_weight=1.1802, random_state=42,
                             eval_metric="logloss", verbosity=0)


def cv(imp, mk, Xd, yd):
    out = []
    for r in range(3):
        for tr, va in StratifiedKFold(5, shuffle=True, random_state=42 + r).split(Xd, yd):
            A, B = Xd.iloc[tr], Xd.iloc[va]
            ya, yb = yd.iloc[tr], yd.iloc[va]
            if imp == "drop":
                A = A.dropna(); ya = ya.loc[A.index]
                B = B.dropna(); yb = yb.loc[B.index]
            p = Pipeline([("p", Pv("median" if imp == "drop" else imp)), ("c", mk())])
            p.fit(A, ya)
            out.append(roc_auc_score(yb, p.predict_proba(B)[:, 1]))
    return np.array(out)


print("Tren TAP HUAN LUYEN (242 dong):")
print("  cach xu ly            LR mean+-sd          XGB mean+-sd")
res = {}
for imp, label in (("knn", "KNN k=5"), ("median", "trung vi"), ("drop", "bo ban ghi khuyet")):
    a = cv(imp, LRm, Xtr, ytr)
    b = cv(imp, XGBm, Xtr, ytr)
    res[label] = (a.mean(), a.std(ddof=1), b.mean(), b.std(ddof=1))
    print(f"  {label:20s} {a.mean():.4f}+-{a.std(ddof=1):.4f}   {b.mean():.4f}+-{b.std(ddof=1):.4f}")
print()
base_lr, base_xgb = res["KNN k=5"][0], res["KNN k=5"][2]
for k, v in res.items():
    print(f"  {k:20s} chenh so voi KNN: LR {v[0]-base_lr:+.4f} | XGB {v[2]-base_xgb:+.4f}")
print(f"\nSo ban ghi khuyet trong train: {int(Xtr.isna().any(axis=1).sum())}")
