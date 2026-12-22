#!/usr/bin/env python3
"""Cài tuvi-agent vào một thư mục làm việc.

  python install.py <thư-mục> [--name "Tên"]     cài mới (thư mục chưa có thì tự tạo)
  python install.py <thư-mục> --update           cập nhật bộ công cụ, giữ nguyên tuvi/ (hồ sơ, bài luận, cấu hình)
  python install.py <thư-mục> --dry-run          chỉ in ra sẽ làm gì

Bộ cài:
  1. tạo môi trường Python riêng <thư-mục>/.tuvi-venv và cài engine `tuvi-mcp-server`
  2. chép skill / lệnh / agent / script vào <thư-mục>/.claude/
  3. gộp quyền + hook vào .claude/settings.json, khai MCP `tuvi` trong .mcp.json
  4. tạo tuvi/ (cấu hình, mẫu hồ sơ, mẫu bài luận, kho cổ thư) nếu chưa có
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
KIT = HERE / "kit"
ENGINE = "tuvi-mcp-server>=0.6.1,<1"
WIN = os.name == "nt"
TEXT_EXT = {".md", ".py", ".json", ".txt", ""}


def venv_python(proj: Path) -> Path:
    v = proj / ".tuvi-venv"
    return v / ("Scripts/python.exe" if WIN else "bin/python")


def render(text: str, ctx: dict) -> str:
    for k, v in ctx.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def run(cmd: list, dry: bool, log: list) -> None:
    log.append("$ " + " ".join(str(c) for c in cmd))
    if not dry:
        subprocess.run([str(c) for c in cmd], check=True)


def setup_venv(proj: Path, dry: bool, log: list, update: bool) -> None:
    py = venv_python(proj)
    if not py.exists():
        run([sys.executable, "-m", "venv", proj / ".tuvi-venv"], dry, log)
    run([py, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-U" if update else "--upgrade-strategy=only-if-needed", ENGINE], dry, log)


def copy_kit(proj: Path, ctx: dict, update: bool, dry: bool, log: list) -> None:
    for src in sorted(KIT.rglob("*")):
        if src.is_dir():
            continue
        rel = src.relative_to(KIT)
        parts = rel.parts
        if rel.as_posix() in {".claude/settings.tuvi.json", ".mcp.tuvi.json"}:
            continue
        dst = proj / rel
        is_tool = parts[0] == ".claude"
        if not is_tool and dst.exists():
            # dữ liệu người dùng (tuvi/, CLAUDE.md): không bao giờ ghi đè
            continue
        if is_tool and dst.exists() and not update:
            log.append(f"  ghi đè {rel.as_posix()}")
        log.append(f"✓ {rel.as_posix()}")
        if dry:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix in TEXT_EXT:
            dst.write_text(render(src.read_text(encoding="utf-8"), ctx), encoding="utf-8")
        else:
            shutil.copy2(src, dst)


def merge_settings(proj: Path, ctx: dict, dry: bool, log: list) -> None:
    ours = json.loads(render((KIT / ".claude/settings.tuvi.json").read_text(encoding="utf-8"),
                             {k: json.dumps(v)[1:-1] for k, v in ctx.items()}))
    path = proj / ".claude/settings.json"
    cur = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    perms = cur.setdefault("permissions", {})
    for key in ("allow", "deny"):
        lst = [p for p in perms.get(key, []) if "tuvi-scripts/tinh.py" not in p]
        for p in ours["permissions"][key]:
            if p not in lst:
                lst.append(p)
        perms[key] = lst
    hooks = cur.setdefault("hooks", {})
    for ev, entries in ours["hooks"].items():
        kept = [e for e in hooks.get(ev, []) if "tuvi-scripts" not in json.dumps(e)]
        hooks[ev] = kept + entries
    log.append("✓ .claude/settings.json (gộp quyền + hook)")
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def merge_mcp(proj: Path, ctx: dict, dry: bool, log: list) -> None:
    ours = json.loads(render((KIT / ".mcp.tuvi.json").read_text(encoding="utf-8"),
                             {k: json.dumps(v)[1:-1] for k, v in ctx.items()}))
    path = proj / ".mcp.json"
    cur = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    cur.setdefault("mcpServers", {}).update(ours["mcpServers"])
    log.append("✓ .mcp.json (MCP tuvi)")
    if not dry:
        path.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def root_gitignore(proj: Path, dry: bool) -> None:
    gi = proj / ".gitignore"
    have = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    need = [l for l in (".tuvi-venv/", ".claude/settings.local.json") if l not in have]
    if need and not dry:
        gi.write_text("\n".join(have + need) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Cài tuvi-agent vào một thư mục")
    ap.add_argument("project")
    ap.add_argument("--name", help="tên hiển thị (mặc định: tên thư mục)")
    ap.add_argument("--update", action="store_true", help="cập nhật bộ công cụ, giữ nguyên dữ liệu tuvi/")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-pip", action="store_true", help=argparse.SUPPRESS)  # dùng cho test
    a = ap.parse_args()

    if sys.version_info < (3, 10):
        print("✗ Cần Python 3.10 trở lên. Bạn đang dùng", sys.version.split()[0])
        return 1
    proj = Path(a.project).expanduser().resolve()
    if proj == HERE or HERE in proj.parents:
        print("✗ Không cài vào chính thư mục bộ cài. Hãy chọn một thư mục khác, vd ~/Documents/TuVi")
        return 1
    if a.update and not (proj / "tuvi/CAU-HINH.md").exists():
        print("✗ Thư mục này chưa cài tuvi-agent — bỏ --update để cài mới.")
        return 1

    ctx = {"PY": venv_python(proj).as_posix(), "TEN": a.name or proj.name}
    log: list[str] = []
    if not a.dry_run:
        proj.mkdir(parents=True, exist_ok=True)
    print(f"→ {'Cập nhật' if a.update else 'Cài'} tuvi-agent vào {proj}")
    if not a.skip_pip:
        print("→ Cài engine Python (lần đầu mất 1–2 phút)…")
        try:
            setup_venv(proj, a.dry_run, log, a.update)
        except subprocess.CalledProcessError as e:
            print("✗ Cài engine lỗi:", e, "\n  Kiểm tra kết nối mạng rồi chạy lại lệnh.")
            return 1
    copy_kit(proj, ctx, a.update, a.dry_run, log)
    merge_settings(proj, ctx, a.dry_run, log)
    merge_mcp(proj, ctx, a.dry_run, log)
    root_gitignore(proj, a.dry_run)
    print("\n".join(l for l in log if not l.startswith("  ")))
    if a.dry_run:
        print("\n(dry-run: chưa thay đổi gì)")
        return 0
    print(f"""
Xong. Tiếp theo:
  1. cd "{proj}"
  2. claude
  3. Lần đầu Claude hỏi tin cậy thư mục và bật MCP `tuvi` → chọn đồng ý cả hai.
  4. Gõ /tuvi-status để kiểm tra, rồi /tuvi-laso để lập lá số đầu tiên.""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
