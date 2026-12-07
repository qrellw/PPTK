"""Insert the RPP ablation section into build_notebook.py and renumber later sections."""
from pathlib import Path

p = Path("build_notebook.py")
s = p.read_text(encoding="utf-8")

# --- 1. renumber existing sections 13..17 -> 14..18 (top-down to avoid cascades) ---
renames = [
    ("## 17. Tổng hợp — bảng số liệu dùng cho báo cáo", "## 18. Tổng hợp — bảng số liệu dùng cho báo cáo"),
    ("## 16. Giải thích mô hình: trọng số và mức độ quan trọng đặc trưng",
     "## 17. Giải thích mô hình: trọng số và mức độ quan trọng đặc trưng"),
    ("## 15. Phân bố bootstrap của Accuracy", "## 16. Phân bố bootstrap của Accuracy"),
    ("## 14. Hình: ma trận nhầm lẫn, ROC, Precision-Recall",
     "## 15. Hình: ma trận nhầm lẫn, ROC, Precision-Recall"),
    ("## 13. Hiệu chuẩn xác suất (Calibration)", "## 14. Hiệu chuẩn xác suất (Calibration)"),
]
for old, new in renames:
    assert s.count(old) == 1, f"expected exactly one {old!r}, got {s.count(old)}"
    s = s.replace(old, new)

NEW = '''md(r"""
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
print("\\nRPP theo nhóm (train):")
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

'''

anchor = 'md(r"""\n## 14. Hiệu chuẩn xác suất (Calibration)'
assert s.count(anchor) == 1, f"anchor count {s.count(anchor)}"
s = s.replace(anchor, NEW + anchor)

# --- update summary: save ablation csv + json key ---
old_save = 'point.round(6).to_csv("final_table_point_estimates.csv", encoding="utf-8-sig")'
new_save = ('abl.round(6).to_csv("final_table_rpp_ablation.csv", index=False, encoding="utf-8-sig")\n'
            'point.round(6).to_csv("final_table_point_estimates.csv", encoding="utf-8-sig")')
assert s.count(old_save) == 1
s = s.replace(old_save, new_save)

old_json = '        "sensitivity": {k: {kk: float(vv) for kk, vv in v.items()} for k, v in sens.iterrows()},'
new_json = old_json + ('\n        "rpp_ablation": abl.to_dict(orient="records"),'
                       '\n        "rpp_group_mean": {str(k): float(v) for k, v in tab["mean"].items()},'
                       '\n        "rpp_ttest_p": float(tt.pvalue),')
assert s.count(old_json) == 1
s = s.replace(old_json, new_json)

p.write_text(s, encoding="utf-8")
print("patched build_notebook.py")
print("sections now:")
for line in s.splitlines():
    if line.startswith("## "):
        print("  ", line)
