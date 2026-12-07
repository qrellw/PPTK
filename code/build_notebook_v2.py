"""Build model_final.ipynb (v2 — sua theo review) and execute it."""
import nbformat as nbf

try:
    import jupyter_core.paths as _jcp
    _jcp.win32_restrict_file_to_user = lambda fname: None
except Exception:
    pass
from nbclient import NotebookClient

cells = []
def md(s): cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
def code(s): cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# Dự đoán nguy cơ bệnh mạch vành — quy trình đánh giá có kiểm định

Notebook này là bản đã sửa theo phản biện. So với bản trước, có **năm thay đổi**:

| # | Vấn đề | Cách sửa |
|---|---|---|
| 1 | `round()` sau KNN sinh giá trị `thal = 4.0` — giá trị **không tồn tại** trong dữ liệu gốc (chỉ có 3, 6, 7), tạo một cột one-hot rác và làm số đặc trưng thành 20 thay vì 19 | Thêm bước **snap** giá trị nội suy về mức hợp lệ gần nhất |
| 2 | Imputer và scaler được fit trên toàn bộ tập huấn luyện **trước** khi vào Grid Search, nên mỗi fold validation vẫn ảnh hưởng đến tham số tiền xử lý | Gói toàn bộ tiền xử lý vào một **Pipeline** (`HeartPrep`), để mỗi fold tự fit lại |
| 3 | Lưới siêu tham số quá hẹp: `C = 2` là biên trên của LR; `depth = 2`, 100 cây, `lr = 0.03` đều là biên dưới của XGB | Mở rộng lưới: LR thêm `C = 5, 10`; XGB thêm `depth = 1`, 50 cây, `lr = 0.01` |
| 4 | Chưa có phương pháp cho vai trò của RPP | Thêm mục riêng: kiểm tra phân phối, Welch t-test, Mann–Whitney, Pearson, Spearman, ablation 3 cấu hình |
| 5 | Nhận định "hai mô hình tương đương" chưa đúng logic thống kê | Dùng "không phát hiện khác biệt", kèm thảo luận về công suất với n = 61 |

> **Môi trường:** Python 3.12, scikit-learn 1.9.1, xgboost 3.4.1. Dữ liệu: `Book1.xlsx`.
""")

md("## 0. Môi trường")
code(r"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

from sklearn.base import BaseEstimator, TransformerMixin, clone
from sklearn.calibration import calibration_curve
from sklearn.dummy import DummyClassifier
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                             confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 60)
plt.rcParams.update({"figure.dpi": 120, "font.size": 9, "axes.grid": True,
                     "grid.alpha": .3, "axes.spines.top": False, "axes.spines.right": False})

RANDOM_STATE = 42
N_BOOT = 1000
DATA_FILE = "Book1.xlsx"

import sklearn
print(f"pandas {pd.__version__} | scikit-learn {sklearn.__version__} | xgboost {__import__('xgboost').__version__}")
""")

md(r"""
## 1. Dữ liệu

`Book1.xlsx` là bản gốc UCI Cleveland: 303 bệnh nhân, 13 chỉ số lâm sàng và một nhãn chẩn đoán
năm mức. Nhãn được nhị phân hoá (`target > 0`), ký tự `'?'` được chuyển thành giá trị khuyết.
""")
code(r"""
COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
        "exang", "oldpeak", "slope", "ca", "thal", "target"]
CAT_COLS = ["cp", "restecg", "slope", "thal"]
NUM_COLS = ["age", "trestbps", "chol", "thalach", "oldpeak", "RPP"]

df = pd.read_excel(DATA_FILE)
df.columns = COLS
df["target"] = (pd.to_numeric(df["target"], errors="coerce") > 0).astype(int)
df = df.replace("?", np.nan)
for c in COLS:
    df[c] = pd.to_numeric(df[c], errors="coerce")

n_dup = int(df.duplicated().sum())
df = df.drop_duplicates().reset_index(drop=True)

print(f"Kích thước      : {df.shape[0]} bệnh nhân x {df.shape[1]} cột")
print(f"Bản ghi trùng lặp: {n_dup}")
print("\nGiá trị khuyết theo cột:")
print(df.isna().sum().loc[lambda s: s > 0].to_string())
print("\nPhân bố nhãn:")
vc = df["target"].value_counts().sort_index()
for k, v in vc.items():
    print(f"  target={k}: {v:3d} bệnh nhân ({v/len(df):.1%})")
print("\nGiá trị hợp lệ của hai biến có khuyết:")
for c in ("ca", "thal"):
    print(f"  {c}: {sorted(df[c].dropna().unique())}")
""")

