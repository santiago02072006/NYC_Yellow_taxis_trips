# ARCHIVO REFACTORIZADO CON AYUDA DE IA

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    when,
    sum as spark_sum,
    count,
    date_format,
    lit,
    broadcast
)

# ============================================================
# 1. INICIALIZACION
# ============================================================

# Iniciar Spark y definir las rutas de entrada y salida
spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Limpieza - NYC Yellow Taxi")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

RUTA_ENTRADA = "/app/data/processed/yellow_taxi_preparado"
RUTA_SALIDA = "/app/data/processed/yellow_taxi_limpio"

print("=" * 65)
print("LIMPIEZA Y PREPARACIÓN - NYC YELLOW TAXI")
print("=" * 65)


# ============================================================
# 2. CARGA DE DATOS
# ============================================================


# Leer los datos preparados y agregar el mes y la marca del periodo
df = (
    spark.read.parquet(RUTA_ENTRADA)
    .withColumnRenamed("mes", "mes_archivo")
    .withColumn(
        "mes",
        date_format(col("tpep_pickup_datetime"), "yyyy-MM")
    )
    .withColumn(
        "periodo_analisis_valido",
        (col("tpep_pickup_datetime") >= lit("2026-01-01").cast("timestamp")) &
        (col("tpep_pickup_datetime") < lit("2026-05-01").cast("timestamp"))
    )
)

print("\n=== DATOS DE ENTRADA ===")
print(f"Columnas: {len(df.columns)}")
total_entrada = df.count()
print(f"Registros: {total_entrada:,}")


# ============================================================
# 3. DEFINICION DE CRITERIOS DE VALIDEZ
# ============================================================

# Definir los limites usados para marcar valores extremos
LIMITE_DISTANCIA = 100.0
LIMITE_DURACION = 1440.0
LIMITE_TARIFA = 500.0
LIMITE_PROPINA = 100.0
LIMITE_PEAJES = 100.0

# Crear indicadores de distancia, duracion e importes extremos o validos
df_limpio = (
    df

    # --------------------------------------------------------
    # Distancia
    # --------------------------------------------------------

    # Marcar distancias extremas y distancias validas para el analisis
    .withColumn(
        "distancia_extrema",
        col("trip_distance") > LIMITE_DISTANCIA
    )

    .withColumn(
        "distancia_analisis_valida",
        (col("trip_distance") >= 0) &
        (col("trip_distance") <= LIMITE_DISTANCIA)
    )

    # --------------------------------------------------------
    # Duracion
    # --------------------------------------------------------

    # Marcar duraciones extremas y duraciones validas para el analisis
    .withColumn(
        "duracion_extrema",
        col("duracion_minutos") > LIMITE_DURACION
    )

    .withColumn(
        "duracion_analisis_valida",
        (col("duracion_minutos") > 0) &
        (col("duracion_minutos") <= LIMITE_DURACION)
    )

    # --------------------------------------------------------
    # Valores economicos extremos
    # --------------------------------------------------------

    # Marcar tarifas, propinas y peajes que superan sus limites
    .withColumn(
        "tarifa_extrema",
        col("fare_amount") > LIMITE_TARIFA
    )

    .withColumn(
        "propina_extrema",
        col("tip_amount") > LIMITE_PROPINA
    )

    .withColumn(
        "peaje_extremo",
        col("tolls_amount") > LIMITE_PEAJES
    )
)


# ============================================================
# 4. RESUMEN DE LOS CRITERIOS APLICADOS
# ============================================================

# Calcular el total de registros y los conteos de cada condicion
resumen = df_limpio.agg(
    count("*").alias("total_registros"),

    spark_sum(
        when(~col("duracion_analisis_valida"), 1).otherwise(0)
    ).alias("duraciones_no_validas"),

    spark_sum(
        when(col("duracion_extrema"), 1).otherwise(0)
    ).alias("duraciones_extremas"),

    spark_sum(
        when(col("distancia_extrema"), 1).otherwise(0)
    ).alias("distancias_extremas"),

    spark_sum(
        when(col("tarifa_extrema"), 1).otherwise(0)
    ).alias("tarifas_extremas"),

    spark_sum(
        when(col("propina_extrema"), 1).otherwise(0)
    ).alias("propinas_extremas"),

    spark_sum(
        when(col("peaje_extremo"), 1).otherwise(0)
    ).alias("peajes_extremos"),

    spark_sum(
        when(col("importe_negativo"), 1).otherwise(0)
    ).alias("importes_negativos"),

    spark_sum(
        when(col("campos_operativos_nulos"), 1).otherwise(0)
    ).alias("registros_con_nulos_operativos")
)

print("\n=== RESUMEN DE LIMPIEZA ===")
resumen.show(truncate=False)


