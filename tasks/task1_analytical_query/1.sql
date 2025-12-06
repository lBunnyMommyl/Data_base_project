-- АНАЛИТИЧЕСКИЙ ОТЧЕТ ДЛЯ ВЕТКЛИНИКИ "ВЕТПОСТ"
-- Дата генерации: текущая дата
-- Период анализа: последние 3 месяца

-- 1. ТОП-5 САМЫХ ЗАГРУЖЕННЫХ ВРАЧЕЙ (последний месяц)
WITH last_month AS (
    SELECT DATE('now', '-1 month') as start_date
)
SELECT 
    d.id,
    u.full_name as врач,
    d.specialization as специализация,
    COUNT(v.id) as количество_визитов,
    SUM(vs.total_price) as общий_доход,
    ROUND(AVG(vs.total_price), 2) as средний_чек
FROM doctors d
JOIN users u ON d.id = u.id
JOIN visits v ON d.id = v.doctor_id
JOIN (
    SELECT visit_id, SUM(price_at_visit * quantity) as total_price
    FROM visit_services
    GROUP BY visit_id
) vs ON v.id = vs.visit_id
WHERE v.scheduled_datetime >= (SELECT start_date FROM last_month)
  AND v.status = 'completed'
GROUP BY d.id, u.full_name, d.specialization
ORDER BY количество_визитов DESC
LIMIT 5;

-- 2. ТОП-10 САМЫХ ПОПУЛЯРНЫХ УСЛУГ (последние 3 месяца)
WITH three_months AS (
    SELECT DATE('now', '-3 months') as start_date
)
SELECT 
    s.id,
    s.name as услуга,
    s.category as категория,
    s.price as цена,
    COUNT(vs.id) as количество_использований,
    SUM(vs.quantity) as общее_количество,
    SUM(vs.price_at_visit * vs.quantity) as общий_доход,
    ROUND(AVG(vs.price_at_visit), 2) as средняя_цена_продажи
FROM services s
JOIN visit_services vs ON s.id = vs.service_id
JOIN visits v ON vs.visit_id = v.id
WHERE v.scheduled_datetime >= (SELECT start_date FROM three_months)
  AND v.status = 'completed'
GROUP BY s.id, s.name, s.category, s.price
ORDER BY количество_использований DESC
LIMIT 10;