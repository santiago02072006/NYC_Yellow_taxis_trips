Se recomienda usar la vista previa de markdown disponible en su editor de codigo para una mejor visualización de este archivo, tambien se recomienda leer el archivo en su totalidad antes de iniciar el proceso de replicación

# NYC Yellow Taxi Analytics

Proyecto de análisis de datos masivos sobre los viajes realizados por taxis amarillos en Nueva York durante el primer cuatrimestre de 2026 (enero-abril).

El proyecto integra herramientas de almacenamiento, procesamiento, análisis y visualización de datos para identificar patrones temporales, geográficos, operativos y económicos.

## 1. Objetivo

Analizar el comportamiento de los viajes realizados por taxis amarillos de Nueva York durante el periodo enero-abril de 2026, mediante el procesamiento de grandes volúmenes de datos, con el propósito de identificar patrones y características relevantes de la actividad.

## 2. Fuente de datos

Los datos utilizados provienen del conjunto público **Yellow Taxi Trip Records**, publicado por la Comisión de Taxis y Limusinas de Nueva York (NYC Taxi and Limousine Commission).

**Fuente oficial:**  
https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

Se utilizaron cuatro archivos mensuales en formato Parquet:

- Enero de 2026.
- Febrero de 2026.
- Marzo de 2026.
- Abril de 2026.

**Volumen total original:** 14.908.446 registros.

De estos, 14.908.433 corresponden al periodo de estudio definido, mientras que 13 registros presentan fechas de recogida fuera de dicho intervalo. Estos registros se conservan en el conjunto de datos y se identifican mediante un indicador de validez temporal.

También se utilizó el catálogo de zonas de taxis (`taxi_zone_lookup.csv`) para enriquecer los registros con información geográfica.

## 3. Arquitectura del proyecto

El proyecto sigue una arquitectura de procesamiento y análisis de datos compuesta por las siguientes etapas:

1. **Fuente:** archivos Parquet publicados por NYC TLC y catálogo de zonas.
2. **Almacenamiento:** archivos originales y procesados en el sistema de archivos del proyecto.
3. **Procesamiento:** Apache Spark para exploración, validación, transformación y limpieza de datos.
4. **Base de datos:** PostgreSQL para almacenar los registros procesados y las tablas agregadas.
5. **Visualización:** aplicación web desarrollada con Streamlit y Plotly.

### Herramientas utilizadas

| Herramienta | Función |
|---|---|
| Apache Spark 4.2.1 | Procesamiento de grandes volúmenes de datos |
| PostgreSQL 17.11 | Almacenamiento y consultas analíticas |
| Docker Desktop | Ejecución y aislamiento de servicios |
| Docker Compose | Orquestación de contenedores |
| Python 3.10 | Desarrollo de scripts y aplicación |
| Streamlit | Construcción del dashboard |
| Plotly | Visualización interactiva |
| Pandas | Manejo de resultados tabulares |
| SQLAlchemy | Conexión entre Python y PostgreSQL |
| psycopg2 | Conector de PostgreSQL para Python |

## 4. Estructura del proyecto

La entrega contiene el código fuente, los archivos de configuración, los scripts SQL, los resultados y las evidencias. Los archivos Parquet originales y procesados no se incluyen en el paquete de entrega debido a su tamaño; se pueden obtener y generar siguiendo las instrucciones de ejecución.

