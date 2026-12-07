"""Vẽ lại 4 hình cho báo cáo: dấu phẩy thập phân, nhãn tiếng Việt, không AP."""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.calibration import calibration_curve
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (brier_score_loss, confusion_matrix,
                             precision_recall_curve, roc_auc_score, roc_curve)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")
plt.rcParams.update({"figure.dpi": 200, "font.size": 9, "axes.grid": True,
                     "grid.alpha": .3, "axes.spines.top": False, "axes.spines.right": False})
comma = FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ","))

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
    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy()
        self.c = list(X.columns)
        self.imp = KNNImputer(n_neighbors=5).fit(X)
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


lr = Pipeline([("p", P()), ("c", LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000))]).fit(Xtr, ytr)
xgb = Pipeline([("p", P()), ("c", XGBClassifier(max_depth=1, n_estimators=50, learning_rate=0.1,
                                                scale_pos_weight=1.1802, random_state=42,
                                                eval_metric="logloss", verbosity=0))]).fit(Xtr, ytr)
proba = {"LR": lr.predict_proba(Xte)[:, 1], "XGB": xgb.predict_proba(Xte)[:, 1]}
pred = {k: (v >= .5).astype(int) for k, v in proba.items()}


def pc(v):
    return f"{v*100:.2f}".replace(".", ",") + "%"


# ---------------- Hình 1: ma trận nhầm lẫn ----------------
fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.6))
for ax, m in zip(axes, ("LR", "XGB")):
    cm = confusion_matrix(yte, pred[m], labels=[0, 1])
    ax.imshow(cm, cmap="Blues", vmin=0, vmax=35)
    for r in range(2):
        for c in range(2):
            ax.text(c, r, str(cm[r, c]), ha="center", va="center", fontsize=14,
                    color="white" if cm[r, c] > 18 else "black")
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["Khoẻ", "Bệnh"]); ax.set_yticklabels(["Khoẻ", "Bệnh"])
    ax.set_xlabel("Mô hình dự đoán"); ax.set_ylabel("Thực tế"); ax.grid(False)
    acc = (cm[0, 0] + cm[1, 1]) / cm.sum()
    rec = cm[1, 1] / (cm[1, 0] + cm[1, 1])
    ax.set_title(f"{m}: độ chính xác {pc(acc)}, độ nhạy {pc(rec)}", fontsize=9)
plt.tight_layout()
plt.savefig("final_01a_confusion.png", bbox_inches="tight")
plt.close()

# ---------------- Hình 2: ROC + PR ----------------
fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.6))
for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    fpr, tpr, _ = roc_curve(yte, proba[m])
    axes[0].plot(fpr, tpr, color=c, lw=1.8, label=f"{m} (AUC = {roc_auc_score(yte, proba[m]):.4f}".replace(".", ",") + ")")
    p, r, _ = precision_recall_curve(yte, proba[m])
    axes[1].plot(r, p, color=c, lw=1.8, label=m)
axes[0].plot([0, 1], [0, 1], "--", color="grey", lw=1)
axes[0].set(xlabel="1 − Độ đặc hiệu", ylabel="Độ nhạy", title="Đường cong ROC")
axes[0].xaxis.set_major_formatter(comma); axes[0].yaxis.set_major_formatter(comma)
axes[0].legend(loc="lower right", fontsize=8)
axes[1].axhline(yte.mean(), ls=":", color="grey", lw=1)
axes[1].set(xlabel="Độ nhạy", ylabel="Độ chính xác dương tính", title="Đường cong Precision–Recall")
axes[1].xaxis.set_major_formatter(comma); axes[1].yaxis.set_major_formatter(comma)
axes[1].legend(loc="lower left", fontsize=8)
plt.tight_layout()
plt.savefig("final_01b_roc_pr.png", bbox_inches="tight")
plt.close()

# ---------------- Hình 3: hiệu chuẩn ----------------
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


fig, axes = plt.subplots(2, 1, figsize=(6.6, 8.4))
axes[0].plot([0, 1], [0, 1], "--", color="grey", lw=1, label="Hiệu chuẩn hoàn hảo")
for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    fr, mp = calibration_curve(yte, proba[m], n_bins=5, strategy="quantile")
    b_ = brier_score_loss(yte, proba[m])
    e_ = ece(yte.values, proba[m])
    axes[0].plot(mp, fr, "o-", color=c,
                 label=f"{m}: Brier = {b_:.4f}, ECE = {e_:.4f}".replace(".", ","))
    axes[1].hist(proba[m], bins=12, alpha=.55, color=c, label=m, edgecolor="white")
axes[0].set(xlabel="Xác suất dự báo trung bình trong khoảng", ylabel="Tỷ lệ dương tính thực tế",
            title="Đường hiệu chuẩn (5 khoảng phân vị)")
axes[0].xaxis.set_major_formatter(comma); axes[0].yaxis.set_major_formatter(comma)
axes[0].legend(fontsize=7, loc="upper left")
axes[1].set(xlabel="Xác suất dự báo trên tập kiểm tra", ylabel="Số bản ghi",
            title="Phân bố xác suất dự báo")
axes[1].xaxis.set_major_formatter(comma)
axes[1].legend(fontsize=8)
plt.tight_layout()
plt.savefig("final_03_calibration.png", bbox_inches="tight")
plt.close()

# ---------------- Hình 4: hệ số + gain ----------------
prep = lr.named_steps["p"]
coef = pd.Series(lr.named_steps["c"].coef_[0], index=prep.fc).sort_values(key=abs, ascending=False)
gain = pd.Series(xgb.named_steps["c"].feature_importances_, index=prep.fc).sort_values(ascending=False)

fig, axes = plt.subplots(2, 1, figsize=(6.6, 8.6))
top = coef.head(8).iloc[::-1]
axes[0].barh(top.index, top["W"] if hasattr(top, "columns") else top.values,
             color=["#d62728" if v > 0 else "#1f77b4" for v in (top["W"] if hasattr(top, "columns") else top.values)])
axes[0].axvline(0, color="black", lw=.8)
vals = top.values
for i, w in enumerate(vals):
    axes[0].text(w + (0.04 if w > 0 else -0.03), i,
                 f"OR {np.exp(w):.2f}".replace('.', ','),
                 va="center", ha="left" if w > 0 else "right", fontsize=7)
axes[0].set_xlim(vals.min() - 0.55, vals.max() + 0.55)
axes[0].set(title="Logistic Regression — hệ số W và OR tương ứng", xlabel="Hệ số W")
axes[0].xaxis.set_major_formatter(comma)
top2 = gain.head(8).iloc[::-1]
axes[1].barh(top2.index, top2.values, color="#2ca02c")
axes[1].set(title="XGBoost — mức quan trọng theo gain", xlabel="Gain trung bình")
axes[1].xaxis.set_major_formatter(comma)
plt.tight_layout()
plt.savefig("final_05_feature_importance.png", bbox_inches="tight")
plt.close()
print("da ve lai 4 hinh")
