#!/usr/bin/env python3
"""Đầu phiên: nạp cấu hình + bài học đang hiệu lực + danh sách hồ sơ vào ngữ cảnh."""
import json, os, sys
from pathlib import Path

root = Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
t = root / "tuvi"
if not (t / "CAU-HINH.md").exists():
    sys.exit(0)
parts = ["[tuvi-agent] Thư mục tử vi. Luôn nạp skill `tuvi` trước khi làm việc tử vi/phong thủy/tướng số.",
         "", (t / "CAU-HINH.md").read_text(encoding="utf-8")]
les = t / "LESSONS.md"
if les.exists():
    lines = [l for l in les.read_text(encoding="utf-8").splitlines() if l.startswith("- ")]
    if lines:
        parts += ["", "## Bài học đang hiệu lực (người dùng đã sửa lưng)", *lines[-30:]]
hs = sorted(p.stem for p in (t / "ho-so").glob("*.md") if not p.name.startswith("_"))
if hs:
    parts += ["", "Hồ sơ đã có: " + ", ".join(hs)]
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                         "additionalContext": "\n".join(parts)}}, ensure_ascii=False))
