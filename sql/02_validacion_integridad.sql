-- Revisamos que las zonas tengan identificadores únicos y completos.
SELECT
    COUNT(*) AS total_zonas,
    COUNT(DISTINCT location_id) AS identificadores_unicos,
    COUNT(*) FILTER (WHERE location_id IS NULL) AS identificadores_nulos
FROM analytics.zonas;


-- Vemos si las recogidas tienen una zona asociada.
SELECT
    COUNT(*) AS total_viajes,
    COUNT(*) FILTER (
        WHERE v."PULocationID" IS NULL
    ) AS identificadores_nulos,
    COUNT(*) FILTER (
        WHERE v."PULocationID" IS NOT NULL
          AND z.location_id IS NULL
    ) AS identificadores_sin_catalogo
FROM analytics.viajes v
LEFT JOIN analytics.zonas z
    ON v."PULocationID" = z.location_id;


-- Vemos si los destinos tienen una zona asociada.
SELECT
    COUNT(*) AS total_viajes,
    COUNT(*) FILTER (
        WHERE v."DOLocationID" IS NULL
    ) AS identificadores_nulos,
    COUNT(*) FILTER (
        WHERE v."DOLocationID" IS NOT NULL
          AND z.location_id IS NULL
    ) AS identificadores_sin_catalogo
FROM analytics.viajes v
LEFT JOIN analytics.zonas z
    ON v."DOLocationID" = z.location_id;


-- Confirmamos cuántos viajes tienen ambas zonas sin duplicarlos.
SELECT
    COUNT(*) AS viajes_originales,
    COUNT(*) FILTER (
        WHERE v."PULocationID" IS NOT NULL
          AND origen.location_id IS NOT NULL
          AND v."DOLocationID" IS NOT NULL
          AND destino.location_id IS NOT NULL
    ) AS viajes_con_ambas_zonas
FROM analytics.viajes v
LEFT JOIN analytics.zonas origen
    ON v."PULocationID" = origen.location_id
LEFT JOIN analytics.zonas destino
    ON v."DOLocationID" = destino.location_id;
