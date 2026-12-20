
-- Usamos menos recursos mientras armamos el resumen
SET max_parallel_workers_per_gather = 1;
SET work_mem = '64MB';

-- Preparamos los datos que mostrará el dashboard
CREATE TABLE IF NOT EXISTS analytics.resumen_dashboard_mensual AS

SELECT
    v.mes,
    COALESCE(z.borough, 'N/A') AS borough,

    COUNT(*) AS total_viajes,

    SUM(v.trip_distance) FILTER (
        WHERE v.trip_distance >= 0
          AND v.trip_distance <= 100
    ) AS suma_distancia_valida,

    COUNT(v.trip_distance) FILTER (
        WHERE v.trip_distance >= 0
          AND v.trip_distance <= 100
    ) AS cantidad_distancia_valida,

    SUM(v.duracion_minutos) FILTER (
        WHERE v.duracion_minutos > 0
          AND v.duracion_minutos <= 1440
    ) AS suma_duracion_valida,

    COUNT(v.duracion_minutos) FILTER (
        WHERE v.duracion_minutos > 0
          AND v.duracion_minutos <= 1440
    ) AS cantidad_duracion_valida,

    SUM(v.total_amount) FILTER (
        WHERE v.total_amount >= 0
    ) AS suma_importe_valido,

    COUNT(v.total_amount) FILTER (
        WHERE v.total_amount >= 0
    ) AS cantidad_importe_valido

FROM analytics.viajes v

LEFT JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id

WHERE v.periodo_analisis_valido = TRUE

GROUP BY
    v.mes,
    z.borough;

-- Actualizamos las estadísticas para que las consultas vayan mejor
ANALYZE analytics.resumen_dashboard_mensual;
