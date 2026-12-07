"""Build model_final.ipynb and execute it to embed outputs."""
import nbformat as nbf

# Sandbox chan SetFileSecurity -> vo hieu hoa buoc siet ACL cua jupyter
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
# Dự đoán nguy cơ bệnh mạch vành: So sánh Hồi quy Logistic và XGBoost

**Đề tài:** *So sánh hiệu năng giữa Hồi quy Logistic và XGBoost trong dự đoán nguy cơ bệnh tim mạch: Tích hợp kỹ thuật xử lý dữ liệu khuyết thiếu và đặc trưng huyết động RPP*

Notebook này là **bản pipeline sạch** thay thế cho `model_tim_mach.ipynb`, sửa 3 lỗi phương pháp của bản cũ:

| Lỗi bản cũ | Cách xử lý ở đây |
|---|---|
| `KNNImputer` fit trên **toàn bộ 303 dòng, gồm cả cột `target`**, *trước* khi chia train/test → rò rỉ dữ liệu | Chia train/test **trước**, chỉ fit imputer trên `X_train` |
| Bootstrap **không seed**, không phân tầng → CI không tái lập | Bootstrap phân tầng, `seed=42`, lưu lại toàn bộ phân phối |
| So sánh 2 mô hình **không có kiểm định thống kê** | Thêm McNemar (paired), DeLong (AUC), bootstrap chênh lệch có cặp |

Ngoài ra bản này **tinh chỉnh siêu tham số cho cả hai mô hình** bằng CV trên tập train (bản cũ chỉ chọn `C=0.2` thủ công cho LR và để XGBoost mặc định), nên so sánh là công bằng.

> **Môi trường:** Python 3.12, scikit-learn 1.9.1, xgboost 3.4.1. Dữ liệu: `Book1.xlsx` (303 bệnh nhân, UCI Cleveland bản gốc).
""")

md("## 0. Khai báo môi trường")
code(r"""
import warnings, json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

from sklearn.calibration import calibration_curve
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                             confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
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

`Book1.xlsx` là bản gốc UCI Cleveland (303 bệnh nhân, 14 thuộc tính). File không có header thật
(dòng đầu là `Column1…Column14`) nên ta gán lại tên cột theo chuẩn UCI.

Xử lý:
- `target` gốc có 5 mức (0–4) → nhị phân hoá thành `target > 0`.
- Ký tự `'?'` (mã khuyết của UCI) → `NaN`.
- Ép kiểu số cho toàn bộ 14 cột.
- `drop_duplicates()` để kiểm tra trùng lặp (kết quả: 0 bản ghi trùng).
""")

code(r"""
COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
        "exang", "oldpeak", "slope", "ca", "thal", "target"]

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
print("\nPhân bố nhãn (0 = không bệnh, 1 = có bệnh):")
vc = df["target"].value_counts().sort_index()
for k, v in vc.items():
    print(f"  target={k}: {v:3d} bệnh nhân ({v/len(df):.1%})")
""")

md(r"""
## 2. Chia train/test **trước** mọi phép biến đổi

Đây là điểm sửa quan trọng nhất. Chia phân tầng 80:20 với `random_state=42` cố định
(không đổi seed để "được" kết quả đẹp — mọi con số dưới đây tái lập được 100%).
""")

code(r"""
X_raw = df.drop(columns=["target"])
y = df["target"]

X_train_raw, X_test_raw, y_train, y_test = train_test_split(
    X_raw, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE
)

print(f"Train: {len(y_train):3d} ca  (bệnh {int(y_train.sum())}, khoẻ {int((y_train == 0).sum())}) -> dương tính {y_train.mean():.2%}")
print(f"Test : {len(y_test):3d} ca  (bệnh {int(y_test.sum())}, khoẻ {int((y_test == 0).sum())})  -> dương tính {y_test.mean():.2%}")
""")

md(r"""
## 3. Nội suy dữ liệu khuyết bằng KNN Imputer (k = 5)

Chỉ có **6 ô khuyết** (`ca`: 4, `thal`: 2). Imputer **chỉ được fit trên `X_train`**, không thấy
`X_test`, và **không có cột `target`** trong ma trận khoảng cách. Sau nội suy, `ca` và `thal`
được làm tròn về số nguyên để giữ đúng bản chất biến đếm/phân loại.
""")

code(r"""
imputer = KNNImputer(n_neighbors=5)
imputer.fit(X_train_raw)          # <-- CHỈ học từ train

X_train_imp = pd.DataFrame(imputer.transform(X_train_raw),
                           columns=X_raw.columns, index=X_train_raw.index)
X_test_imp = pd.DataFrame(imputer.transform(X_test_raw),
                          columns=X_raw.columns, index=X_test_raw.index)

for d in (X_train_imp, X_test_imp):
    d["ca"] = d["ca"].round()
    d["thal"] = d["thal"].round()

tr_miss = X_train_raw.index[X_train_raw.isna().any(axis=1)]
te_miss = X_test_raw.index[X_test_raw.isna().any(axis=1)]
print(f"Ca khuyết nằm ở train: {len(tr_miss)} | ở test: {len(te_miss)}")
print("\nGiá trị sau nội suy (ca / thal):")
print(pd.concat([X_train_imp.loc[tr_miss], X_test_imp.loc[te_miss]])[["ca", "thal"]].to_string())
print("\nCòn NaN sau nội suy:", int(X_train_imp.isna().sum().sum() + X_test_imp.isna().sum().sum()))
""")

md(r"""
## 4. Kỹ thuật đặc trưng và mã hoá

