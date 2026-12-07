"""CV recall/F1 per hyperparameter, to justify a recall-oriented selection rule."""
import warnings
import numpy as np
import pandas as pd
from sklearn.impute import KNNImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, recall_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
        "exang", "oldpeak", "slope", "ca", "thal", "target"]
CAT = ["cp", "restecg", "slope", "thal"]
NUM = ["age", "trestbps", "chol", "thalach", "oldpeak", "RPP"]

df = pd.read_excel("Book1.xlsx")
df.columns = COLS
df["target"] = (pd.to_numeric(df["target"], errors="coerce") > 0).astype(int)
df = df.replace("?", np.nan)
for c in COLS:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df = df.drop_duplicates().reset_index(drop=True)

y = df["target"]
Xraw = df.drop(columns=["target"])

# impute on all train equivalent (whole df here is only used for CV inside train,
# but to match notebook we keep split identical)
from sklearn.model_selection import train_test_split
Xtr_raw, _, ytr, _ = train_test_split(Xraw, y, test_size=0.2, stratify=y, random_state=42)
imp = KNNImputer(n_neighbors=5).fit(Xtr_raw)
Xtr = pd.DataFrame(imp.transform(Xtr_raw), columns=Xraw.columns, index=Xtr_raw.index)
Xtr["ca"] = Xtr["ca"].round(); Xtr["thal"] = Xtr["thal"].round()
Xtr["RPP"] = Xtr["trestbps"] * Xtr["thalach"]
Xtr = pd.get_dummies(Xtr, columns=CAT, drop_first=True, dtype=float)
sc = StandardScaler().fit(Xtr[NUM])
Xtr[NUM] = sc.transform(Xtr[NUM])

cv = StratifiedKFold(5, shuffle=True, random_state=42)


def cv_report(model, grid, name):
    rows = []
    for key, values in grid.items():
        for v in values:
            kw = {key: v}
            m = model(**kw)
            pred = cross_val_predict(m, Xtr, ytr, cv=cv, method="predict")
            prob = cross_val_predict(m, Xtr, ytr, cv=cv, method="predict_proba")[:, 1]
            rows.append({"tham_so": f"{key}={v}", "Recall": recall_score(ytr, pred),
                         "F1": f1_score(ytr, pred), "AUC": roc_auc_score(ytr, prob)})
    t = pd.DataFrame(rows).sort_values("Recall", ascending=False)
    print(f"\n{name} — 5-fold CV tren train")
    print(t.round(4).to_string(index=False))


cv_report(lambda **k: LogisticRegression(penalty="l2", solver="liblinear", max_iter=1000, **k),
          {"C": [0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0]}, "LogisticRegression (theo C)")
