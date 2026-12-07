"""
So sanh 2 bien the pipeline tren cung du lieu Book1.xlsx:
  OLD: KNNImputer fit tren toan bo 303 dong (gom ca cot target) TRUOC khi split  -> co leakage
  NEW: split truoc, KNNImputer chi fit tren X_train, khong co target            -> sach
Muc dich: do xem sua leakage lam ket qua thay doi bao nhieu.
Kem: McNemar, DeLong, bootstrap CI (co seed), 10-fold CV.
"""
import warnings
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, brier_score_loss, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score,
                             roc_curve)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import clone
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

PATH = r"D:\Tài liêu năm 3\PPTK Y Sinh\DoAn_TimMach\Book1.xlsx"
COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
        "exang", "oldpeak", "slope", "ca", "thal", "target"]
CAT = ["cp", "restecg", "slope", "thal"]
SCALE = ["age", "trestbps", "chol", "thalach", "oldpeak", "RPP"]
RNG = 42


def load():
    df = pd.read_excel(PATH)
    df.columns = COLS
    df["target"] = (pd.to_numeric(df["target"], errors="coerce") > 0).astype(int)
    df = df.replace("?", np.nan)
    for c in COLS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.drop_duplicates().reset_index(drop=True)
    return df


def build_features(df, train_cols=None):
    """RPP + one-hot. Neu train_cols=None thi fit moi; nguoc lai align theo train."""
    df = df.copy()
    df["RPP"] = df["trestbps"] * df["thalach"]
    X = df.drop(columns=["target"])
    Xd = pd.get_dummies(X, columns=CAT, drop_first=True, dtype=float)
    if train_cols is not None:
        Xd = Xd.reindex(columns=train_cols, fill_value=0.0)
    return Xd


def metrics(y_true, y_prob, thr=0.5):
    y_pred = (y_prob >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, zero_division=0),
        "Recall": recall_score(y_true, y_pred, zero_division=0),
        "Specificity": tn / (tn + fp) if (tn + fp) else np.nan,
        "F1": f1_score(y_true, y_pred, zero_division=0),
        "ROC_AUC": roc_auc_score(y_true, y_prob),
        "Brier": brier_score_loss(y_true, y_prob),
        "TN": tn, "FP": fp, "FN": fn, "TP": tp,
    }


def fit_models(Xtr, ytr):
    lr = LogisticRegression(C=0.2, penalty="l2", solver="liblinear", max_iter=1000)
    lr.fit(Xtr, ytr)
    spw = (ytr == 0).sum() / (ytr == 1).sum()
    xgb = XGBClassifier(scale_pos_weight=spw, random_state=RNG,
                        eval_metric="logloss", verbosity=0)
    xgb.fit(Xtr, ytr)
    return lr, xgb, spw


# ---------------- OLD (co leakage) ----------------
def run_old():
    df = load()
    imp = KNNImputer(n_neighbors=5)
    arr = imp.fit_transform(df)                      # fit tren TOAN BO + gom target
    d = pd.DataFrame(arr, columns=COLS)
    d["target"] = (d["target"] > 0).astype(int)
    d["ca"] = d["ca"].round()
    d["thal"] = d["thal"].round()
    X = build_features(d)
    y = d["target"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=RNG)
    sc = StandardScaler().fit(Xtr[SCALE])
    Xtr, Xte = Xtr.copy(), Xte.copy()
    Xtr[SCALE], Xte[SCALE] = sc.transform(Xtr[SCALE]), sc.transform(Xte[SCALE])
    lr, xgb, _ = fit_models(Xtr, ytr)
    return {"LR": (metrics(yte, lr.predict_proba(Xte)[:, 1]), lr.predict(Xte)),
            "XGB": (metrics(yte, xgb.predict_proba(Xte)[:, 1]), xgb.predict(Xte))}, yte, Xte


# ---------------- NEW (sach) ----------------
def run_new(test_size=0.2, seed=RNG):
    df = load()
    y = df["target"]
    Xraw = df.drop(columns=["target"])
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        Xraw, y, test_size=test_size, stratify=y, random_state=seed)
    imp = KNNImputer(n_neighbors=5).fit(Xtr_raw)     # CHI fit tren train
    Xtr = pd.DataFrame(imp.transform(Xtr_raw), columns=Xraw.columns, index=Xtr_raw.index)
    Xte = pd.DataFrame(imp.transform(Xte_raw), columns=Xraw.columns, index=Xte_raw.index)
    for d in (Xtr, Xte):
        d["ca"] = d["ca"].round()
        d["thal"] = d["thal"].round()
    Xtr = build_features(pd.concat([Xtr, ytr], axis=1))
    Xte = build_features(pd.concat([Xte, yte], axis=1), train_cols=Xtr.columns)
    sc = StandardScaler().fit(Xtr[SCALE])
    Xtr, Xte = Xtr.copy(), Xte.copy()
    Xtr[SCALE], Xte[SCALE] = sc.transform(Xtr[SCALE]), sc.transform(Xte[SCALE])
    lr, xgb, spw = fit_models(Xtr, ytr)
    out = {"LR": (metrics(yte, lr.predict_proba(Xte)[:, 1]), lr.predict(Xte)),
           "XGB": (metrics(yte, xgb.predict_proba(Xte)[:, 1]), xgb.predict(Xte))}
    return out, yte, Xte, Xtr, ytr, spw