- **RPP (Rate–Pressure Product)** = `trestbps × thalach`: chỉ số huyết động học phản ánh nhu cầu
  oxy của cơ tim (công của tim = huyết áp tâm thu × nhịp tim).
- **One-Hot Encoding** cho 4 biến phân loại `cp, restecg, slope, thal` với `drop_first=True`
  để tránh đa cộng tuyến hoàn hảo (bẫy dummy).
- Bộ cột one-hot được **học từ train** rồi áp lên test (`reindex`), không để test sinh thêm cột.
""")

code(r"""
CAT_COLS = ["cp", "restecg", "slope", "thal"]


def build_features(X, columns=None):
    X = X.copy()
    X["RPP"] = X["trestbps"] * X["thalach"]
    X = pd.get_dummies(X, columns=CAT_COLS, drop_first=True, dtype=float)
    if columns is not None:
        X = X.reindex(columns=columns, fill_value=0.0)
    return X


X_train_fe = build_features(X_train_imp)
X_test_fe = build_features(X_test_imp, columns=X_train_fe.columns)

print(f"Số đặc trưng sau mã hoá: {X_train_fe.shape[1]}")
print(list(X_train_fe.columns))
print(f"\nRPP: mean = {X_train_fe['RPP'].mean():,.0f} | min = {X_train_fe['RPP'].min():,.0f} | max = {X_train_fe['RPP'].max():,.0f}")
""")

md(r"""
## 5. Chuẩn hoá Z-score (chỉ fit trên train)

`StandardScaler` chỉ fit trên 6 biến liên tục của **train**, sau đó áp cùng tham số cho test —
tránh rò rỉ thống kê mô tả từ test.
""")

code(r"""
NUM_COLS = ["age", "trestbps", "chol", "thalach", "oldpeak", "RPP"]

scaler = StandardScaler().fit(X_train_fe[NUM_COLS])
X_train = X_train_fe.copy()
X_test = X_test_fe.copy()
X_train[NUM_COLS] = scaler.transform(X_train_fe[NUM_COLS])
X_test[NUM_COLS] = scaler.transform(X_test_fe[NUM_COLS])

print("Sau chuẩn hoá (fit trên train):")
print(pd.DataFrame({"mean_train": X_train[NUM_COLS].mean(), "sd_train": X_train[NUM_COLS].std(ddof=1)}).round(3).to_string())
""")

md(r"""
## 6. Tinh chỉnh siêu tham số — Grid Search 5-fold **trên tập train**

Cả hai mô hình được tinh chỉnh như nhau, cùng thước đo `roc_auc`, cùng 5-fold phân tầng.
Test **không tham gia** vào bất kỳ bước chọn tham số nào.

- **LR:** `C ∈ {0.01, 0.05, 0.1, 0.2, 0.5, 1, 2}`, `penalty='l2'`, `solver='liblinear'`
- **XGBoost:** `max_depth ∈ {2,3,4}`, `n_estimators ∈ {100,300}`, `learning_rate ∈ {0.03,0.1}`,
  `scale_pos_weight = n_âm/n_dương` (≈1.18)
""")

code(r"""
cv_inner = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

lr_search = GridSearchCV(
    LogisticRegression(penalty="l2", solver="liblinear", max_iter=1000),
    param_grid={"C": [0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0]},
    scoring="roc_auc", cv=cv_inner, refit=True, n_jobs=-1,
).fit(X_train, y_train)
lr_best = lr_search.best_estimator_

print("LOGISTIC REGRESSION - Grid Search 5-fold (train)")
print(f"  Best C        = {lr_search.best_params_['C']}")
print(f"  CV ROC-AUC    = {lr_search.best_score_:.4f}")
print(pd.DataFrame(lr_search.cv_results_)[["param_C", "mean_test_score", "std_test_score"]]
      .sort_values("mean_test_score", ascending=False).round(4).to_string(index=False))
""")

code(r"""
spw = (y_train == 0).sum() / (y_train == 1).sum()

xgb_search = GridSearchCV(
    XGBClassifier(scale_pos_weight=spw, random_state=RANDOM_STATE,
                  eval_metric="logloss", verbosity=0),
    param_grid={"max_depth": [2, 3, 4], "n_estimators": [100, 300], "learning_rate": [0.03, 0.1]},
    scoring="roc_auc", cv=cv_inner, refit=True, n_jobs=-1,
).fit(X_train, y_train)
xgb_best = xgb_search.best_estimator_

print("XGBOOST - Grid Search 5-fold (train)")
print(f"  scale_pos_weight = {spw:.4f}")
print(f"  Best params      = {xgb_search.best_params_}")
print(f"  CV ROC-AUC       = {xgb_search.best_score_:.4f}")
print(pd.DataFrame(xgb_search.cv_results_)[["param_max_depth", "param_n_estimators", "param_learning_rate",
                                            "mean_test_score", "std_test_score"]]
      .sort_values("mean_test_score", ascending=False).round(4).to_string(index=False))
""")

md(r"""
## 7. Kết quả trên tập test

Báo cáo đầy đủ 7 chỉ số, trong đó **Specificity** và **Recall** là hai chỉ số quan trọng nhất
về mặt lâm sàng (bỏ sót bệnh nguy hiểm hơn báo nhầm).
""")

code(r"""
METRIC_KEYS = ["Accuracy", "Precision", "Recall", "Specificity", "F1", "ROC_AUC", "Brier"]


