---
name: tuvi-laso
description: >
  Cách đọc và luận một lá số Tử Vi Đẩu Số (trường phái Việt) từ đầu ra JSON của tinh.py: thứ tự đọc, 12 cung,
  chính tinh/phụ tinh, miếu hãm, Tuần Triệt, Tứ Hóa, cách cục, đại hạn, tiểu hạn, lưu niên. Nạp khi lập lá số,
  luận một cung, xem vận hạn theo lá số, hoặc kiểm một bài luận lá số.
---

# tuvi-laso — đọc lá số

Luật chung ở skill `tuvi` (nạp trước). Ở đây chỉ là **cách đọc**.

## 1. Chuẩn bị
1. Đủ: ngày sinh + lịch (âm/dương) + tháng nhuận (nếu âm) + giờ sinh + giới tính + múi giờ nơi sinh + năm xem.
2. Chạy `tinh.py laso … --nam-xem <năm>`, lưu JSON. Kiểm `thien_ban.ngay_am`, `gio_sinh` với người dùng một câu
   ("Mình tính ra âm lịch 13/5 Ất Hợi, giờ Mùi — đúng không?") trước khi luận dài.
3. Sinh sau 23:00 → engine xử lý "Tý muộn"; nói cho người dùng biết lá số đang tính theo ngày nào.

## 2. Thứ tự đọc (4 lớp)
1. **Tổng quan thiên bàn**: Âm Dương thuận/nghịch lý, Bản Mệnh (nạp âm) – Cục sinh/khắc (`sinh_khac`), Mệnh chủ, Thân chủ,
   cung Thân cư ở đâu (`cung_than: true`), Lai nhân cung.
2. **Mệnh – Thân – Phúc**: chính tinh tại Mệnh (kèm miếu/vượng/đắc/hãm), Tuần/Triệt, phụ tinh đi kèm; xét **tam phương
   tứ chính** (Mệnh + Tài + Quan + Di — dùng `quan_he_hinh_hoc.tam_hop` và `xung_chieu`). Mệnh vô chính diệu → mượn
   sao cung xung chiếu, nói rõ là mượn.
3. **Các cung còn lại** theo việc người dùng hỏi (Tài, Quan, Phu thê, Tử tức, Tật ách, Điền trạch…). Không cần luận đủ
   12 cung nếu người dùng chỉ hỏi một việc.
4. **Thời vận**: đại hạn hiện tại (cung có `dai_han` ≤ tuổi < `dai_han`+10), tiểu hạn năm xem, lưu niên (`van-han`).

## 3. Quy tắc đọc sao
- Chính tinh quyết định tính chất cung; phụ tinh điều chỉnh mức độ. Miếu/vượng phát huy tốt, hãm thì xấu hoặc
  "tốt có điều kiện" — nói cả hai mặt.
- **Tuần, Triệt**: làm giảm lực (sao tốt kém tốt, sao xấu bớt xấu); Triệt nặng hơn về tiền vận, Tuần ảnh hưởng dài.
  Chỉ nói là "theo cách hiểu phổ biến" và để phái khác ở `CAU-HINH.md` ghi đè.
- **Tứ Hóa** (Lộc, Quyền, Khoa, Kỵ): xem Hóa nằm cung nào, chiếu về đâu. Hóa Kỵ ở Mệnh/Tật/Tài nói thận trọng, không phán.
- **Cách cục**: chỉ nêu cách cục có trong `cach_cuc` của JSON (engine đã nhận diện), hoặc tự nhận diện nhưng ghi rõ
  điều kiện cụ thể trên lá số (sao nào, cung nào). Không gán cách cục khi thiếu điều kiện.
- Mâu thuẫn giữa các tín hiệu (sao tốt + Tuần + Hóa Kỵ) → trình bày cả hai, nêu cái nào nặng hơn **theo căn cứ nào**.

## 4. Mẫu một đoạn luận

> **Cung Quan lộc (Mão)** — Thiên Đồng (Hãm), Thiên Lương (Miếu), Hóa Quyền; Tuần.
> Căn cứ: `dia_ban[cung_so=4]`. Lương miếu + Hóa Quyền thường được hiểu là có uy tín trong nghề cần sự cẩn trọng,
> chuyên môn; Đồng hãm và Tuần khiến giai đoạn đầu dễ chậm, hay đổi việc. Xu hướng: hợp nghề kỹ thuật, kiểm định,
> tư vấn; nên tích lũy chuyên môn lâu dài thay vì nhảy việc nhiều.

## 5. Vận hạn
- Hạn năm theo tuổi (sao hạn, Kim Lâu, Tam Tai…): `tinh.py han` — **không** phải từ lá số; ghi rõ hai nguồn khác nhau.
- Lưu niên theo lá số: `tinh.py van-han --nam-xem … --thang-xem …`; đọc lưu Thái Tuế, lưu Lộc Tồn, Kình Đà, Hóa Kỵ lưu
  rơi vào cung nào so với cung gốc.
- Nói theo quý/tháng chỉ khi đã chạy `--thang-xem` cho tháng đó.