```text
Proyecto yellow taxis NYC/
│
├── data/
│   ├── raw/
│   └── reference/
│       └── taxi_zone_lookup.csv
│
├── docker/
│   ├── dashboard/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   └── spark/
│       ├── Dockerfile
│       └── jars/
│           └── postgresql-42.7.14.jar
│
├── docs/
│   └── Proyecto final Analisis de datos masivos.pdf
├── resultados/
│   ├── 02_validacion_integridad.txt
│   ├── 03_analisis_temporal_sql.txt
│   ├── 04_normalizacion_temporal.txt
│   ├── 05_analisis_geografico.txt
│   ├── 06_analisis_operativo.txt
│   ├── 07_analisis_operativo_temporal.txt
│   ├── 08_analisis_economico.txt
│   ├── 09_resumen_dashboard_sql.txt
│   ├── 10_resumen_dashboard_temporal.txt
│   ├── 11_resumen_dashboard_geografico.txt
│   ├── 12_resumen_dashboard_operativo.txt
│   ├── 13_resumen_dashboard_economico.txt
│   ├── 14_resumen_dashboard_distribuciones.txt
│   ├── diagnosticos_spark.txt
│   └── resultados_limpieza.txt
│
├── sql/
│   ├── 01_esquema_analytics.sql
│   ├── 02_validacion_integridad.sql
│   ├── 03_analisis_temporal.sql
│   ├── 04_normalizacion_temporal.sql
│   ├── 05_analisis_geografico.sql
│   ├── 06_analisis_operativo.sql
│   ├── 07_analisis_operativo_temporal.sql
│   ├── 08_analisis_economico.sql
│   ├── 09_resumen_dashboard.sql
│   ├── 10_resumen_dashboard_temporal.sql
│   ├── 11_resumen_dashboard_geografico.sql
│   ├── 12_resumen_dashboard_operativo.sql
│   ├── 13_resumen_dashboard_economico.sql
│   └── 14_resumen_dashboard_distribuciones.sql
│
├── src/
│   ├── dashboard/
│   │   ├── app.py
│   │   ├── database.py
│   │   ├── queries.py
│   │   ├── test_economico.py
│   │   ├── test_geografico.py
│   │   ├── test_operativo.py
│   │   └── components/
│   │       ├── charts.py
│   │       ├── kpi.py
│   │       └── __init__.py
│   │
│   └── spark/
│       ├── 01_exploracion.py
│       ├── 02_calidad_datos.py
│       ├── 03_caracterizacion.py
│       ├── 04_limpieza.py
│       ├── 05_prueba_carga_postgres.py
│       ├── 06_carga_postgres.py
│       ├── 07_carga_zonas.py
│       └── test_jdbc.py
│
├── descargar_datos.py
├── docker-compose.yml
├── .env.example
└── README.md
```

**Nota:** los directorios `data/processed/` y sus archivos se generan durante el procesamiento con Spark. No se incluyen inicialmente en la entrega.

## 5. Requisitos previos

Para ejecutar el proyecto se requiere:

- Docker Desktop.
- Docker Compose.
- WSL 2 habilitado en Windows.
- Python 3.10 o compatible.
- Los archivos originales del conjunto de datos de NYC TLC.
- Espacio de almacenamiento suficiente para los archivos originales, procesados y la base de datos.
- Python 3.10: requerido para ejecutar los scripts auxiliares de descarga y preparación de datos desde el equipo anfitrión.
- pip: debe estar disponible para instalar las librerías de Python requeridas por dichos scripts.

El script de descarga utiliza las siguientes bibliotecas de Python:

- `requests`
- `pandas`
- `pyarrow`

Si no están instaladas, pueden instalarse mediante:

```powershell
pip install requests pandas pyarrow
```



## 6. Configuración

### 6.1. Variables de entorno

En la raíz del proyecto se incluye el archivo `.env.example`, que contiene la estructura de las variables necesarias para configurar PostgreSQL.

Antes de iniciar los servicios, crear una copia con el nombre `.env`:

```powershell
Copy-Item .env.example .env
```

El contenido debe tener la siguiente estructura:

```env
POSTGRES_DB=nyc_taxi
POSTGRES_USER=taxi_admin
POSTGRES_PASSWORD=CAMBIAR_POR_UNA_CLAVE_SEGURA
```

La contraseña debe ser definida por quien configure el entorno.

**Importante:** el archivo `.env` contiene credenciales y no debe publicarse ni compartirse. Por este motivo, no se incluye en la entrega; únicamente se proporciona `.env.example`.

### 6.2. Descarga y preparación de los datos originales

El proyecto utiliza los registros públicos de viajes de taxis amarillos publicados por NYC TLC, correspondientes a enero, febrero, marzo y abril de 2026.

Para facilitar la obtención de los datos y garantizar que los archivos se almacenen en las ubicaciones esperadas, se incluye el script `descargar_datos.py` en la raíz del proyecto.

**Ejecución:**

```powershell
python descargar_datos.py
```

El script realiza las siguientes operaciones:

