
# Importar las herramientas de Spark y las funciones auxiliares.
from pyspark.sql import SparkSession
from pyspark import StorageLevel
from pyspark.sql.functions import (
    col, input_file_name, regexp_extract,
    sum, when, unix_timestamp, count, sha2,
    to_json, struct, lit, coalesce, timestamp_diff
)
from functools import reduce

# Iniciar Spark para procesar los datos localmente.
spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Calidad de datos - NYC Yellow Taxi")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Calcular la duración del viaje en microsegundos.
duracion = timestamp_diff(
    "MICROSECOND",
    col("tpep_pickup_datetime"),
    col("tpep_dropoff_datetime")
) / 60_000_000.0

# Leer los archivos Parquet, extraer el mes del nombre y guardar los datos en disco.
df = (
    spark.read.parquet("/app/data/raw/yellow_tripdata_2026-*.parquet")
    .withColumn(
        "mes",
        regexp_extract(input_file_name(), r"yellow_tripdata_(\d{4}-\d{2})", 1)
    )
).persist(StorageLevel.DISK_ONLY)

# Calcular la duración en segundos para detectar viajes sin duración válida.
duracion = (
    unix_timestamp("tpep_dropoff_datetime")
    - unix_timestamp("tpep_pickup_datetime")
)

# Indicar qué columnas operativas se revisarán para detectar valores nulos.
columnas_nulas = [
    "passenger_count",
    "RatecodeID",
    "store_and_fwd_flag",
    "congestion_surcharge",
    "Airport_fee"
]

# Crear una condición que se cumple cuando las cinco columnas son nulas.
condicion_todos_nulos = reduce(
    lambda a, b: a & b,
    [col(c).isNull() for c in columnas_nulas]
)

# Añadir al DataFrame la duración en minutos y marcas para cada anomalía.
df_preparado = (
    df.withColumn("duracion_minutos", duracion / 60.0)
    .withColumn("duracion_valida", col("duracion_minutos") > 0)
    .withColumn("fare_negativo", col("fare_amount") < 0)
    .withColumn("total_negativo", col("total_amount") < 0)
    .withColumn(
        "importe_negativo",
        (col("fare_amount") < 0) | (col("total_amount") < 0)
    )
    .withColumn("campos_operativos_nulos", condicion_todos_nulos)
)

# Preparar conteos de registros, valores nulos y anomalías.
metricas = [count("*").alias("total")]
metricas.extend(
    sum(when(col(c).isNull(), 1).otherwise(0)).alias(f"nulo__{c}")
    for c in df.columns
)
metricas.extend([
    sum(when(duracion <= 0, 1).otherwise(0)).alias("anomalia__Duración cero o negativa"),
    sum(when(col("trip_distance") < 0, 1).otherwise(0)).alias("anomalia__Distancia negativa"),
    sum(when(col("passenger_count") < 0, 1).otherwise(0)).alias("anomalia__Pasajeros negativos"),
    sum(when(col("fare_amount") < 0, 1).otherwise(0)).alias("anomalia__Tarifa negativa"),
    sum(when(col("total_amount") < 0, 1).otherwise(0)).alias("anomalia__Importe total negativo"),
    sum(when(col("campos_operativos_nulos"), 1).otherwise(0)).alias("cinco_campos_nulos"),
    sum(when(col("duracion_minutos") > 0, 1).otherwise(0)).alias("duracion_positiva"),
    sum(when(col("duracion_minutos") == 0, 1).otherwise(0)).alias("duracion_cero"),
    sum(when(col("duracion_minutos") < 0, 1).otherwise(0)).alias("duracion_negativa"),
    sum(when(col("fare_negativo"), 1).otherwise(0)).alias("tarifa_negativa"),
    sum(when(col("total_negativo"), 1).otherwise(0)).alias("total_negativo"),
    sum(when(col("importe_negativo"), 1).otherwise(0)).alias("algun_importe_negativo")
])

# Ejecutar las métricas en una sola agregación y convertir el resultado a un diccionario.
estadisticas = df_preparado.agg(*metricas).first().asDict()


# Detectar registros duplicados comparando los campos originales.
print("\n=== DETECCIÓN DE DUPLICADOS ===")

# Excluir la columna derivada; comparar solo los 20 campos originales.
columnas_originales = [c for c in df.columns if c != "mes"]

# Generar una huella SHA-256 por registro.
df_hash = df.select(
    sha2(
        to_json(struct(*[col(c) for c in columnas_originales])),
        256
    ).alias("hash")
)

# Agrupar las huellas y contar sus repeticiones.
grupos = (
    df_hash
    .repartition(200, col("hash"))
    .groupBy("hash")
    .count()
    .filter(col("count") > 1)
)

# Calcular grupos duplicados y filas repetidas.
resultado = grupos.agg(
    count("*").alias("grupos_duplicados"),
    coalesce(
        sum(col("count") - 1), lit(0)
    ).alias("registros_duplicados")
).first()

print(f"Grupos duplicados: {resultado['grupos_duplicados']:,}")
print(f"Registros duplicados: {resultado['registros_duplicados']:,}")


# Mostrar el total de registros analizados.
total = estadisticas["total"]
print(f"\nTOTAL DE REGISTROS: {total:,}")

# Mostrar cuántos valores nulos hay en cada columna.
print("\n=== VALORES NULOS ===")

nulos = {
    c: estadisticas[f"nulo__{c}"]
    for c in df.columns
}

for columna, cantidad in nulos.items():
    print(f"{columna}: {cantidad:,}")


# Mostrar el conteo de cada anomalía detectada.
print("\n=== VALORES ANÓMALOS ===")

