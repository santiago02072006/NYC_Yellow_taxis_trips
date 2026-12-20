
# Importar las herramientas de Spark necesarias para el analisis
from pyspark.sql import SparkSession
from pyspark import StorageLevel
from pyspark.sql.functions import (
    col, count, avg, stddev, min, max, when
)

# Iniciar Spark para procesar los datos localmente
spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("Caracterizacion - NYC Yellow Taxi")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Cargar los datos preparados y conservarlos en disco durante el analisis
df = spark.read.parquet(
    "/app/data/processed/yellow_taxi_preparado"
).persist(StorageLevel.DISK_ONLY)

# Definir las variables relacionadas con los viajes
operativas = [
    "passenger_count",
    "trip_distance",
    "duracion_minutos"
]

# Definir las variables relacionadas con los importes
economicas = [
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "Airport_fee",
    "cbd_congestion_fee"
]

# Definir los percentiles que se calcularan para cada variable
percentiles = [0.25, 0.50, 0.75, 0.90, 0.95, 0.99, 0.999]


# Calcular y mostrar estadisticas y percentiles para las variables indicadas
def caracterizar(datos, variables, titulo):
    print(f"\n=== {titulo} ===")

    expresiones = []

    # Preparar las medidas basicas para cada variable
    for c in variables:
        expresiones.extend([
            count(col(c)).alias(f"cantidad__{c}"),
            avg(col(c)).alias(f"promedio__{c}"),
            stddev(col(c)).alias(f"desviacion__{c}"),
            min(col(c)).alias(f"minimo__{c}"),
            max(col(c)).alias(f"maximo__{c}")
        ])

    # Obtener las medidas basicas y los percentiles aproximados
    estadisticas = datos.agg(*expresiones).first()

    cuantiles = datos.approxQuantile(
        variables,
        percentiles,
        0.001
    )

    # Imprimir las medidas de cada variable
    for i, variable in enumerate(variables):
        print(f"\nVariable: {variable}")

        for metrica in [
            "cantidad", "promedio", "desviacion",
            "minimo", "maximo"
        ]:
            valor = estadisticas[f"{metrica}__{variable}"]
            print(f"{metrica}: {valor}")

        print("Percentiles:")
        for p, valor in zip(percentiles, cuantiles[i]):
            print(f"  P{p * 100:g}: {valor}")


# Caracterizar la cantidad de pasajeros y la distancia recorrida
caracterizar(
    df,
    operativas[:2],
    "VARIABLES OPERATIVAS"
)

# Caracterizar la duracion solo para viajes con duracion positiva
df_duracion = df.filter(col("duracion_valida"))

caracterizar(
    df_duracion,
    ["duracion_minutos"],
    "DURACIÓN DE VIAJES VÁLIDOS"
)

# Caracterizar las variables economicas
caracterizar(
    df,
    economicas,
    "VARIABLES ECONÓMICAS"
)


# Mostrar los viajes con los valores mas altos de cada variable seleccionada
print("\n=== INVESTIGACIÓN DE VALORES EXTREMOS ===")

variables_extremas = [
    "trip_distance",
    "duracion_minutos",
    "fare_amount",
    "tip_amount",
    "tolls_amount",
    "total_amount"
]

# Ordenar cada variable de mayor a menor y mostrar una muestra
for variable in variables_extremas:
    print(f"\n--- MAYORES VALORES: {variable} ---")

    df.orderBy(
        col(variable).desc()
    ).select(
        "VendorID",
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "trip_distance",
        "duracion_minutos",
        "fare_amount",
        "tip_amount",
        "tolls_amount",
        "total_amount",
        "payment_type",
        "PULocationID",
        "DOLocationID"
    ).show(10, truncate=False)


# Contar los registros que superan los umbrales definidos
print("\n=== CUANTIFICACIÓN DE VALORES EXTREMOS ===")

umbrales = {
    "distancia_mayor_100_millas": col("trip_distance") > 100,
    "duracion_mayor_24_horas": col("duracion_minutos") > 1440,
    "tarifa_mayor_500": col("fare_amount") > 500,
    "propina_mayor_100": col("tip_amount") > 100,
    "peajes_mayores_100": col("tolls_amount") > 100
}

# Preparar los conteos de cada umbral
metricas = [
    count(when(condicion, 1)).alias(nombre)
    for nombre, condicion in umbrales.items()
]

# Unir los umbrales para identificar registros con algun valor extremo
condicion_cualquier_extremo = None

for condicion in umbrales.values():
    condicion_cualquier_extremo = (
        condicion if condicion_cualquier_extremo is None
        else condicion_cualquier_extremo | condicion
    )

metricas.append(
    count(when(condicion_cualquier_extremo, 1))
    .alias("registros_con_algun_extremo")
)

# Mostrar los conteos de valores extremos en todo el conjunto
df.agg(*metricas).show(truncate=False)

# Mostrar los conteos de valores extremos por mes
print("\n=== DISTRIBUCIÓN MENSUAL DE VALORES EXTREMOS ===")

metricas_mensuales = [
    count(when(condicion, 1)).alias(nombre)
    for nombre, condicion in umbrales.items()
]

metricas_mensuales.append(
    count(when(condicion_cualquier_extremo, 1))
    .alias("registros_con_algun_extremo")
)

(
    df.groupBy("mes")
    .agg(*metricas_mensuales)
    .orderBy("mes")
    .show(truncate=False)
)

# Contar cuantos criterios extremos cumple cada registro
print("\n=== COINCIDENCIA ENTRE VALORES EXTREMOS ===")

condiciones = list(umbrales.values())

cantidad_criterios = sum(
    when(condicion, 1).otherwise(0)
    for condicion in condiciones
)

