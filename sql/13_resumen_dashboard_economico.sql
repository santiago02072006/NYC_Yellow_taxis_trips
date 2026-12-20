-- Preparamos el resumen de importes para el dashboard.

DROP TABLE IF EXISTS analytics.resumen_dashboard_economico;

CREATE TABLE analytics.resumen_dashboard_economico AS
SELECT
    v.mes,
    COALESCE(z.borough, 'N/A') AS borough,
    v.payment_type,

    COUNT(*) AS total_viajes,

    -- Total de tarifas registradas.
    COUNT(v.fare_amount) FILTER (
        WHERE v.fare_amount >= 0
    ) AS cantidad_tarifas_validas,

    SUM(v.fare_amount) FILTER (
        WHERE v.fare_amount >= 0
    ) AS suma_tarifas_validas,

    -- Total de propinas registradas.
    COUNT(v.tip_amount) FILTER (
        WHERE v.tip_amount >= 0
    ) AS cantidad_propinas_validas,

    SUM(v.tip_amount) FILTER (
        WHERE v.tip_amount >= 0
    ) AS suma_propinas_validas,

    -- Total de los importes de los viajes.
    COUNT(v.total_amount) FILTER (
        WHERE v.total_amount >= 0
    ) AS cantidad_importes_validos,

    SUM(v.total_amount) FILTER (
        WHERE v.total_amount >= 0
    ) AS suma_importes_validos

FROM analytics.viajes v

LEFT JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id

WHERE v.periodo_analisis_valido = TRUE

GROUP BY
    v.mes,
    COALESCE(z.borough, 'N/A'),
    v.payment_type;


-- Este índice ayuda con los filtros del dashboard.
CREATE INDEX idx_economico_filtros
ON analytics.resumen_dashboard_economico (
    mes,
    borough,
    payment_type
);

ANALYZE analytics.resumen_dashboard_economico;


-- Revisamos los totales del resumen.

SELECT
    COUNT(*) AS registros_resumen,
    SUM(total_viajes) AS total_viajes,
    SUM(cantidad_tarifas_validas) AS tarifas_validas,
    SUM(cantidad_propinas_validas) AS propinas_validas,
    SUM(cantidad_importes_validos) AS importes_validos
FROM analytics.resumen_dashboard_economico;

SELECT
    payment_type,
    SUM(total_viajes) AS total_viajes
FROM analytics.resumen_dashboard_economico
GROUP BY payment_type
ORDER BY payment_type;