condiciones = {
    "Duración cero o negativa": duracion <= 0,
    "Distancia negativa": col("trip_distance") < 0,
    "Pasajeros negativos": col("passenger_count") < 0,
    "Tarifa negativa": col("fare_amount") < 0,
    "Importe total negativo": col("total_amount") < 0
}

resultados = {
    nombre: estadisticas[f"anomalia__{nombre}"]
    for nombre in condiciones
}

for nombre, cantidad in resultados.items():
    print(f"{nombre}: {cantidad:,}")


# Resumir cuántos registros tienen nulas todas las columnas operativas.
print("\n=== RELACIÓN ENTRE LOS VALORES NULOS ===")
todos_nulos = estadisticas["cinco_campos_nulos"]

print(f"Registros con las cinco columnas nulas: {todos_nulos:,}")

# Mostrar los conteos de duraciones cero y negativas.
print("\n=== DURACIONES NO VÁLIDAS ===")
print("Duración cero:", estadisticas["duracion_cero"])
print("Duración negativa:", estadisticas["duracion_negativa"])

# Comparar qué combinaciones de tarifa e importe total negativos aparecen.
print("\n=== COMBINACIONES DE IMPORTES NEGATIVOS ===")

df.groupBy(
    (col("fare_amount") < 0).alias("tarifa_negativa"),
    (col("total_amount") < 0).alias("total_negativo")
).count().orderBy(
    "tarifa_negativa", "total_negativo"
).show()


# Revisar ejemplos de registros con valores nulos.
print("\n=== MUESTRA DE REGISTROS CON NULOS ===")
df.filter(
    col("passenger_count").isNull()
).select(
    "VendorID", "tpep_pickup_datetime",
    "RatecodeID", "store_and_fwd_flag",
    "congestion_surcharge", "Airport_fee",
    "payment_type", "total_amount"
).show(5, truncate=False)

# Revisar ejemplos de viajes con duración cero.
print("\n=== MUESTRA DE DURACIONES CERO ===")
df.filter(duracion == 0).select(
    "tpep_pickup_datetime", "tpep_dropoff_datetime",
    "trip_distance", "fare_amount", "total_amount"
).show(10, truncate=False)

# Revisar ejemplos de viajes con duración negativa.
print("\n=== REGISTROS CON DURACIÓN NEGATIVA ===")
df.filter(duracion < 0).select(
    "tpep_pickup_datetime", "tpep_dropoff_datetime",
    "trip_distance", "fare_amount", "total_amount"
).show(10, truncate=False)

# Revisar ejemplos de registros con tarifa o importe total negativos.
print("\n=== MUESTRA DE IMPORTES NEGATIVOS ===")
df.filter(
    (col("fare_amount") < 0) |
    (col("total_amount") < 0)
).select(
    "VendorID", "payment_type", "fare_amount",
    "extra", "mta_tax", "tip_amount",
    "tolls_amount", "total_amount"
).show(15, truncate=False)


# Resumir valores nulos e importes negativos por tipo de pago.
print("\n=== NULOS SEGÚN TIPO DE PAGO ===")

resumen_pago = df.groupBy("payment_type").agg(
    count("*").alias("registros"),
    sum(when(col("passenger_count").isNull(), 1).otherwise(0))
        .alias("pasajeros_nulos"),
    sum(when(col("RatecodeID").isNull(), 1).otherwise(0))
        .alias("tarifas_nulas"),
    sum(when(col("fare_amount") < 0, 1).otherwise(0))
        .alias("tarifas_negativas"),
    sum(when(col("total_amount") < 0, 1).otherwise(0))
        .alias("totales_negativos")
).orderBy("payment_type").persist(StorageLevel.MEMORY_AND_DISK)
# Mostrar los conteos de registros y valores nulos por tipo de pago.
resumen_pago.select(
    "payment_type", "registros", "pasajeros_nulos", "tarifas_nulas"
).show()

# Mostrar los importes negativos por tipo de pago.
print("\n=== IMPORTES NEGATIVOS SEGÚN TIPO DE PAGO ===")

resumen_pago.select(
    "payment_type", "registros", "tarifas_negativas", "totales_negativos"
).show()
resumen_pago.unpersist()


# Imprimir los conteos relacionados con los registros preparados.
print("\n=== PREPARACIÓN Y MARCACIÓN DE REGISTROS ===")

for nombre in (
    "total",
    "duracion_positiva",
    "duracion_cero",
    "duracion_negativa",
    "tarifa_negativa",
    "total_negativo",
    "algun_importe_negativo",
    "cinco_campos_nulos"
):
    print(f"{nombre}: {estadisticas[nombre]:,}")


# Guardar los datos preparados en Parquet, separados por mes.
print("\n=== GUARDADO DE DATOS PREPARADOS ===")

ruta_salida = "/app/data/processed/yellow_taxi_preparado"

(
    df_preparado.write
    .mode("overwrite")
    .partitionBy("mes")
    .parquet(ruta_salida)
)

print(f"Datos guardados en: {ruta_salida}")

# Volver a leer los archivos guardados para comprobar el resultado.
df_guardado = spark.read.parquet(ruta_salida)

print(f"Registros guardados: {df_guardado.count():,}")

# Mostrar cuántos registros quedaron guardados en cada mes.
print("\nRegistros por mes:")
df_guardado.groupBy("mes").count().orderBy("mes").show()

# Revisar el esquema y una muestra de las columnas preparadas.
print("\n=== VALIDACIÓN DE DATOS PREPARADOS ===")

df_guardado.printSchema()

print("Columnas:", len(df_guardado.columns))

df_guardado.select(
    "duracion_minutos",
    "duracion_valida",
    "fare_negativo",
    "total_negativo",
    "importe_negativo",
    "campos_operativos_nulos"
).show(5, truncate=False)

# Liberar los datos persistidos y cerrar la sesión de Spark.
df.unpersist()
spark.stop()

