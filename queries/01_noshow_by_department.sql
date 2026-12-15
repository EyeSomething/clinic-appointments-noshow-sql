-- ============================================================
-- 01. Clinic Appointment Status & No-Show Revenue Impact
-- Skills: JOIN, SUM(CASE WHEN ...), GROUP BY, ROUND
-- ============================================================

-- 1.1 Overall appointment outcome breakdown
SELECT
    status,
    COUNT(appointment_id) AS total_appointments,
    ROUND(100.0 * COUNT(appointment_id) / (SELECT COUNT(*) FROM appointments), 2) AS share_pct
FROM appointments
GROUP BY status
ORDER BY total_appointments DESC;

-- 1.2 Department no-show rate, average wait time, and lost revenue from no-shows
SELECT
    dep.department_name,
    COUNT(a.appointment_id) AS total_appointments,
    SUM(CASE WHEN a.status = 'Completed' THEN 1 ELSE 0 END) AS completed_visits,
    SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) AS no_shows,
    ROUND(
        100.0 * SUM(CASE WHEN a.status = 'No-Show' THEN 1 ELSE 0 END) / COUNT(a.appointment_id),
        2
    ) AS no_show_rate_pct,
    ROUND(AVG(CASE WHEN a.status = 'Completed' THEN a.wait_minutes END), 1) AS avg_wait_mins,
    ROUND(
        SUM(CASE WHEN a.status = 'No-Show' THEN dep.visit_fee ELSE 0 END),
        2
    ) AS lost_noshow_revenue
FROM departments dep
INNER JOIN doctors doc ON dep.department_id = doc.department_id
INNER JOIN appointments a ON doc.doctor_id = a.doctor_id
GROUP BY dep.department_id, dep.department_name, dep.visit_fee
ORDER BY lost_noshow_revenue DESC;