(
    df.withColumn(
        "cantidad_criterios_extremos",
        cantidad_criterios
    )
    .filter(col("cantidad_criterios_extremos") > 0)
    .groupBy("cantidad_criterios_extremos")
    .count()
    .orderBy("cantidad_criterios_extremos")
    .show()
)

# Comparar estadisticas con todos los registros y sin valores extremos
print("\n=== COMPARACIÓN ANTES Y DESPUÉS DE EXCLUIR EXTREMOS ===")

variables_comparacion = [
    "trip_distance",
    "duracion_minutos",
    "fare_amount",
    "tip_amount",
    "tolls_amount",
    "total_amount"
]

# Crear el conjunto filtrado sin registros que superen algun umbral
df_filtrado = df.filter(
    ~condicion_cualquier_extremo
).persist(StorageLevel.DISK_ONLY)

# Crear las agregaciones que se usaran para comparar ambos conjuntos
def agregaciones_comparacion():
    expresiones = [count("*").alias("registros")]
    for variable in variables_comparacion:
        expresiones.extend([
            count(col(variable)).alias(f"cantidad__{variable}"),
            avg(col(variable)).alias(f"media__{variable}"),
            stddev(col(variable)).alias(f"desviacion__{variable}")
        ])
    return expresiones

# Calcular estadisticas y medianas para los conjuntos original y filtrado
estadisticas_originales = df.agg(
    *agregaciones_comparacion()
).first()
estadisticas_filtradas = df_filtrado.agg(
    *agregaciones_comparacion()
).first()
medianas_originales = df.approxQuantile(
    variables_comparacion, [0.50], 0.001
)
medianas_filtradas = df_filtrado.approxQuantile(
    variables_comparacion, [0.50], 0.001
)

# Mostrar cuantos registros se conservaron y cuantos se excluyeron
print(f"Registros originales: {estadisticas_originales['registros']:,}")
print(f"Registros filtrados: {estadisticas_filtradas['registros']:,}")
print(
    "Registros excluidos: "
    f"{estadisticas_originales['registros'] - estadisticas_filtradas['registros']:,}"
)

# Mostrar las medidas de cada variable en ambos conjuntos
for indice, variable in enumerate(variables_comparacion):
    resultados = []
    for nombre, estadisticas, medianas in [
        ("ORIGINAL", estadisticas_originales, medianas_originales),
        ("FILTRADO", estadisticas_filtradas, medianas_filtradas)
    ]:
        resultados.append({
            "escenario": nombre,
            "cantidad": estadisticas[f"cantidad__{variable}"],
            "media": estadisticas[f"media__{variable}"],
            "mediana": medianas[indice][0],
            "desviacion": estadisticas[f"desviacion__{variable}"]
        })

    # Imprimir las medidas calculadas para cada escenario
    print(f"\n--- {variable} ---")
    for resultado in resultados:
        print(
            f"{resultado['escenario']}: "
            f"N={resultado['cantidad']:,} | "
            f"Media={resultado['media']:.4f} | "
            f"Mediana={resultado['mediana']:.4f} | "
            f"Desviación={resultado['desviacion']:.4f}"
        )

    # Calcular cuanto cambia cada medida al excluir valores extremos
    print("Variación porcentual:")
    for metrica in ["media", "mediana", "desviacion"]:
        valor_original = resultados[0][metrica]
        valor_filtrado = resultados[1][metrica]
        if valor_original != 0:
            variacion = (
                (valor_filtrado - valor_original)
                / abs(valor_original)
            ) * 100
            print(f"  {metrica}: {variacion:+.4f}%")

# Liberar el conjunto filtrado de la memoria y el disco
df_filtrado.unpersist()

# Examinar coincidencias entre valores extremos y otras anomalias
print("\n=== COINCIDENCIA ENTRE ANOMALÍAS ===")

condiciones_anomalias = {
    "extremos": condicion_cualquier_extremo,
    "duracion_cero": col("duracion_minutos") == 0,
    "duracion_negativa": col("duracion_minutos") < 0,
    "importe_negativo": col("importe_negativo")
}

nombres = list(condiciones_anomalias.keys())
condiciones = list(condiciones_anomalias.values())

# Contar cuantas anomalias cumple cada registro
cantidad = sum(
    when(condicion, 1).otherwise(0)
    for condicion in condiciones
)

# Agrupar los registros segun la cantidad de anomalias encontradas
(
    df.withColumn("cantidad_anomalias", cantidad)
    .filter(col("cantidad_anomalias") > 0)
    .groupBy("cantidad_anomalias")
    .count()
    .orderBy("cantidad_anomalias")
    .show()
)

# Preparar conteos individuales y cruces por pares de anomalias
metricas = []

for i, nombre in enumerate(nombres):
    metricas.append(
        count(when(condiciones[i], 1)).alias(nombre)
    )

for i in range(len(nombres)):
    for j in range(i + 1, len(nombres)):
        metricas.append(
            count(
                when(
                    condiciones[i] & condiciones[j],
                    1
                )
            ).alias(f"{nombres[i]}_y_{nombres[j]}")
        )

# Mostrar los conteos individuales y las coincidencias entre pares
df.agg(*metricas).show(truncate=False)

# Mostrar la cantidad de cada anomalia por mes
print("\n=== DISTRIBUCIÓN INDIVIDUAL DE ANOMALÍAS ===")

for nombre, condicion in condiciones_anomalias.items():
    print(f"\n--- {nombre} ---")

    (
        df.filter(condicion)
        .groupBy("mes")
        .count()
        .orderBy("mes")
        .show()
    )


# Liberar los datos persistidos y cerrar la sesion de Spark
df.unpersist()
spark.stop()