1. Descarga los cuatro archivos Parquet desde las fuentes oficiales de NYC TLC.
2. Almacena los archivos en `data/raw/`.
3. Evita volver a descargar archivos que ya existen.
4. Comprueba el tamaño y la cantidad de registros de cada archivo.
5. Inspecciona los esquemas y compara los tipos de datos entre los meses.
6. Verifica los identificadores geográficos de recogida y destino frente al catálogo `taxi_zone_lookup.csv`.

El catálogo geográfico debe estar disponible en:

```text
data/reference/taxi_zone_lookup.csv
```
No se descarga junto con los demas archivos, esta incluido en el entregable.

Los archivos descargados deben conservar sus nombres originales:

- `yellow_tripdata_2026-01.parquet`
- `yellow_tripdata_2026-02.parquet`
- `yellow_tripdata_2026-03.parquet`
- `yellow_tripdata_2026-04.parquet`

**Fuente oficial:**  
https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

Una vez finalizada la descarga y verificación, los datos quedan preparados para iniciar el procesamiento mediante Apache Spark.

## 7. Ejecución del proyecto

### 7.1. Inicio de los servicios

Desde la carpeta raíz del proyecto, iniciar los servicios mediante:

```powershell
docker compose up -d --build
```

Comprobar el estado de los contenedores:

```powershell
docker compose ps
```

Si el contenedor Spark no aparece activo, iniciarlo mediante:

```powershell
docker compose up -d spark
```

### 7.2. Procesamiento de datos con Apache Spark

Los scripts de procesamiento se encuentran en `src/spark/` y se ejecutan dentro del contenedor Spark mediante Docker Compose.

El procedimiento debe seguir este orden:

**Primera etapa: exploración, calidad y preparación**

1. `01_exploracion.py`: exploración inicial de los archivos.
2. `02_calidad_datos.py`: evaluación de la calidad de los datos.
3. `03_caracterizacion.py`: caracterización estadística.
4. `04_limpieza.py`: validaciones, transformaciones y preparación de los datos.

Ejemplo de ejecución desde PowerShell, ubicado en la raíz del proyecto:

```powershell
docker compose exec spark python3 /app/src/spark/01_exploracion.py
```

Los demás scripts se ejecutan siguiendo el mismo procedimiento, cambiando el nombre del archivo.


**Segunda etapa: creación del esquema en PostgreSQL**

Antes de realizar la prueba de conexión o cargar los registros definitivos, se debe crear el esquema y las tablas de destino mediante el archivo:

```text
sql/01_esquema_analytics.sql
```

Su ejecución se explica en el apartado 7.3.

**Tercera etapa: prueba de conexión JDBC (opcional)**

El archivo `src/spark/05_prueba_carga_postgres.py` permite verificar que Apache Spark puede escribir y leer registros en PostgreSQL mediante JDBC. Este script inserta una muestra de 10 registros en la tabla `analytics.viajes`.

Esta prueba es opcional y tiene como finalidad comprobar la comunicación entre ambos servicios antes de realizar la carga definitiva.

**Importante:** si se ejecuta esta prueba, es obligatorio limpiar los registros insertados antes de continuar con la carga definitiva.

Para ello, ejecutar desde PowerShell, ubicado en la carpeta raíz del proyecto:

```powershell
docker compose exec postgres psql -U taxi_admin -d nyc_taxi -c "TRUNCATE TABLE analytics.viajes RESTART IDENTITY;"
```

Este comando elimina los registros de prueba y reinicia el contador de identificadores de la tabla.

Una vez ejecutado, se puede comprobar que la tabla quedó vacía mediante:

```powershell
docker compose exec postgres psql -U taxi_admin -d nyc_taxi -c "SELECT COUNT(*) FROM analytics.viajes;"
```

El resultado esperado es `0`.

**Cuarta etapa: carga definitiva de los datos**

Una vez creado el esquema y, si se realizó la prueba JDBC, después de limpiar sus registros, continuar con:

1. `06_carga_postgres.py`: carga los registros procesados en la tabla `analytics.viajes` de PostgreSQL.
2. `07_carga_zonas.py`: carga el catálogo geográfico en la tabla `analytics.zonas`.

**No ejecutar el script de prueba después de realizar la carga definitiva**, ya que su propósito es exclusivamente validar las operaciones de lectura y escritura.