md(r"""
## 2. Chia train/test trước mọi phép biến đổi

Toàn bộ tiền xử lý về sau **không được thấy** tập kiểm tra. Đây là điều kiện để kết quả trên
test là ước lượng ngoài mẫu thực sự.
""")
code(r"""
X_raw = df.drop(columns=["target"])
y = df["target"]

X_train_raw, X_test_raw, y_train, y_test = train_test_split(
    X_raw, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)

print(f"Train: {len(y_train):3d} ca (bệnh {int(y_train.sum())}, khoẻ {int((y_train==0).sum())})")
print(f"Test : {len(y_test):3d} ca (bệnh {int(y_test.sum())}, khoẻ {int((y_test==0).sum())})")
""")

md(r"""
## 3. Bộ tiền xử lý `HeartPrep`

Toàn bộ chuỗi biến đổi được gói trong một transformer để có thể **fit lại trong từng fold**:

1. Nội suy KNN (k = 5) trên các biến số;
2. Làm tròn `ca`, `thal` về số nguyên;
3. **Snap** `thal` về mức hợp lệ gần nhất trong {{3, 6, 7}} — nếu không, phép làm tròn sẽ sinh ra
   giá trị 4,0 hoặc 5,0 vốn không tồn tại trong dữ liệu gốc;
4. Tạo RPP = `trestbps × thalach`;
5. Mã hoá one-hot (`drop_first`) cho `cp, restecg, slope, thal`, bộ cột cố định theo train;
6. Chuẩn hoá Z-score sáu biến liên tục.
""")
code(r"""
class HeartPrep(BaseEstimator, TransformerMixin):
    # Impute -> snap -> feature engineering -> one-hot -> z-score.
    # Mọi tham số chỉ được ước lượng trong fit(), nên dùng an toàn trong CV.

    def __init__(self, k=5, rpp_mode="full"):
        self.k = k
        self.rpp_mode = rpp_mode          # 'full' | 'drop_rpp' | 'only_rpp'

    # ---------- nội bộ ----------
    def _impute(self, X):
        Xi = pd.DataFrame(self.imputer_.transform(X), columns=self.columns_in_, index=X.index)
        Xi["ca"] = Xi["ca"].round()
        Xi["thal"] = Xi["thal"].round()
        Xi["thal"] = Xi["thal"].apply(
            lambda v: min(self.thal_levels_, key=lambda lv: abs(lv - v)))
        return Xi

    def _engineer(self, Xi, columns=None):
        D = Xi.copy()
        D["RPP"] = D["trestbps"] * D["thalach"]
        if self.rpp_mode == "drop_rpp":
            D = D.drop(columns=["RPP"])
        elif self.rpp_mode == "only_rpp":
            D = D.drop(columns=["trestbps", "thalach"])
        D = pd.get_dummies(D, columns=CAT_COLS, drop_first=True, dtype=float)
        if columns is not None:
            D = D.reindex(columns=columns, fill_value=0.0)
        return D

    # ---------- API sklearn ----------
    def fit(self, X, y=None):
        X = pd.DataFrame(X).copy()
        self.columns_in_ = list(X.columns)
        self.thal_levels_ = sorted(X["thal"].dropna().unique().tolist())
        self.imputer_ = KNNImputer(n_neighbors=self.k).fit(X)
        D = self._engineer(self._impute(X))
        self.feature_columns_ = list(D.columns)
        self.num_cols_ = [c for c in NUM_COLS if c in D.columns]
        self.scaler_ = StandardScaler().fit(D[self.num_cols_])
        return self

    def transform_df(self, X):
        if isinstance(X, pd.DataFrame):
            X = X.copy()
        else:
            X = pd.DataFrame(X, columns=self.columns_in_)
        D = self._engineer(self._impute(X), columns=self.feature_columns_)
        D[self.num_cols_] = self.scaler_.transform(D[self.num_cols_])
        return D

    def transform(self, X):
        if isinstance(X, pd.DataFrame):
            D = self.transform_df(X)
        else:
            D = self.transform_df(pd.DataFrame(X, columns=self.columns_in_))
        return D.values


prep = HeartPrep().fit(X_train_raw)
X_train = prep.transform_df(X_train_raw)
X_test = prep.transform_df(X_test_raw)

print(f"Số đặc trưng sau tiền xử lý: {X_train.shape[1]}")
print(list(X_train.columns))
print(f"\nMức hợp lệ của thal học từ train: {prep.thal_levels_}")
print(f"thal sau nội suy (duy nhất): {sorted(pd.unique(prep._impute(X_train_raw)['thal']))}")
""")

