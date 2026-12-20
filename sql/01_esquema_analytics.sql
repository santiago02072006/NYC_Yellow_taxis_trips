-- Aquí guardamos las tablas del análisis.
CREATE SCHEMA IF NOT EXISTS analytics;

-- Esta tabla reúne los datos de cada viaje y sus indicadores.
CREATE TABLE IF NOT EXISTS analytics.viajes (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Datos que vienen de los viajes.
    "VendorID" INTEGER,
    tpep_pickup_datetime TIMESTAMP,
    tpep_dropoff_datetime TIMESTAMP,
    passenger_count BIGINT,
    trip_distance DOUBLE PRECISION,
    "RatecodeID" BIGINT,
    store_and_fwd_flag TEXT,
    "PULocationID" INTEGER,
    "DOLocationID" INTEGER,
    payment_type BIGINT,
    fare_amount DOUBLE PRECISION,
    extra DOUBLE PRECISION,
    mta_tax DOUBLE PRECISION,
    tip_amount DOUBLE PRECISION,
    tolls_amount DOUBLE PRECISION,
    improvement_surcharge DOUBLE PRECISION,
    total_amount DOUBLE PRECISION,
    congestion_surcharge DOUBLE PRECISION,
    "Airport_fee" DOUBLE PRECISION,
    cbd_congestion_fee DOUBLE PRECISION,

    -- Marcas para revisar datos incompletos o fuera de lo esperado.
    duracion_minutos DOUBLE PRECISION,
    duracion_valida BOOLEAN,
    fare_negativo BOOLEAN,
    total_negativo BOOLEAN,
    importe_negativo BOOLEAN,
    campos_operativos_nulos BOOLEAN,

    -- Marcas y fechas que usamos para filtrar el análisis.
    mes_archivo VARCHAR(7),
    periodo_analisis_valido BOOLEAN,
    distancia_extrema BOOLEAN,
    distancia_analisis_valida BOOLEAN,
    duracion_extrema BOOLEAN,
    duracion_analisis_valida BOOLEAN,
    tarifa_extrema BOOLEAN,
    propina_extrema BOOLEAN,
    peaje_extremo BOOLEAN,
    mes VARCHAR(7)
);

-- Este catálogo relaciona cada identificador con su zona.
CREATE TABLE IF NOT EXISTS analytics.zonas (
    location_id INTEGER PRIMARY KEY,
    borough TEXT,
    zone TEXT,
    service_zone TEXT
);
