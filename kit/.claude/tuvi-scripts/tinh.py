#!/usr/bin/env python3
"""tinh.py — lớp tính toán TẤT ĐỊNH của tuvi-agent.

Mọi con số, can chi, vị trí sao, cung phi, sao hạn... phải lấy từ đây (hoặc MCP `tuvi`),
không để mô hình tự nhẩm. Đầu ra luôn là JSON (UTF-8) để agent trích lại nguyên văn.

Lệnh:
  laso      Lập lá số Tử Vi (engine tuvi-mcp-server, trường phái Việt)
  van-han   Lưu niên / lưu nguyệt cho một lá số
  han       Tuổi mụ, sao hạn (Cửu diệu), Kim Lâu, Hoang Ốc, Tam Tai, Thái Tuế
  cung-phi  Cung phi Bát trạch, Đông/Tây tứ mệnh, 8 hướng (+ chấm một hướng nhà)
  hop       Quan hệ can chi + nạp âm giữa hai người (không chấm điểm)
  ngay      Thông tin một ngày, hoặc liệt kê một khoảng ngày (hoàng đạo, trực, giờ tốt)
  lich      Đổi dương ↔ âm lịch (múi giờ VN mặc định)
  trich     Kiểm câu trích cổ thư có thật trong tuvi/tri-thuc/ không
  status    Tình trạng thư mục làm việc

Ví dụ:
  python tinh.py laso --ngay 10/6/1995 --gio 14:30 --gioi Nam --nam-xem 2026
  python tinh.py han --ngay 10/6/1995 --gioi Nu --nam-xem 2027
  python tinh.py cung-phi --ngay 10/6/1995 --gioi Nam --huong "Đông Nam"
  python tinh.py hop --a 10/6/1995:Nam --b 2/3/1997:Nu
  python tinh.py ngay --tu 1/1/2027 --den 31/1/2027 --chi-hoang-dao
  python tinh.py trich --luan tuvi/luan/2026-12-22-mau.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
HANH_CAN = ["Mộc", "Mộc", "Hỏa", "Hỏa", "Thổ", "Thổ", "Kim", "Kim", "Thủy", "Thủy"]
HANH_CHI = ["Thủy", "Thổ", "Mộc", "Mộc", "Thổ", "Hỏa", "Hỏa", "Thổ", "Kim", "Kim", "Thổ", "Thủy"]

# Nạp âm 60 hoa giáp — mỗi cặp (can chi chẵn, lẻ) dùng chung một nạp âm.
NAP_AM = [
    "Hải Trung Kim", "Lư Trung Hỏa", "Đại Lâm Mộc", "Lộ Bàng Thổ", "Kiếm Phong Kim",
    "Sơn Đầu Hỏa", "Giản Hạ Thủy", "Thành Đầu Thổ", "Bạch Lạp Kim", "Dương Liễu Mộc",
    "Tuyền Trung Thủy", "Ốc Thượng Thổ", "Tích Lịch Hỏa", "Tùng Bách Mộc", "Trường Lưu Thủy",
    "Sa Trung Kim", "Sơn Hạ Hỏa", "Bình Địa Mộc", "Bích Thượng Thổ", "Kim Bạch Kim",
    "Phú Đăng Hỏa", "Thiên Hà Thủy", "Đại Trạch Thổ", "Thoa Xuyến Kim", "Tang Đố Mộc",
    "Đại Khê Thủy", "Sa Trung Thổ", "Thiên Thượng Hỏa", "Thạch Lựu Mộc", "Đại Hải Thủy",
]

SINH = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
KHAC = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}

QUAI = {1: "Khảm", 2: "Khôn", 3: "Chấn", 4: "Tốn", 6: "Càn", 7: "Đoài", 8: "Cấn", 9: "Ly"}
HANH_QUAI = {1: "Thủy", 2: "Thổ", 3: "Mộc", 4: "Mộc", 6: "Kim", 7: "Kim", 8: "Thổ", 9: "Hỏa"}
DONG_TU = {1, 3, 4, 9}
HUONG = ["Bắc", "Đông Bắc", "Đông", "Đông Nam", "Nam", "Tây Nam", "Tây", "Tây Bắc"]
# Bát trạch: thứ tự Sinh Khí, Thiên Y, Diên Niên, Phục Vị, Họa Hại, Lục Sát, Ngũ Quỷ, Tuyệt Mệnh
BAT_TRACH_TEN = ["Sinh Khí", "Thiên Y", "Diên Niên", "Phục Vị", "Họa Hại", "Lục Sát", "Ngũ Quỷ", "Tuyệt Mệnh"]
BAT_TRACH = {
    1: ["Đông Nam", "Đông", "Nam", "Bắc", "Tây", "Tây Bắc", "Đông Bắc", "Tây Nam"],
    2: ["Đông Bắc", "Tây", "Tây Bắc", "Tây Nam", "Đông", "Nam", "Đông Nam", "Bắc"],
    3: ["Nam", "Bắc", "Đông Nam", "Đông", "Tây Nam", "Đông Bắc", "Tây Bắc", "Tây"],
    4: ["Bắc", "Nam", "Đông", "Đông Nam", "Tây Bắc", "Tây", "Tây Nam", "Đông Bắc"],
    6: ["Tây", "Đông Bắc", "Tây Nam", "Tây Bắc", "Đông Nam", "Bắc", "Đông", "Nam"],
    7: ["Tây Bắc", "Tây Nam", "Đông Bắc", "Tây", "Bắc", "Đông Nam", "Nam", "Đông"],
    8: ["Tây Nam", "Tây Bắc", "Tây", "Đông Bắc", "Nam", "Đông", "Bắc", "Đông Nam"],
    9: ["Đông", "Đông Nam", "Bắc", "Nam", "Đông Bắc", "Tây Nam", "Tây", "Tây Bắc"],
}

CUU_DIEU_NAM = ["La Hầu", "Thổ Tú", "Thủy Diệu", "Thái Bạch", "Thái Dương", "Vân Hớn", "Kế Đô", "Thái Âm", "Mộc Đức"]
CUU_DIEU_NU = ["Kế Đô", "Vân Hớn", "Mộc Đức", "Thái Âm", "Thổ Tú", "La Hầu", "Thái Dương", "Thái Bạch", "Thủy Diệu"]
LOAI_SAO_HAN = {  # phân loại phổ biến trong sách lịch Việt
    "La Hầu": "xấu", "Kế Đô": "xấu", "Thái Bạch": "xấu",
    "Thổ Tú": "trung bình", "Vân Hớn": "trung bình", "Thủy Diệu": "trung bình",
    "Thái Dương": "tốt", "Thái Âm": "tốt", "Mộc Đức": "tốt",
}
KIM_LAU = {1: "Kim Lâu Thân (hại bản thân)", 3: "Kim Lâu Thê (hại vợ)", 6: "Kim Lâu Tử (hại con)", 8: "Kim Lâu Lục Súc (hại vật nuôi / kinh tế)"}
HOANG_OC = ["Nhất Cát", "Nhì Nghi", "Tam Địa Sát", "Tứ Tấn Tài", "Ngũ Thọ Tử", "Lục Hoang Ốc"]
HOANG_OC_XAU = {"Tam Địa Sát", "Ngũ Thọ Tử", "Lục Hoang Ốc"}
TAM_HOP = [{"Thân", "Tý", "Thìn"}, {"Dần", "Ngọ", "Tuất"}, {"Hợi", "Mão", "Mùi"}, {"Tỵ", "Dậu", "Sửu"}]
TAM_TAI = {"Thân": ["Dần", "Mão", "Thìn"], "Dần": ["Thân", "Dậu", "Tuất"],
           "Hợi": ["Tỵ", "Ngọ", "Mùi"], "Tỵ": ["Hợi", "Tý", "Sửu"]}
LUC_HOP = [{"Tý", "Sửu"}, {"Dần", "Hợi"}, {"Mão", "Tuất"}, {"Thìn", "Dậu"}, {"Tỵ", "Thân"}, {"Ngọ", "Mùi"}]
LUC_HAI = [{"Tý", "Mùi"}, {"Sửu", "Ngọ"}, {"Dần", "Tỵ"}, {"Mão", "Thìn"}, {"Thân", "Hợi"}, {"Dậu", "Tuất"}]
TU_HANH_XUNG = [{"Tý", "Ngọ", "Mão", "Dậu"}, {"Thìn", "Tuất", "Sửu", "Mùi"}, {"Dần", "Thân", "Tỵ", "Hợi"}]
CAN_HOP = [{"Giáp", "Kỷ"}, {"Ất", "Canh"}, {"Bính", "Tân"}, {"Đinh", "Nhâm"}, {"Mậu", "Quý"}]


def nguon_tinh(phan: str) -> str:
    return f"tinh.py {phan} (công thức tất định, xem skill tuvi §Nguồn công thức)"


# ---------------------------------------------------------------- tiện ích
def loi(msg: str, **kw) -> None:
    print(json.dumps({"loi": msg, **kw}, ensure_ascii=False, indent=2))
    sys.exit(2)


def doc_ngay(s: str) -> tuple[int, int, int]:
    m = re.fullmatch(r"\s*(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})\s*", s or "")
    if not m:
        loi(f"Ngày '{s}' không đúng dạng dd/mm/yyyy")
    d, mo, y = map(int, m.groups())
    return d, mo, y


def can_chi_nam(y: int) -> tuple[str, str]:
    return CAN[(y - 4) % 10], CHI[(y - 4) % 12]


def nap_am(can: str, chi: str) -> str:
    i, j = CAN.index(can), CHI.index(chi)
    # chỉ số trong vòng 60 hoa giáp
    k = next(n for n in range(60) if n % 10 == i and n % 12 == j)
    return NAP_AM[k // 2]


def hanh_nap_am(ten: str) -> str:
    return ten.split()[-1]


def quan_he_hanh(a: str, b: str) -> str:
    if a == b:
        return f"{a} hòa {b} (bình hòa)"
    if SINH[a] == b:
        return f"{a} sinh {b}"
    if SINH[b] == a:
        return f"{b} sinh {a}"
    if KHAC[a] == b:
        return f"{a} khắc {b}"
    return f"{b} khắc {a}"


def gioi_tinh(s: str) -> str:
    t = unicodedata.normalize("NFC", (s or "").strip().lower())
    if t in {"nam", "male", "m", "trai"}:
        return "Nam"
    if t in {"nu", "nữ", "female", "f", "gai", "gái"}:
        return "Nữ"
    loi(f"Giới tính '{s}' không rõ — dùng Nam hoặc Nu")


def tz_float(s) -> float:
    try:
        return float(str(s).replace(":30", ".5"))
    except ValueError:
        loi(f"Múi giờ '{s}' không hợp lệ")


def tuvi_mcp():
    try:
        from tuvi_mcp import _server, _calendar  # noqa
        return _server, _calendar
    except ImportError:
        loi("Chưa cài tuvi-mcp-server trong môi trường Python này. Chạy lại install.py hoặc: "
            "<venv>/bin/pip install tuvi-mcp-server")


def nam_am_tu_duong(d: int, m: int, y: int, tz: float) -> dict:
    _, cal = tuvi_mcp()
    r = cal.convert_solar_to_lunar(d, m, y, timezone=tz)
    if "error" in r:
        loi(r["error"])
    return r


def nam_sinh_am(args) -> tuple[int, dict | None]:
    """Năm sinh âm lịch: từ --ngay (dương, mặc định) hoặc --nam-am."""
    if getattr(args, "nam_am", None):
        return int(args.nam_am), None
    if not getattr(args, "ngay", None):
        loi("Cần --ngay dd/mm/yyyy (dương lịch) hoặc --nam-am YYYY (năm âm lịch)")
    d, m, y = doc_ngay(args.ngay)
    if getattr(args, "am", False):
        return y, None
    r = nam_am_tu_duong(d, m, y, tz_float(args.tz))
    return r["lunar_year"], r


def in_json(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


# ---------------------------------------------------------------- lá số
def cmd_laso(a):
    srv, _ = tuvi_mcp()
    d, m, y = doc_ngay(a.ngay)
    r = srv.generate_horoscope(
        name=a.ten, day=d, month=m, year=y, hour_val=a.gio, gender_val=gioi_tinh(a.gioi),
        is_solar=not a.am, current_year=a.nam_xem or dt.date.today().year,
        generate_image=False, timezone=a.tz, lunar_leap=a.nhuan,
    )
    if isinstance(r, dict) and r.get("error"):
        loi(r["error"])
    out = {"nguon": "tuvi-mcp-server (engine lasotuvi, trường phái Việt) qua tinh.py laso",
           "dau_vao": {"ngay": a.ngay, "lich": "âm" if a.am else "dương", "gio": a.gio,
                        "gioi": gioi_tinh(a.gioi), "mui_gio": a.tz, "nam_xem": a.nam_xem},
           "la_so": r}
    if a.gon:
        out["la_so"] = rut_gon_laso(r)
    in_json(out)


def rut_gon_laso(r: dict) -> dict:
    """Giữ thiên bàn + mỗi cung: tên, cung chủ, sao (tên + miếu/hãm), Tuần/Triệt, đại hạn."""
    cung = []
    for c in r.get("dia_ban", []):
        cung.append({
            "cung_so": c.get("cung_so"), "cung_ten": c.get("cung_ten"), "cung_chu": c.get("cung_chu"),
            "than": c.get("cung_than"), "dai_han": c.get("dai_han"),
            "tuan": c.get("tuan_trung"), "triet": c.get("triet_lo"),
            "sao": [s["name"] + (f" ({s['attribute']})" if s.get("attribute") else "") for s in c.get("sao", [])],
        })
    return {"thien_ban": r.get("thien_ban"), "dia_ban": cung, "cach_cuc": r.get("cach_cuc")}


def cmd_van_han(a):
    srv, _ = tuvi_mcp()
    d, m, y = doc_ngay(a.ngay)
    r = srv.get_van_han(
        name=a.ten, day=d, month=m, year=y, hour_val=a.gio, gender_val=gioi_tinh(a.gioi),
        is_solar=not a.am, current_year=a.nam_xem, current_month=a.thang_xem,
        timezone=a.tz, lunar_leap=a.nhuan,
    )
    in_json({"nguon": "tuvi-mcp-server get_van_han qua tinh.py van-han", "ket_qua": r})


# ---------------------------------------------------------------- hạn năm
def tinh_han(nam_am: int, gioi: str, nam_xem: int) -> dict:
    tuoi = nam_xem - nam_am + 1
    if tuoi < 1:
        loi("Năm xem phải từ năm sinh trở đi")
    can, chi = can_chi_nam(nam_am)
    can_x, chi_x = can_chi_nam(nam_xem)
    day = CUU_DIEU_NAM if gioi == "Nam" else CUU_DIEU_NU
    sao = day[(tuoi - 1) % 9]
    du = tuoi % 9
    kim_lau = KIM_LAU.get(du)
    hoang_oc = None
    if tuoi >= 10:
        hoang_oc = HOANG_OC[(tuoi // 10 - 1 + tuoi % 10) % 6]
    nhom = next(g for g in TAM_HOP if chi in g)
    goc = next(k for k in TAM_TAI if k in nhom)
    tam_tai = TAM_TAI[goc]
    thai_tue = []
    if chi_x == chi:
        thai_tue.append("Trực Thái Tuế (năm xem trùng chi năm sinh)")
    if abs(CHI.index(chi_x) - CHI.index(chi)) == 6:
        thai_tue.append("Xung Thái Tuế (năm xem xung chi năm sinh)")
    if {chi, chi_x} in LUC_HAI:
        thai_tue.append("Hại Thái Tuế (lục hại)")
    return {
        "nguon": nguon_tinh("han"),
        "nam_sinh_am": nam_am, "tuoi_can_chi": f"{can} {chi}", "nap_am": nap_am(can, chi),
        "gioi": gioi, "nam_xem": nam_xem, "nam_xem_can_chi": f"{can_x} {chi_x}",
        "tuoi_mu": tuoi,
        "sao_han": {"ten": sao, "loai_pho_bien": LOAI_SAO_HAN[sao]},
        "kim_lau": {"pham": bool(kim_lau), "loai": kim_lau, "cach_tinh": f"tuổi mụ {tuoi} chia 9 dư {du}; phạm khi dư 1, 3, 6, 8"},
        "hoang_oc": {"cung": hoang_oc, "pham": hoang_oc in HOANG_OC_XAU if hoang_oc else None,
                      "ghi_chu": None if hoang_oc else "dưới 10 tuổi không tính Hoang Ốc"},
        "tam_tai": {"cac_nam_chi": tam_tai, "pham_nam_nay": chi_x in tam_tai,
                    "vi_tri": (tam_tai.index(chi_x) + 1) if chi_x in tam_tai else None},
        "thai_tue": thai_tue,
        "luu_y": "Kim Lâu/Hoang Ốc/Tam Tai dùng khi tính cưới hỏi, làm nhà; người xem có thể mượn tuổi — không tự kết luận thay người dùng.",
    }


def cmd_han(a):
    nam, chuyen = nam_sinh_am(a)
    out = tinh_han(nam, gioi_tinh(a.gioi), a.nam_xem or dt.date.today().year)
    if chuyen:
        out["doi_lich"] = chuyen
    in_json(out)


# ---------------------------------------------------------------- cung phi
def cung_phi(nam_am: int, gioi: str) -> int:
    s = sum(int(c) for c in str(nam_am % 100).zfill(2))
    while s > 9:
        s = sum(int(c) for c in str(s))
    the_ky_21 = nam_am >= 2000
    if gioi == "Nam":
        k = (9 if the_ky_21 else 10) - s
        k = k if k > 0 else k + 9
        return 2 if k == 5 else k
    k = (6 if the_ky_21 else 5) + s
    while k > 9:
        k -= 9
    return 8 if k == 5 else k


def chuan_huong(s: str) -> str:
    t = unicodedata.normalize("NFC", s.strip()).lower().replace("-", " ")
    bang = {h.lower(): h for h in HUONG}
    bang.update({"b": "Bắc", "n": "Nam", "đ": "Đông", "t": "Tây", "đb": "Đông Bắc", "đn": "Đông Nam",
                 "tb": "Tây Bắc", "tn": "Tây Nam", "n": "Nam"})
    if t in bang:
        return bang[t]
    loi(f"Hướng '{s}' không rõ — dùng một trong: {', '.join(HUONG)}")


def cmd_cung_phi(a):
    nam, chuyen = nam_sinh_am(a)
    g = gioi_tinh(a.gioi)
    k = cung_phi(nam, g)
    tot = {BAT_TRACH_TEN[i]: BAT_TRACH[k][i] for i in range(4)}
    xau = {BAT_TRACH_TEN[i]: BAT_TRACH[k][i] for i in range(4, 8)}
    out = {
        "nguon": nguon_tinh("cung-phi"),
        "nam_sinh_am": nam, "gioi": g, "cung_phi": QUAI[k], "so_quai": k, "hanh_cung_phi": HANH_QUAI[k],
        "nhom": "Đông tứ mệnh" if k in DONG_TU else "Tây tứ mệnh",
        "huong_tot": tot, "huong_xau": xau,
        "ghi_chu": "Bát trạch là một trường phái; Huyền không phi tinh có thể cho kết quả khác.",
    }
    if a.huong:
        h = chuan_huong(a.huong)
        i = BAT_TRACH[k].index(h)
        out["danh_gia_huong"] = {"huong": h, "cung": BAT_TRACH_TEN[i], "tot": i < 4}
    if chuyen:
        out["doi_lich"] = chuyen
    in_json(out)


# ---------------------------------------------------------------- hợp tuổi
def mot_nguoi(spec: str, tz: float) -> dict:
    if ":" not in spec:
        loi(f"'{spec}' cần dạng dd/mm/yyyy:Nam hoặc dd/mm/yyyy:Nu")
    ngay, g = spec.rsplit(":", 1)
    d, m, y = doc_ngay(ngay)
    nam = nam_am_tu_duong(d, m, y, tz)["lunar_year"]
    can, chi = can_chi_nam(nam)
    g = gioi_tinh(g)
    return {"ngay_duong": ngay, "gioi": g, "nam_am": nam, "can": can, "chi": chi,
            "nap_am": nap_am(can, chi), "cung_phi": QUAI[cung_phi(nam, g)],
            "nhom_bat_trach": "Đông tứ mệnh" if cung_phi(nam, g) in DONG_TU else "Tây tứ mệnh"}


def cmd_hop(a):
    tz = tz_float(a.tz)
    A, B = mot_nguoi(a.a, tz), mot_nguoi(a.b, tz)
    chi = {A["chi"], B["chi"]}
    qh_chi = []
    if A["chi"] == B["chi"]:
        qh_chi.append("cùng chi")
    if any(chi <= g for g in TAM_HOP) and len(chi) == 2:
        qh_chi.append("tam hợp")
    if chi in LUC_HOP:
        qh_chi.append("lục hợp")
    if len(chi) == 2 and abs(CHI.index(A["chi"]) - CHI.index(B["chi"])) == 6:
        qh_chi.append("lục xung")
    if chi in LUC_HAI:
        qh_chi.append("lục hại")
    if len(chi) == 2 and any(chi <= g for g in TU_HANH_XUNG) and "lục xung" not in qh_chi:
        qh_chi.append("cùng nhóm tứ hành xung (không xung trực tiếp)")
    can = {A["can"], B["can"]}
    ha, hb = HANH_CAN[CAN.index(A["can"])], HANH_CAN[CAN.index(B["can"])]
    qh_can = "thiên can hợp" if can in CAN_HOP else quan_he_hanh(ha, hb)
    in_json({
        "nguon": nguon_tinh("hop"),
        "nguoi_a": A, "nguoi_b": B,
        "nap_am": quan_he_hanh(hanh_nap_am(A["nap_am"]), hanh_nap_am(B["nap_am"])),
        "thien_can": f"{A['can']} ({ha}) – {B['can']} ({hb}): {qh_can}",
        "dia_chi": qh_chi or ["không có quan hệ hợp/xung/hại đặc biệt"],
        "bat_trach": "cùng nhóm" if A["nhom_bat_trach"] == B["nhom_bat_trach"] else "khác nhóm",
        "luu_y": "Chỉ nêu quan hệ. Không có thang điểm chuẩn — không tự quy ra điểm số hay kết luận 'nên/không nên cưới'.",
    })


# ---------------------------------------------------------------- xem ngày
def cmd_ngay(a):
    srv, _ = tuvi_mcp()
    if a.tu:
        d1 = dt.date(*reversed(doc_ngay(a.tu)))
        d2 = dt.date(*reversed(doc_ngay(a.den or a.tu)))
        if (d2 - d1).days > 92:
            loi("Khoảng ngày tối đa 93 ngày mỗi lần")
        ds = []
        cur = d1
        while cur <= d2:
            r = srv.get_auspicious_info(day=cur.day, month=cur.month, year=cur.year, timezone=a.tz)
            hd = r.get("ngay_hoang_dao", {})
            if not a.chi_hoang_dao or hd.get("is_hoang_dao"):
                ds.append({
                    "duong": r.get("duong_lich"), "am": r.get("am_lich"), "can_chi": r.get("can_chi_ngay"),
                    "hoang_dao": f"{hd.get('loai')} – {hd.get('ten_sao')}",
                    "truc": r.get("truc_ngay", {}).get("ten"),
                    "truc_danh_gia": r.get("truc_ngay", {}).get("danh_gia"),
                    "sao_28": r.get("nhi_thap_bat_tu", {}).get("ten"),
                })
            cur += dt.timedelta(days=1)
        in_json({"nguon": "tuvi-mcp-server get_auspicious_info qua tinh.py ngay", "so_ngay": len(ds), "ngay": ds})
        return
    if not a.ngay:
        loi("Cần --ngay hoặc --tu/--den")
    d, m, y = doc_ngay(a.ngay)
    r = srv.get_auspicious_info(day=d, month=m, year=y, is_solar=not a.am, timezone=a.tz)
    in_json({"nguon": "tuvi-mcp-server get_auspicious_info qua tinh.py ngay", "ket_qua": r})


def cmd_lich(a):
    _, cal = tuvi_mcp()
    d, m, y = doc_ngay(a.ngay)
    tz = tz_float(a.tz)
    r = cal.convert_lunar_to_solar(d, m, y, is_leap=a.nhuan, timezone=tz) if a.am else cal.convert_solar_to_lunar(d, m, y, timezone=tz)
    in_json({"nguon": "tuvi-mcp-server lịch Hồ Ngọc Đức qua tinh.py lich", "ket_qua": r})


# ---------------------------------------------------------------- kiểm trích dẫn
def chuan(s: str) -> str:
    s = unicodedata.normalize("NFC", s).lower()
    s = re.sub(r"[\"“”‘’'«»]", "", s)
    return re.sub(r"\s+", " ", s).strip(" .,;:")


TRICH_RE = re.compile(r"Trích:\s*[\"“](.+?)[\"”]\s*\(\s*nguồn:\s*([^)\s]+)[^)]*\)", re.I)


def goc_du_an(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "tuvi" / "CAU-HINH.md").exists():
            return p
    return start


def cmd_trich(a):
    root = goc_du_an(Path.cwd())
    kq = []
    cap = []
    if a.luan:
        txt = Path(a.luan).read_text(encoding="utf-8")
        cap = TRICH_RE.findall(txt)
        if not cap:
            in_json({"luan": a.luan, "so_trich": 0, "ghi_chu": "Không có dòng 'Trích: \"…\" (nguồn: tuvi/tri-thuc/…)' nào"})
            return
    elif a.cau and a.file:
        cap = [(a.cau, a.file)]
    else:
        loi("Dùng --luan <file> hoặc --cau \"…\" --file <đường dẫn>")
    for cau, f in cap:
        p = (root / f) if not Path(f).is_absolute() else Path(f)
        if not p.exists():
            kq.append({"cau": cau, "file": f, "ket_qua": "KHÔNG THẤY FILE"})
            continue
        ok = chuan(cau) in chuan(p.read_text(encoding="utf-8", errors="ignore"))
        kq.append({"cau": cau, "file": f, "ket_qua": "KHỚP" if ok else "KHÔNG KHỚP"})
    sai = [k for k in kq if k["ket_qua"] != "KHỚP"]
    in_json({"so_trich": len(kq), "khop": len(kq) - len(sai), "khong_khop": sai, "chi_tiet": kq})
    if sai:
        sys.exit(1)


def cmd_status(a):
    root = goc_du_an(Path.cwd())
    t = root / "tuvi"
    if not (t / "CAU-HINH.md").exists():
        loi("Không thấy tuvi/CAU-HINH.md — đang mở nhầm thư mục? Hãy mở thư mục đã cài tuvi-agent.")
    def ds(d):
        return sorted(p.name for p in (t / d).glob("*") if p.is_file() and not p.name.startswith(("_", ".")) and p.name != "README.md")
    try:
        import tuvi_mcp
        eng = tuvi_mcp.__version__
    except ImportError:
        eng = None
    in_json({
        "thu_muc": str(root),
        "engine_tuvi_mcp": eng or "CHƯA CÀI",
        "ho_so": ds("ho-so"),
        "bai_luan": ds("luan"),
        "tri_thuc": ds("tri-thuc"),
        "bai_hoc": sum(1 for l in (t / "LESSONS.md").read_text(encoding="utf-8").splitlines() if l.startswith("- ")) if (t / "LESSONS.md").exists() else 0,
    })


# ---------------------------------------------------------------- CLI
def main(argv=None):
    p = argparse.ArgumentParser(prog="tinh.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="lenh", required=True)

    def chung(sp, ngay_bat_buoc=True):
        sp.add_argument("--ngay", required=ngay_bat_buoc, help="ngày sinh dd/mm/yyyy (mặc định dương lịch)")
        sp.add_argument("--am", action="store_true", help="--ngay là âm lịch")
        sp.add_argument("--nhuan", action="store_true", help="tháng âm lịch nhuận")
        sp.add_argument("--tz", default="7", help="múi giờ nơi sinh, mặc định 7 (Việt Nam)")

    s = sub.add_parser("laso"); chung(s)
    s.add_argument("--gio", required=True, help="giờ sinh: 14:30, 14, hoặc tên chi 'Mùi'")
    s.add_argument("--gioi", required=True); s.add_argument("--ten", default="Khách")
    s.add_argument("--nam-xem", type=int); s.add_argument("--gon", action="store_true", help="rút gọn để đọc nhanh")
    s.set_defaults(f=cmd_laso)

    s = sub.add_parser("van-han"); chung(s)
    s.add_argument("--gio", required=True); s.add_argument("--gioi", required=True); s.add_argument("--ten", default="Khách")
    s.add_argument("--nam-xem", type=int, default=dt.date.today().year); s.add_argument("--thang-xem", type=int, default=1)
    s.set_defaults(f=cmd_van_han)

    for ten, f in (("han", cmd_han), ("cung-phi", cmd_cung_phi)):
        s = sub.add_parser(ten); chung(s, ngay_bat_buoc=False)
        s.add_argument("--nam-am", type=int, help="năm sinh âm lịch (thay cho --ngay)")
        s.add_argument("--gioi", required=True)
        if ten == "han":
            s.add_argument("--nam-xem", type=int)
        else:
            s.add_argument("--huong", help="hướng nhà/cửa cần chấm")
        s.set_defaults(f=f)

    s = sub.add_parser("hop")
    s.add_argument("--a", required=True, help="dd/mm/yyyy:Nam"); s.add_argument("--b", required=True, help="dd/mm/yyyy:Nu")
    s.add_argument("--tz", default="7"); s.set_defaults(f=cmd_hop)

    s = sub.add_parser("ngay"); chung(s, ngay_bat_buoc=False)
    s.add_argument("--tu"); s.add_argument("--den"); s.add_argument("--chi-hoang-dao", action="store_true")
    s.set_defaults(f=cmd_ngay)

    s = sub.add_parser("lich"); chung(s); s.set_defaults(f=cmd_lich)

    s = sub.add_parser("trich")
    s.add_argument("--luan"); s.add_argument("--cau"); s.add_argument("--file"); s.set_defaults(f=cmd_trich)

    s = sub.add_parser("status"); s.set_defaults(f=cmd_status)

    a = p.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