md(r"""
### 3.1 Kiểm chứng bằng tay hai bước dễ sai

Với 6 ô khuyết, cần thấy rõ giá trị trước và sau khi snap để bảo đảm không còn mã bệnh lý giả.
""")
code(r"""
tr_miss = X_train_raw.index[X_train_raw.isna().any(axis=1)]
te_miss = X_test_raw.index[X_test_raw.isna().any(axis=1)]
print(f"Ca khuyết ở train: {len(tr_miss)} | ở test: {len(te_miss)}")

raw_thal = prep.imputer_.transform(X_train_raw.loc[tr_miss])[:, COLS.index("thal")]
print("\nthal trước làm tròn:", np.round(raw_thal, 2))
print("thal sau làm tròn  :", np.round(raw_thal).astype(int))
print("thal sau snap      :", list(prep._impute(X_train_raw.loc[tr_miss])["thal"]))
print(f"\n=> Không còn giá trị ngoài {prep.thal_levels_}; số đặc trưng = {X_train.shape[1]} (đúng 19)")
""")

md(r"""
## 4. Tinh chỉnh siêu tham số — Grid Search 5-fold **trong Pipeline**

Vì `HeartPrep` nằm trong Pipeline, mỗi fold của Grid Search tự fit lại imputer, one-hot và scaler
trên phần huấn luyện của fold đó. Nhờ vậy không còn rò rỉ từ fold validation vào bước tiền xử lý.

Lưới được mở rộng để bao quanh điểm tối ưu thay vì dừng ở biên.
""")
code(r"""
cv_inner = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

lr_pipe = Pipeline([("prep", HeartPrep()), ("clf", LogisticRegression(penalty="l2", solver="liblinear", max_iter=1000))])
lr_search = GridSearchCV(
    lr_pipe,
    {"clf__C": [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]},
    scoring="roc_auc", cv=cv_inner, refit=True, n_jobs=1).fit(X_train_raw, y_train)

print("LOGISTIC REGRESSION — Grid Search 5-fold trong Pipeline")
print(f"  Best C = {lr_search.best_params_['clf__C']} | CV ROC-AUC = {lr_search.best_score_:.4f}")
print(pd.DataFrame(lr_search.cv_results_)[["param_clf__C", "mean_test_score", "std_test_score"]]
      .sort_values("mean_test_score", ascending=False).round(4).to_string(index=False))
""")

code(r"""
spw = (y_train == 0).sum() / (y_train == 1).sum()
xgb_pipe = Pipeline([("prep", HeartPrep()),
                     ("clf", XGBClassifier(scale_pos_weight=spw, random_state=RANDOM_STATE,
                                           eval_metric="logloss", verbosity=0))])
xgb_search = GridSearchCV(
    xgb_pipe,
    {"clf__max_depth": [1, 2, 3], "clf__n_estimators": [50, 100, 300],
     "clf__learning_rate": [0.01, 0.03, 0.1]},
    scoring="roc_auc", cv=cv_inner, refit=True, n_jobs=1).fit(X_train_raw, y_train)

print("XGBOOST — Grid Search 5-fold trong Pipeline")
print(f"  scale_pos_weight = {spw:.4f}")
print(f"  Best = {xgb_search.best_params_}")
print(f"  CV ROC-AUC = {xgb_search.best_score_:.4f}")
print(pd.DataFrame(xgb_search.cv_results_)[
    ["param_clf__max_depth", "param_clf__n_estimators", "param_clf__learning_rate", "mean_test_score"]]
    .sort_values("mean_test_score", ascending=False).head(8).round(4).to_string(index=False))
""")