### 7.3. Ejecución de scripts SQL con PostgreSQL

Los archivos SQL se encuentran en la carpeta `sql/`. Contienen las instrucciones para crear el esquema, validar la integridad de los datos, realizar consultas analíticas y generar tablas agregadas para el dashboard.

Los scripts se ejecutan manualmente desde PowerShell, utilizando el cliente `psql` dentro del contenedor PostgreSQL.

Ejemplo de ejecución:

```powershell
Get-Content .\sql\01_esquema_analytics.sql -Raw |
    docker compose exec -T postgres psql -U taxi_admin -d nyc_taxi
```

El procedimiento consiste en:

1. Seleccionar el archivo SQL que se desea ejecutar.
2. Leer su contenido desde PowerShell mediante `Get-Content`.
3. Enviar las instrucciones al cliente `psql` del contenedor PostgreSQL.
4. Ejecutar las consultas sobre la base de datos `nyc_taxi`.

**Orden de ejecución de los archivos SQL:**

| Orden | Archivo | Propósito |
|---|---|---|
| 1 | `01_esquema_analytics.sql` | Crear el esquema y las tablas de destino. |
| 2 | `02_validacion_integridad.sql` | Validar la integridad de los registros y las relaciones geográficas, después de cargar los datos. |
| 3 | `03_analisis_temporal.sql` | Analizar el comportamiento temporal. |
| 4 | `04_normalizacion_temporal.sql` | Normalizar y comparar indicadores temporales. |
| 5 | `05_analisis_geografico.sql` | Analizar la distribución geográfica. |
| 6 | `06_analisis_operativo.sql` | Analizar las características operativas. |
| 7 | `07_analisis_operativo_temporal.sql` | Analizar el comportamiento operativo según el tiempo. |
| 8 | `08_analisis_economico.sql` | Analizar las variables económicas. |
| 9 | `09_resumen_dashboard.sql` | Crear los resúmenes generales para el dashboard. |
| 10 | `10_resumen_dashboard_temporal.sql` | Crear los resúmenes temporales. |
| 11 | `11_resumen_dashboard_geografico.sql` | Crear los resúmenes geográficos. |
| 12 | `12_resumen_dashboard_operativo.sql` | Crear los resúmenes operativos. |
| 13 | `13_resumen_dashboard_economico.sql` | Crear los resúmenes económicos. |
| 14 | `14_resumen_dashboard_distribuciones.sql` | Crear los resúmenes de distribuciones. |

**Importante:** el archivo `01_esquema_analytics.sql` se ejecuta antes de las cargas JDBC de Spark. Los archivos `02` a `14` se ejecutan después de completar la carga definitiva de los viajes y del catálogo de zonas, respetando el orden indicado.
**Tiempo de ejecución:** En el equipo utilizado durante el desarrollo, el archivo `01_esquema_analytics.sql` tardó aproximadamente entre 5 y 10 minutos en ejecutarse. Este tiempo puede variar según las características de hardware del equipo donde se ejecute.

Para comprobar las tablas existentes:

```powershell
docker compose exec postgres psql -U taxi_admin -d nyc_taxi -c "\dt analytics.*"
```

### 7.4. Acceso al dashboard

Una vez cargados los datos y generadas las tablas agregadas, abrir en el navegador:

http://localhost:8501

El dashboard cuenta con cinco secciones:

- Resumen general.
- Análisis temporal.
- Análisis geográfico.
- Análisis operativo.
- Análisis económico.

Los filtros permiten consultar los resultados por mes y borough de recogida, según la sección del dashboard.

### 7.5. Conexión a PostgreSQL

El servicio PostgreSQL está disponible desde el equipo anfitrión en:

- **Host:** `localhost`
- **Puerto:** `5433`
- **Base de datos:** `nyc_taxi`

Dentro de la red de Docker Compose, los servicios se comunican utilizando el nombre del servicio PostgreSQL (`postgres`) y el puerto interno `5432`.

## 8. Criterios de tratamiento de datos

El proyecto conserva los registros originales y evita eliminar observaciones únicamente por presentar valores atípicos.

Se incorporan indicadores para identificar condiciones que requieren tratamiento específico durante el análisis, entre ellas:

