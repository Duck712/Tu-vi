#!/usr/bin/env python3
"""Tự kiểm tra bộ tu-vi. Chạy bằng python có cài tuvi-mcp-server:

    <thư-mục>/.tuvi-venv/bin/python tests/selftest.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kit/.claude/tuvi-scripts"))
import tinh  # noqa: E402

ok = fail = 0


def check(name, cond, detail=""):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print(f"✗ {name} {detail}")


# 1. Nạp âm khớp engine cho đủ 60 hoa giáp (lấy ban_menh từ lá số mỗi năm 1984–2043)
from tuvi_mcp import _server  # noqa: E402

# cùng một nạp âm, chỉ khác cách phiên âm giữa các sách
BIEN_THE = {"LỘ BÀNG": "LỘ BÀN", "GIẢN HẠ": "GIÁNG HẠ", "TUYỀN TRUNG": "TRUYỀN TRUNG",
            "TÙNG BÁCH": "TÒNG BÁ", "THOA XUYẾN": "XOA XUYẾN"}

for y in range(1984, 2044):
    r = _server.generate_horoscope(day=15, month=6, year=y, hour_val="12:00", gender_val="Nam",
                                   generate_image=False, current_year=2026)
    can, chi = tinh.can_chi_nam(y)
    check(f"can chi {y}", (r["thien_ban"]["can_nam"], r["thien_ban"]["chi_nam"]) == (can, chi))
    a, b = tinh.nap_am(can, chi).upper(), r["thien_ban"]["ban_menh"].upper()
    for x, y2 in BIEN_THE.items():
        a = a.replace(x, y2)
    check(f"nạp âm {y}", a == b, f"{tinh.nap_am(can, chi)} ≠ {r['thien_ban']['ban_menh']}")

# 2. Cung phi — bảng tra phổ biến (chu kỳ 9 năm: 1986≡1995, 2003≡1994+9)
for (y, g), q in {(1994, "Nam"): "Càn", (1995, "Nam"): "Khôn", (1995, "Nữ"): "Khảm", (1990, "Nam"): "Khảm",
                   (1990, "Nữ"): "Cấn", (2000, "Nam"): "Ly", (2000, "Nữ"): "Càn", (1986, "Nam"): "Khôn",
                   (1986, "Nữ"): "Khảm", (2003, "Nam"): "Càn", (2003, "Nữ"): "Ly"}.items():
    check(f"cung phi {y} {g}", tinh.QUAI[tinh.cung_phi(y, g)] == q, tinh.QUAI[tinh.cung_phi(y, g)])

# 3. Bát trạch: mỗi quái đủ 8 hướng, không trùng; Phục Vị là hướng của chính quái
PHUC_VI = {1: "Bắc", 2: "Tây Nam", 3: "Đông", 4: "Đông Nam", 6: "Tây Bắc", 7: "Tây", 8: "Đông Bắc", 9: "Nam"}
for k, hs in tinh.BAT_TRACH.items():
    check(f"bát trạch {k}", sorted(hs) == sorted(tinh.HUONG) and hs[3] == PHUC_VI[k])

# 4. Hoang Ốc — các tuổi phạm theo bảng phổ biến (10–75)
PHAM = {12, 14, 15, 18, 21, 23, 24, 27, 29, 30, 32, 33, 36, 38, 39, 41, 42, 45, 47, 48, 50, 51, 54, 56, 57,
        60, 63, 65, 66, 69, 72, 74, 75}
for t in range(10, 76):
    c = tinh.HOANG_OC[(t // 10 - 1 + t % 10) % 6]
    check(f"hoang ốc {t}", (c in tinh.HOANG_OC_XAU) == (t in PHAM), c)

# 5. Sao hạn: La Hầu nam / Kế Đô nữ ở tuổi 10, 19, 28, 37
for t in (10, 19, 28, 37):
    check(f"sao hạn nam {t}", tinh.CUU_DIEU_NAM[(t - 1) % 9] == "La Hầu")
    check(f"sao hạn nữ {t}", tinh.CUU_DIEU_NU[(t - 1) % 9] == "Kế Đô")

# 6. CLI chạy được, ra JSON
py = sys.executable
T = ROOT / "kit/.claude/tuvi-scripts/tinh.py"
for args in (["han", "--ngay", "10/6/1995", "--gioi", "Nam", "--nam-xem", "2026"],
             ["cung-phi", "--nam-am", "1994", "--gioi", "Nam", "--huong", "Tây Bắc"],
             ["hop", "--a", "10/6/1995:Nam", "--b", "2/3/1997:Nu"],
             ["ngay", "--ngay", "22/12/2026"],
             ["laso", "--ngay", "10/6/1995", "--gio", "14:30", "--gioi", "Nam", "--gon"],
             ["lich", "--ngay", "13/5/1995", "--am"]):
    p = subprocess.run([py, str(T), *args], capture_output=True, text=True, encoding="utf-8")
    try:
        json.loads(p.stdout)
        check(f"cli {args[0]}", p.returncode == 0, p.stderr[-300:])
    except json.JSONDecodeError:
        check(f"cli {args[0]}", False, p.stdout[:200] + p.stderr[-300:])

# 7. Kiểm trích dẫn + cài vào thư mục tạm (bỏ qua pip)
with tempfile.TemporaryDirectory() as d:
    proj = Path(d) / "TuVi Thu"
    p = subprocess.run([py, str(ROOT / "install.py"), str(proj), "--name", "Thử", "--skip-pip"],
                       capture_output=True, text=True, encoding="utf-8")
    check("install", p.returncode == 0, p.stdout + p.stderr)
    for f in (".claude/skills/tuvi/SKILL.md", ".claude/tuvi-scripts/tinh.py", "tuvi/CAU-HINH.md", ".mcp.json",
              ".claude/settings.json", "CLAUDE.md", "tuvi/luan/_TEMPLATE.md"):
        check(f"có {f}", (proj / f).exists())
    left = [str(f.relative_to(proj)) for f in proj.rglob("*") if f.is_file() and "{{" in f.read_text(encoding="utf-8", errors="ignore")]
    check("không còn {{…}}", not left, str(left))
    s = json.loads((proj / ".claude/settings.json").read_text(encoding="utf-8"))
    check("hook SessionStart", len(s["hooks"]["SessionStart"]) == 1)
    # cập nhật lần 2 không nhân đôi, không ghi đè dữ liệu
    (proj / "tuvi/CAU-HINH.md").write_text("đã sửa", encoding="utf-8")
    p = subprocess.run([py, str(ROOT / "install.py"), str(proj), "--update", "--skip-pip"], capture_output=True, text=True)
    s = json.loads((proj / ".claude/settings.json").read_text(encoding="utf-8"))
    check("update giữ dữ liệu", (proj / "tuvi/CAU-HINH.md").read_text(encoding="utf-8") == "đã sửa")
    check("update không nhân đôi hook", len(s["hooks"]["SessionStart"]) == 1)
    check("update không nhân đôi quyền", len(s["permissions"]["allow"]) == len(set(s["permissions"]["allow"])))

    kho = proj / "tuvi/tri-thuc/mau.txt"
    kho.write_text("Mệnh vô chính diệu, đắc tam không nhi phú quý khả kỳ.", encoding="utf-8")
    bai = proj / "tuvi/luan/bai.md"
    bai.write_text('Trích: "đắc tam không nhi phú quý khả kỳ" (nguồn: tuvi/tri-thuc/mau.txt)\n'
                   'Trích: "câu bịa không có" (nguồn: tuvi/tri-thuc/mau.txt)\n', encoding="utf-8")
    p = subprocess.run([py, str(T), "trich", "--luan", str(bai)], capture_output=True, text=True, cwd=proj, encoding="utf-8")
    r = json.loads(p.stdout)
    check("trích: bắt câu bịa", r["khop"] == 1 and len(r["khong_khop"]) == 1 and p.returncode == 1, p.stdout)

print(f"\n{ok} đạt, {fail} lỗi")
sys.exit(1 if fail else 0)
