SET max_parallel_workers_per_gather = 1;
SET work_mem = '32MB';

DROP TABLE IF EXISTS analytics.resumen_dashboard_operativo;

CREATE TABLE analytics.resumen_dashboard_operativo AS

WITH base AS (
    SELECT
        v.mes,
        COALESCE(z.borough, 'N/A') AS borough,
        v.passenger_count,
        v.trip_distance,
        v.duracion_minutos,
        v.distancia_analisis_valida,
        v.duracion_analisis_valida
    FROM analytics.viajes v
    LEFT JOIN analytics.zonas z
        ON v."PULocationID" = z.location_id
    WHERE v.periodo_analisis_valido = TRUE
),

-- Agrupamos los viajes por cantidad de pasajeros.
pasajeros AS (
    SELECT
        mes,
        borough,
        'Pasajeros'::TEXT AS dimension,
        COALESCE(passenger_count::TEXT, 'Sin dato') AS categoria,
        COALESCE(passenger_count, 999)::INTEGER AS orden,
        COUNT(*) AS total_viajes
    FROM base
    GROUP BY mes, borough, passenger_count
),

-- Agrupamos por rangos de distancia válida.
distancias AS (
    SELECT
        mes,
        borough,
        'Distancia'::TEXT AS dimension,
        CASE
            WHEN trip_distance <= 1 THEN '0 - 1 mi'
            WHEN trip_distance <= 3 THEN '>1 - 3 mi'
            WHEN trip_distance <= 5 THEN '>3 - 5 mi'
            WHEN trip_distance <= 10 THEN '>5 - 10 mi'
            WHEN trip_distance <= 20 THEN '>10 - 20 mi'
            WHEN trip_distance <= 50 THEN '>20 - 50 mi'
            ELSE '>50 - 100 mi'
        END AS categoria,
        CASE
            WHEN trip_distance <= 1 THEN 1
            WHEN trip_distance <= 3 THEN 2
            WHEN trip_distance <= 5 THEN 3
            WHEN trip_distance <= 10 THEN 4
            WHEN trip_distance <= 20 THEN 5
            WHEN trip_distance <= 50 THEN 6
            ELSE 7
        END AS orden,
        COUNT(*) AS total_viajes
    FROM base
    WHERE distancia_analisis_valida = TRUE
    GROUP BY mes, borough, categoria, orden
),

-- Agrupamos por rangos de duración válida.
duraciones AS (
    SELECT
        mes,
        borough,
        'Duracion'::TEXT AS dimension,
        CASE
            WHEN duracion_minutos <= 5 THEN '0 - 5 min'
            WHEN duracion_minutos <= 10 THEN '>5 - 10 min'
            WHEN duracion_minutos <= 15 THEN '>10 - 15 min'
            WHEN duracion_minutos <= 30 THEN '>15 - 30 min'
            WHEN duracion_minutos <= 45 THEN '>30 - 45 min'
            WHEN duracion_minutos <= 60 THEN '>45 - 60 min'
            WHEN duracion_minutos <= 120 THEN '>60 - 120 min'
            ELSE '>120 - 1440 min'
        END AS categoria,
        CASE
            WHEN duracion_minutos <= 5 THEN 1
            WHEN duracion_minutos <= 10 THEN 2
            WHEN duracion_minutos <= 15 THEN 3
            WHEN duracion_minutos <= 30 THEN 4
            WHEN duracion_minutos <= 45 THEN 5
            WHEN duracion_minutos <= 60 THEN 6
            WHEN duracion_minutos <= 120 THEN 7
            ELSE 8
        END AS orden,
        COUNT(*) AS total_viajes
    FROM base
    WHERE duracion_analisis_valida = TRUE
    GROUP BY mes, borough, categoria, orden
)

SELECT * FROM pasajeros
UNION ALL
SELECT * FROM distancias
UNION ALL
SELECT * FROM duraciones;


-- Este índice ayuda con los filtros del dashboard.
CREATE INDEX idx_operativo_filtros
ON analytics.resumen_dashboard_operativo (
    dimension,
    mes,
    borough,
    orden
);

ANALYZE analytics.resumen_dashboard_operativo;


-- Revisamos cuántos viajes quedaron en cada grupo.
SELECT
    dimension,
    COUNT(*) AS filas_resumen,
    SUM(total_viajes) AS total_viajes
FROM analytics.resumen_dashboard_operativo
GROUP BY dimension
ORDER BY dimension;
