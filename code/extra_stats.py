"""Bổ sung số liệu theo phản biện vòng 5."""
import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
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

imp = KNNImputer(n_neighbors=5).fit(Xtr)
A = pd.DataFrame(imp.transform(Xtr), columns=X.columns, index=Xtr.index)
B = pd.DataFrame(imp.transform(Xte), columns=X.columns, index=Xte.index)
for D in (A, B):
    D["ca"] = D["ca"].round(); D["thal"] = D["thal"].round()
    D["thal"] = D["thal"].apply(lambda v: min(THAL, key=lambda k: abs(k - v)))
    D["RPP"] = D["trestbps"] * D["thalach"]

out = {}

# ---------- 1. AUC đơn biến + Cohen's d cho ba biến ----------
print("=== 1. Suc manh don bien (tap huan luyen) ===")
uni = {}
for c in ("RPP", "thalach", "trestbps"):
    auc = roc_auc_score(ytr, A[c])
    auc = max(auc, 1 - auc)
    g1, g0 = A[c][ytr == 1], A[c][ytr == 0]
    d = (g1.mean() - g0.mean()) / np.sqrt((g1.var(ddof=1) + g0.var(ddof=1)) / 2)
    uni[c] = {"auc": round(float(auc), 4), "d": round(float(d), 3)}
    print(f"  {c:9s} AUC đơn biến = {auc:.4f} | Cohen d = {d:+.3f}")
out["univariate"] = uni

# ---------- 2. Tương quan RPP với 13 biến gốc + Holm ----------
print("=== 2. Tuong quan RPP voi 13 bien goc (Holm) ===")
base = [c for c in COLS if c != "target"]
ps = []
for c in base:
    if A[c].nunique() < 3:
        continue
    r, p = stats.pearsonr(A["RPP"], A[c])
    rs, ps_ = stats.spearmanr(A["RPP"], A[c])
    ps.append((c, r, p, rs, ps_))
m = len(ps)
order = sorted(range(m), key=lambda i: ps[i][2])
holm = {}
for rank, i in enumerate(order):
    holm[ps[i][0]] = min(1.0, ps[i][2] * (m - rank))
rows = []
for c, r, p, rs, sp in sorted(ps, key=lambda t: -abs(t[1])):
    rows.append({"biến": c, "pearson_r": round(r, 3), "p": p, "holm_p": holm[c],
                 "spearman": round(rs, 3)})
print(pd.DataFrame(rows).to_string(index=False))
out["corr"] = rows

# ---------- 3. Lưới 48: AUC tốt nhất theo từng độ sâu ----------
print("=== 3. AUC tot nhat theo do sau cay ===")


class P(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy(); self.c = list(X.columns)
        self.imp = KNNImputer(n_neighbors=5).fit(X)
        D = self._f(self._i(X)); self.fc = list(D.columns)
        self.nc = [c for c in NUM if c in D.columns]
        self.sc = StandardScaler().fit(D[self.nc]); return self

    def _i(self, X):
        X = pd.DataFrame(X, columns=self.c, index=X.index)
        D = pd.DataFrame(self.imp.transform(X), columns=self.c, index=X.index)
        D["ca"] = D["ca"].round(); D["thal"] = D["thal"].round()
        D["thal"] = D["thal"].apply(lambda v: min(THAL, key=lambda k: abs(k - v)))
        return D

    def _f(self, D, cols=None):
        D = D.copy(); D["RPP"] = D["trestbps"] * D["thalach"]
        D = pd.get_dummies(D, columns=CAT, drop_first=True, dtype=float)
        if cols is not None:
            D = D.reindex(columns=cols, fill_value=0.0)
        return D

    def transform(self, X):
        D = self._f(self._i(pd.DataFrame(X, columns=self.c)), self.fc)
        D[self.nc] = self.sc.transform(D[self.nc]); return D.values


pipe = Pipeline([("p", P()), ("c", XGBClassifier(scale_pos_weight=1.1802, random_state=42,
                                                 eval_metric="logloss", verbosity=0))])
g = GridSearchCV(pipe, {"c__max_depth": [1, 2, 3], "c__n_estimators": [50, 100, 300],
                        "c__learning_rate": [0.01, 0.03, 0.1, 0.2]},
                 scoring="roc_auc", cv=StratifiedKFold(5, shuffle=True, random_state=42), n_jobs=1).fit(Xtr, ytr)
res = pd.DataFrame(g.cv_results_)
per_depth = {int(d): round(float(res[res.param_c__max_depth == d].mean_test_score.max()), 4) for d in (1, 2, 3)}
print("  ", per_depth)
out["per_depth"] = per_depth

# ---------- 4. ECE: khoảng tin cậy bootstrap ----------
print("=== 4. ECE + CI bootstrap ===")
lr = Pipeline([("p", P()), ("c", LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000))]).fit(Xtr, ytr)
xgb = Pipeline([("p", P()), ("c", XGBClassifier(max_depth=1, n_estimators=50, learning_rate=0.1,
                                                scale_pos_weight=1.1802, random_state=42,
                                                eval_metric="logloss", verbosity=0))]).fit(Xtr, ytr)
