SET max_parallel_workers_per_gather = 1;
SET work_mem = '32MB';

DROP TABLE IF EXISTS analytics.resumen_dashboard_geografico;

CREATE TABLE analytics.resumen_dashboard_geografico AS
SELECT
    v.mes,

    -- Datos de la zona donde empieza el viaje.
    COALESCE(p.borough, 'N/A') AS pickup_borough,
    v."PULocationID" AS pickup_location_id,
    COALESCE(p.zone, 'Unknown') AS pickup_zone,

    -- Datos de la zona donde termina el viaje.
    COALESCE(d.borough, 'N/A') AS dropoff_borough,
    v."DOLocationID" AS dropoff_location_id,
    COALESCE(d.zone, 'Unknown') AS dropoff_zone,

    COUNT(*) AS total_viajes

FROM analytics.viajes v

LEFT JOIN analytics.zonas p
    ON v."PULocationID" = p.location_id

LEFT JOIN analytics.zonas d
    ON v."DOLocationID" = d.location_id

WHERE v.periodo_analisis_valido = TRUE

GROUP BY
    v.mes,
    p.borough,
    v."PULocationID",
    p.zone,
    d.borough,
    v."DOLocationID",
    d.zone;


-- Estos índices ayudan a filtrar y agrupar más rápido.
CREATE INDEX idx_geo_mes_borough
ON analytics.resumen_dashboard_geografico (mes, pickup_borough);

CREATE INDEX idx_geo_mes_zona
ON analytics.resumen_dashboard_geografico (mes, pickup_location_id);

CREATE INDEX idx_geo_rutas
ON analytics.resumen_dashboard_geografico (
    mes,
    pickup_location_id,
    dropoff_location_id
);

ANALYZE analytics.resumen_dashboard_geografico;


-- Comprobamos el tamaño del resumen y sus zonas.
SELECT
    COUNT(*) AS filas_resumen,
    SUM(total_viajes) AS total_viajes,
    COUNT(DISTINCT pickup_location_id) AS zonas_origen,
    COUNT(DISTINCT dropoff_location_id) AS zonas_destino
FROM analytics.resumen_dashboard_geografico;