# ============================================================
# 5. DISTRIBUCION MENSUAL
# ============================================================

# Agrupar por mes y contar los registros con condiciones relevantes
print("\n=== VALIDACIÓN POR MES ===")

(
    df_limpio
    .groupBy("mes")
    .agg(
        count("*").alias("total_registros"),

        spark_sum(
            when(~col("duracion_analisis_valida"), 1).otherwise(0)
        ).alias("duraciones_no_validas"),

        spark_sum(
            when(col("distancia_extrema"), 1).otherwise(0)
        ).alias("distancias_extremas"),

        spark_sum(
            when(col("importe_negativo"), 1).otherwise(0)
        ).alias("importes_negativos")
    )
    .orderBy("mes")
    .show(truncate=False)
)


# ============================================================
# 6. ALMACENAMIENTO DEL CONJUNTO LIMPIO
# ============================================================

# Guardar los datos marcados en Parquet y particionarlos por mes
print("\n=== GUARDANDO DATOS ===")

(
    df_limpio
    .write
    .mode("overwrite")
    .partitionBy("mes")
    .parquet(RUTA_SALIDA)
)

print(f"Datos guardados en: {RUTA_SALIDA}")


# ============================================================
# 7. VALIDACION DEL RESULTADO
# ============================================================

# Volver a leer el resultado guardado para verificarlo
df_verificacion = spark.read.parquet(RUTA_SALIDA)

# Listar los indicadores que se revisaran en el archivo guardado
columnas_indicadoras = [
    "distancia_extrema",
    "distancia_analisis_valida",
    "duracion_extrema",
    "duracion_analisis_valida",
    "tarifa_extrema",
    "propina_extrema",
    "peaje_extremo"
]

# Contar los valores nulos de cada indicador
expresiones_nulos = [
    spark_sum(
        when(col(nombre).isNull(), 1).otherwise(0)
    ).alias(f"nulos_{nombre}")
    for nombre in columnas_indicadoras
]

# Definir las condiciones que deben coincidir con cada indicador
condiciones = [
    (
        "distancia_extrema",
        col("trip_distance") > LIMITE_DISTANCIA
    ),
    (
        "distancia_analisis_valida",
        (col("trip_distance") >= 0) &
        (col("trip_distance") <= LIMITE_DISTANCIA)
    ),
    (
        "duracion_extrema",
        col("duracion_minutos") > LIMITE_DURACION
    ),
    (
        "duracion_analisis_valida",
        (col("duracion_minutos") > 0) &
        (col("duracion_minutos") <= LIMITE_DURACION)
    ),
    (
        "tarifa_extrema",
        col("fare_amount") > LIMITE_TARIFA
    ),
    (
        "propina_extrema",
        col("tip_amount") > LIMITE_PROPINA
    ),
    (
        "peaje_extremo",
        col("tolls_amount") > LIMITE_PEAJES
    )
]

# Contar las diferencias entre cada indicador y su condicion esperada
expresiones_inconsistencias = [
    spark_sum(
        when(
            col(nombre) != condicion,
            1
        ).otherwise(0)
    ).alias(f"inconsistencias_{nombre}")
    for nombre, condicion in condiciones
]

# Definir condiciones para revisar fechas, periodo y mes asignado
condicion_periodo = (
    (col("tpep_pickup_datetime") < "2026-01-01") |
    (col("tpep_pickup_datetime") >= "2026-05-01")
)
condicion_orden = (
    col("tpep_pickup_datetime") > col("tpep_dropoff_datetime")
)
condicion_fechas_nulas = (
    col("tpep_pickup_datetime").isNull() |
    col("tpep_dropoff_datetime").isNull()
)
condicion_mes_inconsistente = (
    date_format(col("tpep_pickup_datetime"), "yyyy-MM") != col("mes")
)

expresiones_resumen_validacion = [
    count("*").alias("total_final"),
    *expresiones_nulos,
    *expresiones_inconsistencias,
    count(when(condicion_periodo, 1)).alias("recogidas_fuera_periodo"),
    count(when(condicion_orden, 1)).alias("recogidas_posteriores"),
    count(when(condicion_fechas_nulas, 1)).alias("fechas_nulas"),
    count(when(condicion_periodo & condicion_orden, 1)).alias("coincidencias_temporales"),
    count(when(condicion_mes_inconsistente, 1)).alias("meses_inconsistentes")
]

# Calcular todas las medidas de validacion en una sola agregacion
validacion = df_verificacion.agg(*expresiones_resumen_validacion).first().asDict()
total_final = validacion["total_final"]

# Mostrar los valores nulos e inconsistencias de los indicadores
print("\n=== VALIDACIÓN DE INDICADORES ===")