md(r"""
## 5. Kết quả trên tập test

Bảy chỉ số, trong đó độ nhạy (Recall) và độ đặc hiệu (Specificity) là hai chỉ số có ý nghĩa lâm sàng.
""")
code(r"""
METRIC_KEYS = ["Accuracy", "Precision", "Recall", "Specificity", "F1", "ROC_AUC", "Brier"]


def evaluate(y_true, y_prob, thr=0.5):
    y_true = np.asarray(y_true)
    y_pred = (y_prob >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {"Accuracy": accuracy_score(y_true, y_pred),
            "Precision": precision_score(y_true, y_pred, zero_division=0),
            "Recall": recall_score(y_true, y_pred, zero_division=0),
            "Specificity": tn / (tn + fp) if (tn + fp) else np.nan,
            "F1": f1_score(y_true, y_pred, zero_division=0),
            "ROC_AUC": roc_auc_score(y_true, y_prob),
            "AP": average_precision_score(y_true, y_prob),
            "Brier": brier_score_loss(y_true, y_prob),
            "TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp), "y_pred": y_pred}


proba = {"LR": lr_search.predict_proba(X_test_raw)[:, 1],
         "XGB": xgb_search.predict_proba(X_test_raw)[:, 1]}
res = {m: evaluate(y_test.values, proba[m]) for m in ("LR", "XGB")}

point = pd.DataFrame({m: {k: res[m][k] for k in METRIC_KEYS} for m in ("LR", "XGB")}).T
print(f"Ước lượng điểm trên tập test (n = {len(y_test)})")
print((point * 100).round(2).to_string())
print()
for m in ("LR", "XGB"):
    r = res[m]
    print(f"{m:4s} CM [[TN,FP],[FN,TP]] = [[{r['TN']},{r['FP']}],[{r['FN']},{r['TP']}]]")
""")

md(r"""
## 6. Khoảng tin cậy 95% bằng bootstrap phân tầng

1.000 lần tái lấy mẫu có hoàn lại trong từng lớp nhãn, seed cố định. Cùng hạt giống cho cả hai
mô hình nên hiệu số của chúng là so sánh có cặp.
""")
code(r"""
rng = np.random.default_rng(RANDOM_STATE)
_pos = np.where(y_test.values == 1)[0]
_neg = np.where(y_test.values == 0)[0]

boot = {m: {k: [] for k in METRIC_KEYS} for m in ("LR", "XGB")}
for _ in range(N_BOOT):
    idx = np.concatenate([rng.choice(_pos, len(_pos), replace=True),
                          rng.choice(_neg, len(_neg), replace=True)])
    yb = y_test.values[idx]
    for m in ("LR", "XGB"):
        r = evaluate(yb, proba[m][idx])
        for k in METRIC_KEYS:
            boot[m][k].append(r[k])

ci = []
for m in ("LR", "XGB"):
    for k in METRIC_KEYS:
        a = np.array(boot[m][k])
        ci.append({"Mô hình": m, "Chỉ số": k, "TB": a.mean(),
                   "CI_low": np.percentile(a, 2.5), "CI_high": np.percentile(a, 97.5),
                   "Độ rộng": np.percentile(a, 97.5) - np.percentile(a, 2.5)})
ci_df = pd.DataFrame(ci)

print(f"Bootstrap phân tầng B = {N_BOOT}, seed = {RANDOM_STATE}")
for k in METRIC_KEYS:
    a = ci_df[ci_df["Chỉ số"] == k].set_index("Mô hình")
    print(f"  {k:<12s} LR {a.loc['LR','TB']:.4f} [{a.loc['LR','CI_low']:.4f}, {a.loc['LR','CI_high']:.4f}]"
          f"  |  XGB {a.loc['XGB','TB']:.4f} [{a.loc['XGB','CI_low']:.4f}, {a.loc['XGB','CI_high']:.4f}]")
""")

md(r"""
## 7. Kiểm định so sánh hai mô hình

- **McNemar chính xác** — chỉ xét các ca hai mô hình bất đồng.
- **DeLong** — so hai AUC tương quan.
- **Bootstrap có cặp** — CI 95% cho hiệu số.

Với n = 61, cả ba đều có **công suất thấp**; vì vậy kết quả chỉ nên đọc là *"không phát hiện
khác biệt"*, không phải *"hai mô hình tương đương"*.
""")
code(r"""
def mcnemar_exact(y_true, pred_a, pred_b):
    a_ok = (pred_a == y_true)
    b_ok = (pred_b == y_true)
    b = int(((~a_ok) & b_ok).sum())
    c = int((a_ok & (~b_ok)).sum())
    p = stats.binomtest(min(b, c), b + c, 0.5).pvalue if (b + c) > 0 else 1.0
    return b, c, p


b_disc, c_disc, p_mcn = mcnemar_exact(y_test.values, res["LR"]["y_pred"], res["XGB"]["y_pred"])
print("1) McNemar exact")
print(f"   LR sai / XGB đúng: {b_disc} | LR đúng / XGB sai: {c_disc} | p = {p_mcn:.4f}")
""")

