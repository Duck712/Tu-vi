---
description: Lập và luận lá số Tử Vi — hỏi đủ ngày giờ sinh, chạy engine, viết bài luận có căn cứ
argument-hint: [tên hồ sơ hoặc "ngày giờ sinh, giới tính"]
---
Nạp skill `tuvi` và `tuvi-laso`. Thông tin: $ARGUMENTS
1. Tìm hồ sơ trong `tuvi/ho-so/`; thiếu thông tin thì hỏi (skill tuvi §1.3), tạo hồ sơ.
2. `{{PY}} .claude/tuvi-scripts/tinh.py laso … --nam-xem <năm nay>` → lưu JSON vào `tuvi/luan/`.
3. Xác nhận âm lịch + giờ sinh với người dùng, rồi luận theo 4 lớp (tuvi-laso §2), theo mẫu `tuvi/luan/_TEMPLATE.md`.
4. Có trích dẫn → `tinh.py trich --luan <file>`. Spawn agent `tuvi-kiem-tra` đối chiếu bài với JSON; sửa theo phát hiện.
5. Trong chat: tóm tắt 5–7 ý chính + đường dẫn file bài luận.