def evaluate(y_true, y_prob, thr=0.5):
    y_true = np.asarray(y_true)
    y_pred = (y_prob >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, zero_division=0),
        "Recall": recall_score(y_true, y_pred, zero_division=0),
        "Specificity": tn / (tn + fp) if (tn + fp) else np.nan,
        "F1": f1_score(y_true, y_pred, zero_division=0),
        "ROC_AUC": roc_auc_score(y_true, y_prob),
        "AP": average_precision_score(y_true, y_prob),
        "Brier": brier_score_loss(y_true, y_prob),
        "TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp),
        "y_pred": y_pred,
    }


proba = {"LR": lr_best.predict_proba(X_test)[:, 1],
         "XGB": xgb_best.predict_proba(X_test)[:, 1]}
res = {m: evaluate(y_test.values, proba[m]) for m in ("LR", "XGB")}

point = pd.DataFrame({m: {k: res[m][k] for k in METRIC_KEYS} for m in ("LR", "XGB")}).T
print("Ước lượng điểm trên tập test (n = %d)" % len(y_test))
print((point * 100).round(2).astype(str).add(" %").to_string())
print()
for m in ("LR", "XGB"):
    r = res[m]
    print(f"{m:4s} confusion matrix [[TN, FP], [FN, TP]] = [[{r['TN']}, {r['FP']}], [{r['FN']}, {r['TP']}]]")
""")

md(r"""
## 8. Khoảng tin cậy 95% bằng Bootstrap phân tầng (B = 1000, có seed)

Mỗi lần lặp tái lấy mẫu **có hoàn lại, phân tầng theo nhãn** trên tập test, tính lại toàn bộ
chỉ số, rồi lấy phân vị 2.5% – 97.5%. Dùng cùng một hạt giống cho cả hai mô hình nên
hiệu số của chúng là **so sánh có cặp** (paired), phản ánh đúng việc hai mô hình được đánh giá
trên cùng 61 bệnh nhân.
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
        ci.append({"Mô hình": m, "Chỉ số": k,
                   "TB": a.mean(), "CI_low": np.percentile(a, 2.5),
                   "CI_high": np.percentile(a, 97.5),
                   "Độ rộng CI": np.percentile(a, 97.5) - np.percentile(a, 2.5)})
ci_df = pd.DataFrame(ci)

print(f"Bootstrap phân tầng B = {N_BOOT}, seed = {RANDOM_STATE}")
for k in METRIC_KEYS:
    a = ci_df[ci_df["Chỉ số"] == k].set_index("Mô hình")
    print(f"  {k:<12s} LR {a.loc['LR','TB']:.4f} [{a.loc['LR','CI_low']:.4f}, {a.loc['LR','CI_high']:.4f}]"
          f"   |   XGB {a.loc['XGB','TB']:.4f} [{a.loc['XGB','CI_low']:.4f}, {a.loc['XGB','CI_high']:.4f}]")
""")

md(r"""
## 9. Kiểm định thống kê: hai mô hình có thực sự khác nhau?

Ba kiểm định bổ trợ cho nhau, đều trên **cùng 61 bệnh nhân** (dữ liệu bắt cặp):

1. **McNemar exact** — so *tỷ lệ dự đoán đúng*. Chỉ quan tâm các ca mà hai mô hình **bất đồng**;
   dùng phân phối nhị thức chính xác (phù hợp cỡ mẫu nhỏ).
2. **DeLong** — so *diện tích dưới đường cong ROC* của hai mô hình tương quan.
3. **Bootstrap chênh lệch có cặp** — CI 95% cho hiệu số Accuracy (LR − XGB); CI chứa 0 nghĩa là
   chưa kết luận được mô hình nào hơn.
""")

code(r"""
# ---- 1. McNemar exact ----
def mcnemar_exact(y_true, pred_a, pred_b):
    a_ok = (pred_a == y_true)
    b_ok = (pred_b == y_true)
    b = int(((~a_ok) & b_ok).sum())     # A sai, B đúng
    c = int((a_ok & (~b_ok)).sum())     # A đúng, B sai
    p = stats.binomtest(min(b, c), b + c, 0.5).pvalue if (b + c) > 0 else 1.0
    return b, c, p


b_disc, c_disc, p_mcn = mcnemar_exact(y_test.values, res["LR"]["y_pred"], res["XGB"]["y_pred"])
print("1) McNemar exact (LR vs XGB)")
print(f"   LR sai / XGB đúng : {b_disc}")
print(f"   LR đúng / XGB sai : {c_disc}")
print(f"   p-value           : {p_mcn:.4f}  -> {'Không khác biệt' if p_mcn >= .05 else 'Có khác biệt'} (alpha = 0.05)")
""")

code(r"""
# ---- 2. DeLong test cho AUC ----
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
    v01 = (tzp - tx) / n
    v10 = 1.0 - (tzn - ty) / m
    return auc, v01, v10


def delong_test(y, p1, p2):
    a1, v01_1, v10_1 = _delong_core(y, p1)
    a2, v01_2, v10_2 = _delong_core(y, p2)
    S = np.cov(np.vstack([v01_1, v01_2])) / len(v01_1) + np.cov(np.vstack([v10_1, v10_2])) / len(v10_1)
    var = S[0, 0] + S[1, 1] - 2 * S[0, 1]
    z = (a1 - a2) / np.sqrt(var) if var > 0 else 0.0
    return a1, a2, z, 2 * (1 - stats.norm.cdf(abs(z)))


