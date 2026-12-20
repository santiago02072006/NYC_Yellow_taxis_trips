import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Obtener los datos de conexión desde las variables de entorno
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5433")),
    "database": os.getenv("POSTGRES_DB"),
    "username": os.getenv("POSTGRES_USER"),
    "password": os.getenv("POSTGRES_PASSWORD")
}

# Construir la URL de conexión de forma segura
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_CONFIG["username"],
    password=DB_CONFIG["password"],
    host=DB_CONFIG["host"],
    port=DB_CONFIG["port"],
    database=DB_CONFIG["database"]
)

# Crear el motor de conexión
engine = create_engine(
    database_url,
    pool_pre_ping=True
)


def verificar_conexion():
    """Comprueba que PostgreSQL esté disponible."""
    try:
        with engine.connect() as connection:
            resultado = connection.execute(
                text("SELECT current_database(), version()")
            ).fetchone()

        return {
            "estado": True,
            "base_datos": resultado[0],
            "version": resultado[1]
        }

    except Exception as error:
        return {
            "estado": False,
            "error": str(error)
        }


def ejecutar_consulta(consulta, parametros=None):
    """Ejecuta una consulta SQL y devuelve un DataFrame."""
    import pandas as pd

    return pd.read_sql_query(
        text(consulta),
        engine,
        params=parametros
    )
