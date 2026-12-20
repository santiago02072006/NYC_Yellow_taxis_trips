-- Reparto de viajes según el borough de recogida.

SELECT
    z.borough,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (),
        2
    ) AS porcentaje
FROM analytics.viajes v
JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id
WHERE v.periodo_analisis_valido = TRUE
GROUP BY z.borough
ORDER BY total_viajes DESC;


-- Reparto de viajes según el borough de destino.

SELECT
    z.borough,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (),
        2
    ) AS porcentaje
FROM analytics.viajes v
JOIN analytics.zonas z
    ON v."DOLocationID" = z.location_id
WHERE v.periodo_analisis_valido = TRUE
GROUP BY z.borough
ORDER BY total_viajes DESC;


-- Las 15 zonas donde más se inicia un viaje.

SELECT
    z.borough,
    z.zone,
    COUNT(*) AS total_recogidas
FROM analytics.viajes v
JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id
WHERE v.periodo_analisis_valido = TRUE
GROUP BY z.borough, z.zone
ORDER BY total_recogidas DESC
LIMIT 15;


-- Las 15 zonas a las que más se llega.

SELECT
    z.borough,
    z.zone,
    COUNT(*) AS total_destinos
FROM analytics.viajes v
JOIN analytics.zonas z
    ON v."DOLocationID" = z.location_id
WHERE v.periodo_analisis_valido = TRUE
GROUP BY z.borough, z.zone
ORDER BY total_destinos DESC
LIMIT 15;


-- Las 20 rutas más frecuentes entre zonas.

SELECT
    origen.borough AS borough_origen,
    origen.zone AS zona_origen,
    destino.borough AS borough_destino,
    destino.zone AS zona_destino,
    COUNT(*) AS total_viajes
FROM analytics.viajes v
JOIN analytics.zonas origen
    ON v."PULocationID" = origen.location_id
JOIN analytics.zonas destino
    ON v."DOLocationID" = destino.location_id
WHERE v.periodo_analisis_valido = TRUE
GROUP BY
    origen.borough,
    origen.zone,
    destino.borough,
    destino.zone
ORDER BY total_viajes DESC
LIMIT 20;


-- Reparto de viajes según la zona de servicio de recogida.

SELECT
    z.service_zone,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (),
        2
    ) AS porcentaje
FROM analytics.viajes v
JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id
WHERE v.periodo_analisis_valido = TRUE
GROUP BY z.service_zone
ORDER BY total_viajes DESC;
