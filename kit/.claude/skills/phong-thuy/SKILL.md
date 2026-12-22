---
name: phong-thuy
description: >
  Phong thủy nhà ở theo Bát trạch (cung phi, Đông/Tây tứ mệnh, 8 hướng Sinh Khí…Tuyệt Mệnh), tuổi làm nhà
  (Kim Lâu, Hoang Ốc, Tam Tai, mượn tuổi), màu sắc theo ngũ hành nạp âm, và xem hợp tuổi (can, chi, nạp âm, nhóm Bát trạch).
  Nạp khi người dùng hỏi hướng nhà, hướng cửa/bếp/giường/bàn làm việc, năm nào làm nhà, hợp tuổi vợ chồng hay đối tác.
---

# phong-thuy — Bát trạch, tuổi làm nhà, hợp tuổi

Luật chung ở skill `tuvi`. Số liệu luôn từ `tinh.py cung-phi`, `tinh.py han`, `tinh.py hop`.

## 1. Hỏi trước khi tính
- Năm sinh **âm lịch** của chủ nhà (người sinh tháng 1–2 dương lịch rất hay nhầm năm) → đưa ngày sinh dương cho script tự đổi.
- Ai là **chủ nhà** (thường là người trụ cột/đứng tên); vợ chồng khác nhóm Đông/Tây → nói rõ ưu tiên ai là quan niệm,
  hỏi người dùng muốn ưu tiên ai.
- Hướng nhà đo **thế nào**: đứng trong nhà nhìn ra cửa chính (cách phổ biến). Người dùng chỉ đoán hướng → khuyên đo bằng
  la bàn điện thoại, ghi độ nếu được. Nhà lệch giữa hai hướng (vd 22°–23°) → nêu cả hai.

## 2. Hướng nhà, bố trí
1. `tinh.py cung-phi --ngay … --gioi … --huong "<hướng>"` → cung phi, nhóm, 4 hướng tốt, 4 hướng xấu, hướng đang có là cung gì.
2. Hướng xấu → không phán "nhà xấu"; đưa cách bố trí phổ biến: cửa phụ, hướng bếp (tọa hung hướng cát), giường/bàn làm việc
   quay về hướng tốt. Nói rõ đây là quan niệm Bát trạch.
3. Màu/vật liệu theo ngũ hành: dùng `hanh_cung_phi` hoặc nạp âm (ghi rõ đang dùng cái nào; hai cách có thể khác nhau).

## 3. Tuổi làm nhà
1. `tinh.py han --ngay … --gioi … --nam-xem <năm dự định>` cho từng năm người dùng cân nhắc (chạy vài năm nếu họ hỏi "năm nào").
2. Trình bày bảng: năm | tuổi mụ | Kim Lâu | Hoang Ốc | Tam Tai. Phạm → nêu cách dân gian hay làm: **mượn tuổi** người khác
   (người mượn cũng phải chạy `han` để kiểm), hoặc lùi năm. Không tự quyết thay.
3. Kim Lâu xét cho cưới hỏi chủ yếu theo tuổi cô dâu — hỏi người dùng đang xét việc gì.

## 4. Hợp tuổi
1. `tinh.py hop --a <ngày>:<giới> --b <ngày>:<giới>` → nạp âm sinh/khắc, thiên can, địa chi (tam hợp, lục hợp, xung, hại), nhóm Bát trạch.
2. Trình bày từng quan hệ + ý nghĩa phổ biến. **Không** quy đổi ra điểm /10, không kết luận "không nên lấy nhau" — script cố ý
   không cho điểm vì không có thang chuẩn. Kết bằng: hợp tuổi chỉ là một yếu tố tham khảo, sự tôn trọng và giao tiếp mới quyết định.
3. Xem đối tác làm ăn: cùng công cụ, nói theo hướng "dễ bổ trợ / dễ va chạm ở điểm nào".
