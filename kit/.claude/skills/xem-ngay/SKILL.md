---
name: xem-ngay
description: >
  Xem và chọn ngày giờ tốt theo lịch Việt: hoàng đạo/hắc đạo, 12 trực, nhị thập bát tú, giờ hoàng đạo, hướng xuất hành,
  đối chiếu tuổi người làm việc. Nạp khi người dùng hỏi một ngày có tốt không, hoặc nhờ chọn ngày cưới, khai trương, động thổ,
  nhập trạch, ký hợp đồng, xuất hành.
---

# xem-ngay — chọn ngày giờ

Luật chung ở skill `tuvi`.

## 1. Hỏi
Việc gì · khoảng thời gian (từ – đến, tối đa 93 ngày mỗi lần chạy) · tuổi người chủ việc (ngày sinh + giới) ·
ràng buộc thực tế (chỉ cuối tuần, tránh ngày lễ, giờ hành chính…).

## 2. Làm
1. `tinh.py ngay --tu … --den … --chi-hoang-dao` → danh sách ngày hoàng đạo kèm trực, sao 28.
2. Lọc theo việc bằng **lời khuyên trực** có sẵn trong đầu ra (`tinh.py ngay --ngay <d>` cho chi tiết từng ngày ứng viên).
   Trực nào hợp việc nào: chỉ dùng câu `loi_khuyen` engine trả về; ngoài đó là kiến thức chung → ghi rõ.
3. Đối chiếu tuổi: chi ngày **xung** chi năm sinh người chủ việc (cách 6) → loại hoặc đánh dấu "xung tuổi".
   Tính chi năm sinh bằng `tinh.py han` (trường `tuoi_can_chi`), không nhẩm.
4. Kết quả: bảng 3–5 ngày ứng viên tốt nhất | dương | âm | can chi | hoàng đạo | trực | xung tuổi? | giờ hoàng đạo gợi ý (từ `gio_hoang_dao`).
   Cưới hỏi: nhắc kiểm thêm Kim Lâu năm của cô dâu (`tinh.py han`).
5. Nói rõ: không có ngày "hoàn hảo"; ưu tiên ngày thuận cho mọi người tham dự.
