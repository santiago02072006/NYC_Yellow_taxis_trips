import os

from pyspark.sql import SparkSession


# Configuración de conexión
jdbc_url = (
    f"jdbc:postgresql://postgres:5432/"
    f"{os.environ['POSTGRES_DB']}"
)

# Crear sesión Spark y cargar el controlador JDBC
spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Prueba JDBC PostgreSQL")
    .config(
        "spark.jars",
        "/opt/spark/extra-jars/postgresql-42.7.14.jar"
    )
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Crear DataFrame de prueba
datos = [
    (1, "Conexion correcta"),
    (2, "Spark puede escribir"),
    (3, "Spark puede leer")
]

df = spark.createDataFrame(
    datos,
    ["id", "mensaje"]
)

# Escribir en PostgreSQL
(
    df.write
    .format("jdbc")
    .option("url", jdbc_url)
    .option("dbtable", "prueba_conexion")
    .option("user", os.environ["POSTGRES_USER"])
    .option("password", os.environ["POSTGRES_PASSWORD"])
    .option("driver", "org.postgresql.Driver")
    .mode("overwrite")
    .save()
)

print("ESCRITURA COMPLETADA")

# Leer nuevamente desde PostgreSQL
resultado = (
    spark.read
    .format("jdbc")
    .option("url", jdbc_url)
    .option("dbtable", "prueba_conexion")
    .option("user", os.environ["POSTGRES_USER"])
    .option("password", os.environ["POSTGRES_PASSWORD"])
    .option("driver", "org.postgresql.Driver")
    .load()
)

print("LECTURA DESDE POSTGRESQL:")
resultado.show(truncate=False)

spark.stop()
