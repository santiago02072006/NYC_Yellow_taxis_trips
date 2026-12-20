SET max_parallel_workers_per_gather = 1;
SET work_mem = '32MB';

DROP TABLE IF EXISTS analytics.resumen_dashboard_temporal;

CREATE TABLE analytics.resumen_dashboard_temporal AS
SELECT
    v.mes,
    COALESCE(z.borough, 'N/A') AS borough,
    EXTRACT(ISODOW FROM v.tpep_pickup_datetime)::INTEGER AS dia_semana,
    EXTRACT(HOUR FROM v.tpep_pickup_datetime)::INTEGER AS hora,
    COUNT(*) AS total_viajes

FROM analytics.viajes v

LEFT JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id

WHERE v.periodo_analisis_valido = TRUE

GROUP BY
    v.mes,
    COALESCE(z.borough, 'N/A'),
    EXTRACT(ISODOW FROM v.tpep_pickup_datetime),
    EXTRACT(HOUR FROM v.tpep_pickup_datetime);


ANALYZE analytics.resumen_dashboard_temporal;


-- Revisamos cuántas filas y viajes quedaron en el resumen

SELECT
    COUNT(*) AS filas_resumen,
    SUM(total_viajes) AS total_viajes
FROM analytics.resumen_dashboard_temporal;