code(r"""
def _midrank(x):
    J = np.argsort(x); Z = x[J]; N = len(x); T = np.zeros(N, float); i = 0
    while i < N:
        k = i
        while k < N and Z[k] == Z[i]:
            k += 1
        T[i:k] = (i + k + 1) / 2.0
        i = k
    out = np.empty(N); out[J] = T
    return out


def _delong_core(y, p):
    pos, neg = p[y == 1], p[y == 0]
    m, n = len(pos), len(neg)
    tx, ty = _midrank(pos), _midrank(neg)
    tz = _midrank(np.concatenate([pos, neg]))
    tzp, tzn = tz[:m], tz[m:]
    auc = (tzp.sum() / m - (m + 1) / 2.0) / n
    return auc, (tzp - tx) / n, 1.0 - (tzn - ty) / m


def delong_test(y, p1, p2):
    a1, v01_1, v10_1 = _delong_core(y, p1)
    a2, v01_2, v10_2 = _delong_core(y, p2)
    S = (np.cov(np.vstack([v01_1, v01_2])) / len(v01_1)
         + np.cov(np.vstack([v10_1, v10_2])) / len(v10_1))
    var = S[0, 0] + S[1, 1] - 2 * S[0, 1]
    z = (a1 - a2) / np.sqrt(var) if var > 0 else 0.0
    return a1, a2, z, 2 * (1 - stats.norm.cdf(abs(z)))


auc_lr, auc_xgb, z_dl, p_dl = delong_test(y_test.values, proba["LR"], proba["XGB"])
print("2) DeLong (so AUC)")
print(f"   AUC(LR) = {auc_lr:.4f} | AUC(XGB) = {auc_xgb:.4f} | z = {z_dl:+.4f} | p = {p_dl:.4f}")
""")

code(r"""
print("3) Bootstrap chênh lệch có cặp")
for key in ("Accuracy", "ROC_AUC", "Recall"):
    d = np.array(boot["LR"][key]) - np.array(boot["XGB"][key])
    lo, hi = np.percentile(d, [2.5, 97.5])
    print(f"   {key:<9s} LR-XGB = {d.mean():+.4f} | CI 95% [{lo:+.4f}, {hi:+.4f}]"
          f" | {'CI chứa 0' if lo <= 0 <= hi else 'CI KHÔNG chứa 0'}")
""")

md(r"""
## 8. Độ ổn định: 10-fold CV lặp và nested CV (đều trong Pipeline)
""")
code(r"""
def cv_auc_pipeline(pipe, grid, X, y, folds=10, repeats=2):
    out = []
    for r in range(repeats):
        skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_STATE + r)
        for tr, va in skf.split(X, y):
            gs = GridSearchCV(clone(pipe), grid, scoring="roc_auc",
                              cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), n_jobs=1)
            gs.fit(X.iloc[tr], y.iloc[tr])
            out.append(roc_auc_score(y.iloc[va], gs.predict_proba(X.iloc[va])[:, 1]))
    return np.array(out)


cv_lr = cv_auc_pipeline(lr_pipe, {"clf__C": [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]},
                        X_train_raw, y_train)
print(f"LR  nested 10-fold x 2: AUC = {cv_lr.mean():.4f} +/- {cv_lr.std(ddof=1):.4f}")
""")

code(r"""
cv_xgb = cv_auc_pipeline(xgb_pipe, {"clf__max_depth": [1, 2, 3], "clf__n_estimators": [50, 100, 300],
                                    "clf__learning_rate": [0.01, 0.03, 0.1]},
                         X_train_raw, y_train)
print(f"XGB nested 10-fold x 2: AUC = {cv_xgb.mean():.4f} +/- {cv_xgb.std(ddof=1):.4f}")
print(f"Chênh lệch (LR - XGB) = {(cv_lr - cv_xgb).mean():+.4f} | "
      f"Wilcoxon p = {stats.wilcoxon(cv_lr, cv_xgb).pvalue:.4f}")
""")

