
from pyspark.sql import SparkSession
from pyspark.sql.functions import input_file_name, regexp_extract

# 1. Iniciar Spark
spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Exploracion inicial - NYC Yellow Taxi")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# 2. Leer los cuatro archivos Parquet
ruta = "/app/data/raw/yellow_tripdata_2026-*.parquet"

df = (
    spark.read
    .parquet(ruta)
    .withColumn(
        "mes",
        regexp_extract(input_file_name(), r"yellow_tripdata_(\d{4}-\d{2})", 1)
    )
)

# 3. Explorar estructura
print("\n=== ESTRUCTURA DEL DATASET ===")
df.printSchema()

print(f"\nCantidad de columnas: {len(df.columns)}")

# 4. Contar registros por mes
print("\n=== REGISTROS POR MES ===")

resultados = (
    df.groupBy("mes")
    .count()
    .orderBy("mes")
    .collect()
)

total = 0

for fila in resultados:
    print(f"{fila['mes']}: {fila['count']:,} registros")
    total += fila["count"]

print(f"\nTOTAL: {total:,} registros")

# 5. Finalizar Spark
spark.stop()
