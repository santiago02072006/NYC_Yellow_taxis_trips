
import os

from pyspark.sql import SparkSession


RUTA_PARQUET = "/app/data/processed/yellow_taxi_limpio"
TABLA_DESTINO = "analytics.viajes"
REGISTROS_ESPERADOS = 14_908_446

JDBC_URL = (
    f"jdbc:postgresql://postgres:5432/"
    f"{os.environ['POSTGRES_DB']}"
)

COLUMNAS = [
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "RatecodeID",
    "store_and_fwd_flag",
    "PULocationID",
    "DOLocationID",
    "payment_type",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "Airport_fee",
    "cbd_congestion_fee",
    "duracion_minutos",
    "duracion_valida",
    "fare_negativo",
    "total_negativo",
    "importe_negativo",
    "campos_operativos_nulos",
    "mes_archivo",
    "periodo_analisis_valido",
    "distancia_extrema",
    "distancia_analisis_valida",
    "duracion_extrema",
    "duracion_analisis_valida",
    "tarifa_extrema",
    "propina_extrema",
    "peaje_extremo",
    "mes"
]


spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Carga definitiva NYC Taxi PostgreSQL")
    .config(
        "spark.jars",
        "/opt/spark/extra-jars/postgresql-42.7.14.jar"
    )
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

usuario = os.environ["POSTGRES_USER"]
contrasena = os.environ["POSTGRES_PASSWORD"]

try:
    # Comprobar que PostgreSQL está vacío
    tabla_actual = (
        spark.read
        .format("jdbc")
        .option("url", JDBC_URL)
        .option("dbtable", TABLA_DESTINO)
        .option("user", usuario)
        .option("password", contrasena)
        .option("driver", "org.postgresql.Driver")
        .load()
    )

    cantidad_actual = tabla_actual.count()

    if cantidad_actual != 0:
        raise RuntimeError(
            f"La tabla contiene {cantidad_actual} registros. "
            "Se cancela la carga para evitar duplicados."
        )

    # Leer los datos limpios
    df = (
        spark.read
        .parquet(RUTA_PARQUET)
        .select(*COLUMNAS)
    )

    cantidad_origen = df.count()

    print("REGISTROS EN PARQUET:", cantidad_origen)
    print("COLUMNAS:", len(df.columns))

    if cantidad_origen != REGISTROS_ESPERADOS:
        raise RuntimeError(
            "La cantidad de registros no coincide con la esperada."
        )

    # Distribuir la escritura en dos particiones
    df = df.repartition(2)

    print("INICIANDO CARGA EN POSTGRESQL...")

    (
        df.write
        .format("jdbc")
        .option("url", JDBC_URL)
        .option("dbtable", TABLA_DESTINO)
        .option("user", usuario)
        .option("password", contrasena)
        .option("driver", "org.postgresql.Driver")
        .option("batchsize", "5000")
        .option("numPartitions", "2")
        .mode("append")
        .save()
    )

    print("ESCRITURA COMPLETADA")

    # Verificar cantidad final en PostgreSQL
    resultado = (
        spark.read
        .format("jdbc")
        .option("url", JDBC_URL)
        .option("dbtable", TABLA_DESTINO)
        .option("user", usuario)
        .option("password", contrasena)
        .option("driver", "org.postgresql.Driver")
        .load()
    )

    cantidad_final = resultado.count()

    print("REGISTROS FINALES EN POSTGRESQL:", cantidad_final)

    if cantidad_final != REGISTROS_ESPERADOS:
        raise RuntimeError(
            "La cantidad final no coincide con la esperada."
        )

    print("VALIDACIÓN EXITOSA: CARGA COMPLETA")

finally:
    spark.stop()
