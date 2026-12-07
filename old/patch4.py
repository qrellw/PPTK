"""Áp phản biện vòng 4: đơn vị RPP, trung tính hoá từ ngữ, dời hạn chế sang Bàn luận."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:80]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- I. gộp câu cụt + sửa câu mơ hồ ----------
rep('para("Phát hiện sớm bệnh mạch vành ảnh hưởng trực tiếp đến hiệu quả điều trị. Các phương pháp "\n'
    '     "chẩn đoán hiện hành vẫn còn nhiều hạn chế. Chụp mạch vành, siêu âm tim gắng sức, chụp cắt "',
    'para("Phát hiện sớm bệnh mạch vành ảnh hưởng trực tiếp đến hiệu quả điều trị, nhưng các phương "\n'
    '     "pháp chẩn đoán hiện hành vẫn còn nhiều hạn chế. Chụp mạch vành, siêu âm tim gắng sức, chụp cắt "')

rep('"có nguồn lực hạn chế [4]. Tại các nước đang phát triển, thiếu thiết bị chẩn đoán và thiếu "\n'
    '     "bác sĩ chuyên khoa làm việc chẩn đoán trở nên khó khăn hơn [3], [5]. Bệnh mạch vành ở giai "',
    '"có nguồn lực hạn chế [4]. Tại các nước đang phát triển, việc thiếu thiết bị chẩn đoán và thiếu "\n'
    '     "bác sĩ chuyên khoa khiến việc chẩn đoán trở nên khó khăn hơn [3], [5]. Bệnh mạch vành ở giai "')

# ---------- I. dự báo 23,6 triệu: gắn đúng nguồn ----------
rep('"Con số này được dự báo vượt 23,6 triệu ca vào năm 2030 nếu các yếu tố nguy cơ không được "\n'
    '     "kiểm soát [2].',
    '"Theo dự báo được nêu trong [2], con số này có thể vượt 23,6 triệu ca vào năm 2030 nếu các yếu "\n'
    '     "tố nguy cơ không được kiểm soát.')

# ---------- I. "đã được chứng minh" -> "đã được báo cáo" + đơn vị ngưỡng 10,8 ----------
rep('"ánh mức tiêu thụ oxy của cơ tim và đã được chứng minh có giá trị tiên lượng trên nhóm bệnh "\n'
    '     "nhân hội chứng vành cấp. Trong một nghiên cứu trên 1.301 bệnh nhân được can thiệp PCI, nhóm "\n'
    '     "có RPP vượt ngưỡng 10,8 chịu odds tử vong nội viện cao gấp 4,33 lần so với nhóm thấp nhất "',
    '"ánh mức tiêu thụ oxy của cơ tim và đã được báo cáo có giá trị tiên lượng trên nhóm bệnh nhân "\n'
    '     "hội chứng vành cấp. Trong một nghiên cứu trên 1.301 bệnh nhân được can thiệp PCI, nhóm có "\n'
    '     "RPP vượt ngưỡng 10,8 (đơn vị ×10³ mmHg·nhịp/phút) chịu odds tử vong nội viện cao gấp 4,33 "\n'
    '     "lần so với nhóm thấp nhất "')

# ---------- II.B3: bỏ câu "ảnh hưởng nhỏ" (dời sang Bàn luận) ----------
rep('"hợp lệ gần nhất. Bộ nội suy chạy trên dữ liệu chưa chuẩn hoá nên khoảng cách giữa các bản ghi "\n'
    '     "chịu ảnh hưởng của những biến có thang đo lớn như chol và thalach; với chỉ sáu ô khuyết, "\n'
    '     "ảnh hưởng của yếu tố này được xem là nhỏ.",',
    '"hợp lệ gần nhất.",')

# ---------- II.B4: bỏ "drop_first" ----------
rep('para("4) Xây dựng đặc trưng: chỉ số RPP được tạo trước tiên từ dữ liệu đã nội suy (xem mục C), "\n'
    '     "sau đó bốn biến phân loại cp, restecg, slope và thal được mã hoá one-hot với drop_first; "',
    'para("4) Xây dựng đặc trưng: chỉ số RPP được tạo trước tiên từ dữ liệu đã nội suy (xem mục C), "\n'
    '     "sau đó bốn biến phân loại cp, restecg, slope và thal được mã hoá one-hot, bỏ một mức tham "\n'
    '     "chiếu cho mỗi biến; "')

# ---------- II.C: "Cần phân biệt hai cách đo" -> trung tính ----------
rep('"Cần phân biệt hai cách đo. Nghiên cứu [10] tính RPP từ nhịp tim và huyết áp đo cùng thời "',
    '"Tài liệu dùng hai cách đo. Nghiên cứu [10] tính RPP từ nhịp tim và huyết áp đo cùng thời "')

# ---------- II.D: bỏ câu depth-1 (dời sang Bàn luận) ----------
rep('"phần dư của các cây trước [13]. Khi độ sâu bằng 1, mỗi cây chỉ là một ngưỡng đơn, nên mô "\n'
    '     "hình trở thành tổng của các ngưỡng và không chứa số hạng tương tác giữa các biến. Vì tập huấn luyện có 131 bản ghi không bệnh và 111 bản ghi có "',
    '"phần dư của các cây trước [13]. Vì tập huấn luyện có 131 bản ghi không bệnh và 111 bản ghi có "')

# ---------- II.E: bỏ câu công suất thấp (dời sang Bàn luận) ----------
rep('"từng chỉ số cũng được ước lượng bằng bootstrap có cặp để kiểm tra khoảng tin cậy có chứa 0. "\n'
    '     "Với 61 bản ghi kiểm tra, cả ba phép kiểm định đều có công suất thấp.",',
    '"từng chỉ số cũng được ước lượng bằng bootstrap có cặp để kiểm tra khoảng tin cậy có chứa 0.",')

# ---------- II.E: ECE nêu rõ cách chia khoảng ----------
rep('"(ECE) [16] với 5 khoảng phân vị và đường cong hiệu chuẩn trên tập kiểm tra. Trong công thức ECE "',
    '"(ECE) [16] với 5 khoảng chia theo phân vị và đường cong hiệu chuẩn trên tập kiểm tra; cần lưu ý "\n'
    '     "Guo và cộng sự dùng khoảng chia đều, nên giá trị ECE ở đây không so sánh trực tiếp với kết "\n'
    '     "quả của họ. Trong công thức ECE "')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi")
