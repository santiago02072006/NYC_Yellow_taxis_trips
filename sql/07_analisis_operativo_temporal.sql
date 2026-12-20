-- Comparamos los datos de los viajes según el momento en que ocurren

-- Distancia y duración promedio para cada día de la semana

SELECT
    EXTRACT(ISODOW FROM tpep_pickup_datetime)::INTEGER
        AS numero_dia,
    TO_CHAR(tpep_pickup_datetime, 'TMDay') AS dia_semana,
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
  AND distancia_analisis_valida = TRUE
  AND duracion_analisis_valida = TRUE
GROUP BY
    EXTRACT(ISODOW FROM tpep_pickup_datetime),
    TO_CHAR(tpep_pickup_datetime, 'TMDay')
ORDER BY numero_dia;


-- Distancia y duración promedio para cada hora de recogida

SELECT
    EXTRACT(HOUR FROM tpep_pickup_datetime)::INTEGER
        AS hora,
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
  AND distancia_analisis_valida = TRUE
  AND duracion_analisis_valida = TRUE
GROUP BY EXTRACT(HOUR FROM tpep_pickup_datetime)
ORDER BY hora;


-- Agrupamos los viajes según su rango de distancia

SELECT
    CASE
        WHEN trip_distance <= 1 THEN '0 a 1 milla'
        WHEN trip_distance <= 3 THEN 'Mas de 1 a 3'
        WHEN trip_distance <= 5 THEN 'Mas de 3 a 5'
        WHEN trip_distance <= 10 THEN 'Mas de 5 a 10'
        WHEN trip_distance <= 20 THEN 'Mas de 10 a 20'
        WHEN trip_distance <= 50 THEN 'Mas de 20 a 50'
        ELSE 'Mas de 50 a 100'
    END AS rango_distancia,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS porcentaje
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND distancia_analisis_valida = TRUE
GROUP BY 1
ORDER BY MIN(trip_distance);


-- Agrupamos los viajes según su rango de duración

SELECT
    CASE
        WHEN duracion_minutos <= 5 THEN 'Hasta 5 minutos'
        WHEN duracion_minutos <= 10 THEN 'Mas de 5 a 10'
        WHEN duracion_minutos <= 15 THEN 'Mas de 10 a 15'
        WHEN duracion_minutos <= 30 THEN 'Mas de 15 a 30'
        WHEN duracion_minutos <= 45 THEN 'Mas de 30 a 45'
        WHEN duracion_minutos <= 60 THEN 'Mas de 45 a 60'
        WHEN duracion_minutos <= 120 THEN 'Mas de 60 a 120'
        ELSE 'Mas de 120 a 1440'
    END AS rango_duracion,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS porcentaje
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
  AND duracion_analisis_valida = TRUE
GROUP BY 1
ORDER BY MIN(duracion_minutos);
