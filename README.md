# Tử vi — trợ lý tử vi, phong thủy, tướng số cho Claude Code

Bộ skill + lệnh + agent cho Claude Code, cài vào **một thư mục làm việc** trên máy bạn, để hỏi bằng tiếng Việt:

| Việc | Lệnh |
|---|---|
| Lập & luận lá số Tử Vi Đẩu Số (trường phái Việt) | `/tuvi-laso` |
| Xem hạn năm: sao hạn, Kim Lâu, Hoang Ốc, Tam Tai, Thái Tuế, lưu niên | `/tuvi-han` |
| Phong thủy nhà: cung phi, hướng tốt/xấu, năm làm nhà | `/tuvi-nha` |
| Hợp tuổi vợ chồng / đối tác | `/tuvi-hop` |
| Xem ngày, chọn ngày cưới / khai trương / động thổ | `/tuvi-ngay` |
| Xem tướng mặt, chỉ tay (từ ảnh hoặc mô tả) | `/tuvi-tuong` |
| Việc khác, nói bằng lời thường | `/tuvi <việc>` |
| Kiểm tra cài đặt, xem hồ sơ đã có | `/tuvi-status` |

## Bốn điều luôn đúng

| | |
|---|---|
| **Máy tính, AI luận** | Âm lịch, can chi, vị trí sao, cung phi, sao hạn… luôn do script tính (`tinh.py`, engine [tuvi-mcp-server](https://github.com/nmhaaa3218/TuViMCP)), AI không tự nhẩm |
| **Không bịa** | Mỗi nhận định ghi căn cứ (sao nào, cung nào). Trích cổ thư chỉ khi câu đó có thật trong `tuvi/tri-thuc/` — máy kiểm bằng `tinh.py trich`. Bài dài có agent `tuvi-kiem-tra` soát lại với dữ liệu trước khi giao |
| **Chưa rõ thì hỏi** | Thiếu giờ sinh, nhầm âm/dương lịch, tháng nhuận, sinh ở nước ngoài… → hỏi trước khi tính |
| **Riêng tư** | Ngày giờ sinh, ảnh mặt/tay chỉ lưu trên máy (`tuvi/ho-so`, `tuvi/luan` đã loại khỏi git), chặn đăng lên mạng |

Agent không phán sống chết, không chẩn đoán bệnh, không khuyên tài chính hay chia tay dựa trên tuổi. Nội dung mang tính tham khảo văn hóa.

## Cài

### Cần có (một lần cho mỗi máy)
1. Tài khoản Claude **trả phí** (Pro / Max / Team / Enterprise).
2. **Python 3.10+** — Windows: tải ở <https://www.python.org/downloads/>, nhớ tích **Add python.exe to PATH**.
   Mac: tải bản macOS ở cùng trang. Ubuntu: `sudo apt install -y python3 python3-venv git`.
3. **Git** — Windows: <https://git-scm.com/downloads/win>. Mac: gõ `git --version`, máy hỏi thì bấm Install.
4. **Claude Code**:
   - Windows (PowerShell): `irm https://claude.ai/install.ps1 | iex`
   - Mac / Ubuntu: `curl -fsSL https://claude.ai/install.sh | bash`

   Mở cửa sổ lệnh mới, gõ `claude` để đăng nhập một lần, rồi `/exit`.

Đã cài `qa-agent` thì máy đã đủ 4 thứ trên — bỏ qua phần này.

### Tải bộ cài (một lần)

| Máy | Lệnh |
|---|---|
| Windows (PowerShell) | `git clone https://github.com/<tài-khoản>/tu-vi $HOME\Documents\GitHub\tu-vi` |
| Mac / Ubuntu | `git clone https://github.com/<tài-khoản>/tu-vi ~/Documents/GitHub/tu-vi` |

(Hoặc dùng GitHub Desktop: **File → Clone repository → URL**.)

### Cài vào thư mục làm việc

| Máy | Lệnh |
|---|---|
| Windows | `python $HOME\Documents\GitHub\tu-vi\install.py $HOME\Documents\TuVi --name "Tử vi nhà tôi"` |
| Mac / Ubuntu | `python3 ~/Documents/GitHub/tu-vi/install.py ~/Documents/TuVi --name "Tử vi nhà tôi"` |

Bộ cài tự tạo thư mục, cài engine vào môi trường Python riêng (`.tuvi-venv`, 1–2 phút), chép agent vào `.claude/`,
khai MCP `tuvi` và tạo thư mục `tuvi/`. Thấy các dòng `✓` và mục **Xong. Tiếp theo** là được.

### Mở và dùng

| Máy | Lệnh |
|---|---|
| Windows | `cd $HOME\Documents\TuVi; claude` |
| Mac / Ubuntu | `cd ~/Documents/TuVi && claude` |

Lần đầu Claude hỏi **tin cậy thư mục** và **bật MCP `tuvi`** → chọn đồng ý cả hai. Gõ `/tuvi-status` để kiểm tra, rồi thử:

```text
/tuvi-laso Nguyễn Văn A, sinh 10/6/1995 dương lịch, 14:30, nam
/tuvi-han nguyen-van-a 2027
/tuvi-nha nguyen-van-a nhà hướng Đông Nam, định làm nhà 2027 hoặc 2028
/tuvi-hop 10/6/1995 nam và 2/3/1997 nữ
/tuvi-ngay khai trương tháng 2/2027, chủ là nguyen-van-a
/tuvi giải thích Hóa Kỵ ở cung Tài bạch
```

## Thư mục làm việc sau khi cài

```
TuVi/
├── .claude/            agent (skills, lệnh, agent soát bài, script tinh.py) — bộ cài quản lý
├── .tuvi-venv/         Python + engine tuvi-mcp-server — bộ cài quản lý
├── .mcp.json           khai MCP tuvi
├── CLAUDE.md
└── tuvi/               DỮ LIỆU CỦA BẠN — cập nhật không bao giờ ghi đè
    ├── CAU-HINH.md     trường phái, giọng văn, độ dài bài — sửa tùy ý
    ├── LESSONS.md      điều bạn đã sửa lưng agent, tự nạp mỗi phiên
    ├── ho-so/          hồ sơ từng người (ngày giờ sinh…)
    ├── luan/           bài luận + dữ liệu JSON gốc
    └── tri-thuc/       bỏ cổ thư .txt/.md vào để agent trích dẫn có kiểm
```

**Kho cổ thư:** bỏ file `.txt` (UTF-8) vào `tuvi/tri-thuc/` — vd Cốt Tủy Phú, Tử Vi Đẩu Số Toàn Thư, Ma Y Thần Tướng.
Agent chỉ trích câu có thật trong các file này; không có thì ghi "kiến thức phổ biến, chưa trích nguồn".

**Theo trường phái riêng:** ghi vào `tuvi/CAU-HINH.md §Trường phái`; luận sai thì nói thẳng với agent, nó ghi vào `LESSONS.md`.

## Nhận bản mới

```bash
git -C ~/Documents/GitHub/tu-vi pull
python3 ~/Documents/GitHub/tu-vi/install.py ~/Documents/TuVi --update
```
(Windows: thay `python3` bằng `python`, đường dẫn dạng `$HOME\Documents\…`.) Dữ liệu trong `tuvi/` giữ nguyên.

## Gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| `python` mở Microsoft Store (Windows) | Cài lại Python, tích **Add python.exe to PATH**, mở PowerShell mới |
| `No module named venv` / `ensurepip` (Ubuntu) | `sudo apt install -y python3-venv` rồi chạy lại install.py |
| Cài engine lỗi | Kiểm tra mạng, chạy lại lệnh cài (an toàn khi chạy lại) |
| `/tuvi-status` báo `CHƯA CÀI` hoặc không thấy lệnh | Đang mở nhầm thư mục, hoặc chưa đồng ý tin cậy thư mục → mở đúng thư mục `TuVi`, mở lại `claude` |
| Đã chuyển thư mục `TuVi` sang chỗ khác | Chạy lại `install.py <chỗ mới> --update` (đường dẫn Python được ghi tuyệt đối) |

## Dành cho người phát triển

- Kiểm tra: `<TuVi>/.tuvi-venv/bin/python tests/selftest.py` (Windows: `.tuvi-venv\Scripts\python.exe`) — đối chiếu nạp âm
  60 hoa giáp với engine, cung phi, Bát trạch, Hoang Ốc, sao hạn, CLI, cài/cập nhật, kiểm trích dẫn.
- Công thức hạn/cung phi/hợp tuổi nằm ở `kit/.claude/tuvi-scripts/tinh.py`; lá số, xem ngày, lịch dùng
  [tuvi-mcp-server](https://pypi.org/project/tuvi-mcp-server/) (Apache-2.0, engine gốc từ lasotuvi — MIT).
- Cấu trúc học theo [qa-agent](https://github.com/Duck712/qa-agent): bộ cài một lần, `install.py` chép `kit/` vào từng thư mục,
  `--update` không đụng dữ liệu người dùng.
