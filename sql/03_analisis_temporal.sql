-- Contamos los viajes de cada mes y su parte del total.

SELECT
    mes,
    COUNT(*) AS total_viajes,
    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (),
        2
    ) AS porcentaje
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
GROUP BY mes
ORDER BY mes;


-- Contamos los viajes para cada día de la semana.

SELECT
    EXTRACT(ISODOW FROM tpep_pickup_datetime)::INTEGER
        AS numero_dia,
    CASE EXTRACT(ISODOW FROM tpep_pickup_datetime)
        WHEN 1 THEN 'Lunes'
        WHEN 2 THEN 'Martes'
        WHEN 3 THEN 'Miercoles'
        WHEN 4 THEN 'Jueves'
        WHEN 5 THEN 'Viernes'
        WHEN 6 THEN 'Sabado'
        WHEN 7 THEN 'Domingo'
    END AS dia_semana,
    COUNT(*) AS total_viajes
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
GROUP BY numero_dia, dia_semana
ORDER BY numero_dia;


-- Contamos los viajes para cada hora del día.

SELECT
    EXTRACT(HOUR FROM tpep_pickup_datetime)::INTEGER
        AS hora,
    COUNT(*) AS total_viajes
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
GROUP BY hora
ORDER BY hora;


-- Comparamos los viajes según el día y la hora.

SELECT
    EXTRACT(ISODOW FROM tpep_pickup_datetime)::INTEGER
        AS numero_dia,
    EXTRACT(HOUR FROM tpep_pickup_datetime)::INTEGER
        AS hora,
    COUNT(*) AS total_viajes
FROM analytics.viajes
WHERE periodo_analisis_valido = TRUE
GROUP BY numero_dia, hora
ORDER BY numero_dia, hora;
