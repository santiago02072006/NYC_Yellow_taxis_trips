-- Sacamos el promedio de viajes por día para cada mes

WITH calendario AS (
    SELECT fecha::date
    FROM generate_series(
        DATE '2026-01-01',
        DATE '2026-04-30',
        INTERVAL '1 day'
    ) AS fecha
),
viajes_dia AS (
    SELECT
        tpep_pickup_datetime::date AS fecha,
        COUNT(*) AS total_viajes
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
    GROUP BY tpep_pickup_datetime::date
)
SELECT
    TO_CHAR(c.fecha, 'YYYY-MM') AS mes,
    SUM(COALESCE(v.total_viajes, 0)) AS total_viajes,
    COUNT(*) AS dias,
    ROUND(
        AVG(COALESCE(v.total_viajes, 0)),
        2
    ) AS promedio_diario
FROM calendario c
LEFT JOIN viajes_dia v ON c.fecha = v.fecha
GROUP BY TO_CHAR(c.fecha, 'YYYY-MM')
ORDER BY mes;


-- Comparamos el promedio de viajes en cada día de la semana

WITH calendario AS (
    SELECT fecha::date
    FROM generate_series(
        DATE '2026-01-01',
        DATE '2026-04-30',
        INTERVAL '1 day'
    ) AS fecha
),
viajes_dia AS (
    SELECT
        tpep_pickup_datetime::date AS fecha,
        COUNT(*) AS total_viajes
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
    GROUP BY tpep_pickup_datetime::date
)
SELECT
    EXTRACT(ISODOW FROM c.fecha)::INTEGER AS numero_dia,
    CASE EXTRACT(ISODOW FROM c.fecha)
        WHEN 1 THEN 'Lunes'
        WHEN 2 THEN 'Martes'
        WHEN 3 THEN 'Miercoles'
        WHEN 4 THEN 'Jueves'
        WHEN 5 THEN 'Viernes'
        WHEN 6 THEN 'Sabado'
        WHEN 7 THEN 'Domingo'
    END AS dia_semana,
    COUNT(*) AS ocurrencias,
    SUM(COALESCE(v.total_viajes, 0)) AS total_viajes,
    ROUND(
        AVG(COALESCE(v.total_viajes, 0)),
        2
    ) AS promedio_por_dia
FROM calendario c
LEFT JOIN viajes_dia v ON c.fecha = v.fecha
GROUP BY numero_dia, dia_semana
ORDER BY numero_dia;


-- Calculamos el promedio de viajes para cada hora

WITH calendario AS (
    SELECT fecha::date
    FROM generate_series(
        DATE '2026-01-01',
        DATE '2026-04-30',
        INTERVAL '1 day'
    ) AS fecha
),
horas AS (
    SELECT generate_series(0, 23) AS hora
),
viajes_dia_hora AS (
    SELECT
        tpep_pickup_datetime::date AS fecha,
        EXTRACT(HOUR FROM tpep_pickup_datetime)::INTEGER AS hora,
        COUNT(*) AS total_viajes
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
    GROUP BY fecha, hora
)
SELECT
    h.hora,
    ROUND(
        AVG(COALESCE(v.total_viajes, 0)),
        2
    ) AS promedio_por_hora
FROM calendario c
CROSS JOIN horas h
LEFT JOIN viajes_dia_hora v
    ON v.fecha = c.fecha
   AND v.hora = h.hora
GROUP BY h.hora
ORDER BY h.hora;


-- Vemos el promedio de viajes para cada día y hora

WITH calendario AS (
    SELECT fecha::date
    FROM generate_series(
        DATE '2026-01-01',
        DATE '2026-04-30',
        INTERVAL '1 day'
    ) AS fecha
),
horas AS (
    SELECT generate_series(0, 23) AS hora
),
viajes_dia_hora AS (
    SELECT
        tpep_pickup_datetime::date AS fecha,
        EXTRACT(HOUR FROM tpep_pickup_datetime)::INTEGER AS hora,
        COUNT(*) AS total_viajes
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
    GROUP BY fecha, hora
)
SELECT
    EXTRACT(ISODOW FROM c.fecha)::INTEGER AS numero_dia,
    h.hora,
    COUNT(*) AS ocurrencias,
    ROUND(
        AVG(COALESCE(v.total_viajes, 0)),
        2
    ) AS promedio_viajes
FROM calendario c
CROSS JOIN horas h
LEFT JOIN viajes_dia_hora v
    ON v.fecha = c.fecha
   AND v.hora = h.hora
GROUP BY numero_dia, h.hora
ORDER BY numero_dia, h.hora;