proba = {"LR": lr.predict_proba(Xte)[:, 1], "XGB": xgb.predict_proba(Xte)[:, 1]}


def ece(y_true, p, bins=5):
    edges = np.quantile(p, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    which = np.digitize(p, edges[1:-1])
    e = 0.0
    for b in range(bins):
        msk = which == b
        if msk.sum():
            e += msk.mean() * abs(y_true[msk].mean() - p[msk].mean())
    return e


pos, neg = np.where(yte.values == 1)[0], np.where(yte.values == 0)[0]
eci = {}
for mn in ("LR", "XGB"):
    vals = []
    for _ in range(1000):
        idx = np.concatenate([rng.choice(pos, len(pos), True), rng.choice(neg, len(neg), True)])
        vals.append(ece(yte.values[idx], proba[mn][idx]))
    eci[mn] = [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]
    print(f"  {mn}: ECE = {ece(yte.values, proba[mn]):.4f} | CI 95% {eci[mn]}")
out["ece_ci"] = eci

# ---------- 5. Ablation: chênh lệch + CI theo cặp fold ----------
print("=== 5. Ablation: chenh so voi day du (CV 5x3) ===")


class P2(P):
    def __init__(self, mode="full"):
        self.mode = mode

    def _f(self, D, cols=None):
        D = D.copy()
        if self.mode == "interaction":
            sc = StandardScaler().fit(D[["trestbps", "thalach"]])
            z = sc.transform(D[["trestbps", "thalach"]])
            D["RPP"] = z[:, 0] * z[:, 1]
        elif self.mode == "log":
            D["RPP"] = np.log(D["trestbps"] * D["thalach"])
        else:
            D["RPP"] = D["trestbps"] * D["thalach"]
        if self.mode == "drop_rpp":
            D = D.drop(columns=["RPP"])
        elif self.mode == "only_rpp":
            D = D.drop(columns=["trestbps", "thalach"])
        D = pd.get_dummies(D, columns=CAT, drop_first=True, dtype=float)
        if cols is not None:
            D = D.reindex(columns=cols, fill_value=0.0)
        return D


def folds_auc(mode, mk):
    res = []
    for r in range(3):
        skf = StratifiedKFold(5, shuffle=True, random_state=42 + r)
        for tr, va in skf.split(Xtr, ytr):
            p = Pipeline([("p", P2(mode)), ("c", mk())])
            p.fit(Xtr.iloc[tr], ytr.iloc[tr])
            res.append(roc_auc_score(ytr.iloc[va], p.predict_proba(Xtr.iloc[va])[:, 1]))
    return np.array(res)


LRm = lambda: LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000)
XGBm = lambda: XGBClassifier(max_depth=1, n_estimators=50, learning_rate=0.1,
                             scale_pos_weight=1.1802, random_state=42,
                             eval_metric="logloss", verbosity=0)
abl = {}
for name, mk in (("LR", LRm), ("XGB", XGBm)):
    full = folds_auc("full", mk)
    for mode in ("drop_rpp", "only_rpp", "interaction", "log"):
        d = folds_auc(mode, mk) - full
        lo, hi = np.percentile(d, [2.5, 97.5])
        abl[f"{name}_{mode}"] = {"delta": round(float(d.mean()), 4), "lo": round(float(lo), 4),
                                 "hi": round(float(hi), 4), "p": round(float(stats.wilcoxon(folds_auc(mode, mk), full).pvalue), 3)}
        print(f"  {name:3s} {mode:11s} Δ = {d.mean():+.4f}  CI [{lo:+.4f}, {hi:+.4f}]  p = {abl[f'{name}_{mode}']['p']}")
out["ablation_ci"] = abl

with open("extra_stats.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2, default=str)
print("\nDa luu extra_stats.json")
