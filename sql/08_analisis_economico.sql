-- ============================================================
-- 08. ANALISIS ECONOMICO - REFACTORIZADO CON IA
-- Periodo: enero - abril de 2026
-- ============================================================

-- Control de memoria para esta sesión de análisis.
-- Se deshabilita el paralelismo de consultas para evitar que
-- varios procesos incrementen simultáneamente el consumo de RAM.
SET work_mem = '64MB';
SET max_parallel_workers_per_gather = 0;


-- ============================================================
-- 1. ESTADISTICAS Y CALIDAD DE LOS COMPONENTES ECONOMICOS
-- ============================================================
-- Se identifican nulos, negativos y ceros.
-- Las estadísticas se calculan con valores no negativos.
--
-- OPTIMIZACION:
-- Se procesa un componente económico por consulta, evitando
-- expandir cada viaje en diez registros mediante LATERAL.
-- Se calculan la mediana y el P90 conjuntamente.


DROP TABLE IF EXISTS pg_temp.resultado_componentes_economicos;

CREATE TEMP TABLE resultado_componentes_economicos (
    orden SMALLINT,
    componente TEXT,
    total_registros BIGINT,
    registros_no_nulos BIGINT,
    valores_nulos BIGINT,
    valores_negativos BIGINT,
    valores_cero BIGINT,
    valores_positivos BIGINT,
    promedio_no_negativo NUMERIC,
    mediana_no_negativa NUMERIC,
    p90_no_negativo NUMERIC,
    maximo_no_negativo NUMERIC
);


