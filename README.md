# Outpatient Clinic Appointments & No-Show Analysis (SQL Case Study)

**Level:** Beginner SQL  
**Tools:** SQLite (ANSI SQL), Python (data build & runner)  
**Dataset:** 3,200 scheduled appointments, 900 patients, 8 doctors, and 5 departments at **CarePoint Clinic** (2025)

---

## Executive Summary

Across **3,200 scheduled visits** at **CarePoint Clinic**, **2,517 (78.66%)** were completed, **227 (7.09%)** were cancelled, and **456 (14.25%)** resulted in patient no-shows — costing the clinic **\$81,920.00 in lost visit revenue**.

While **Dermatology** records the highest no-show rate (**18.83%**), **Cardiology** suffers the largest financial loss (**\$21,580.00**) despite having the lowest no-show rate (**10.56%**) due to its \$260 specialist visit fee. No-shows are significantly higher among **New Patients (18.22% vs. 12.59% returning)** and peak on **Mondays (16.40%)** and **Fridays (14.96%)**.

---

## Database Schema (ERD)

```mermaid
erDiagram
    departments ||--o{ doctors : "employs"
    doctors ||--o{ appointments : "conducts"
    patients ||--o{ appointments : "books"

    departments {
        int department_id PK
        text department_name
        real visit_fee
    }
    doctors {
        int doctor_id PK
        text doctor_name
        int department_id FK
    }
    patients {
        int patient_id PK
        text patient_name
        text age_group
        text insurance_type
    }
    appointments {
        int appointment_id PK
        int patient_id FK
        int doctor_id FK
        date appointment_date
        text status
        int wait_minutes
        int is_new_patient
    }
```

---

## SQL Skills Demonstrated

- Conditional aggregation (`SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END)`)
- Conditional averages (`AVG(CASE WHEN status = 'Completed' THEN wait_minutes END)`)
- Multi-table `INNER JOIN`s (`departments` → `doctors` → `appointments`)
- Day-of-week extraction (`STRFTIME('%w', ...)`) mapped with `CASE`

---

## Key Findings

### 1. No-Show Rate & Lost Revenue by Department
![No-Show by Department](visuals/noshow_by_department.svg)

| Department | Scheduled | Completed | No-Shows | No-Show Rate | Avg Wait (Min) | Lost No-Show Revenue |
|---|---:|---:|---:|---:|---:|---:|
| Cardiology | 786 | 659 | 83 | 10.56% | 23.6 | **\$21,580.00** |
| Primary Care | 821 | 626 | 137 | 16.69% | 17.7 | \$17,810.00 |
| Pediatrics | 818 | 639 | 109 | 13.33% | 14.5 | \$15,805.00 |
| Dermatology | 377 | 281 | 71 | **18.83%** | 14.7 | \$13,845.00 |
| Orthopedics | 398 | 312 | 56 | 14.07% | **25.9** | \$12,880.00 |

### 2. High-Risk Scheduling Patterns
- **New Patients** miss **18.22%** of appointments compared to **12.59%** for Returning Patients (+5.6 percentage points).
- **Mondays (16.40%)** and **Fridays (14.96%)** have the highest no-show rates, while **Wednesdays (12.50%)** are most reliable.

---

## Featured SQL Query

```sql
-- Department no-show rate and lost revenue using conditional aggregation
SELECT
    dep.department_name,
    COUNT(a.appointment_id) AS total_appointments,
    SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows,
    ROUND(100.0 * SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(a.appointment_id), 2) AS no_show_rate_pct,
    ROUND(SUM(CASE WHEN a.status = 'No-Show' THEN dep.visit_fee ELSE 0 END), 2) AS lost_noshow_revenue
FROM departments dep
INNER JOIN doctors doc ON dep.department_id = doc.department_id
INNER JOIN appointments a ON doc.doctor_id = a.doctor_id
GROUP BY dep.department_id, dep.department_name, dep.visit_fee
ORDER BY lost_noshow_revenue DESC;
```

---

## Business Recommendations

1. **Prioritize Two-Way SMS Confirmations for New Patients & Monday/Friday Slots:** Reducing new-patient and Monday/Friday no-shows by 30% would recover **~\$24,000/year** in clinic revenue.
2. **Add a 48-Hour Confirmation Call for Cardiology & Orthopedics:** Because specialist slots cost \$230–\$260 each, proactive human confirmation + a same-day waitlist delivers the highest dollar return per call.
3. **Audit Orthopedics Wait Times (25.9 min avg):** Staggering intake buffers can reduce waiting-room bottlenecks.

---

## How to Run Locally

```bash
python scripts/build_and_run.py
```
