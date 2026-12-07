"""Phản biện vòng 5 — phần 3: Thảo luận và Hạn chế."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")
n = 0

def rep(old, new):
    global s, n
    assert s.count(old) == 1, f"KHONG KHOP ({s.count(old)}): {old[:90]!r}"
    s = s.replace(old, new)
    n += 1

# ---------- I.1 ----------
rep('para("Kết quả chính của nghiên cứu là không có mô hình nào vượt trội. Ba phép kiểm định trên cùng "\n'
    '     "tập kiểm tra đều không bác bỏ giả thuyết không, và kiểm định chéo lồng cho hai giá trị "\n'
    '     "ROC-AUC chênh nhau 0,0008. Độ nhạy bằng nhau ở 89,29% là điểm đáng chú ý về mặt lâm sàng: "\n'
    '     "hai mô hình bỏ sót đúng cùng ba bản ghi, nên lựa chọn giữa chúng không làm thay đổi số ca "\n'
    '     "bệnh bị bỏ sót.",',
    'para("Kết quả chính của nghiên cứu là không phát hiện mô hình nào vượt trội. Ba phép kiểm định "\n'
    '     "trên cùng tập kiểm tra đều không bác bỏ giả thuyết không, và kiểm định chéo lồng cho hai giá "\n'
    '     "trị ROC-AUC chênh nhau 0,0008. Hai mô hình có cùng độ nhạy 89,29% vì cùng bỏ sót ba bản ghi, "\n'
    '     "nên lựa chọn giữa chúng không làm thay đổi số ca bệnh bị bỏ sót. Tuy vậy, cận dưới của khoảng "\n'
    '     "tin cậy cho độ nhạy là 78,57%, nên độ nhạy thực tế có thể thấp hơn đáng kể so với giá trị "\n'
    '     "điểm.",')

# ---------- I.2: thêm số theo từng độ sâu ----------
rep('para("Việc XGBoost không vượt Hồi quy Logistic có thể giải thích từ cấu hình được chọn. Với độ sâu "\n'
    '     "1, mỗi cây chỉ là một ngưỡng đơn, nên mô hình trở thành tổng của các ngưỡng và không chứa số "\n'
    '     "hạng tương tác giữa các biến. Các lưới sâu hơn đều cho kết quả thấp hơn, gợi ý rằng với 242 "\n'
    '     "bản ghi huấn luyện, dữ liệu chưa đủ tín hiệu tương tác để mô hình cây phức tạp hơn có lợi. "\n'
    '     "Kết quả này phù hợp với các nghiên cứu trên cùng bộ dữ liệu gốc, nơi độ chính xác thường nằm "\n'
    '     "trong khoảng 76–90% [7], [8].",',
    'para("Việc XGBoost không vượt Hồi quy Logistic có thể giải thích từ cấu hình được chọn. Với độ sâu "\n'
    '     "1, mỗi cây chỉ là một ngưỡng đơn, nên mô hình trở thành tổng của các ngưỡng và không chứa số "\n'
    '     "hạng tương tác giữa các biến. ROC-AUC chéo tốt nhất theo từng độ sâu là 0,8995 với độ sâu 1, "\n'
    '     "0,8934 với độ sâu 2 và 0,8785 với độ sâu 3, tức càng tăng độ sâu càng giảm. Điều này gợi ý "\n'
    '     "rằng với 242 bản ghi huấn luyện, dữ liệu chưa đủ tín hiệu tương tác để mô hình cây phức tạp "\n'
    '     "hơn có lợi. Kết quả này phù hợp với các nghiên cứu trên cùng bộ dữ liệu gốc, nơi độ chính xác "\n'
    '     "thường nằm trong khoảng 76–90% [7], [8].",')

# ---------- I.3: bỏ "phù hợp với VIF" và khẳng định không có bằng chứng ----------
rep('para("Đối với RPP, chỉ số này khác biệt rõ giữa hai nhóm bệnh nhân với cỡ hiệu ứng trung bình, "\n'
    '     "nhưng không mang thêm thông tin khi đã có trestbps và thalach. Điều này phù hợp với hệ số "\n'
    '     "phóng đại phương sai 111,2 và với tương quan 0,736 cùng 0,647 với hai biến gốc. Việc dùng "\n'
    '     "số hạng tương tác của hai biến đã chuẩn hoá hoặc log của tích đều không cải thiện kết quả, "\n'
    '     "nên giá trị của RPP không nằm ở dạng hàm mà ở chỗ nó gộp hai phép đo thành một biến duy nhất. "\n'
    '     "Trên XGBoost, cấu hình chỉ giữ RPP còn cao hơn cấu hình đầy đủ 0,0038, tức có thể giảm một "\n'
    '     "đặc trưng mà không mất hiệu năng.",',
    'para("Đối với RPP, chỉ số này khác biệt rõ giữa hai nhóm bệnh nhân với cỡ hiệu ứng trung bình "\n'
    '     "nhưng không mang thêm thông tin khi đã có trestbps và thalach. Hệ số phóng đại phương sai "\n'
    '     "111,2 cho thấy hệ số hồi quy của RPP bất ổn do đa cộng tuyến, đây là hệ quả của việc RPP được "\n'
    '     "định nghĩa bằng tích hai biến chứ không phải bằng chứng về lượng thông tin bổ sung. Việc thay "\n'
    '     "RPP bằng số hạng tương tác của hai biến đã chuẩn hoá hoặc bằng log của tích đều không cải "\n'
    '     "thiện kết quả. Cấu hình chỉ giữ RPP cũng không tạo ra khác biệt có ý nghĩa: hiệu số so với cấu "\n'
    '     "hình đầy đủ là −0,0036 với Hồi quy Logistic và +0,0050 với XGBoost, cả hai khoảng tin cậy đều "\n'
    '     "chứa 0. Kết luận phù hợp là không phát hiện đóng góp bổ sung của RPP, và việc bỏ nó đi không "\n'
    '     "làm giảm hiệu năng.",')

# ---------- I.4: hướng RPP ngược với [10] ----------
rep('para("Kết quả này cần được đọc trong bối cảnh hai nghiên cứu tham chiếu. Nghiên cứu [10] đo RPP "\n'
    '     "trên bệnh nhân hội chứng vành cấp tại thời điểm nhập viện và xem RPP là yếu tố tiên lượng tử "\n'
    '     "vong; nghiên cứu [11] dùng RPP cực đại trong một mô hình phân tầng nguy cơ tập luyện gồm 46 "\n'
    '     "biến. Cả hai đặt RPP trong một bối cảnh lâm sàng khác với bài toán sàng lọc trên dữ liệu "\n'
    '     "Cleveland, nên việc RPP không bổ sung thông tin ở đây không mâu thuẫn với các kết quả đó.",',
    'para("Chiều của kết quả này ngược với nghiên cứu [10]: ở đây nhóm có bệnh có RPP thấp hơn, còn "\n'
    '     "[10] báo cáo RPP cao đi cùng tử vong cao. Khác biệt có thể do bối cảnh đo. Nghiên cứu [10] "\n'
    '     "đo RPP lúc nhập viện trên bệnh nhân hội chứng vành cấp, nơi RPP cao phản ánh đáp ứng giao cảm "\n'
    '     "và mức độ nặng của đợt cấp. Trong dữ liệu Cleveland, RPP lại kéo theo thalach, và nhóm có "\n'
    '     "bệnh là nhóm có nhịp tim tối đa thấp hơn. Bằng chứng đơn biến phù hợp với giải thích này: "\n'
    '     "ROC-AUC đơn biến của thalach là 0,7373 (Cohen\'s d = −0,889), cao hơn nhiều so với RPP "\n'
    '     "(0,6407; −0,446) và trestbps (0,5724; +0,273). Nói cách khác, phần lớn tín hiệu của RPP đến "\n'
    '     "từ thalach, và RPP chỉ là một cách gộp hai phép đo. Nghiên cứu [11] dùng RPP cực đại trong mô "\n'
    '     "hình gồm 46 biến ở bối cảnh tập luyện, cũng khác với bài toán trên dữ liệu Cleveland.",')

# ---------- I.5: hạn chế mở rộng ----------
rep('para("Nghiên cứu có bốn hạn chế. Thứ nhất, RPP trong báo cáo là một xấp xỉ vì huyết áp được đo "\n'
    '     "lúc nghỉ còn nhịp tim là giá trị tối đa khi gắng sức, hai đại lượng không cùng trạng thái "\n'
    '     "sinh lý. Thứ hai, bộ nội suy chạy trên dữ liệu chưa chuẩn hoá nên khoảng cách giữa các bản "\n'
    '     "ghi chịu ảnh hưởng của các biến có thang đo lớn; phân tích độ nhạy cho thấy ảnh hưởng này "\n'
    '     "không vượt quá 0,011 ROC-AUC. Thứ ba, tập kiểm tra chỉ có 61 bản ghi, nên công suất của cả "\n'
    '     "ba phép kiểm định đều thấp và kết quả chỉ nên đọc là không phát hiện khác biệt, không phải "\n'
    '     "hai mô hình tương đương. Thứ tư, XGBoost dùng trọng số lớp nên độ hiệu chuẩn của hai mô hình "\n'
    '     "không so sánh trực tiếp được.",',
    'para("Nghiên cứu có sáu hạn chế. Thứ nhất, kết quả chỉ dựa trên một lần chia tập với 61 bản ghi "\n'
    '     "kiểm tra và ngưỡng phân loại cố định 0,5; một lần chia khác hoặc một ngưỡng khác có thể cho "\n'
    '     "kết luận khác. Thứ hai, bộ dữ liệu Cleveland gồm bệnh nhân được chỉ định chụp mạch vành, "\n'
    '     "không phải quần thể sàng lọc, nên kết quả không nên ngoại suy cho bối cảnh sàng lọc cộng "\n'
    '     "đồng. Thứ ba, nhãn được gộp từ năm mức thành hai lớp, và nghiên cứu chưa có kiểm chứng trên "\n'
    '     "một bộ dữ liệu độc lập. Thứ tư, RPP trong báo cáo là một xấp xỉ vì huyết áp được đo lúc nghỉ "\n'
    '     "còn nhịp tim là giá trị tối đa khi gắng sức, hai đại lượng không cùng trạng thái sinh lý. "\n'
    '     "Thứ năm, bộ nội suy chạy trên dữ liệu chưa chuẩn hoá nên khoảng cách giữa các bản ghi chịu "\n'
    '     "ảnh hưởng của các biến có thang đo lớn; phân tích độ nhạy cho thấy ảnh hưởng này không vượt "\n'
    '     "quá 0,0019 ROC-AUC. Thứ sáu, tập kiểm tra nhỏ khiến công suất của các phép kiểm định thấp, "\n'
    '     "các fold của kiểm định chéo lặp lại chồng lấn, và ECE rất nhiễu; kết quả vì vậy chỉ nên đọc "\n'
    '     "là không phát hiện khác biệt, không phải hai mô hình tương đương.",')

p.write_text(s, encoding="utf-8")
print(f"da ap {n} thay doi (phan 3)")