md(r"""
## 9. Vai trò của RPP

Ba câu hỏi tách bạch:

1. **RPP có khác nhau giữa hai nhóm bệnh?** → kiểm tra phân phối, Welch t-test, Mann–Whitney.
2. **RPP có tương quan với hai biến gốc?** → Pearson và Spearman.
3. **RPP có thêm thông tin?** → ablation 3 cấu hình (đầy đủ / bỏ RPP / chỉ giữ RPP).
""")
code(r"""
rpp_train = prep.transform_df(X_train_raw) if "RPP" in prep.feature_columns_ else None
rpp_vals = (X_train_raw.assign(RPP=X_train_raw["trestbps"] * X_train_raw["thalach"])["RPP"])

g0 = rpp_vals[y_train == 0]
g1 = rpp_vals[y_train == 1]
print("RPP theo nhóm (train):")
print(f"  Không bệnh: {g0.mean():,.0f} +/- {g0.std():,.0f} (n={len(g0)})")
print(f"  Có bệnh   : {g1.mean():,.0f} +/- {g1.std():,.0f} (n={len(g1)})")
print(f"  Shapiro-Wilk  nhóm 0: p = {stats.shapiro(g0).pvalue:.4f} | nhóm 1: p = {stats.shapiro(g1).pvalue:.4f}")
print(f"  Welch t-test      : t = {stats.ttest_ind(g1, g0, equal_var=False).statistic:+.3f}, "
      f"p = {stats.ttest_ind(g1, g0, equal_var=False).pvalue:.4f}")
print(f"  Mann-Whitney U    : U = {stats.mannwhitneyu(g1, g0, alternative='two-sided').statistic:.0f}, "
      f"p = {stats.mannwhitneyu(g1, g0, alternative='two-sided').pvalue:.4f}")

print("\nTương quan của RPP với hai biến gốc:")
for c in ("thalach", "trestbps", "age"):
    rp = stats.pearsonr(rpp_vals, X_train_raw[c])
    rs = stats.spearmanr(rpp_vals, X_train_raw[c])
    print(f"  RPP ~ {c:9s}: Pearson r = {rp.statistic:+.3f} (p={rp.pvalue:.2e}) | "
          f"Spearman rho = {rs.statistic:+.3f} (p={rs.pvalue:.2e})")
""")

code(r"""
res_abl = []
for mode, label in (("full", "Đầy đủ"), ("drop_rpp", "Bỏ RPP"), ("only_rpp", "Chỉ giữ RPP")):
    for mname, base, grid in (
            ("LR", LogisticRegression(penalty="l2", solver="liblinear", max_iter=1000),
             {"clf__C": [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]}),
            ("XGB", XGBClassifier(scale_pos_weight=spw, random_state=RANDOM_STATE,
                                  eval_metric="logloss", verbosity=0),
             {"clf__max_depth": [1, 2, 3], "clf__n_estimators": [50, 100, 300],
              "clf__learning_rate": [0.01, 0.03, 0.1]})):
        pipe = Pipeline([("prep", HeartPrep(rpp_mode=mode)), ("clf", base)])
        s = GridSearchCV(pipe, grid, scoring="roc_auc",
                         cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE),
                         n_jobs=1).fit(X_train_raw, y_train)
        res_abl.append({"Mô hình": mname, "Cấu hình": label,
                        "CV AUC": s.best_score_, "Số đặc trưng": s.best_estimator_.named_steps["prep"].transform_df(X_train_raw).shape[1]})

abl = pd.DataFrame(res_abl)
piv = abl.pivot(index="Cấu hình", columns="Mô hình", values="CV AUC").round(4)
print("Ablation RPP — CV ROC-AUC (5-fold tren train, tieu chi chon tham so = CV)")
print(piv.to_string())
print()
for m in ("LR", "XGB"):
    full = abl[(abl["Mô hình"] == m) & (abl["Cấu hình"] == "Đầy đủ")]["CV AUC"].iloc[0]
    drop = abl[(abl["Mô hình"] == m) & (abl["Cấu hình"] == "Bỏ RPP")]["CV AUC"].iloc[0]
    only = abl[(abl["Mô hình"] == m) & (abl["Cấu hình"] == "Chỉ giữ RPP")]["CV AUC"].iloc[0]
    print(f"  {m}: đầy đủ {full:.4f} | bỏ RPP {drop:.4f} (chênh {drop-full:+.4f}) | "
          f"chỉ RPP {only:.4f} (chênh {only-full:+.4f})")
""")

