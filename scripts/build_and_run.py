"""Build CarePoint Clinic SQLite DB, run SQL queries, and generate SVG visuals."""

from __future__ import annotations

import csv
import datetime as dt
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CSV_DIR = DATA_DIR / "csv"
DB_PATH = DATA_DIR / "clinic.db"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"
VISUALS_DIR = ROOT / "visuals"


def ensure_dirs() -> None:
    for d in (DATA_DIR, CSV_DIR, RESULTS_DIR, VISUALS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def generate_data():
    rng = random.Random(303)
    departments = [
        (1, "Primary Care", 130.00),
        (2, "Dermatology", 195.00),
        (3, "Cardiology", 260.00),
        (4, "Orthopedics", 230.00),
        (5, "Pediatrics", 145.00),
    ]
    doctors = [
        (1, "Dr. Sarah Lin", 1),
        (2, "Dr. Omar Hassan", 1),
        (3, "Dr. Rachel Brooks", 2),
        (4, "Dr. Daniel Park", 3),
        (5, "Dr. Priya Patel", 3),
        (6, "Dr. Kevin Morales", 4),
        (7, "Dr. Hannah Wright", 5),
        (8, "Dr. James Foster", 5),
    ]
    doc_dep = {d[0]: d[2] for d in doctors}

    first = ["Aiden", "Grace", "Mateo", "Chloe", "Ethan", "Zoe", "Leo", "Nora", "Owen", "Lily", "Caleb", "Aria"]
    last = ["Adams", "Baker", "Carter", "Diaz", "Evans", "Flores", "Green", "Hill", "King", "Lopez", "Moore", "Nelson"]
    ages = ["0-17", "18-34", "35-54", "55+"]
    ins = ["Commercial", "Medicare", "Medicaid", "Self-Pay"]

    patients = [(pid, f"{rng.choice(first)} {rng.choice(last)}", rng.choice(ages), rng.choices(ins, weights=[55, 20, 15, 10], k=1)[0]) for pid in range(1, 901)]

    appointments = []
    start = dt.date(2025, 1, 2)
    aid = 1
    for _ in range(3200):
        offset = rng.randint(0, 360)
        adate = start + dt.timedelta(days=offset)
        if adate.weekday() == 6:  # Closed Sunday
            adate += dt.timedelta(days=1)
        doc_id = rng.randint(1, len(doctors))
        dep_id = doc_dep[doc_id]
        pid = rng.randint(1, 900)
        is_new = 1 if rng.random() < 0.28 else 0

        # Higher no-show on Mondays/Fridays, New Patients, and Primary Care / Dermatology
        ns_prob = {1: 0.14, 2: 0.16, 3: 0.08, 4: 0.10, 5: 0.11}[dep_id]
        if adate.weekday() in (0, 4):
            ns_prob += 0.04
        if is_new:
            ns_prob += 0.06

        r = rng.random()
        if r < ns_prob:
            status = "No-Show"
            wait = None
        elif r < ns_prob + 0.07:
            status = "Cancelled"
            wait = None
        else:
            status = "Completed"
            base_wait = {1: 18, 2: 14, 3: 24, 4: 26, 5: 15}[dep_id]
            wait = max(4, int(rng.gauss(base_wait, 6)))

        appointments.append((aid, pid, doc_id, adate.isoformat(), status, wait, is_new))
        aid += 1

    return departments, doctors, patients, appointments


def write_csv(path: Path, headers: list[str], rows: list[tuple]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def build_database(departments, doctors, patients, appointments) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO departments VALUES (?, ?, ?)", departments)
    conn.executemany("INSERT INTO doctors VALUES (?, ?, ?)", doctors)
    conn.executemany("INSERT INTO patients VALUES (?, ?, ?, ?)", patients)
    conn.executemany("INSERT INTO appointments VALUES (?, ?, ?, ?, ?, ?, ?)", appointments)
    conn.commit()
    conn.close()

    write_csv(CSV_DIR / "departments.csv", ["department_id", "department_name", "visit_fee"], departments)
    write_csv(CSV_DIR / "doctors.csv", ["doctor_id", "doctor_name", "department_id"], doctors)
    write_csv(CSV_DIR / "patients.csv", ["patient_id", "patient_name", "age_group", "insurance_type"], patients)
    write_csv(CSV_DIR / "appointments.csv", ["appointment_id", "patient_id", "doctor_id", "appointment_date", "status", "wait_minutes", "is_new_patient"], appointments)


def split_sql(sql_text: str) -> list[str]:
    stmts, buf = [], []
    for line in sql_text.splitlines():
        s = line.strip()
        if not s or s.startswith("--"):
            continue
        buf.append(line)
        if s.endswith(";"):
            stmts.append("\n".join(buf))
            buf = []
    if buf:
        stmts.append("\n".join(buf))
    return stmts


def run_queries():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    outputs = {}
    for sql_file in sorted(QUERIES_DIR.glob("*.sql")):
        for idx, stmt in enumerate(split_sql(sql_file.read_text(encoding="utf-8")), start=1):
            cur.execute(stmt)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            key = f"{sql_file.stem}_q{idx}"
            outputs[key] = (cols, rows)
            write_csv(RESULTS_DIR / f"{key}.csv", cols, rows)
    conn.close()
    return outputs


def make_hbar_svg(title: str, subtitle: str, labels: list[str], vals: list[float], suffix: str, color: str, out_path: Path) -> None:
    width, height = 820, 360
    pad_l, pad_r, pad_t, pad_b = 150, 85, 74, 38
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b
    max_val = max(vals) * 1.15
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#0f172a" rx="12"/>',
        f'<text x="36" y="34" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700">{title}</text>',
        f'<text x="36" y="54" fill="#94a3b8" font-family="Segoe UI, Arial, sans-serif" font-size="12">{subtitle}</text>',
    ]
    step = plot_h / len(labels)
    bar_h = min(34, step * 0.6)
    for i, (lbl, val) in enumerate(zip(labels, vals)):
        y = pad_t + i * step + (step - bar_h) / 2
        w = plot_w * val / max_val
        lines.append(f'<text x="{pad_l - 12}" y="{y + bar_h/2 + 4:.1f}" text-anchor="end" fill="#e2e8f0" font-family="Segoe UI, Arial, sans-serif" font-size="12">{lbl}</text>')
        lines.append(f'<rect x="{pad_l}" y="{y:.1f}" width="{w:.1f}" height="{bar_h:.1f}" rx="5" fill="{color}"/>')
        lines.append(f'<text x="{pad_l + w + 8:.1f}" y="{y + bar_h/2 + 4:.1f}" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="600">{val:.1f}{suffix}</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    build_database(*generate_data())
    outputs = run_queries()
    _, d_rows = outputs["01_noshow_by_department_q2"]
    make_hbar_svg("No-Show Rate by Clinic Department (2025)", "CarePoint Outpatient Clinic — 3,200 Scheduled Visits", [r[0] for r in d_rows], [float(r[4]) for r in d_rows], "%", "#f87171", VISUALS_DIR / "noshow_by_department.svg")
    for k, (cols, rows) in outputs.items():
        print(f"\n--- {k} ---")
        print(" | ".join(cols))
        for r in rows[:8]:
            print(" | ".join(str(x) for x in r))


if __name__ == "__main__":
    main()
