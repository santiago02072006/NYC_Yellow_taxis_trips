from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import requests

# URL base de los archivos oficiales de NYC TLC
anio = 2026
url_base = f"https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{anio}-"

# Primeros cuatro meses de 2026
meses = ["01", "02", "03", "04"]
carpeta_descargas = Path(__file__).parent / "data" / "raw"
carpeta_descargas.mkdir(parents=True, exist_ok=True)

resultados = []
esquemas = {}
archivos_fallidos = []
total_bytes = 0
total_registros = 0

for mes in meses:

    nombre_archivo = f"yellow_tripdata_{anio}-{mes}.parquet"
    url = f"{url_base}{mes}.parquet"
    ruta_archivo = carpeta_descargas / nombre_archivo
    ruta_temporal = ruta_archivo.with_suffix(".parquet.part")

    try:
        if ruta_archivo.exists():
            print(f"Archivo existente, se omite la descarga: {nombre_archivo}")
        else:
            print(f"Descargando {nombre_archivo}...")
            with requests.get(url, stream=True, timeout=(30, 120)) as respuesta:
                respuesta.raise_for_status()
                with ruta_temporal.open("wb") as archivo:
                    for bloque in respuesta.iter_content(chunk_size=1024 * 1024):
                        if bloque:
                            archivo.write(bloque)

            ruta_temporal.replace(ruta_archivo)

        tamaño_bytes = ruta_archivo.stat().st_size
        parquet = pq.ParquetFile(ruta_archivo)
        cantidad_registros = parquet.metadata.num_rows
        esquemas[mes] = {
            campo.name: str(campo.type)
            for campo in parquet.schema_arrow
        }

        total_bytes += tamaño_bytes
        total_registros += cantidad_registros
        resultados.append({
            "Mes": mes,
            "Archivo": nombre_archivo,
            "Tamaño (MiB)": tamaño_bytes / (1024 ** 2),
            "Registros": cantidad_registros
        })

        print(f"  Archivo disponible en: {ruta_archivo}")
        print(f"  Tamaño: {tamaño_bytes / (1024 ** 2):.2f} MiB")
        print(f"  Registros: {cantidad_registros:,}")

    except (requests.exceptions.RequestException, OSError, pa.ArrowException) as error:
        archivos_fallidos.append(nombre_archivo)
        print(f"  Error con {nombre_archivo}: no se pudo descargar o leer: {error}")
    finally:
        if ruta_temporal.exists():
            ruta_temporal.unlink()

# Presentar resultados
print("\n========== RESULTADOS ==========")

for resultado in resultados:
    print(
        f"{resultado['Mes']}: "
        f"{resultado['Registros']:,} registros, "
        f"{resultado['Tamaño (MiB)']:.2f} MiB"
    )

print("\n========== TOTAL ==========")

print(f"Archivos procesados: {len(resultados)} de {len(meses)}")
print(f"Tamaño total: {total_bytes / (1024 ** 2):.2f} MiB")
print(f"Tamaño total: {total_bytes / 1_000_000:.2f} MB")
print(f"Registros totales: {total_registros:,}")

if archivos_fallidos:
    print("\nERROR: No se completó el procesamiento de los cuatro archivos.")
    print("Archivos faltantes o no procesables:", ", ".join(archivos_fallidos))
    raise SystemExit(1)


for mes in meses:
    esquema = esquemas[mes]
    print(f"\nMes: {mes}")
    print(f"Cantidad de columnas: {len(esquema)}")
    print("Columnas:", list(esquema))
    for columna, tipo in esquema.items():
        print(f"{columna}: {tipo}")

print("\n========== COMPARACIÓN DE ESQUEMAS Y TIPOS ==========")

referencia = esquemas["01"]
columnas_referencia = set(referencia)

for mes, esquema in esquemas.items():
    columnas_mes = set(esquema)
    faltantes = columnas_referencia - columnas_mes
    adicionales = columnas_mes - columnas_referencia
    diferencias_tipos = [
        f"{columna}: {referencia[columna]} != {esquema[columna]}"
        for columna in referencia
        if columna in esquema and referencia[columna] != esquema[columna]
    ]

    print(f"\nMes {mes}:")
    if faltantes:
        print("Columnas faltantes:", sorted(faltantes))
    if adicionales:
        print("Columnas adicionales:", sorted(adicionales))
    if not faltantes and not adicionales:
        print("Columnas consistentes.")

    if diferencias_tipos:
        print("Diferencias de tipos:")
        for diferencia in diferencias_tipos:
            print(diferencia)
    else:
        print("Tipos de datos consistentes.")
        


# Rutas de los archivos
archivo_lookup = Path(__file__).parent / "data" / "reference" / "taxi_zone_lookup.csv"

# Conjuntos para almacenar identificadores únicos
ids_recogida = set()
ids_destino = set()

# Contadores de valores nulos
nulos_recogida = 0
nulos_destino = 0

# 1. Leer los identificadores de los cuatro Parquet
for mes in meses:

    archivo = carpeta_descargas / f"yellow_tripdata_{anio}-{mes}.parquet"
    parquet = pq.ParquetFile(archivo)

    print(f"Procesando mes {mes}...")

    for bloque in parquet.iter_batches(
        batch_size=250_000,
        columns=["PULocationID", "DOLocationID"]
    ):

        recogida = bloque.column("PULocationID")
        destino = bloque.column("DOLocationID")

        # Contabilizar valores nulos
        nulos_recogida += pc.sum(
            pc.is_null(recogida)
        ).as_py()

        nulos_destino += pc.sum(
            pc.is_null(destino)
        ).as_py()

        # Obtener valores únicos de cada bloque
        ids_recogida.update(
            pc.unique(recogida.drop_null()).to_pylist()
        )

        ids_destino.update(
            pc.unique(destino.drop_null()).to_pylist()
        )

print("\nLectura de Parquet finalizada.")

# 2. Leer el catálogo geográfico
zonas = pd.read_csv(archivo_lookup)

# Identificadores registrados en el CSV
ids_catalogo = set(
    zonas["LocationID"].dropna().astype(int)
)

# 3. Comparar los identificadores
faltantes_recogida = ids_recogida - ids_catalogo
faltantes_destino = ids_destino - ids_catalogo

# 4. Mostrar resultados
print("\n========== RESULTADOS ==========")

print(f"Zonas únicas de recogida: {len(ids_recogida)}")
print(f"Zonas únicas de destino: {len(ids_destino)}")
print(f"Zonas únicas en el catálogo: {len(ids_catalogo)}")

print("\n========== VALORES NULOS ==========")
print(f"Recogida: {nulos_recogida}")
print(f"Destino: {nulos_destino}")

print("\n========== IDENTIFICADORES SIN CORRESPONDENCIA ==========")

print("\nRecogida:")
if faltantes_recogida:
    print(sorted(faltantes_recogida))
else:
    print("Todos los identificadores tienen correspondencia.")

print("\nDestino:")
if faltantes_destino:
    print(sorted(faltantes_destino))
else:
    print("Todos los identificadores tienen correspondencia.")

# 5. Verificar claves duplicadas en el catálogo
duplicados = zonas["LocationID"].duplicated().sum()

print("\n========== CATÁLOGO ==========")
print(f"Identificadores duplicados: {duplicados}")

print(
    "Solo aparece en recogidas:",
    sorted(ids_recogida - ids_destino)
)

print(
    "Solo aparece en destinos:",
    sorted(ids_destino - ids_recogida)
)

print(
    zonas.loc[
        zonas["LocationID"] == 199
    ]
)