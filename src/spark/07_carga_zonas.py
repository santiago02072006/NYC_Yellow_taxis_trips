
import os

from pyspark.sql import SparkSession


RUTA_CSV = "/app/data/reference/taxi_zone_lookup.csv"
TABLA_DESTINO = "analytics.zonas"

JDBC_URL = (
    f"jdbc:postgresql://postgres:5432/"
    f"{os.environ['POSTGRES_DB']}"
)

spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Carga zonas NYC PostgreSQL")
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
    # Leer catálogo de zonas
    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(RUTA_CSV)
    )

    print("ESQUEMA DEL CATÁLOGO:")
    df.printSchema()

    print("REGISTROS EN EL CSV:", df.count())

    print("MUESTRA:")
    df.show(10, truncate=False)

    # Verificar cantidad esperada
    if df.count() != 265:
        raise RuntimeError(
            "La cantidad de registros no coincide con la esperada."
        )

    # Adaptar nombres al esquema PostgreSQL
    df = df.selectExpr(
        "LocationID AS location_id",
        "Borough AS borough",
        "Zone AS zone",
        "service_zone"
    )

    # Comprobar que la tabla destino esté vacía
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

    if tabla_actual.count() != 0:
        raise RuntimeError(
            "La tabla zonas no está vacía. Se cancela la carga."
        )

    # Cargar en PostgreSQL
    (
        df.write
        .format("jdbc")
        .option("url", JDBC_URL)
        .option("dbtable", TABLA_DESTINO)
        .option("user", usuario)
        .option("password", contrasena)
        .option("driver", "org.postgresql.Driver")
        .mode("append")
        .save()
    )

    print("CARGA DE ZONAS COMPLETADA")

    # Validación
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

    print("REGISTROS EN POSTGRESQL:", cantidad_final)

    if cantidad_final != 265:
        raise RuntimeError(
            "La cantidad final de zonas no coincide."
        )

    print("VALIDACIÓN EXITOSA")

finally:
    spark.stop()