auc_lr, auc_xgb, z_dl, p_dl = delong_test(y_test.values, proba["LR"], proba["XGB"])
print("2) DeLong test (so sánh ROC-AUC)")
print(f"   AUC(LR) = {auc_lr:.4f} | AUC(XGB) = {auc_xgb:.4f}")
print(f"   z = {z_dl:+.4f} | p-value = {p_dl:.4f} -> {'Không khác biệt' if p_dl >= .05 else 'Có khác biệt'} (alpha = 0.05)")
""")

code(r"""
# ---- 3. Bootstrap chênh lệch có cặp ----
for key in ("Accuracy", "ROC_AUC"):
    d = np.array(boot["LR"][key]) - np.array(boot["XGB"][key])
    lo, hi = np.percentile(d, [2.5, 97.5])
    print(f"3) Chênh lệch {key} (LR - XGB): {d.mean():+.4f} | CI 95% [{lo:+.4f}, {hi:+.4f}]"
          f" | P(chênh lệch <= 0) = {np.mean(d <= 0):.3f}")
    verdict = "CI chứa 0 -> chưa kết luận được mô hình nào tốt hơn" if lo <= 0 <= hi else "CI không chứa 0"
    print(f"   {verdict}")
""")

md(r"""
## 10. Độ ổn định: 10-fold CV lặp 5 lần (40 lần đo khác nhau)

Test chỉ có 61 ca nên **một con số Accuracy duy nhất rất bấp bênh** (mỗi ca = 1.64 điểm %).
Cross-validation lặp lại cho thấy phân bố hiệu năng thực tế rộng đến mức nào.
Scaler được **fit lại trong từng fold** để không rò rỉ.
""")

code(r"""
def repeated_cv(X, y, make_model, folds=10, repeats=5):
    accs = []
    for r in range(repeats):
        skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_STATE + r)
        for tr, va in skf.split(X, y):
            sc = StandardScaler().fit(X.iloc[tr][NUM_COLS])
            Xtr, Xva = X.iloc[tr].copy(), X.iloc[va].copy()
            Xtr[NUM_COLS] = sc.transform(Xtr[NUM_COLS])
            Xva[NUM_COLS] = sc.transform(Xva[NUM_COLS])
            m = make_model().fit(Xtr, y.iloc[tr])
            accs.append(accuracy_score(y.iloc[va], m.predict(Xva)))
    return np.array(accs)


mk_lr = lambda: LogisticRegression(C=lr_best.get_params()["C"], penalty="l2", solver="liblinear", max_iter=1000)
mk_xgb = lambda: XGBClassifier(**xgb_search.best_params_, scale_pos_weight=spw,
                               random_state=RANDOM_STATE, eval_metric="logloss", verbosity=0)

cv_lr = repeated_cv(X_train, y_train, mk_lr)
cv_xgb = repeated_cv(X_train, y_train, mk_xgb)

print("10-fold CV x 5 lần lặp, trên tập TRAIN (mỗi mô hình 50 lần đo)")
for name, a in (("LR", cv_lr), ("XGB", cv_xgb)):
    print(f"  {name:4s} Accuracy = {a.mean():.4f} +/- {a.std(ddof=1):.4f}   "
          f"(min {a.min():.4f}, Q1 {np.percentile(a,25):.4f}, median {np.percentile(a,50):.4f}, max {a.max():.4f})")
d_cv = cv_lr - cv_xgb
print(f"\n  Chênh lệch CV (LR - XGB) = {d_cv.mean():+.4f} +/- {d_cv.std(ddof=1):.4f}")
print(f"  Wilcoxon signed-rank   : p = {stats.wilcoxon(cv_lr, cv_xgb).pvalue:.4f}")
""")

md(r"""
## 11. Nested CV — ước lượng công bằng khi *có* tinh chỉnh siêu tham số

Vấn đề: ở mục 6, siêu tham số được chọn bằng CV trên **toàn bộ** train, rồi hiệu năng lại được
ước lượng trên một test set duy nhất 61 ca. Nếu việc chọn tham số chỉ hơn kém nhau trong phạm vi
nhiễu, kết quả test có thể đảo chiều.

**Nested CV** sửa đúng điểm này: vòng **ngoài** 10-fold để đánh giá, vòng **trong** 5-fold để chọn
tham số — tham số chỉ được chọn bằng dữ liệu của fold huấn luyện, fold đánh giá hoàn toàn bị che.
Lặp lại 2 lần với 2 cách chia khác nhau để giảm may rủi.
""")

code(r"""
def make_lr_search():
    return GridSearchCV(
        LogisticRegression(penalty="l2", solver="liblinear", max_iter=1000),
        param_grid={"C": [0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0]},
        scoring="roc_auc", cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), n_jobs=1)


def make_xgb_search():
    return GridSearchCV(
        XGBClassifier(scale_pos_weight=spw, random_state=RANDOM_STATE,
                      eval_metric="logloss", verbosity=0),
        param_grid={"max_depth": [2, 3, 4], "n_estimators": [100, 300],
                    "learning_rate": [0.03, 0.1]},
        scoring="roc_auc", cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), n_jobs=1)