columnas_resumen_validacion = [
    f"nulos_{nombre}" for nombre in columnas_indicadoras
] + [
    f"inconsistencias_{nombre}" for nombre, _ in condiciones
]
(
    spark.createDataFrame([validacion])
    .select(*columnas_resumen_validacion)
    .show(truncate=False)
)

# Comparar los totales de entrada y salida para confirmar la conservacion
print("\n=== VALIDACIÓN FINAL ===")
print(f"Registros de entrada: {total_entrada:,}")
print(f"Registros de salida:  {total_final:,}")
print(f"Columnas de salida:   {len(df_verificacion.columns)}")

if total_entrada == total_final:
    print("VALIDACIÓN CORRECTA: no se eliminaron registros.")
else:
    print("ADVERTENCIA: las cantidades de registros no coinciden.")

print("\nProceso de limpieza finalizado.")


# ============================================================
# 8. VALIDACION TEMPORAL, GEOGRAFICA Y DE PARTICIONES
# ============================================================

# Mostrar los conteos de problemas temporales detectados
print("\n=== VALIDACIÓN TEMPORAL ===")

recogidas_fuera_periodo = validacion["recogidas_fuera_periodo"]
recogidas_posteriores = validacion["recogidas_posteriores"]
fechas_nulas = validacion["fechas_nulas"]

print(f"Recogidas fuera del periodo: {recogidas_fuera_periodo:,}")
print(f"Recogidas posteriores a entrega: {recogidas_posteriores:,}")
print(f"Registros con fechas nulas: {fechas_nulas:,}")


# ============================================================
# 9. VALIDACION GEOGRAFICA
# ============================================================

# Cargar el catalogo de zonas de taxi para revisar los identificadores
print("\n=== VALIDACIÓN GEOGRÁFICA ===")

RUTA_ZONAS = "/app/data/reference/taxi_zone_lookup.csv"

zonas = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(RUTA_ZONAS)
    .select(
        col("LocationID").cast("int").alias("location_id")
    )
    .distinct()
)

# Crear una lista unica con las ubicaciones de recogida y destino
ubicaciones = (
    df_verificacion
    .select(
        lit("recogida").alias("tipo"),
        col("PULocationID").cast("int").alias("location_id")
    )
    .unionByName(
        df_verificacion.select(
            lit("destino").alias("tipo"),
            col("DOLocationID").cast("int").alias("location_id")
        )
    )
    .distinct()
)

# Buscar ubicaciones ausentes del catalogo y separar recogidas y destinos
ubicaciones_invalidas = (
    ubicaciones
    .join(broadcast(zonas), on="location_id", how="left_anti")
    .collect()
)
ids_recogida_invalidos = [
    (fila["location_id"],)
    for fila in ubicaciones_invalidas
    if fila["tipo"] == "recogida"
]
ids_destino_invalidos = [
    (fila["location_id"],)
    for fila in ubicaciones_invalidas
    if fila["tipo"] == "destino"
]

print("Identificadores de recogida inexistentes:", len(ids_recogida_invalidos))
print("Identificadores de destino inexistentes:", len(ids_destino_invalidos))

if ids_recogida_invalidos:
    print("Zonas de recogida no encontradas:")
    spark.createDataFrame(ids_recogida_invalidos, ["location_id"]).show(truncate=False)

if ids_destino_invalidos:
    print("Zonas de destino no encontradas:")
    spark.createDataFrame(ids_destino_invalidos, ["location_id"]).show(truncate=False)


# ============================================================
# 10. VALIDACION DE PARTICIONES MENSUALES
# ============================================================

# Contar los registros de cada mes y compararlos con los meses esperados
print("\n=== VALIDACIÓN DE PARTICIONES ===")

resumen_mensual = (
    df_verificacion
    .groupBy("mes")
    .agg(
        count("*").alias("total_registros")
    )
    .orderBy("mes")
)
filas_mensuales = resumen_mensual.collect()
spark.createDataFrame(filas_mensuales, resumen_mensual.schema).show(truncate=False)

meses_esperados = ["2026-01", "2026-02", "2026-03", "2026-04"]

meses_obtenidos = [fila["mes"] for fila in filas_mensuales]

print(f"Meses esperados: {meses_esperados}")
print(f"Meses encontrados: {meses_obtenidos}")

if meses_obtenidos == meses_esperados:
    print("VALIDACIÓN CORRECTA: están presentes los cuatro meses.")
else:
    print("ADVERTENCIA: los meses encontrados no coinciden.")


# ============================================================
# 11. RESUMEN DE VALIDACIONES
# ============================================================

# Mostrar el estado de cada una de las validaciones complementarias
print("\n=== RESUMEN FINAL DE VALIDACIONES ===")

print(
    "Periodo temporal:",
    "CORRECTO" if recogidas_fuera_periodo == 0 else "REVISAR"
)