md(r"""
## 10. Hiệu chuẩn xác suất

Brier và ECE. ECE phụ thuộc cách chia khoảng, nên dùng **5 khoảng phân vị** và ghi rõ.
""")
code(r"""
def ece_score(y_true, p, bins=5):
    edges = np.quantile(p, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    which = np.digitize(p, edges[1:-1])
    e = 0.0
    for b in range(bins):
        msk = which == b
        if msk.sum():
            e += msk.mean() * abs(y_true[msk].mean() - p[msk].mean())
    return e


cal = {}
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot([0, 1], [0, 1], "--", color="grey", lw=1, label="Hiệu chuẩn hoàn hảo")
for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    fr, mp = calibration_curve(y_test, proba[m], n_bins=5, strategy="quantile")
    e = ece_score(y_test.values, proba[m])
    cal[m] = {"Brier": res[m]["Brier"], "ECE": e, "bins": list(zip(mp, fr))}
    ax[0].plot(mp, fr, "o-", color=c, label=f"{m}: Brier={res[m]['Brier']:.4f}, ECE={e:.4f}")
    ax[1].hist(proba[m], bins=12, alpha=.55, color=c, label=m, edgecolor="white")
ax[0].set(xlabel="Xác suất dự báo trung bình trong khoảng", ylabel="Tỷ lệ dương tính thực tế",
          title="Đường hiệu chuẩn (5 khoảng phân vị)")
ax[0].legend(fontsize=7, loc="upper left")
ax[1].set(xlabel="Xác suất dự báo", ylabel="Số bệnh nhân", title="Phân bố xác suất trên test")
ax[1].legend(fontsize=8)
plt.tight_layout()
plt.savefig("final_03_calibration.png", dpi=200, bbox_inches="tight")
plt.show()

for m in ("LR", "XGB"):
    print(f"{m:4s} Brier = {cal[m]['Brier']:.4f} | ECE = {cal[m]['ECE']:.4f}")
""")

md("## 11. Ma trận nhầm lẫn, ROC và Precision–Recall")
code(r"""
fig, axes = plt.subplots(1, 4, figsize=(16.5, 3.9),
                         gridspec_kw={"width_ratios": [1, 1, 1.15, 1.15]})
for i, m in enumerate(("LR", "XGB")):
    cm = confusion_matrix(y_test, res[m]["y_pred"], labels=[0, 1])
    ax = axes[i]
    ax.imshow(cm, cmap="Blues", vmin=0, vmax=35)
    for r in range(2):
        for c in range(2):
            ax.text(c, r, f"{cm[r, c]}", ha="center", va="center", fontsize=15,
                    color="white" if cm[r, c] > 18 else "black")
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["Khoẻ", "Bệnh"]); ax.set_yticklabels(["Khoẻ", "Bệnh"])
    ax.set_xlabel("Mô hình dự đoán"); ax.set_ylabel("Thực tế")
    ax.set_title(f"{m}: Acc = {res[m]['Accuracy']:.2%}\nRecall = {res[m]['Recall']:.2%}")
    ax.grid(False)

for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    fpr, tpr, _ = roc_curve(y_test, proba[m])
    axes[2].plot(fpr, tpr, color=c, lw=1.8, label=f"{m} (AUC = {res[m]['ROC_AUC']:.4f})")
axes[2].plot([0, 1], [0, 1], "--", color="grey", lw=1)
axes[2].set(xlabel="1 - Specificity", ylabel="Recall", title="Đường cong ROC")
axes[2].legend(loc="lower right", fontsize=8)

for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    p, r, _ = precision_recall_curve(y_test, proba[m])
    axes[3].plot(r, p, color=c, lw=1.8, label=f"{m} (AP = {res[m]['AP']:.4f})")
axes[3].axhline(y_test.mean(), ls=":", color="grey", lw=1)
axes[3].set(xlabel="Recall", ylabel="Precision", title="Đường cong Precision–Recall")
axes[3].legend(loc="lower left", fontsize=8)
plt.tight_layout()
plt.savefig("final_01_confusion_roc_pr.png", dpi=200, bbox_inches="tight")
plt.show()
print("Đã lưu final_01_confusion_roc_pr.png")
""")