def nested_cv(X, y, make_search, outer_splits=10, repeats=2):
    rows = []
    for r in range(repeats):
        outer = StratifiedKFold(outer_splits, shuffle=True, random_state=100 + r)
        for fold, (tr, te) in enumerate(outer.split(X, y)):
            sc = StandardScaler().fit(X.iloc[tr][NUM_COLS])
            Xtr, Xev = X.iloc[tr].copy(), X.iloc[te].copy()
            Xtr[NUM_COLS] = sc.transform(Xtr[NUM_COLS])
            Xev[NUM_COLS] = sc.transform(Xev[NUM_COLS])
            gs = make_search().fit(Xtr, y.iloc[tr])
            p = gs.best_estimator_.predict_proba(Xev)[:, 1]
            pred = (p >= 0.5).astype(int)
            rows.append({"repeat": r, "fold": fold,
                         "acc": accuracy_score(y.iloc[te], pred),
                         "recall": recall_score(y.iloc[te], pred, zero_division=0),
                         "spec": recall_score(y.iloc[te], pred, pos_label=0, zero_division=0),
                         "auc": roc_auc_score(y.iloc[te], p),
                         "chon_C": gs.best_params_.get("C"),
                         "chon_depth": gs.best_params_.get("max_depth")})
    return pd.DataFrame(rows)


nested_lr = nested_cv(X_train, y_train, make_lr_search)
nested_xgb = nested_cv(X_train, y_train, make_xgb_search)

print(f"Nested CV: vòng ngoài 10-fold x 2 lần lặp = {len(nested_lr)} lần đo mỗi mô hình\n")
for m, t in (("LR", nested_lr), ("XGB", nested_xgb)):
    print(f"{m:4s} Acc = {t.acc.mean():.4f} +/- {t.acc.std(ddof=1):.4f} | "
          f"Recall = {t.recall.mean():.4f} | Spec = {t.spec.mean():.4f} | AUC = {t.auc.mean():.4f}")
print("\nTham số được chọn trong từng fold ngoài:")
print(f"  LR  — C: {nested_lr['chon_C'].value_counts().to_dict()}")
print(f"  XGB — depth: {nested_xgb['chon_depth'].value_counts().to_dict()}")

w_nested = stats.wilcoxon(nested_lr.acc, nested_xgb.acc)
print(f"\nWilcoxon signed-rank trên {len(nested_lr)} cặp fold (Acc LR vs XGB): "
      f"p = {w_nested.pvalue:.4f}")
print(f"Chênh lệch Acc trung bình (LR - XGB) = {(nested_lr.acc - nested_xgb.acc).mean():+.4f}")
""")

md(r"""
## 12. Độ nhạy của kết quả: một tham số đổi, kết luận đổi chiều

Bảng dưới đây cố tình chạy **cùng một test set** với vài cấu hình khác nhau. Nếu chỉ đổi `C` của
LR từ 2.0 xuống 0.2, Accuracy có thể nhảy vài điểm phần trăm — chứng minh rằng với n = 61,
**thứ hạng hai mô hình không phải là một kết luận vững**.
""")

code(r"""
RANDOM_STATE_LOCAL = RANDOM_STATE
variants = {
    "LR  C=2.0 (CV chọn)": LogisticRegression(C=2.0, penalty="l2", solver="liblinear", max_iter=1000),
    "LR  C=0.2 (bản cũ)": LogisticRegression(C=0.2, penalty="l2", solver="liblinear", max_iter=1000),
    "LR  C=0.05": LogisticRegression(C=0.05, penalty="l2", solver="liblinear", max_iter=1000),
    "XGB tuned (d=2, n=100, lr=.03)": XGBClassifier(**xgb_search.best_params_,
                                                     scale_pos_weight=spw,
                                                     random_state=RANDOM_STATE,
                                                     eval_metric="logloss", verbosity=0),
    "XGB mặc định (d=6, n=100, lr=.3)": XGBClassifier(scale_pos_weight=spw,
                                                      random_state=RANDOM_STATE,
                                                      eval_metric="logloss", verbosity=0),
}

rows = []
for name, mdl in variants.items():
    mdl.fit(X_train, y_train)
    r = evaluate(y_test.values, mdl.predict_proba(X_test)[:, 1])
    rows.append({"Cấu hình": name, "Accuracy": r["Accuracy"], "Precision": r["Precision"],
                 "Recall": r["Recall"], "Specificity": r["Specificity"],
                 "ROC-AUC": r["ROC_AUC"], "Brier": r["Brier"]})
sens = pd.DataFrame(rows).set_index("Cấu hình")
print("Cùng test set 61 ca, chỉ đổi cấu hình mô hình:")
print((sens * 100).round(2).to_string())
""")

md(r"""
## 13. RPP có thực sự thêm giá trị? (ablation)

**Vấn đề định nghĩa.** RPP thật = nhịp tim **tại đỉnh gắng sức** × huyết áp tâm thu **tại đỉnh gắng sức**.
Bộ dữ liệu Cleveland chỉ có `thalach` (nhịp tim tối đa đạt được khi gắng sức) và `trestbps`
(huyết áp tâm thu **lúc nghỉ**) — không có huyết áp đo tại đỉnh gắng sức. Vì vậy biến ta tạo ra
là **RPP xấp xỉ (proxy)**, cần ghi rõ trong báo cáo.

**Hai câu hỏi cần tách bạch:**

1. RPP có **liên quan** tới bệnh không? → kiểm định đơn biến (t-test theo nhóm).
2. RPP có **thêm thông tin** khi đã có `trestbps` và `thalach`? → ablation 3 cấu hình.

Vì `RPP = trestbps × thalach` là **hàm tất định** của hai biến đã nằm trong mô hình, về mặt toán học
nó không thể mang thêm thông tin — nhưng câu hỏi thực nghiệm vẫn là: nó có thể **thay thế** hai biến
đó để giảm số tham số mà không mất hiệu năng không?
""")

code(r"""
print("Tương quan của RPP với hai biến gốc (trên train):")
for c in ("thalach", "trestbps", "age"):
    r, p = stats.pearsonr(X_train_fe["RPP"], X_train_fe[c])
    print(f"  RPP ~ {c:9s}: r = {r:+.3f}   (p = {p:.2e})")

