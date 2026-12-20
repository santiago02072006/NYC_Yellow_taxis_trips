
# ESTE ARCHIVO ES SOLO PARA PRUEBAS, SI SE EJECUTA RECUERDE QUE LA TABLA RELACIONADA 
# DEBE SER VACIADA POSTERIORMENTE PARA EVITAR DUPLICADOS O ERRORES EN LA CARGA

import os

from pyspark.sql import SparkSession


# Configuración
RUTA_PARQUET = "/app/data/processed/yellow_taxi_limpio"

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

# Iniciar Spark
spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Prueba carga PostgreSQL")
    .config(
        "spark.jars",
        "/opt/spark/extra-jars/postgresql-42.7.14.jar"
    )
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Credenciales
usuario = os.environ["POSTGRES_USER"]
contrasena = os.environ["POSTGRES_PASSWORD"]

# Verificar que la tabla esté vacía
tabla_actual = (
    spark.read
    .format("jdbc")
    .option("url", JDBC_URL)
    .option("dbtable", "analytics.viajes")
    .option("user", usuario)
    .option("password", contrasena)
    .option("driver", "org.postgresql.Driver")
    .load()
)

cantidad_actual = tabla_actual.count()

if cantidad_actual != 0:
    raise RuntimeError(
        f"La tabla no está vacía: contiene {cantidad_actual} registros. "
        "Se cancela la prueba para evitar duplicados."
    )

# Leer una muestra del Parquet limpio
df = (
    spark.read
    .parquet(RUTA_PARQUET)
    .select(*COLUMNAS)
    .limit(10)
)

print("REGISTROS DE PRUEBA:", df.count())
print("COLUMNAS:", len(df.columns))

# Escribir en PostgreSQL
(
    df.write
    .format("jdbc")
    .option("url", JDBC_URL)
    .option("dbtable", "analytics.viajes")
    .option("user", usuario)
    .option("password", contrasena)
    .option("driver", "org.postgresql.Driver")
    .option("batchsize", "1000")
    .mode("append")
    .save()
)

print("ESCRITURA DE PRUEBA COMPLETADA")

# Leer los registros desde PostgreSQL
resultado = (
    spark.read
    .format("jdbc")
    .option("url", JDBC_URL)
    .option("dbtable", "analytics.viajes")
    .option("user", usuario)
    .option("password", contrasena)
    .option("driver", "org.postgresql.Driver")
    .load()
)

print("REGISTROS EN POSTGRESQL:", resultado.count())
resultado.select("id", "VendorID", "mes", "total_amount").show(
    10, truncate=False
)

spark.stop()
