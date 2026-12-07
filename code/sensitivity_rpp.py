"""Phân tích độ nhạy phép nội suy + bổ sung thống kê cho RPP."""
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import BaseEstimator, TransformerMixin, clone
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
X_raw = df.drop(columns=["target"])


class Prep(BaseEstimator, TransformerMixin):
    def __init__(self, imputer="knn", rpp_mode="full"):
        self.imputer = imputer
        self.rpp_mode = rpp_mode

    def _imp(self, X):
        if self.imputer == "dropna":
            return X.dropna().copy()
        D = pd.DataFrame(self.imp_.transform(X), columns=self.cols_, index=X.index)
        D["ca"] = D["ca"].round()
        D["thal"] = D["thal"].round()
        D["thal"] = D["thal"].apply(lambda v: min(THAL, key=lambda k: abs(k - v)))
        return D

    def _feat(self, D, cols=None, fitting=False):
        D = D.copy()
        if self.rpp_mode == "interaction":
            if fitting:
                self.isc_ = StandardScaler().fit(D[["trestbps", "thalach"]])
            z = self.isc_.transform(D[["trestbps", "thalach"]])
            D["RPP"] = z[:, 0] * z[:, 1]
        elif self.rpp_mode == "log":
            D["RPP"] = np.log(D["trestbps"] * D["thalach"])
        else:
            D["RPP"] = D["trestbps"] * D["thalach"]
        if self.rpp_mode == "drop_rpp":
            D = D.drop(columns=["RPP"])
        elif self.rpp_mode == "only_rpp":
            D = D.drop(columns=["trestbps", "thalach"])
        D = pd.get_dummies(D, columns=CAT, drop_first=True, dtype=float)
        if cols is not None:
            D = D.reindex(columns=cols, fill_value=0.0)
        return D

    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy()
        self.cols_ = list(X.columns)
        if self.imputer == "knn":
            self.imp_ = KNNImputer(n_neighbors=5).fit(X)
        elif self.imputer == "median":
            self.imp_ = SimpleImputer(strategy="median").fit(X)
        D = self._feat(self._imp(X), fitting=True)
        self.fc_ = list(D.columns)
        self.nc_ = [c for c in NUM if c in D.columns]
        self.sc_ = StandardScaler().fit(D[self.nc_])
        return self

    def transform(self, X):
        X = pd.DataFrame(X, columns=self.cols_).copy()
        D = self._feat(self._imp(X), self.fc_)
        D[self.nc_] = self.sc_.transform(D[self.nc_])
        return D.values


def cv_auc(imputer, rpp_mode, make_clf, X, y, folds=5, repeats=3):
    out = []
    for r in range(repeats):
        skf = StratifiedKFold(folds, shuffle=True, random_state=42 + r)
        for tr, va in skf.split(X, y):
            Xtr, ytr, Xva, yva = X.iloc[tr], y.iloc[tr], X.iloc[va], y.iloc[va]
            if imputer == "dropna":
                Xtr = Xtr.dropna(); ytr = ytr.loc[Xtr.index]
                Xva = Xva.dropna(); yva = yva.loc[Xva.index]
                if len(np.unique(ytr)) < 2 or len(np.unique(yva)) < 2:
                    continue
            p = Pipeline([("p", Prep(imputer=imputer, rpp_mode=rpp_mode)), ("c", clone(make_clf()))])
            p.fit(Xtr, ytr)
            out.append(roc_auc_score(yva, p.predict_proba(Xva)[:, 1]))
    return np.array(out)


LR = lambda: LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000)
XGB = lambda: XGBClassifier(max_depth=1, n_estimators=50, learning_rate=0.1,
                            scale_pos_weight=1.18, random_state=42,
                            eval_metric="logloss", verbosity=0)

print("=" * 72)
print("1) DO NHay PHEP NOI SUY  (CV 5-fold x 3, tham so co dinh)")
print("=" * 72)
rows = []
for imp in ("knn", "median"):
    for name, mk in (("LR", LR), ("XGB", XGB)):
        a = cv_auc(imp, "full", mk, X_raw, y)
        rows.append({"NoiSuy": imp, "MoHinh": name, "AUC": round(a.mean(), 4), "SD": round(a.std(ddof=1), 4)})
mask = X_raw.notna().all(axis=1)
Xc, yc = X_raw[mask].reset_index(drop=True), y[mask].reset_index(drop=True)
for name, mk in (("LR", LR), ("XGB", XGB)):
    a = cv_auc("dropna", "full", mk, Xc, yc)
    rows.append({"NoiSuy": "bo 6 dong (297)", "MoHinh": name, "AUC": round(a.mean(), 4), "SD": round(a.std(ddof=1), 4)})
print(pd.DataFrame(rows).to_string(index=False))

print()
print("=" * 72)
print("2) RPP: co hieu ung + Holm")
print("=" * 72)
Xtr, _, ytr, _ = train_test_split(X_raw, y, test_size=0.2, stratify=y, random_state=42)
rpp = Xtr["trestbps"] * Xtr["thalach"]
g0, g1 = rpp[ytr == 0], rpp[ytr == 1]
d = (g1.mean() - g0.mean()) / np.sqrt((g1.var(ddof=1) + g0.var(ddof=1)) / 2)
u = stats.mannwhitneyu(g1, g0, alternative="two-sided")
rb = 2 * u.statistic / (len(g1) * len(g0)) - 1
print(f"  benh {g1.mean():,.0f} | khoe {g0.mean():,.0f}")
print(f"  Cohen d = {d:+.3f} | rank-biserial = {rb:+.3f} | MWU p = {u.pvalue:.2e}")
ps = [(f"RPP~{c}", stats.pearsonr(rpp, Xtr[c]).pvalue) for c in ("thalach", "trestbps", "age")]
m = len(ps)
order = sorted(range(m), key=lambda i: ps[i][1])
holm = {ps[i][0]: min(1.0, ps[i][1] * (m - rank)) for rank, i in enumerate(order)}
print("  Holm (3 tuong quan):", {k: f"{v:.2e}" for k, v in holm.items()})

print()
print("=" * 72)
print("3) ABLATION MO RONG (CV 5-fold x 3, tham so co dinh)")
print("=" * 72)
rows = []
for mode in ("full", "drop_rpp", "only_rpp", "interaction", "log"):
    for name, mk in (("LR", LR), ("XGB", XGB)):
        a = cv_auc("knn", mode, mk, X_raw, y)
        rows.append({"CauHinh": mode, "MoHinh": name, "AUC": round(a.mean(), 4), "SD": round(a.std(ddof=1), 4)})
t = pd.DataFrame(rows)
print(t.pivot(index="CauHinh", columns="MoHinh", values="AUC").to_string())
print()
print("SD:")
print(t.pivot(index="CauHinh", columns="MoHinh", values="SD").to_string())
