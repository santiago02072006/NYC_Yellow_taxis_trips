-- Revisamos pasajeros, distancias y duración de los viajes
-- El periodo de análisis va de enero a abril de 2026


-- Vemos cuántos viajes hay para cada cantidad de pasajeros
-- Dejamos todos los valores para detectar casos poco comunes

SELECT
    passenger_count,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS porcentaje
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
GROUP BY passenger_count
ORDER BY passenger_count;


-- Resumimos las distancias entre 0 y 100 millas

SELECT
    COUNT(*) AS viajes_con_distancia_valida,
    ROUND(AVG(trip_distance)::numeric, 2) AS promedio_millas,
    ROUND(
        PERCENTILE_CONT(0.50) WITHIN GROUP
        (ORDER BY trip_distance)::numeric, 2
    ) AS mediana_millas,
    ROUND(
        PERCENTILE_CONT(0.25) WITHIN GROUP
        (ORDER BY trip_distance)::numeric, 2
    ) AS p25_millas,
    ROUND(
        PERCENTILE_CONT(0.75) WITHIN GROUP
        (ORDER BY trip_distance)::numeric, 2
    ) AS p75_millas,
    ROUND(
        PERCENTILE_CONT(0.90) WITHIN GROUP
        (ORDER BY trip_distance)::numeric, 2
    ) AS p90_millas,
    ROUND(
        PERCENTILE_CONT(0.95) WITHIN GROUP
        (ORDER BY trip_distance)::numeric, 2
    ) AS p95_millas,
    ROUND(MAX(trip_distance)::numeric, 2) AS maximo_millas
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND distancia_analisis_valida = TRUE;


-- Separamos los viajes por tipo de distancia, incluidos los casos extremos

SELECT
    COUNT(*) AS total_viajes,
    COUNT(*) FILTER (
        WHERE distancia_analisis_valida = TRUE
    ) AS distancia_valida,
    COUNT(*) FILTER (
        WHERE trip_distance = 0
    ) AS distancia_cero,
    COUNT(*) FILTER (
        WHERE distancia_extrema = TRUE
    ) AS distancia_extrema,
    COUNT(*) FILTER (
        WHERE trip_distance < 0
    ) AS distancia_negativa
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE;


-- Resumimos las duraciones mayores que 0 y de hasta 1440 minutos

SELECT
    COUNT(*) AS viajes_con_duracion_valida,
    ROUND(AVG(duracion_minutos)::numeric, 2) AS promedio_minutos,
    ROUND(
        PERCENTILE_CONT(0.50) WITHIN GROUP
        (ORDER BY duracion_minutos)::numeric, 2
    ) AS mediana_minutos,
    ROUND(
        PERCENTILE_CONT(0.25) WITHIN GROUP
        (ORDER BY duracion_minutos)::numeric, 2
    ) AS p25_minutos,
    ROUND(
        PERCENTILE_CONT(0.75) WITHIN GROUP
        (ORDER BY duracion_minutos)::numeric, 2
    ) AS p75_minutos,
    ROUND(
        PERCENTILE_CONT(0.90) WITHIN GROUP
        (ORDER BY duracion_minutos)::numeric, 2
    ) AS p90_minutos,
    ROUND(
        PERCENTILE_CONT(0.95) WITHIN GROUP
        (ORDER BY duracion_minutos)::numeric, 2
    ) AS p95_minutos,
    ROUND(MAX(duracion_minutos)::numeric, 2) AS maximo_minutos
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND duracion_analisis_valida = TRUE;


-- Separamos los viajes por tipo de duración

SELECT
    COUNT(*) AS total_viajes,
    COUNT(*) FILTER (
        WHERE duracion_analisis_valida = TRUE
    ) AS duracion_valida,
    COUNT(*) FILTER (
        WHERE duracion_minutos = 0
    ) AS duracion_cero,
    COUNT(*) FILTER (
        WHERE duracion_minutos < 0
    ) AS duracion_negativa,
    COUNT(*) FILTER (
        WHERE duracion_extrema = TRUE
    ) AS duracion_extrema
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE;


-- Comparamos distancia y duración según la cantidad de pasajeros
-- Solo contamos viajes con distancia y duración válidas

SELECT
    passenger_count,
    COUNT(*) AS total_viajes,
    ROUND(AVG(trip_distance)::numeric, 2) AS promedio_millas,
    ROUND(AVG(duracion_minutos)::numeric, 2) AS promedio_minutos,
    ROUND(
        PERCENTILE_CONT(0.50) WITHIN GROUP
        (ORDER BY trip_distance)::numeric, 2
    ) AS mediana_millas,
    ROUND(
        PERCENTILE_CONT(0.50) WITHIN GROUP
        (ORDER BY duracion_minutos)::numeric, 2
    ) AS mediana_minutos
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND passenger_count > 0
  AND distancia_analisis_valida = TRUE
  AND duracion_analisis_valida = TRUE
GROUP BY passenger_count
ORDER BY passenger_count;