def mcnemar_exact(y_true, pred_a, pred_b):
    a_ok, b_ok = pred_a == y_true, pred_b == y_true
    b = int(((~a_ok) & b_ok).sum())
    c = int((a_ok & (~b_ok)).sum())
    p = stats.binomtest(min(b, c), b + c, 0.5).pvalue if b + c else 1.0
    return b, c, p


def delong(y, p1, p2):
    def midrank(x):
        j = np.argsort(x)
        z = x[j]
        n = len(x)
        t = np.zeros(n)
        i = 0
        while i < n:
            k = i
            while k < n and z[k] == z[i]:
                k += 1
            t[i:k] = (i + k + 1) / 2.0
            i = k
        out = np.empty(n)
        out[j] = t
        return out

    def core(y, p):
        pos = p[y == 1]
        neg = p[y == 0]
        m, n = len(pos), len(neg)
        tx, ty, tz = midrank(pos), midrank(neg), midrank(np.concatenate([pos, neg]))
        tz_pos, tz_neg = tz[:m], tz[m:]
        auc = (tz_pos.sum() / m - (m + 1) / 2.0) / n
        v01 = (tz_pos - tx) / n
        v10 = 1.0 - (tz_neg - ty) / m
        return auc, v01, v10

    a1, v01_1, v10_1 = core(y, p1)
    a2, v01_2, v10_2 = core(y, p2)
    s01 = np.cov(np.vstack([v01_1, v01_2]))
    s10 = np.cov(np.vstack([v10_1, v10_2]))
    s = s01 / len(v01_1) + s10 / len(v10_1)
    var = s[0, 0] + s[1, 1] - 2 * s[0, 1]
    z = (a1 - a2) / np.sqrt(var) if var > 0 else 0.0
    return a1, a2, z, 2 * (1 - stats.norm.cdf(abs(z)))


def bootstrap_ci(y, pa, pb, B=1000, seed=RNG):
    rng = np.random.default_rng(seed)
    idx_pos, idx_neg = np.where(y == 1)[0], np.where(y == 0)[0]
    rec = {k: [] for k in ["LR", "XGB"]}
    diff = []
    for _ in range(B):
        ip = rng.choice(idx_pos, len(idx_pos), replace=True)
        iN = rng.choice(idx_neg, len(idx_neg), replace=True)
        idx = np.concatenate([ip, iN])
        yb = y[idx]
        if len(np.unique(yb)) < 2:
            continue
        mlr, mxgb = metrics(yb, pa[idx]), metrics(yb, pb[idx])
        rec["LR"].append([mlr[k] for k in ["Accuracy", "Precision", "Recall", "F1", "ROC_AUC", "Brier"]])
        rec["XGB"].append([mxgb[k] for k in ["Accuracy", "Precision", "Recall", "F1", "ROC_AUC", "Brier"]])
        diff.append(mlr["Accuracy"] - mxgb["Accuracy"])
    names = ["Accuracy", "Precision", "Recall", "F1", "ROC_AUC", "Brier"]
    res = {}
    for m in ("LR", "XGB"):
        arr = np.array(rec[m])
        res[m] = {n: (np.mean(arr[:, i]), np.percentile(arr[:, i], 2.5), np.percentile(arr[:, i], 97.5))
                  for i, n in enumerate(names)}
    d = np.array(diff)
    res["diff_acc"] = (d.mean(), np.percentile(d, 2.5), np.percentile(d, 97.5),
                       float((d <= 0).mean()))
    return res


def cv_scores(X, y, folds=10, reps=1):
    out = {}
    for name, mk in {"LR": lambda: LogisticRegression(C=0.2, penalty="l2", solver="liblinear", max_iter=1000),
                     "XGB": lambda: XGBClassifier(random_state=RNG, eval_metric="logloss", verbosity=0)}.items():
        accs = []
        for r in range(reps):
            skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RNG + r)
            for tr, va in skf.split(X, y):
                sc = StandardScaler().fit(X.iloc[tr][SCALE])
                a, b = X.iloc[tr].copy(), X.iloc[va].copy()
                a[SCALE], b[SCALE] = sc.transform(a[SCALE]), sc.transform(b[SCALE])
                m = mk().fit(a, y.iloc[tr])
                accs.append(accuracy_score(y.iloc[va], m.predict(b)))
        out[name] = (np.mean(accs), np.std(accs), np.min(accs), np.max(accs))
    return out


