"""Hoàn tất mục II: sửa danh mục theo PDF gốc + bổ sung chi tiết cho phần RPP."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:80]!r}"
    s = s.replace(old, new)
    n += 1

# ---- 1. Detrano: sai tên tác giả (Sandler -> Sandhu; Guppy -> K. H. Guppy), bỏ DOI không có trong PDF ----
rep('"R. Detrano, A. Janosi, W. Steinbrunn, M. Pfisterer, J.-J. Schmid, S. Sandler, K. Guppy, "\n'
    '    "S. Lee, and V. Froelicher, “International application of a new probability algorithm for "\n'
    '    "the diagnosis of coronary artery disease,” American Journal of Cardiology, vol. 64, "\n'
    '    "no. 5, pp. 304–310, 1989, doi: 10.1016/0002-9149(89)90524-9.",',
    '"R. Detrano, A. Janosi, W. Steinbrunn, M. Pfisterer, J.-J. Schmid, S. Sandhu, K. H. Guppy, "\n'
    '    "S. Lee, and V. Froelicher, “International application of a new probability algorithm for "\n'
    '    "the diagnosis of coronary artery disease,” American Journal of Cardiology, vol. 64, "\n'
    '    "no. 5, pp. 304–310, 1989.",')

# ---- 2. McNemar: sửa DOI ----
rep('"doi: 10.1007/BF02295996.",', '"doi: 10.1007/BF02289263.",')

# ---- 3. Guo: thêm PMLR volume ----
rep('"networks,” in Proc. 34th International Conference on Machine Learning, 2017, "\n'
    '    "pp. 1321–1330.",',
    '"networks,” in Proc. 34th International Conference on Machine Learning, PMLR vol. 70, "\n'
    '    "2017, pp. 1321–1330.",')

# ---- 4. "bảy chỉ số" vs 8 dòng bảng: nói rõ ECE là chỉ số riêng ----
rep('"cong ROC và điểm Brier. Ngưỡng phân loại được cố định ở 0,5. Bảng 2 trình bày công thức, "',
    '"cong ROC và điểm Brier; sai số hiệu chuẩn kỳ vọng (ECE) được dùng riêng cho phần hiệu chuẩn. "\n'
    '     "Ngưỡng phân loại được cố định ở 0,5. Bảng 2 trình bày công thức, "')

# ---- 5. Phần RPP: nêu tập dữ liệu, cỡ hiệu ứng, Holm, 5 cấu hình ----
rep('para("Vai trò của RPP được đánh giá theo ba hướng. Thứ nhất, khác biệt giữa hai nhóm bệnh nhân "\n'
    '     "được kiểm định bằng Welch t-test và kiểm định Mann–Whitney, kèm kiểm định Shapiro–Wilk để "\n'
    '     "kiểm tra phân phối. Thứ hai, tương quan giữa RPP với các biến gốc được đo bằng hệ số Pearson "\n'
    '     "và Spearman. Thứ ba, giá trị gia tăng của RPP được đánh giá bằng thực nghiệm đối chứng với "\n'
    '     "ba cấu hình: giữ đầy đủ đặc trưng, bỏ RPP, và chỉ giữ RPP thay cho trestbps cùng thalach; "\n'
    '     "mỗi cấu hình được chọn tham số và đánh giá bằng cùng một quy trình kiểm định chéo.",',
    'para("Vai trò của RPP được đánh giá trên tập huấn luyện theo ba hướng. Thứ nhất, khác biệt giữa "\n'
    '     "hai nhóm bệnh nhân được kiểm định bằng Welch t-test và kiểm định Mann–Whitney, kèm kiểm "\n'
    '     "định Shapiro–Wilk để kiểm tra phân phối; cỡ hiệu ứng được báo cáo bằng Cohen\'s d và hệ số "\n'
    '     "rank-biserial. Thứ hai, tương quan giữa RPP với các biến gốc được đo bằng hệ số Pearson và "\n'
    '     "Spearman, có hiệu chỉnh Holm cho số phép so sánh. Thứ ba, giá trị gia tăng của RPP được "\n'
    '     "đánh giá bằng thực nghiệm đối chứng với năm cấu hình: giữ đầy đủ đặc trưng, bỏ RPP, chỉ giữ "\n'
    '     "RPP thay cho trestbps cùng thalach, thay RPP bằng số hạng tương tác của hai biến đã chuẩn "\n'
    '     "hoá, và thay bằng log của tích. Mỗi cấu hình được đánh giá bằng cùng một quy trình kiểm "\n'
    '     "định chéo với tham số cố định, nhờ đó so sánh chỉ phản ánh khác biệt về đặc trưng.",')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi")
