"""Rút gọn mục IV."""
from pathlib import Path

p = Path("build_report.py")
s = p.read_text(encoding="utf-8")

start = s.index('heading("IV. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")')
end = s.index("# ================= TAI LIEU THAM KHAO =================")

NEW = r'''heading("IV. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")
para("Nghiên cứu xây dựng một quy trình dự đoán bệnh mạch vành trên bộ dữ liệu Cleveland gốc. Mọi "
     "phép biến đổi có ước lượng tham số chỉ được thực hiện trên tập huấn luyện và được gói trong một "
     "pipeline, nhằm giảm thiểu rò rỉ dữ liệu. Mã nguồn và dữ liệu được cung cấp kèm theo báo cáo.",
     indent_first=0.5)
para("Có ba kết quả chính. Thứ nhất, không phát hiện khác biệt về độ chính xác và ROC-AUC giữa Hồi "
     "quy Logistic và XGBoost, cả trên tập kiểm tra (McNemar p = 0,625; DeLong p = 0,378) lẫn trong "
     "kiểm định chéo lồng (chênh 0,0008). Thứ hai, RPP khác biệt giữa hai nhóm bệnh nhân (Cohen's "
     "d = −0,446) nhưng không cải thiện hiệu năng dự báo; kết quả phù hợp với việc hai thành phần của "
     "RPP tác động ngược chiều. Thứ ba, điểm Brier của Hồi quy Logistic thấp hơn (ΔBrier = −0,0240; "
     "CI 95%: −0,0462 đến −0,0015); khác biệt này chưa được hiệu chỉnh đa kiểm định, ECE không phân "
     "biệt được hai mô hình, và có thể do mức co rút xác suất của cấu hình XGBoost được chọn.",
     indent_first=0.5)
para("Kết quả cần được đọc cùng các giới hạn: một lần chia tập với 61 bản ghi kiểm tra, dữ liệu chỉ "
     "gồm bệnh nhân được chỉ định chụp mạch vành, RPP là xấp xỉ, và hai đặc trưng quan trọng nhất "
     "(thal, ca) đến từ kỹ thuật hình ảnh nên mô hình chưa phải công cụ chi phí thấp. Do công suất "
     "kiểm định thấp, không thể kết luận hai mô hình tương đương.",
     indent_first=0.5)
para("Hướng phát triển gồm: kiểm chứng trên bộ dữ liệu độc lập, đặc biệt với cấu hình không dùng đặc "
     "trưng hình ảnh; hiệu chỉnh xác suất sau huấn luyện và chọn ngưỡng theo chi phí lâm sàng; và đo "
     "RPP với huyết áp tại đỉnh gắng sức.",
     indent_first=0.5)

'''
s = s[:start] + NEW + s[end:]
p.write_text(s, encoding="utf-8")
print("da thay muc IV")