-- 1.1 Tarifa
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(fare_amount) AS no_nulos,
        COUNT(*) FILTER (WHERE fare_amount IS NULL) AS nulos,
        COUNT(*) FILTER (WHERE fare_amount < 0) AS negativos,
        COUNT(*) FILTER (WHERE fare_amount = 0) AS ceros,
        COUNT(*) FILTER (WHERE fare_amount > 0) AS positivos,
        ROUND(
            AVG(fare_amount) FILTER (WHERE fare_amount >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY fare_amount)
            FILTER (WHERE fare_amount >= 0) AS percentiles,
        ROUND(
            MAX(fare_amount) FILTER (WHERE fare_amount >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    1, 'Tarifa', total, no_nulos, nulos, negativos, ceros, positivos,
    promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.2 Propina
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(tip_amount) AS no_nulos,
        COUNT(*) FILTER (WHERE tip_amount IS NULL) AS nulos,
        COUNT(*) FILTER (WHERE tip_amount < 0) AS negativos,
        COUNT(*) FILTER (WHERE tip_amount = 0) AS ceros,
        COUNT(*) FILTER (WHERE tip_amount > 0) AS positivos,
        ROUND(
            AVG(tip_amount) FILTER (WHERE tip_amount >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY tip_amount)
            FILTER (WHERE tip_amount >= 0) AS percentiles,
        ROUND(
            MAX(tip_amount) FILTER (WHERE tip_amount >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    2, 'Propina', total, no_nulos, nulos, negativos, ceros, positivos,
    promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.3 Importe total
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(total_amount) AS no_nulos,
        COUNT(*) FILTER (WHERE total_amount IS NULL) AS nulos,
        COUNT(*) FILTER (WHERE total_amount < 0) AS negativos,
        COUNT(*) FILTER (WHERE total_amount = 0) AS ceros,
        COUNT(*) FILTER (WHERE total_amount > 0) AS positivos,
        ROUND(
            AVG(total_amount) FILTER (WHERE total_amount >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY total_amount)
            FILTER (WHERE total_amount >= 0) AS percentiles,
        ROUND(
            MAX(total_amount) FILTER (WHERE total_amount >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    3, 'Importe total', total, no_nulos, nulos, negativos, ceros,
    positivos, promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.4 Cargo adicional
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(extra) AS no_nulos,
        COUNT(*) FILTER (WHERE extra IS NULL) AS nulos,
        COUNT(*) FILTER (WHERE extra < 0) AS negativos,
        COUNT(*) FILTER (WHERE extra = 0) AS ceros,
        COUNT(*) FILTER (WHERE extra > 0) AS positivos,
        ROUND(
            AVG(extra) FILTER (WHERE extra >= 0)::numeric, 2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY extra)
            FILTER (WHERE extra >= 0) AS percentiles,
        ROUND(
            MAX(extra) FILTER (WHERE extra >= 0)::numeric, 2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    4, 'Cargo adicional', total, no_nulos, nulos, negativos, ceros,
    positivos, promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.5 Impuesto MTA
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(mta_tax) AS no_nulos,
        COUNT(*) FILTER (WHERE mta_tax IS NULL) AS nulos,
        COUNT(*) FILTER (WHERE mta_tax < 0) AS negativos,
        COUNT(*) FILTER (WHERE mta_tax = 0) AS ceros,
        COUNT(*) FILTER (WHERE mta_tax > 0) AS positivos,
        ROUND(
            AVG(mta_tax) FILTER (WHERE mta_tax >= 0)::numeric, 2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY mta_tax)
            FILTER (WHERE mta_tax >= 0) AS percentiles,
        ROUND(
            MAX(mta_tax) FILTER (WHERE mta_tax >= 0)::numeric, 2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    5, 'Impuesto MTA', total, no_nulos, nulos, negativos, ceros,
    positivos, promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.6 Peajes
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(tolls_amount) AS no_nulos,
        COUNT(*) FILTER (WHERE tolls_amount IS NULL) AS nulos,
        COUNT(*) FILTER (WHERE tolls_amount < 0) AS negativos,
        COUNT(*) FILTER (WHERE tolls_amount = 0) AS ceros,
        COUNT(*) FILTER (WHERE tolls_amount > 0) AS positivos,
        ROUND(
            AVG(tolls_amount) FILTER (WHERE tolls_amount >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY tolls_amount)
            FILTER (WHERE tolls_amount >= 0) AS percentiles,
        ROUND(
            MAX(tolls_amount) FILTER (WHERE tolls_amount >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    6, 'Peajes', total, no_nulos, nulos, negativos, ceros, positivos,
    promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.7 Recargo de mejora
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(improvement_surcharge) AS no_nulos,
        COUNT(*) FILTER (
            WHERE improvement_surcharge IS NULL
        ) AS nulos,
        COUNT(*) FILTER (
            WHERE improvement_surcharge < 0
        ) AS negativos,
        COUNT(*) FILTER (
            WHERE improvement_surcharge = 0
        ) AS ceros,
        COUNT(*) FILTER (
            WHERE improvement_surcharge > 0
        ) AS positivos,
        ROUND(
            AVG(improvement_surcharge)
                FILTER (WHERE improvement_surcharge >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY improvement_surcharge)
            FILTER (WHERE improvement_surcharge >= 0) AS percentiles,
        ROUND(
            MAX(improvement_surcharge)
                FILTER (WHERE improvement_surcharge >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    7, 'Recargo de mejora', total, no_nulos, nulos, negativos, ceros,
    positivos, promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.8 Recargo de congestión
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(congestion_surcharge) AS no_nulos,
        COUNT(*) FILTER (
            WHERE congestion_surcharge IS NULL
        ) AS nulos,
        COUNT(*) FILTER (
            WHERE congestion_surcharge < 0
        ) AS negativos,
        COUNT(*) FILTER (
            WHERE congestion_surcharge = 0
        ) AS ceros,
        COUNT(*) FILTER (
            WHERE congestion_surcharge > 0
        ) AS positivos,
        ROUND(
            AVG(congestion_surcharge)
                FILTER (WHERE congestion_surcharge >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY congestion_surcharge)
            FILTER (WHERE congestion_surcharge >= 0) AS percentiles,
        ROUND(
            MAX(congestion_surcharge)
                FILTER (WHERE congestion_surcharge >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    8, 'Recargo congestion', total, no_nulos, nulos, negativos, ceros,
    positivos, promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.9 Cargo aeropuerto
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT("Airport_fee") AS no_nulos,
        COUNT(*) FILTER (WHERE "Airport_fee" IS NULL) AS nulos,
        COUNT(*) FILTER (WHERE "Airport_fee" < 0) AS negativos,
        COUNT(*) FILTER (WHERE "Airport_fee" = 0) AS ceros,
        COUNT(*) FILTER (WHERE "Airport_fee" > 0) AS positivos,
        ROUND(
            AVG("Airport_fee")
                FILTER (WHERE "Airport_fee" >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY "Airport_fee")
            FILTER (WHERE "Airport_fee" >= 0) AS percentiles,
        ROUND(
            MAX("Airport_fee")
                FILTER (WHERE "Airport_fee" >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    9, 'Cargo aeropuerto', total, no_nulos, nulos, negativos, ceros,
    positivos, promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- 1.10 Cargo de congestión CBD
WITH estadisticas AS (
    SELECT
        COUNT(*) AS total,
        COUNT(cbd_congestion_fee) AS no_nulos,
        COUNT(*) FILTER (
            WHERE cbd_congestion_fee IS NULL
        ) AS nulos,
        COUNT(*) FILTER (
            WHERE cbd_congestion_fee < 0
        ) AS negativos,
        COUNT(*) FILTER (
            WHERE cbd_congestion_fee = 0
        ) AS ceros,
        COUNT(*) FILTER (
            WHERE cbd_congestion_fee > 0
        ) AS positivos,
        ROUND(
            AVG(cbd_congestion_fee)
                FILTER (WHERE cbd_congestion_fee >= 0)::numeric,
            2
        ) AS promedio,
        PERCENTILE_CONT(ARRAY[0.50, 0.90])
            WITHIN GROUP (ORDER BY cbd_congestion_fee)
            FILTER (WHERE cbd_congestion_fee >= 0) AS percentiles,
        ROUND(
            MAX(cbd_congestion_fee)
                FILTER (WHERE cbd_congestion_fee >= 0)::numeric,
            2
        ) AS maximo
    FROM analytics.viajes
    WHERE periodo_analisis_valido = TRUE
)
INSERT INTO resultado_componentes_economicos
SELECT
    10, 'Cargo congestion CBD', total, no_nulos, nulos, negativos,
    ceros, positivos, promedio,
    ROUND((percentiles[1])::numeric, 2),
    ROUND((percentiles[2])::numeric, 2),
    maximo
FROM estadisticas;


-- Resultado consolidado de los diez componentes
SELECT
    componente,
    total_registros,
    registros_no_nulos,
    valores_nulos,
    valores_negativos,
    valores_cero,
    valores_positivos,
    promedio_no_negativo,
    mediana_no_negativa,
    p90_no_negativo,
    maximo_no_negativo
FROM resultado_componentes_economicos
ORDER BY orden;


-- 2. DISTRIBUCION DE TARIFAS SEGUN RANGOS
-- Se excluyen tarifas negativas y nulas.

SELECT
    CASE
        WHEN fare_amount = 0 THEN 'Tarifa cero'
        WHEN fare_amount <= 10 THEN 'Mayor que 0 hasta 10'
        WHEN fare_amount <= 20 THEN 'Mayor que 10 hasta 20'
        WHEN fare_amount <= 40 THEN 'Mayor que 20 hasta 40'
        WHEN fare_amount <= 60 THEN 'Mayor que 40 hasta 60'
        WHEN fare_amount <= 100 THEN 'Mayor que 60 hasta 100'
        ELSE 'Mayor que 100'
    END AS rango_tarifa,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS porcentaje
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND fare_amount >= 0
GROUP BY 1
ORDER BY MIN(fare_amount);


-- 3. DISTRIBUCION DE PROPINAS SEGUN RANGOS
-- Los valores nulos y negativos no se incluyen.

SELECT
    CASE
        WHEN tip_amount = 0 THEN 'Sin propina registrada'
        WHEN tip_amount <= 2 THEN 'Mayor que 0 hasta 2'
        WHEN tip_amount <= 5 THEN 'Mayor que 2 hasta 5'
        WHEN tip_amount <= 10 THEN 'Mayor que 5 hasta 10'
        WHEN tip_amount <= 20 THEN 'Mayor que 10 hasta 20'
        WHEN tip_amount <= 50 THEN 'Mayor que 20 hasta 50'
        ELSE 'Mayor que 50'
    END AS rango_propina,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS porcentaje
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND tip_amount >= 0
GROUP BY 1
ORDER BY MIN(tip_amount);


-- 4. DISTRIBUCION DEL IMPORTE TOTAL SEGUN RANGOS

SELECT
    CASE
        WHEN total_amount = 0 THEN 'Importe cero'
        WHEN total_amount <= 10 THEN 'Mayor que 0 hasta 10'
        WHEN total_amount <= 20 THEN 'Mayor que 10 hasta 20'
        WHEN total_amount <= 40 THEN 'Mayor que 20 hasta 40'
        WHEN total_amount <= 60 THEN 'Mayor que 40 hasta 60'
        WHEN total_amount <= 100 THEN 'Mayor que 60 hasta 100'
        ELSE 'Mayor que 100'
    END AS rango_importe,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS porcentaje
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND total_amount >= 0
GROUP BY 1
ORDER BY MIN(total_amount);


-- 5. IMPORTES SEGUN TIPO DE PAGO
-- Se muestran las cantidades y los promedios no negativos.
-- Los tipos de pago se conservan como categorías originales.

SELECT
    payment_type,
    COUNT(*) AS total_viajes,
    COUNT(fare_amount) AS tarifas_registradas,
    COUNT(tip_amount) AS propinas_registradas,
    COUNT(total_amount) AS importes_registrados,
    ROUND(AVG(fare_amount) FILTER
        (WHERE fare_amount >= 0)::numeric, 2) AS tarifa_promedio,
    ROUND(AVG(tip_amount) FILTER
        (WHERE tip_amount >= 0)::numeric, 2) AS propina_promedio,
    ROUND(AVG(total_amount) FILTER
        (WHERE total_amount >= 0)::numeric, 2) AS importe_promedio
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
GROUP BY payment_type
ORDER BY payment_type;


-- 6. EVOLUCION MENSUAL DE LOS IMPORTES
-- Se comparan promedios y medianas por mes.
-- Cada componente utiliza sus propios valores no negativos.

SELECT
    mes,
    COUNT(*) AS total_viajes,
    ROUND(AVG(fare_amount) FILTER
        (WHERE fare_amount >= 0)::numeric, 2) AS tarifa_promedio,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP
        (ORDER BY fare_amount)
        FILTER (WHERE fare_amount >= 0)::numeric, 2) AS tarifa_mediana,
    ROUND(AVG(tip_amount) FILTER
        (WHERE tip_amount >= 0)::numeric, 2) AS propina_promedio,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP
        (ORDER BY tip_amount)
        FILTER (WHERE tip_amount >= 0)::numeric, 2) AS propina_mediana,
    ROUND(AVG(total_amount) FILTER
        (WHERE total_amount >= 0)::numeric, 2) AS importe_promedio,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP
        (ORDER BY total_amount)
        FILTER (WHERE total_amount >= 0)::numeric, 2) AS importe_mediano
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
GROUP BY mes
ORDER BY mes;
