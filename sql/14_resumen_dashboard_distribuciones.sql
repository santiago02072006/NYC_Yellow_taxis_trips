-- Preparamos los rangos de importes que verá el dashboard.

DROP TABLE IF EXISTS analytics.resumen_dashboard_distribuciones;

CREATE TABLE analytics.resumen_dashboard_distribuciones AS

-- Agrupamos los viajes según el valor de la tarifa.
SELECT
    v.mes,
    COALESCE(z.borough, 'N/A') AS borough,
    'Tarifa' AS dimension,

    CASE
        WHEN v.fare_amount = 0 THEN '0 USD'
        WHEN v.fare_amount <= 10 THEN 'Mayor a 0 - 10 USD'
        WHEN v.fare_amount <= 20 THEN 'Mayor a 10 - 20 USD'
        WHEN v.fare_amount <= 40 THEN 'Mayor a 20 - 40 USD'
        WHEN v.fare_amount <= 60 THEN 'Mayor a 40 - 60 USD'
        WHEN v.fare_amount <= 100 THEN 'Mayor a 60 - 100 USD'
        ELSE 'Mayor a 100 USD'
    END AS categoria,

    CASE
        WHEN v.fare_amount = 0 THEN 1
        WHEN v.fare_amount <= 10 THEN 2
        WHEN v.fare_amount <= 20 THEN 3
        WHEN v.fare_amount <= 40 THEN 4
        WHEN v.fare_amount <= 60 THEN 5
        WHEN v.fare_amount <= 100 THEN 6
        ELSE 7
    END AS orden,

    COUNT(*) AS total_viajes

FROM analytics.viajes v
LEFT JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id

WHERE v.periodo_analisis_valido = TRUE
  AND v.fare_amount >= 0

GROUP BY
    v.mes,
    COALESCE(z.borough, 'N/A'),
    categoria,
    orden

UNION ALL

-- Agrupamos los viajes según su importe total
SELECT
    v.mes,
    COALESCE(z.borough, 'N/A') AS borough,
    'Importe total' AS dimension,

    CASE
        WHEN v.total_amount = 0 THEN '0 USD'
        WHEN v.total_amount <= 10 THEN 'Mayor a 0 - 10 USD'
        WHEN v.total_amount <= 20 THEN 'Mayor a 10 - 20 USD'
        WHEN v.total_amount <= 40 THEN 'Mayor a 20 - 40 USD'
        WHEN v.total_amount <= 60 THEN 'Mayor a 40 - 60 USD'
        WHEN v.total_amount <= 100 THEN 'Mayor a 60 - 100 USD'
        ELSE 'Mayor a 100 USD'
    END AS categoria,

    CASE
        WHEN v.total_amount = 0 THEN 1
        WHEN v.total_amount <= 10 THEN 2
        WHEN v.total_amount <= 20 THEN 3
        WHEN v.total_amount <= 40 THEN 4
        WHEN v.total_amount <= 60 THEN 5
        WHEN v.total_amount <= 100 THEN 6
        ELSE 7
    END AS orden,

    COUNT(*) AS total_viajes

FROM analytics.viajes v
LEFT JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id

WHERE v.periodo_analisis_valido = TRUE
  AND v.total_amount >= 0

GROUP BY
    v.mes,
    COALESCE(z.borough, 'N/A'),
    categoria,
    orden;


-- Este índice ayuda a filtrar y ordenar los resultados
CREATE INDEX idx_distribuciones_economicas
ON analytics.resumen_dashboard_distribuciones (
    dimension,
    mes,
    borough,
    orden
);

ANALYZE analytics.resumen_dashboard_distribuciones;


-- Revisamos los totales de cada grupo

SELECT
    dimension,
    SUM(total_viajes) AS total_viajes
FROM analytics.resumen_dashboard_distribuciones
GROUP BY dimension
ORDER BY dimension;

SELECT
    dimension,
    categoria,
    SUM(total_viajes) AS total_viajes
FROM analytics.resumen_dashboard_distribuciones
GROUP BY dimension, categoria, orden
ORDER BY dimension, orden;