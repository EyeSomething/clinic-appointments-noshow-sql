-- ============================================================
-- 02. Day-of-Week Patterns, New vs. Returning Patients & Doctor Load
-- Skills: STRFTIME, CASE WHEN, GROUP BY, ORDER BY
-- ============================================================

-- 2.1 No-show rate by day of week
SELECT
    CASE CAST(STRFTIME('%w', appointment_date) AS INTEGER)
        WHEN 1 THEN 'Monday'
        WHEN 2 THEN 'Tuesday'
        WHEN 3 THEN 'Wednesday'
        WHEN 4 THEN 'Thursday'
        WHEN 5 THEN 'Friday'
        ELSE 'Saturday'
    END AS day_name,
    COUNT(appointment_id) AS total_appointments,
    SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(appointment_id),
        2
    ) AS no_show_rate_pct
FROM appointments
GROUP BY day_name
ORDER BY no_show_rate_pct DESC;

-- 2.2 New vs. Returning patient no-show comparison
SELECT
    CASE WHEN is_new_patient = 1 THEN 'New Patient' ELSE 'Returning Patient' END AS patient_type,
    COUNT(appointment_id) AS total_appointments,
    SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(appointment_id),
        2
    ) AS no_show_rate_pct
FROM appointments
GROUP BY patient_type
ORDER BY no_show_rate_pct DESC;

-- 2.3 Busiest doctors by completed visits
SELECT
    doc.doctor_name,
    dep.department_name,
    COUNT(a.appointment_id) AS scheduled_visits,
    SUM(CASE WHEN a.status = 'Completed' THEN 1 ELSE 0 END) AS completed_visits,
    ROUND(AVG(CASE WHEN a.status = 'Completed' THEN a.wait_minutes END), 1) AS avg_wait_mins
FROM doctors doc
INNER JOIN departments dep ON doc.department_id = dep.department_id
INNER JOIN appointments a ON doc.doctor_id = a.doctor_id
GROUP BY doc.doctor_id, doc.doctor_name, dep.department_name
ORDER BY completed_visits DESC;