- Viajes fuera del periodo de estudio.
- Distancias extremas.
- Duraciones no válidas o extremas.
- Valores económicos negativos.
- Valores faltantes en determinadas variables.

Los indicadores y filtros de validez se aplican de acuerdo con cada análisis, sin imponer una eliminación global de registros ni realizar imputaciones indiscriminadas.

## 9. Resultados del análisis

El proyecto permite estudiar:

- Evolución mensual y distribución temporal de los viajes.
- Comportamiento por día de la semana y hora.
- Concentración geográfica de recogidas y destinos.
- Zonas y rutas más frecuentes.
- Distribución de pasajeros, distancias y duraciones.
- Distribución de tarifas, propinas e importes.
- Comportamiento según el medio de pago.

Los resultados se presentan mediante consultas SQL, tablas agregadas y visualizaciones interactivas en el dashboard.

### 9.1. Archivos de resultados y evidencias de análisis

La carpeta `resultados/` contiene archivos de texto con los resultados obtenidos durante las ejecuciones de los scripts de procesamiento con Apache Spark y las consultas analíticas realizadas en PostgreSQL.

Estos archivos se conservan como material de apoyo para la documentación del proyecto, ya que permiten consultar los resultados obtenidos durante el desarrollo, contrastar los valores presentados en el informe y disponer de una referencia para verificar nuevas ejecuciones.

Su contenido corresponde a los resultados obtenidos durante la ejecución del proyecto y se espera que, al reproducir el mismo procedimiento con los mismos datos, configuraciones y criterios de procesamiento, se obtengan resultados equivalentes.

Los archivos incluidos son:

| Archivo | Contenido |
|---|---|
| `diagnosticos_spark.txt` | Resultados de la exploración, evaluación de calidad y caracterización de los datos con Apache Spark. |
| `resultados_limpieza.txt` | Resultados de las validaciones y transformaciones realizadas durante la etapa de limpieza. |
| `03_analisis_temporal_sql.txt` | Resultados del análisis de la distribución temporal de los viajes. |
| `04_normalizacion_temporal.txt` | Resultados de la normalización y comparación de indicadores temporales. |
| `05_analisis_geografico.txt` | Resultados del análisis de recogidas y destinos por zonas geográficas. |
| `06_analisis_operativo.txt` | Resultados del análisis de pasajeros, distancias y duraciones. |
| `07_analisis_operativo_temporal.txt` | Resultados del análisis del comportamiento operativo según el día y la hora. |
| `08_analisis_economico.txt` | Resultados del análisis de tarifas, propinas, importes y medios de pago. |
| `09_resumen_dashboard_sql.txt` | Resultados de los resúmenes generales utilizados por el dashboard. |
| `10_resumen_dashboard_temporal.txt` | Resultados de los resúmenes temporales utilizados por el dashboard. |
| `11_resumen_dashboard_geografico.txt` | Resultados de los resúmenes geográficos utilizados por el dashboard. |
| `12_resumen_dashboard_operativo.txt` | Resultados de los resúmenes operativos utilizados por el dashboard. |
| `13_resumen_dashboard_economico.txt` | Resultados de los resúmenes económicos utilizados por el dashboard. |
| `14_resumen_dashboard_distribuciones.txt` | Resultados de los resúmenes de distribuciones utilizados por el dashboard. |

**Nota:** estos archivos son complementarios y no intervienen directamente en la ejecución del procesamiento, las consultas SQL ni el funcionamiento del dashboard. Se incluyen para facilitar la revisión, comparación y comprensión de los resultados documentados.

## 10. Detener los servicios

Para detener los contenedores sin eliminar los datos persistentes:

```powershell
docker compose down
```

Los volúmenes de Docker no se eliminan mediante este comando.

**Importante:** no utilizar `docker compose down -v` salvo que se desee eliminar también los volúmenes y los datos persistentes de PostgreSQL.

**Nota sobre Docker y WSL2:** En ocasiones, el subsistema WSL2 puede presentar bloqueos que afecten el funcionamiento de Docker. Si esto ocurre, se recomienda cerrar Docker Desktop y reiniciar WSL desde PowerShell mediante `wsl --shutdown`. Después, abrir nuevamente Docker Desktop y esperar a que sus servicios estén disponibles. Si el problema persiste, reiniciar el equipo.