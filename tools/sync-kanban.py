"""Sinkronisasi Kanban Excel -> data/tasks.json (web Acara Nataba).

Cara pakai:
  1. Edit file Kanban.xlsx (kolom sesuai header di sheet "Kanban").
  2. Jalankan: python3 sync-kanban.py
  3. Status di Excel: To Do / In Progress / Done (gak case-sensitive).
     Checklist: pisah item pakai ";", tandai selesai pakai awalan "[x] ".
"""
import openpyxl, json, os, sys

XLSX = os.path.expanduser("~/Documents/UKM/oxigen/tabanata/Kanban.xlsx")
OUT = os.path.expanduser("~/Documents/dev/acara-nabata/data/tasks.json")
STATUS_MAP = {
    "to do": "todo", "todo": "todo",
    "in progress": "in_progress", "inprogress": "in_progress", "progress": "in_progress",
    "done": "done", "selesai": "done",
}

wb = openpyxl.load_workbook(XLSX, data_only=True)
ws = wb["Kanban"] if "Kanban" in wb.sheetnames else wb.active

rows = list(ws.iter_rows(values_only=True))
header = [str(c).strip().lower() if c else "" for c in rows[0]]
idx = {name: i for i, name in enumerate(header)}
need = ["id", "judul", "divisi", "pic", "status", "prioritas", "deadline"]
for col in need:
    if col not in idx:
        sys.exit(f"Kolom '{col}' gak ada di header Excel: {header}")

def cell(row, name):
    v = row[idx[name]] if idx[name] < len(row) else None
    if v is None:
        return ""
    if hasattr(v, "strftime"):  # sel tanggal dari Excel
        return v.strftime("%Y-%m-%d")
    return str(v).strip()

tasks = []
for row in rows[1:]:
    if not any(row):
        continue
    title = cell(row, "judul")
    if not title:
        continue
    status_raw = cell(row, "status").lower()
    status = STATUS_MAP.get(status_raw, "todo")
    desc = cell(row, "deskripsi") if "deskripsi" in idx else ""
    notes = cell(row, "catatan") if "catatan" in idx else ""
    checklist = []
    if "checklist" in idx:
        for part in cell(row, "checklist").split(";"):
            part = part.strip()
            if not part:
                continue
            done = part.lower().startswith("[x]")
            checklist.append({"item": part[3:].strip() if done else part, "done": done})
    tasks.append({
        "id": cell(row, "id") or f"T-{len(tasks)+1:02d}",
        "title": title,
        "division": cell(row, "divisi") or "Acara",
        "pic": cell(row, "pic"),
        "status": status,
        "priority": cell(row, "prioritas").lower() or "medium",
        "deadline": cell(row, "deadline") or None,
        "description": desc,
        "notes": notes,
        "checklist": checklist,
    })

doc = {
    "event": "Acara Nataba",
    "period": "Periode kepanitiaan: Nov 2026 – Feb 2027",
    "tasks": tasks,
}
with open(OUT, "w") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print(f"OK: {len(tasks)} tugas dari {os.path.basename(XLSX)} -> {OUT}")