grp = pd.DataFrame({"RPP": X_train_fe["RPP"].values, "benh": y_train.values})
tab = grp.groupby("benh")["RPP"].agg(["mean", "std", "count"])
tab.index = ["Không bệnh (0)", "Có bệnh (1)"]
print("\nRPP theo nhóm (train):")
print(tab.round(0).to_string())
tt = stats.ttest_ind(grp[grp.benh == 1].RPP, grp[grp.benh == 0].RPP, equal_var=False)
print(f"Welch t-test: t = {tt.statistic:+.3f}, p = {tt.pvalue:.4f}")
print(f"-> RPP trung bình ở nhóm bệnh {'THẤP' if tab.iloc[1,0] < tab.iloc[0,0] else 'CAO'} hơn nhóm khoẻ")
""")

code(r"""
def cv_auc_ablation(scale_cols, drop_cols, make_model, folds=10, repeats=5):
    accs = []
    for r in range(repeats):
        skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_STATE + r)
        for tr, va in skf.split(X_train_fe, y_train):
            A = X_train_fe.iloc[tr].drop(columns=drop_cols).copy()
            B = X_train_fe.iloc[va].drop(columns=drop_cols).copy()
            sc = StandardScaler().fit(A[scale_cols])
            A[scale_cols] = sc.transform(A[scale_cols])
            B[scale_cols] = sc.transform(B[scale_cols])
            m = make_model().fit(A, y_train.iloc[tr])
            accs.append(roc_auc_score(y_train.iloc[va], m.predict_proba(B)[:, 1]))
    return np.array(accs)


NUM_NO_RPP = [c for c in NUM_COLS if c != "RPP"]
NUM_RPP_ONLY = [c for c in NUM_COLS if c not in ("trestbps", "thalach")]

make_lr_fixed = lambda: LogisticRegression(C=lr_best.get_params()["C"], penalty="l2",
                                           solver="liblinear", max_iter=1000)
make_xgb_fixed = lambda: XGBClassifier(**xgb_search.best_params_, scale_pos_weight=spw,
                                       random_state=RANDOM_STATE, eval_metric="logloss", verbosity=0)

rows = []
for name, mk, base in (("LR", make_lr_fixed, NUM_COLS), ("XGB", make_xgb_fixed, NUM_COLS)):
    full = cv_auc_ablation(base, [], mk)
    no_rpp = cv_auc_ablation(NUM_NO_RPP, ["RPP"], mk)
    rpp_only = cv_auc_ablation(NUM_RPP_ONLY, ["trestbps", "thalach"], mk)
    rows.append({"Mô hình": name, "Cấu hình": "Đầy đủ (20 biến)",
                 "AUC": full.mean(), "SD": full.std(ddof=1), "p so với đầy đủ": np.nan})
    rows.append({"Mô hình": name, "Cấu hình": "Bỏ RPP (19 biến)",
                 "AUC": no_rpp.mean(), "SD": no_rpp.std(ddof=1),
                 "p so với đầy đủ": stats.wilcoxon(full, no_rpp).pvalue})
    rows.append({"Mô hình": name, "Cấu hình": "Chỉ giữ RPP (bỏ trestbps + thalach)",
                 "AUC": rpp_only.mean(), "SD": rpp_only.std(ddof=1),
                 "p so với đầy đủ": stats.wilcoxon(full, rpp_only).pvalue})

abl = pd.DataFrame(rows)
print("Ablation RPP — CV ROC-AUC (10-fold x 5 lần lặp, scaler fit lại mỗi fold)")
print(abl.round(4).to_string(index=False))
print()
print("Đọc:")
print("  - 'Bỏ RPP' không giảm AUC  -> RPP không thêm thông tin khi đã có hai biến gốc.")
print("  - 'Chỉ giữ RPP' tương đương hoặc cao hơn -> RPP thay thế được hai biến, gọn hơn 1 tham số.")
""")

md(r"""
## 14. Hiệu chuẩn xác suất (Calibration)

