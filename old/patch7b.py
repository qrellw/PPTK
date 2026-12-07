"""Phản biện vòng 5 — phần 2: mục F, G, H, I."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:90]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- F.1: thêm tập, quy ước dấu, AUC đơn biến ----------
rep('para("RPP trung bình ở nhóm không mắc bệnh là 20.419 ± 3.555 (n = 131) và ở nhóm có bệnh là "\n'
    '     "18.692 ± 4.165 (n = 111). Kiểm định Shapiro–Wilk cho thấy nhóm không bệnh phù hợp với phân "\n'
    '     "phối chuẩn (p = 0,153) còn nhóm có bệnh thì không (p = 0,0021), nên cả hai phép kiểm định "\n'
    '     "đều được báo cáo. Welch t-test cho p = 0,0007 và Mann–Whitney cho p = 0,0002. Cỡ hiệu ứng "\n'
    '     "theo Cohen\'s d là −0,446 và hệ số rank-biserial là −0,281, tức mức khác biệt trung bình.",',
    'para("Các kiểm định trong mục này được thực hiện trên tập huấn luyện (n = 242) và hiệu số được "\n'
    '     "tính theo chiều có bệnh trừ không bệnh. RPP trung bình ở nhóm không mắc bệnh là 20.419 ± "\n'
    '     "3.555 (n = 131) và ở nhóm có bệnh là 18.692 ± 4.165 (n = 111), tức nhóm có bệnh có RPP "\n'
    '     "thấp hơn. Kiểm định Shapiro–Wilk cho thấy nhóm không bệnh phù hợp với phân phối chuẩn "\n'
    '     "(p = 0,153) còn nhóm có bệnh thì không (p = 0,0021), nên cả hai phép kiểm định đều được báo "\n'
    '     "cáo. Welch t-test cho p = 0,0007 và Mann–Whitney cho p = 0,0002. Cỡ hiệu ứng theo Cohen\'s d "\n'
    '     "là −0,446, mức trung bình; hệ số rank-biserial là −0,281, mức nhỏ đến trung bình.",')

# ---------- F.2: tương quan 13 biến + Holm + bản chất cấu tạo ----------
rep('para("RPP tương quan mạnh với hai biến cấu thành: Pearson r = 0,736 với thalach và 0,647 với "\n'
    '     "trestbps. Sau hiệu chỉnh Holm cho ba phép so sánh, hai tương quan này vẫn có ý nghĩa "\n'
    '     "(p = 3,9 × 10⁻⁴² và 8,4 × 10⁻³⁰), còn tương quan với tuổi không có ý nghĩa (p = 0,090).",',
    'para("Tương quan giữa RPP với các biến gốc được tính cho các biến có ít nhất ba mức, tổng cộng "\n'
    '     "mười biến, và được hiệu chỉnh Holm trên mười phép so sánh. RPP tương quan mạnh nhất với "\n'
    '     "thalach (Pearson r = 0,736; Spearman ρ = 0,720) và trestbps (r = 0,647; ρ = 0,607); hai "\n'
    '     "tương quan này vẫn có ý nghĩa sau hiệu chỉnh. Ở mức thấp hơn, cp (r = −0,341) và slope "\n'
    '     "(r = −0,245) cũng còn ý nghĩa, trong khi ca, oldpeak, tuổi, thal, chol và restecg thì không. "\n'
    '     "Vì RPP được định nghĩa là tích của hai biến, tương quan với chính hai biến đó là hệ quả cấu "\n'
    '     "tạo chứ không phải một phát hiện, nên chỉ giá trị r được diễn giải.",')

# ---------- F.3: ablation với Δ và CI + giải thích cột XGB trùng ----------
rep('para("Bảng 6 trình bày thực nghiệm đối chứng với năm cấu hình, dùng cùng bộ tham số để so sánh chỉ "\n'
    '     "phản ánh khác biệt về đặc trưng. Với Hồi quy Logistic, bỏ RPP làm ROC-AUC tăng 0,0003; với "\n'
    '     "XGBoost, bỏ RPP không làm thay đổi kết quả. Thay RPP bằng số hạng tương tác của hai biến đã "\n'
    '     "chuẩn hoá hoặc bằng log của tích đều không tốt hơn. Ngược lại, chỉ giữ RPP thay cho cả "\n'
    '     "trestbps và thalach làm giảm 0,0043 với Hồi quy Logistic nhưng tăng 0,0038 với XGBoost.",',
    'para("Bảng 6 trình bày thực nghiệm đối chứng với năm cấu hình, dùng cùng bộ tham số nên so sánh "\n'
    '     "chỉ phản ánh khác biệt về đặc trưng; hiệu số được tính theo cặp fold và kèm khoảng tin cậy. "\n'
    '     "Với Hồi quy Logistic, bỏ RPP làm ROC-AUC đổi +0,0005 với khoảng tin cậy chứa 0, và chỉ giữ "\n'
    '     "RPP làm giảm 0,0036, cũng chưa tách khỏi nhiễu. Với XGBoost, bỏ RPP không làm thay đổi kết "\n'
    '     "quả, còn chỉ giữ RPP làm tăng 0,0050 nhưng khoảng tin cậy vẫn chứa 0. Thay RPP bằng số hạng "\n'
    '     "tương tác của hai biến đã chuẩn hoá hoặc bằng log của tích đều không cải thiện. Bốn dòng của "\n'
    '     "XGBoost trùng giá trị vì cây quyết định bất biến với phép biến đổi đơn điệu như log, và RPP "\n'
    '     "không được chọn làm điểm chia trong mô hình này, nên các cấu hình cho cùng một mô hình.",')

# ---------- Bảng 6: số mới ----------
rep('''caption("Bảng 6. Thực nghiệm đối chứng về vai trò của RPP (ROC-AUC, CV 5-fold × 3)")
table(
    ["Cấu hình", "LR", "XGB"],
    [
        ["Đầy đủ", "0,9100", "0,9086"],
        ["Bỏ RPP", "0,9103", "0,9086"],
        ["Chỉ giữ RPP", "0,9057", "0,9124"],
        ["Tương tác z(trestbps) × z(thalach)", "0,9092", "0,9086"],
        ["log(RPP)", "0,9095", "0,9086"],
    ],
    widths=[4.4, 1.9, 1.9], size=7.5)''',
    '''caption("Bảng 6. Thực nghiệm đối chứng về vai trò của RPP (ROC-AUC, CV 5-fold × 3, tập huấn luyện)")
table(
    ["Cấu hình", "LR", "XGB", "Δ so với đầy đủ (LR; XGB)"],
    [
        ["Đầy đủ", "0,9008", "0,8958", "—"],
        ["Bỏ RPP", "0,9012", "0,8958", "+0,0005; 0,0000"],
        ["Chỉ giữ RPP", "0,8971", "0,9008", "−0,0036; +0,0050"],
        ["Tương tác z(trestbps)×z(thalach)", "0,8956", "0,8955", "−0,0052; −0,0002"],
        ["log(RPP)", "0,9004", "0,8958", "−0,0003; 0,0000"],
    ],
    widths=[3.3, 1.2, 1.2, 2.4], size=7)''')

# ---------- G. độ nhạy nội suy: số trên tập huấn luyện ----------
rep('para("Thay KNN Imputer bằng nội suy trung vị làm ROC-AUC chéo đổi từ 0,9100 thành 0,9115 với Hồi "\n'
    '     "quy Logistic và từ 0,9086 thành 0,9112 với XGBoost. Loại bỏ sáu bản ghi khuyết, chỉ còn 297 "\n'
    '     "bản ghi, làm giảm ROC-AUC xuống 0,9009 và 0,9038. Mức thay đổi lớn nhất là 0,011, nhỏ hơn "\n'
    '     "nhiều so với độ rộng khoảng tin cậy trên tập kiểm tra.",',
    'para("Phân tích độ nhạy được thực hiện trên cùng các fold của tập huấn luyện. Với KNN Imputer, "\n'
    '     "ROC-AUC là 0,9008 với Hồi quy Logistic và 0,8958 với XGBoost. Thay bằng nội suy trung vị cho "\n'
    '     "0,9007 và 0,8949. Loại bỏ các bản ghi khuyết, tuy nhiên, làm thay đổi chính tập được đánh giá "\n'
    '     "nên chỉ nên xem là tham khảo. Mức thay đổi lớn nhất so với phương án KNN là 0,0019, tức nhỏ "\n'
    '     "hơn nhiều so với độ rộng khoảng tin cậy trên tập kiểm tra.",')

# ---------- H.1: hiệu chuẩn — CI cho ECE + giải thích co rút ----------
rep('para("Điểm Brier của Hồi quy Logistic là 0,0847 và của XGBoost là 0,1086; sai số hiệu chuẩn kỳ "\n'
    '     "vọng tương ứng là 0,1045 và 0,0857. Hai chỉ số này xếp hạng hai mô hình theo hai chiều ngược "\n'
    '     "nhau, và do XGBoost dùng trọng số lớp nên mức xác suất của mô hình này bị dịch chuyển; vì vậy "\n'
    '     "so sánh trực tiếp độ hiệu chuẩn giữa hai mô hình chỉ nên xem là tương đối. Hình 3 biểu diễn "\n'
    '     "đường cong hiệu chuẩn của cả hai.",',
    'para("Điểm Brier của Hồi quy Logistic là 0,0847 và của XGBoost là 0,1086. Sai số hiệu chuẩn kỳ "\n'
    '     "vọng tương ứng là 0,1045 với khoảng tin cậy bootstrap [0,0579; 0,1637] và 0,0857 với khoảng "\n'
    '     "[0,0695; 0,1876]. Hai khoảng này chồng lấn gần như hoàn toàn, nên không thể kết luận mô hình "\n'
    '     "nào hiệu chuẩn tốt hơn. Hình 3 còn cho thấy xác suất của XGBoost tập trung ở vùng giữa, phù "\n'
    '     "hợp với việc mô hình chỉ gồm 50 cây nông với tốc độ học 0,10, tức mức co rút mạnh khiến xác "\n'
    '     "suất kém phân tán. Với 61 bản ghi, mỗi khoảng chỉ có khoảng 12 bản ghi, nên một bản ghi thay "\n'
    '     "đổi nhãn đã làm tỉ lệ thực tế trong khoảng dịch khoảng 0,08; ECE vì vậy là chỉ số rất nhiễu.",')

# ---------- H.2: RPP gain = 0 + cảnh báo thang đo ----------
rep('para("Về mức đóng góp của từng đặc trưng, Hồi quy Logistic cho hệ số lớn nhất ở thal_7.0 "\n'
    '     "(OR = 3,65), tiếp theo là ca (3,30), sex (3,25) và cp_4.0 (3,05). XGBoost xếp hạng thal_7.0, "\n'
    '     "cp_4.0 và ca ở ba vị trí đầu với gain lần lượt 0,234; 0,196 và 0,156. RPP không nằm trong "\n'
    '     "nhóm mười đặc trưng quan trọng nhất của XGBoost. Hình 4 biểu diễn hai danh sách này.",',
    'para("Về mức đóng góp của từng đặc trưng, Hồi quy Logistic cho hệ số lớn nhất ở thal_7.0 "\n'
    '     "(OR = 3,65), tiếp theo là ca (3,30), sex (3,25) và cp_4.0 (3,05). Hệ số này tính trên thang đã "\n'
    '     "chuẩn hoá với sáu biến liên tục, còn ca và các biến nhị phân thay đổi theo một đơn vị gốc, nên "\n'
    '     "OR giữa các nhóm biến không so sánh trực tiếp với nhau. XGBoost xếp hạng thal_7.0, cp_4.0 và "\n'
    '     "ca ở ba vị trí đầu với gain lần lượt 0,234; 0,196 và 0,156, trong khi RPP không được dùng ở "\n'
    '     "cây nào. Hình 4 biểu diễn hai danh sách này.",')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi (phan 2)")