if __name__ == "__main__":
    print("=" * 78)
    print("OLD pipeline (KNNImputer fit tren toan bo + gom target)  -> co leakage")
    print("=" * 78)
    old, yte_o, Xte_o = run_old()

    print("\nNEW pipeline (split truoc, imputer chi fit tren train)  -> sach")
    new, yte, Xte, Xtr, ytr, spw = run_new()
    print(f"test: n={len(yte)} (pos={int(yte.sum())}, neg={int((yte==0).sum())}) | "
          f"train: n={len(ytr)} | X shape={Xte.shape} | scale_pos_weight={spw:.4f}")

    keys = ["Accuracy", "Precision", "Recall", "Specificity", "F1", "ROC_AUC", "Brier"]
    print("\n" + "-" * 78)
    print(f"{'chi so':<12}{'OLD LR':>10}{'OLD XGB':>10}{'NEW LR':>10}{'NEW XGB':>10}{'dLR':>9}{'dXGB':>9}")
    print("-" * 78)
    for k in keys:
        a, b = old["LR"][0][k], old["XGB"][0][k]
        c, d = new["LR"][0][k], new["XGB"][0][k]
        print(f"{k:<12}{a:>10.4f}{b:>10.4f}{c:>10.4f}{d:>10.4f}{c-a:>+9.4f}{d-b:>+9.4f}")
    for m in ("LR", "XGB"):
        o, n = old[m][0], new[m][0]
        print(f"CM {m}: OLD TN={o['TN']} FP={o['FP']} FN={o['FN']} TP={o['TP']}  |  "
              f"NEW TN={n['TN']} FP={n['FP']} FN={n['FN']} TP={n['TP']}")

    print("\n" + "=" * 78)
    print("KIEM DINH THONG KE tren pipeline SACH (test n=%d)" % len(yte))
    print("=" * 78)
    b_, c_, p_ = mcnemar_exact(yte.values, new["LR"][1], new["XGB"][1])
    print(f"McNemar exact: LR dung/XGB sai = {b_}, LR sai/XGB dung = {c_}, p = {p_:.4f}")
    a1, a2, z, pz = delong(yte.values, new["LR"][0] and 0 or 0, 0) if False else (None, None, None, None)
    # DeLong can proba -> recompute
    lr_p = LogisticRegression(C=0.2, penalty="l2", solver="liblinear", max_iter=1000).fit(Xtr, ytr)
    spw2 = (ytr == 0).sum() / (ytr == 1).sum()
    xgb_p = XGBClassifier(scale_pos_weight=spw2, random_state=RNG, eval_metric="logloss", verbosity=0).fit(Xtr, ytr)
    plr, pxgb = lr_p.predict_proba(Xte)[:, 1], xgb_p.predict_proba(Xte)[:, 1]
    a1, a2, z, pz = delong(yte.values, plr, pxgb)
    print(f"DeLong AUC: LR={a1:.4f} XGB={a2:.4f} z={z:+.4f} p={pz:.4f}")

    bs = bootstrap_ci(yte.values, plr, pxgb)
    print("\nBootstrap 95% CI (stratified, B=1000, seed=42):")
    print(f"{'chi so':<12}{'LR mean':>9}{'LR 95% CI':>22}{'XGB mean':>9}{'XGB 95% CI':>22}")
    for k in ["Accuracy", "Precision", "Recall", "F1", "ROC_AUC", "Brier"]:
        m1, l1, u1 = bs["LR"][k]
        m2, l2, u2 = bs["XGB"][k]
        print(f"{k:<12}{m1:>9.4f}   [{l1:.4f}, {u1:.4f}]{m2:>9.4f}   [{l2:.4f}, {u2:.4f}]")
    dm, dl, du, pneg = bs["diff_acc"]
    print(f"\nChenh Accuracy (LR - XGB): {dm:+.4f}, CI 95% [{dl:+.4f}, {du:+.4f}], "
          f"P(diff<=0) = {pneg:.3f}")

    cv = cv_scores(Xtr, ytr, folds=10, reps=5)
    print("\n10-fold CV x5 repeats tren train (leak-free, scaler trong fold):")
    for m, (mu, sd, lo, hi) in cv.items():
        print(f"  {m:<4} Acc = {mu:.4f} +/- {sd:.4f}  (min {lo:.4f}, max {hi:.4f})")