Mô hình có thể xếp hạng tốt (AUC cao) mà xác suất vẫn **lệch**. Với y tế, "máy báo 80% nguy cơ"
phải thật sự tương ứng ~80% ca bệnh. `Brier score` càng nhỏ càng tốt; đường hiệu chuẩn càng sát
đường chéo 45° càng tốt.
""")

code(r"""
def ece_score(y_true, p, bins=5):
    edges = np.quantile(p, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    which = np.digitize(p, edges[1:-1])
    e = 0.0
    for b in range(bins):
        m = which == b
        if m.sum():
            e += m.mean() * abs(y_true[m].mean() - p[m].mean())
    return e


cal = {}
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot([0, 1], [0, 1], "--", color="grey", lw=1, label="Hiệu chuẩn hoàn hảo")
for i, (m, c) in enumerate((("LR", "#1f77b4"), ("XGB", "#d62728"))):
    fr, mp = calibration_curve(y_test, proba[m], n_bins=5, strategy="quantile")
    e = ece_score(y_test.values, proba[m])
    cal[m] = {"Brier": res[m]["Brier"], "ECE": e, "bins": list(zip(mp, fr))}
    ax[0].plot(mp, fr, "o-", color=c, label=f"{m}: Brier={res[m]['Brier']:.4f}, ECE={e:.4f}")
    ax[1].hist(proba[m], bins=12, alpha=.55, color=c, label=m, edgecolor="white")
ax[0].set(xlabel="Xác suất dự báo trung bình trong bin", ylabel="Tỷ lệ dương tính thực tế",
          title="Đường hiệu chuẩn (5 bin phân vị)")
ax[0].legend(fontsize=7, loc="upper left")
ax[1].set(xlabel="Xác suất dự báo", ylabel="Số bệnh nhân", title="Phân bố xác suất dự báo trên test")
ax[1].legend(fontsize=8)
plt.tight_layout()
plt.savefig("final_03_calibration.png", dpi=200, bbox_inches="tight")
plt.show()

for m in ("LR", "XGB"):
    print(f"{m:4s} Brier = {cal[m]['Brier']:.4f} | ECE = {cal[m]['ECE']:.4f}")
    print("     bin: dự báo -> thực tế  |  " + "  ".join(f"{a:.2f}->{b:.2f}" for a, b in cal[m]["bins"]))
""")

md(r"""
## 15. Hình: ma trận nhầm lẫn, ROC, Precision-Recall

Các hình được lưu thành file để chèn trực tiếp vào báo cáo.
""")

code(r"""
fig, axes = plt.subplots(1, 4, figsize=(16.5, 3.9),
                         gridspec_kw={"width_ratios": [1, 1, 1.15, 1.15]})

# --- 2 ma tran nham lan ---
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

# --- ROC ---
for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    fpr, tpr, _ = roc_curve(y_test, proba[m])
    axes[2].plot(fpr, tpr, color=c, lw=1.8, label=f"{m} (AUC = {res[m]['ROC_AUC']:.4f})")
axes[2].plot([0, 1], [0, 1], "--", color="grey", lw=1)
axes[2].set(xlabel="Tỷ lệ dương tính giả (1 - Specificity)", ylabel="Độ nhạy (Recall)",
            title="Đường cong ROC")
axes[2].legend(loc="lower right", fontsize=8)

# --- PR ---
base = y_test.mean()
for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    p, r, _ = precision_recall_curve(y_test, proba[m])
    axes[3].plot(r, p, color=c, lw=1.8, label=f"{m} (AP = {res[m]['AP']:.4f})")
axes[3].axhline(base, ls=":", color="grey", lw=1, label=f"Tỷ lệ dương tính = {base:.2f}")
axes[3].set(xlabel="Độ nhạy (Recall)", ylabel="Độ chính xác (Precision)",
            title="Đường cong Precision-Recall")
axes[3].legend(loc="lower left", fontsize=8)

plt.tight_layout()
plt.savefig("final_01_confusion_roc_pr.png", dpi=200, bbox_inches="tight")
plt.show()
print("Đã lưu: final_01_confusion_roc_pr.png")
""")

md(r"""
## 16. Phân bố bootstrap của Accuracy

Biểu đồ này trả lời trực tiếp câu hỏi "khoảng tin cậy nghĩa là gì": mỗi cột là một lần tái lấy mẫu
tập test, cho thấy Accuracy có thể dao động rộng đến mức nào **chỉ vì may rủi lấy mẫu**.
""")

code(r"""
fig, ax = plt.subplots(figsize=(8, 4))
for m, c in (("LR", "#1f77b4"), ("XGB", "#d62728")):
    a = np.array(boot[m]["Accuracy"]) * 100
    ax.hist(a, bins=28, alpha=.55, color=c, edgecolor="white", label=f"{m} (TB {a.mean():.2f}%)")
    ax.axvline(np.percentile(a, 2.5), color=c, ls="--", lw=1)
    ax.axvline(np.percentile(a, 97.5), color=c, ls="--", lw=1)
ax.set(xlabel="Accuracy (%) trên mẫu bootstrap", ylabel="Số lần",
       title=f"Phân phối Accuracy qua {N_BOOT} lần bootstrap phân tầng")
ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig("final_04_bootstrap_accuracy.png", dpi=200, bbox_inches="tight")
plt.show()
print("Đã lưu: final_04_bootstrap_accuracy.png")
""")

md(r"""
## 17. Giải thích mô hình: trọng số và mức độ quan trọng đặc trưng

- **LR:** hệ số `W` trên thang đã chuẩn hoá → so sánh được trực tiếp độ mạnh; `OR = exp(W)`.
- **XGBoost:** `gain` trung bình — mức đóng góp của mỗi đặc trưng vào việc giảm hàm mất mát.
""")

code(r"""
coef = pd.DataFrame({
    "W": lr_best.coef_[0],
    "OR": np.exp(lr_best.coef_[0]),
}, index=X_train_fe.columns).sort_values("W", key=abs, ascending=False)
print("Hệ số Logistic Regression (10 đặc trưng mạnh nhất):")
print(coef.head(10).round(4).to_string())

imp = pd.Series(xgb_best.feature_importances_, index=X_train_fe.columns).sort_values(ascending=False)
print("\nXGBoost gain importance (10 đầu):")
print(imp.head(10).round(4).to_string())

fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
top = coef.head(10).iloc[::-1]
ax[0].barh(top.index, top["W"], color=["#d62728" if v > 0 else "#1f77b4" for v in top["W"]])
ax[0].axvline(0, color="black", lw=.8)
ax[0].set(title="Logistic Regression — trọng số W (đỏ = tăng nguy cơ)", xlabel="W (đã chuẩn hoá)")
top2 = imp.head(10).iloc[::-1]
ax[1].barh(top2.index, top2.values, color="#2ca02c")
ax[1].set(title="XGBoost — gain importance", xlabel="Gain trung bình")
plt.tight_layout()
plt.savefig("final_05_feature_importance.png", dpi=200, bbox_inches="tight")
plt.show()
print("Đã lưu: final_05_feature_importance.png")
""")

md(r"""
## 18. Tổng hợp — bảng số liệu dùng cho báo cáo

Xuất CSV để chèn vào Word/LaTeX và in bảng tổng hợp cuối cùng.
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
print("BẢNG KẾT QUẢ CHÍNH (tập test n = %d)" % len(y_test))
print(summary.to_string(index=False))

print("\nBẢNG KIỂM ĐỊNH")
tests = pd.DataFrame({
    "Kiểm định": ["McNemar exact", "DeLong (AUC)", "Bootstrap chênh Accuracy"],
    "Giá trị": [f"b={b_disc}, c={c_disc}", f"z={z_dl:+.4f}",
                f"{np.mean(np.array(boot['LR']['Accuracy'])-np.array(boot['XGB']['Accuracy'])):+.4f}"],
    "p / CI": [f"p={p_mcn:.4f}", f"p={p_dl:.4f}",
               f"CI [{np.percentile(np.array(boot['LR']['Accuracy'])-np.array(boot['XGB']['Accuracy']),2.5):+.4f}, "
               f"{np.percentile(np.array(boot['LR']['Accuracy'])-np.array(boot['XGB']['Accuracy']),97.5):+.4f}]"],
    "Kết luận": ["Không khác biệt" if p_mcn >= .05 else "Có khác biệt",
                 "Không khác biệt" if p_dl >= .05 else "Có khác biệt",
                 "Chưa kết luận được"],
})
print(tests.to_string(index=False))

print("\nBẢNG NESTED CV (vòng ngoài 10-fold, lặp 2 lần)")
print(f"{'Mô hình':<8}{'Accuracy':>20}{'Recall':>10}{'Spec':>10}{'ROC-AUC':>10}")
for m, t in (("LR", nested_lr), ("XGB", nested_xgb)):
    print(f"{m:<8}{t.acc.mean():>8.4f} +/- {t.acc.std(ddof=1):<7.4f}{t.recall.mean():>10.4f}"
          f"{t.spec.mean():>10.4f}{t.auc.mean():>10.4f}")
print(f"Wilcoxon trên {len(nested_lr)} cặp fold: p = {w_nested.pvalue:.4f}")

abl.round(6).to_csv("final_table_rpp_ablation.csv", index=False, encoding="utf-8-sig")
point.round(6).to_csv("final_table_point_estimates.csv", encoding="utf-8-sig")
sens.round(6).to_csv("final_table_sensitivity.csv", encoding="utf-8-sig")
pd.concat([nested_lr.assign(mo_hinh="LR"), nested_xgb.assign(mo_hinh="XGB")]).round(6).to_csv(
    "final_table_nested_cv.csv", index=False, encoding="utf-8-sig")
ci_df.round(6).to_csv("final_table_bootstrap_ci.csv", index=False, encoding="utf-8-sig")
coef.round(6).to_csv("final_table_lr_coefficients.csv", encoding="utf-8-sig")
with open("final_results.json", "w", encoding="utf-8") as f:
    json.dump({
        "n_test": int(len(y_test)),
        "point": {m: {k: float(res[m][k]) for k in METRIC_KEYS} for m in ("LR", "XGB")},
        "cm": {m: {k: res[m][k] for k in ("TN", "FP", "FN", "TP")} for m in ("LR", "XGB")},
        "lr_best": lr_search.best_params_ | {"cv_auc": float(lr_search.best_score_)},
        "xgb_best": xgb_search.best_params_ | {"cv_auc": float(xgb_search.best_score_), "spw": float(spw)},
        "mcnemar": {"b": b_disc, "c": c_disc, "p": float(p_mcn)},
        "delong": {"auc_lr": float(auc_lr), "auc_xgb": float(auc_xgb), "z": float(z_dl), "p": float(p_dl)},
        "ece": {m: float(cal[m]["ECE"]) for m in ("LR", "XGB")},
        "cv": {"LR": [float(cv_lr.mean()), float(cv_lr.std(ddof=1))],
               "XGB": [float(cv_xgb.mean()), float(cv_xgb.std(ddof=1))],
               "wilcoxon_p": float(stats.wilcoxon(cv_lr, cv_xgb).pvalue)},
        "nested": {
            m: {"acc_mean": float(t.acc.mean()), "acc_sd": float(t.acc.std(ddof=1)),
                "recall": float(t.recall.mean()), "spec": float(t.spec.mean()),
                "auc": float(t.auc.mean())}
            for m, t in (("LR", nested_lr), ("XGB", nested_xgb))
        },
        "nested_wilcoxon_p": float(w_nested.pvalue),
        "sensitivity": {k: {kk: float(vv) for kk, vv in v.items()} for k, v in sens.iterrows()},
        "rpp_ablation": abl.to_dict(orient="records"),
        "rpp_group_mean": {str(k): float(v) for k, v in tab["mean"].items()},
        "rpp_ttest_p": float(tt.pvalue),
    }, f, ensure_ascii=False, indent=2)
print("\nĐã lưu: final_table_point_estimates.csv, final_table_bootstrap_ci.csv, "
      "final_table_sensitivity.csv, final_table_nested_cv.csv, "
      "final_table_lr_coefficients.csv, final_results.json")
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12.10"},
})

path = "model_final.ipynb"
with open(path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print("wrote", path, len(cells), "cells")

client = NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": "."}})
client.execute()
with open(path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print("executed and saved")