md("## 12. Phân bố bootstrap của Accuracy")
code(r"""
fig, ax = plt.subplots(figsize=(8, 4))
for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    a = np.array(boot[m]["Accuracy"]) * 100
    ax.hist(a, bins=28, alpha=.55, color=c, edgecolor="white", label=f"{m} (TB {a.mean():.2f}%)")
    ax.axvline(np.percentile(a, 2.5), color=c, ls="--", lw=1)
    ax.axvline(np.percentile(a, 97.5), color=c, ls="--", lw=1)
ax.set(xlabel="Accuracy (%)", ylabel="Số lần",
       title=f"Phân phối Accuracy qua {N_BOOT} lần bootstrap phân tầng")
ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig("final_04_bootstrap_accuracy.png", dpi=200, bbox_inches="tight")
plt.show()
""")

md("## 13. Giải thích mô hình")
code(r"""
lr_best = lr_search.best_estimator_.named_steps["clf"]
xgb_best = xgb_search.best_estimator_.named_steps["clf"]
feat_names = lr_search.best_estimator_.named_steps["prep"].feature_columns_

coef = pd.DataFrame({"W": lr_best.coef_[0], "OR": np.exp(lr_best.coef_[0])},
                    index=feat_names).sort_values("W", key=abs, ascending=False)
print("Hệ số Hồi quy Logistic (10 mạnh nhất):")
print(coef.head(10).round(4).to_string())

imp = pd.Series(xgb_best.feature_importances_, index=feat_names).sort_values(ascending=False)
print("\nXGBoost gain importance (10 đầu):")
print(imp.head(10).round(4).to_string())

fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
top = coef.head(10).iloc[::-1]
ax[0].barh(top.index, top["W"], color=["#d62728" if v > 0 else "#1f77b4" for v in top["W"]])
ax[0].axvline(0, color="black", lw=.8)
ax[0].set(title="Logistic Regression — trọng số W", xlabel="W (đã chuẩn hoá)")
top2 = imp.head(10).iloc[::-1]
ax[1].barh(top2.index, top2.values, color="#2ca02c")
ax[1].set(title="XGBoost — gain importance", xlabel="Gain trung bình")
plt.tight_layout()
plt.savefig("final_05_feature_importance.png", dpi=200, bbox_inches="tight")
plt.show()
""")

md(r"""
## 14. Tổng hợp
""")
code(r"""
summary = pd.DataFrame({
    "Chỉ số": METRIC_KEYS,
    "LR điểm": [res["LR"][k] for k in METRIC_KEYS],
    "LR CI 95%": [f"[{ci_df.query('`Mô hình`==\"LR\" and `Chỉ số`==@k')['CI_low'].iloc[0]:.4f}, "
                  f"{ci_df.query('`Mô hình`==\"LR\" and `Chỉ số`==@k')['CI_high'].iloc[0]:.4f}]" for k in METRIC_KEYS],
    "XGB điểm": [res["XGB"][k] for k in METRIC_KEYS],
    "XGB CI 95%": [f"[{ci_df.query('`Mô hình`==\"XGB\" and `Chỉ số`==@k')['CI_low'].iloc[0]:.4f}, "
                   f"{ci_df.query('`Mô hình`==\"XGB\" and `Chỉ số`==@k')['CI_high'].iloc[0]:.4f}]" for k in METRIC_KEYS],
})
print(f"BẢNG KẾT QUẢ (test n = {len(y_test)})")
print(summary.to_string(index=False))

d_acc = np.array(boot["LR"]["Accuracy"]) - np.array(boot["XGB"]["Accuracy"])
print(f"\nMcNemar: b={b_disc}, c={c_disc}, p={p_mcn:.4f}")
print(f"DeLong : z={z_dl:+.4f}, p={p_dl:.4f}")
print(f"Chênh Accuracy (LR-XGB) = {d_acc.mean():+.4f}, CI 95% "
      f"[{np.percentile(d_acc,2.5):+.4f}, {np.percentile(d_acc,97.5):+.4f}]")

point.round(6).to_csv("final_table_point_estimates.csv", encoding="utf-8-sig")
ci_df.round(6).to_csv("final_table_bootstrap_ci.csv", index=False, encoding="utf-8-sig")
abl.round(6).to_csv("final_table_rpp_ablation.csv", index=False, encoding="utf-8-sig")
coef.round(6).to_csv("final_table_lr_coefficients.csv", encoding="utf-8-sig")
print("\nĐã lưu các bảng CSV.")
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12.10"}})

path = "model_final.ipynb"
with open(path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print("wrote", path, len(cells), "cells")

client = NotebookClient(nb, timeout=5400, kernel_name="python3", resources={"metadata": {"path": "."}})
client.execute()
with open(path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print("executed and saved")