print(
    "Orden cronológico:",
    "CORRECTO" if recogidas_posteriores == 0 else "REVISAR"
)

print(
    "Fechas nulas:",
    "CORRECTO" if fechas_nulas == 0 else "REVISAR"
)

print(
    "Integridad geográfica:",
    "CORRECTO"
    if not ids_recogida_invalidos
    and not ids_destino_invalidos
    else "REVISAR"
)

print(
    "Particiones mensuales:",
    "CORRECTO" if meses_obtenidos == meses_esperados else "REVISAR"
)

print("\nValidaciones complementarias finalizadas.")

# ============================================================
# 11. INVESTIGACION DE INCONSISTENCIAS TEMPORALES
# ============================================================

# Filtrar y mostrar viajes con recogidas fuera del periodo esperado
print("\n=== REGISTROS FUERA DEL PERIODO ===")

fuera_periodo = df_verificacion.filter(condicion_periodo)

fuera_periodo.select(
    "mes",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "duracion_minutos",
    "PULocationID",
    "DOLocationID",
    "trip_distance",
    "fare_amount"
).orderBy("tpep_pickup_datetime").show(30, truncate=False)


# Filtrar y mostrar viajes cuya recogida ocurre despues de la entrega
print("\n=== REGISTROS CON ORDEN TEMPORAL INCORRECTO ===")

orden_incorrecto = df_verificacion.filter(condicion_orden)

orden_incorrecto.select(
    "mes",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "duracion_minutos",
    "PULocationID",
    "DOLocationID",
    "trip_distance",
    "fare_amount"
).show(20, truncate=False)


# Contar cuantos registros cumplen ambas condiciones temporales
coincidencias = validacion["coincidencias_temporales"]

print("\n=== RELACIÓN ENTRE INCONSISTENCIAS ===")
print(f"Registros que cumplen ambas condiciones: {coincidencias}")


# Comparar el mes asignado con el mes de la fecha de recogida

mes_inconsistente = df_verificacion.filter(condicion_mes_inconsistente)

print(
    "Registros cuyo mes de recogida no coincide con la partición:",
    validacion["meses_inconsistentes"]
)

mes_inconsistente.select(
    "mes",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
).show(20, truncate=False)

# Agregar una columna con el mes real de recogida
df_auditoria = (
    df_verificacion
    .withColumn(
        "mes_recogida",
        date_format(col("tpep_pickup_datetime"), "yyyy-MM")
    )
)

# Resumir las diferencias entre el mes asignado y el mes de recogida
print("\n=== DISTRIBUCIÓN DE MESES INCONSISTENTES ===")

condicion_mes_diferente = col("mes") != col("mes_recogida")
(
    df_auditoria
    .filter(condicion_mes_diferente)
    .groupBy("mes", "mes_recogida")
    .agg(count("*").alias("cantidad"))
    .orderBy("mes", "mes_recogida")
    .show(100, truncate=False)
)

# Mostrar los registros cuyo mes asignado no coincide con la recogida
print("\n=== DETALLE DE LOS MESES INCONSISTENTES ===")

(
    df_auditoria
    .filter(condicion_mes_diferente)
    .select(
        "mes",
        "mes_recogida",
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "duracion_minutos",
        "trip_distance",
        "fare_amount",
        "payment_type"
    )
    .orderBy("mes", "tpep_pickup_datetime")
    .show(100, truncate=False)
)

# Usar el DataFrame validado para las comprobaciones finales
df_verificado = df_verificacion

# Mostrar el esquema basico y el total de registros del archivo limpio
print("\n=== VALIDACIÓN DEL ARCHIVO LIMPIO ===")
print("Columnas:", len(df_verificado.columns))
print("Registros:", total_final)

# Revisar los registros por validez temporal y mes
print("\n=== VALIDACIÓN DEL PERIODO EN EL ARCHIVO ===")

df_verificado.groupBy("periodo_analisis_valido") \
    .count() \
    .show()

# Mostrar la cantidad de registros validos por mes
print("\n=== DISTRIBUCIÓN MENSUAL EN EL ARCHIVO ===")

(df_verificado
    .filter(col("periodo_analisis_valido"))
    .groupBy("mes")
    .count()
    .orderBy("mes")
    .show())

# Enumerar las columnas guardadas en el archivo limpio
print("\n=== ESTRUCTURA DEL ARCHIVO LIMPIO ===")

for i, nombre in enumerate(df_verificado.columns, start=1):
    print(f"{i:02d}. {nombre}")

# Buscar nombres de columna repetidos en el esquema
print("\n=== COLUMNAS DUPLICADAS ===")

columnas = df_verificado.columns

duplicadas = [
    nombre for nombre in set(columnas)
    if columnas.count(nombre) > 1
]

print(duplicadas)

# Cerrar la sesion de Spark
spark.stop()




