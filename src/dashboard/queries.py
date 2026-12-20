# ARCHIVO REFACTORIZADO PARCIALMENTE MEDIANTE IA
from sqlalchemy import text
from database import engine, ejecutar_consulta
import calendar

MESES = {
    "2026-01": "Enero",
    "2026-02": "Febrero",
    "2026-03": "Marzo",
    "2026-04": "Abril"
}


def obtener_filtros():
    consulta = text("""
        SELECT DISTINCT borough
        FROM analytics.resumen_dashboard_mensual
        ORDER BY borough;
    """)

    with engine.connect() as connection:
        boroughs = connection.execute(consulta).scalars().all()

    return boroughs


def obtener_kpis(mes="Todos", borough="Todos"):
    consulta = text("""
        SELECT
            COALESCE(SUM(total_viajes), 0) AS total_viajes,

            SUM(suma_distancia_valida)
                / NULLIF(SUM(cantidad_distancia_valida), 0)
                AS distancia_promedio,

            SUM(suma_duracion_valida)
                / NULLIF(SUM(cantidad_duracion_valida), 0)
                AS duracion_promedio,

            SUM(suma_importe_valido)
                / NULLIF(SUM(cantidad_importe_valido), 0)
                AS importe_promedio

        FROM analytics.resumen_dashboard_mensual

        WHERE (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR borough = :borough);
    """)

    parametros = {
        "mes": mes,
        "borough": borough
    }

    with engine.connect() as connection:
        resultado = connection.execute(
            consulta, parametros
        ).mappings().one()

    datos = dict(resultado)

    if mes == "Todos":
        dias_periodo = 120
    else:
        anio, numero_mes = map(int, mes.split("-"))
        dias_periodo = calendar.monthrange(anio, numero_mes)[1]

    datos["promedio_diario"] = (
        datos["total_viajes"] / dias_periodo
        if dias_periodo else 0
    )

    return datos


def obtener_viajes_mensuales(borough="Todos", mes="Todos"):
    consulta = text("""
        SELECT
            mes,
            SUM(total_viajes) AS total_viajes

        FROM analytics.resumen_dashboard_mensual

        WHERE (:borough = 'Todos' OR borough = :borough)
          AND (:mes = 'Todos' OR mes = :mes)

        GROUP BY mes
        ORDER BY mes;
    """)

    with engine.connect() as connection:
        resultados = connection.execute(
            consulta,
            {
                "borough": borough,
                "mes": mes
            }
        ).mappings().all()

    return [
        {
            "mes": MESES.get(fila["mes"], fila["mes"]),
            "total_viajes": fila["total_viajes"]
        }
        for fila in resultados
    ]
    

def obtener_viajes_por_dia(borough="Todos", mes="Todos"):
    consulta = text("""
        WITH dias AS (
            SELECT
                EXTRACT(ISODOW FROM fecha)::INTEGER AS dia_semana,
                COUNT(*) AS cantidad_dias
            FROM generate_series(
                CASE
                    WHEN :mes = 'Todos' THEN DATE '2026-01-01'
                    ELSE TO_DATE(:mes || '-01', 'YYYY-MM-DD')
                END,
                CASE
                    WHEN :mes = 'Todos' THEN DATE '2026-04-30'
                    ELSE (
                        TO_DATE(:mes || '-01', 'YYYY-MM-DD')
                        + INTERVAL '1 month - 1 day'
                    )::DATE
                END,
                INTERVAL '1 day'
            ) AS serie(fecha)
            GROUP BY EXTRACT(ISODOW FROM fecha)
        ),
        viajes AS (
            SELECT
                dia_semana,
                SUM(total_viajes) AS total
            FROM analytics.resumen_dashboard_temporal
            WHERE (:mes = 'Todos' OR mes = :mes)
              AND (:borough = 'Todos' OR borough = :borough)
            GROUP BY dia_semana
        )
        SELECT
            dias.dia_semana,
            COALESCE(viajes.total, 0)::NUMERIC
                / dias.cantidad_dias AS promedio_viajes
        FROM dias
        LEFT JOIN viajes
            ON dias.dia_semana = viajes.dia_semana
        ORDER BY dias.dia_semana;
    """)

    with engine.connect() as connection:
        resultados = connection.execute(
            consulta,
            {"mes": mes, "borough": borough}
        ).mappings().all()

    nombres = [
        "Lunes", "Martes", "Miércoles", "Jueves",
        "Viernes", "Sábado", "Domingo"
    ]

    return [
        {
            "dia": nombres[fila["dia_semana"] - 1],
            "promedio_viajes": float(fila["promedio_viajes"])
        }
        for fila in resultados
    ]


def obtener_viajes_por_hora(borough="Todos", mes="Todos"):
    consulta = text("""
        WITH dias AS (
            SELECT COUNT(*) AS cantidad_dias
            FROM generate_series(
                CASE
                    WHEN :mes = 'Todos' THEN DATE '2026-01-01'
                    ELSE TO_DATE(:mes || '-01', 'YYYY-MM-DD')
                END,
                CASE
                    WHEN :mes = 'Todos' THEN DATE '2026-04-30'
                    ELSE (
                        TO_DATE(:mes || '-01', 'YYYY-MM-DD')
                        + INTERVAL '1 month - 1 day'
                    )::DATE
                END,
                INTERVAL '1 day'
            ) AS serie(fecha)
        ),
        horas AS (
            SELECT GENERATE_SERIES(0, 23) AS hora
        ),
        viajes AS (
            SELECT
                hora,
                SUM(total_viajes) AS total
            FROM analytics.resumen_dashboard_temporal
            WHERE (:mes = 'Todos' OR mes = :mes)
              AND (:borough = 'Todos' OR borough = :borough)
            GROUP BY hora
        )
        SELECT
            horas.hora,
            COALESCE(viajes.total, 0)::NUMERIC
                / dias.cantidad_dias AS promedio_viajes
        FROM horas
        CROSS JOIN dias
        LEFT JOIN viajes ON horas.hora = viajes.hora
        ORDER BY horas.hora;
    """)

    with engine.connect() as connection:
        resultados = connection.execute(
            consulta,
            {"mes": mes, "borough": borough}
        ).mappings().all()

    return [
        {
            "hora": f'{fila["hora"]:02d}:00',
            "promedio_viajes": float(fila["promedio_viajes"])
        }
        for fila in resultados
    ]


def obtener_mapa_calor(borough="Todos", mes="Todos"):
    consulta = text("""
        WITH dias AS (
            SELECT
                EXTRACT(ISODOW FROM fecha)::INTEGER AS dia_semana,
                COUNT(*) AS cantidad_dias
            FROM generate_series(
                CASE
                    WHEN :mes = 'Todos' THEN DATE '2026-01-01'
                    ELSE TO_DATE(:mes || '-01', 'YYYY-MM-DD')
                END,
                CASE
                    WHEN :mes = 'Todos' THEN DATE '2026-04-30'
                    ELSE (
                        TO_DATE(:mes || '-01', 'YYYY-MM-DD')
                        + INTERVAL '1 month - 1 day'
                    )::DATE
                END,
                INTERVAL '1 day'
            ) AS serie(fecha)
            GROUP BY EXTRACT(ISODOW FROM fecha)
        ),
        horas AS (
            SELECT GENERATE_SERIES(0, 23) AS hora
        ),
        viajes AS (
            SELECT
                dia_semana,
                hora,
                SUM(total_viajes) AS total
            FROM analytics.resumen_dashboard_temporal
            WHERE (:mes = 'Todos' OR mes = :mes)
              AND (:borough = 'Todos' OR borough = :borough)
            GROUP BY dia_semana, hora
        )
        SELECT
            dias.dia_semana,
            horas.hora,
            COALESCE(viajes.total, 0)::NUMERIC
                / dias.cantidad_dias AS promedio_viajes
        FROM dias
        CROSS JOIN horas
        LEFT JOIN viajes
            ON dias.dia_semana = viajes.dia_semana
           AND horas.hora = viajes.hora
        ORDER BY dias.dia_semana, horas.hora;
    """)

    with engine.connect() as connection:
        resultados = connection.execute(
            consulta,
            {"mes": mes, "borough": borough}
        ).mappings().all()

    return [
        {
            "dia_semana": fila["dia_semana"],
            "hora": fila["hora"],
            "promedio_viajes": float(fila["promedio_viajes"])
        }
        for fila in resultados
    ]



def obtener_viajes_por_borough(borough="Todos", mes="Todos"):
    consulta = text("""
        SELECT
            pickup_borough AS borough,
            SUM(total_viajes) AS total_viajes
        FROM analytics.resumen_dashboard_geografico
        WHERE (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR pickup_borough = :borough)
        GROUP BY pickup_borough
        ORDER BY total_viajes DESC;
    """)

    with engine.connect() as connection:
        resultados = connection.execute(
            consulta,
            {"mes": mes, "borough": borough}
        ).mappings().all()

    return [
        {
            "borough": fila["borough"],
            "total_viajes": int(fila["total_viajes"])
        }
        for fila in resultados
    ]


def obtener_viajes_por_zona(borough="Todos", mes="Todos", limite=10):
    consulta = text("""
        SELECT
            pickup_zone AS zona,
            pickup_borough AS borough,
            SUM(total_viajes) AS total_viajes
        FROM analytics.resumen_dashboard_geografico
        WHERE (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR pickup_borough = :borough)
        GROUP BY pickup_zone, pickup_borough
        ORDER BY total_viajes DESC
        LIMIT :limite;
    """)

    with engine.connect() as connection:
        resultados = connection.execute(
            consulta,
            {
                "mes": mes,
                "borough": borough,
                "limite": limite
            }
        ).mappings().all()

    return [
        {
            "zona": fila["zona"],
            "borough": fila["borough"],
            "total_viajes": int(fila["total_viajes"])
        }
        for fila in resultados
    ]


def obtener_rutas_frecuentes(borough="Todos", mes="Todos", limite=10):
    consulta = text("""
        SELECT
            pickup_zone AS origen,
            pickup_borough AS borough_origen,
            dropoff_zone AS destino,
            dropoff_borough AS borough_destino,
            SUM(total_viajes) AS total_viajes
        FROM analytics.resumen_dashboard_geografico
        WHERE (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR pickup_borough = :borough)
        GROUP BY
            pickup_zone,
            pickup_borough,
            dropoff_zone,
            dropoff_borough
        ORDER BY total_viajes DESC
        LIMIT :limite;
    """)

    with engine.connect() as connection:
        resultados = connection.execute(
            consulta,
            {
                "mes": mes,
                "borough": borough,
                "limite": limite
            }
        ).mappings().all()

    return [
        {
            "origen": fila["origen"],
            "borough_origen": fila["borough_origen"],
            "destino": fila["destino"],
            "borough_destino": fila["borough_destino"],
            "total_viajes": int(fila["total_viajes"])
        }
        for fila in resultados
    ]



def obtener_distribucion_operativa(
    dimension,
    borough="Todos",
    mes="Todos"
):
    consulta = """
        SELECT
            categoria,
            SUM(total_viajes) AS total_viajes,
            MIN(orden) AS orden
        FROM analytics.resumen_dashboard_operativo
        WHERE dimension = :dimension
          AND (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR borough = :borough)
        GROUP BY categoria
        ORDER BY MIN(orden);
    """

    parametros = {
        "dimension": dimension,
        "mes": mes,
        "borough": borough
    }

    return ejecutar_consulta(consulta, parametros)


def obtener_distribucion_pasajeros(
    borough="Todos",
    mes="Todos"
):
    return obtener_distribucion_operativa(
        "Pasajeros", borough, mes
    )


def obtener_distribucion_distancias(
    borough="Todos",
    mes="Todos"
):
    return obtener_distribucion_operativa(
        "Distancia", borough, mes
    )


def obtener_distribucion_duraciones(
    borough="Todos",
    mes="Todos"
):
    return obtener_distribucion_operativa(
        "Duracion", borough, mes
    )


def obtener_kpis_economicos(borough="Todos", mes="Todos"):
    consulta = """
        SELECT
            SUM(cantidad_tarifas_validas) AS cantidad_tarifas,
            SUM(suma_tarifas_validas) AS suma_tarifas,

            SUM(cantidad_propinas_validas) AS cantidad_propinas,
            SUM(suma_propinas_validas) AS suma_propinas,

            SUM(cantidad_importes_validos) AS cantidad_importes,
            SUM(suma_importes_validos) AS suma_importes

        FROM analytics.resumen_dashboard_economico

        WHERE (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR borough = :borough);
    """

    parametros = {
        "mes": mes,
        "borough": borough
    }

    return ejecutar_consulta(consulta, parametros)


def obtener_distribuciones_economicas(
    dimension,
    borough="Todos",
    mes="Todos"
):
    consulta = """
        SELECT
            categoria,
            SUM(total_viajes) AS total_viajes,
            MIN(orden) AS orden

        FROM analytics.resumen_dashboard_distribuciones

        WHERE dimension = :dimension
          AND (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR borough = :borough)

        GROUP BY categoria
        ORDER BY MIN(orden);
    """

    parametros = {
        "dimension": dimension,
        "mes": mes,
        "borough": borough
    }

    return ejecutar_consulta(consulta, parametros)


def obtener_viajes_por_pago(borough="Todos", mes="Todos"):
    consulta = """
        SELECT
            payment_type,

            CASE payment_type
                WHEN 0 THEN 'Flex Fare'
                WHEN 1 THEN 'Tarjeta de crédito'
                WHEN 2 THEN 'Efectivo'
                WHEN 3 THEN 'Sin cargo'
                WHEN 4 THEN 'Disputa'
                ELSE 'Desconocido'
            END AS tipo_pago,

            SUM(total_viajes) AS total_viajes,

            SUM(suma_tarifas_validas)
                / NULLIF(SUM(cantidad_tarifas_validas), 0)
                AS tarifa_promedio,

            SUM(suma_propinas_validas)
                / NULLIF(SUM(cantidad_propinas_validas), 0)
                AS propina_promedio,

            SUM(suma_importes_validos)
                / NULLIF(SUM(cantidad_importes_validos), 0)
                AS importe_promedio

        FROM analytics.resumen_dashboard_economico

        WHERE (:mes = 'Todos' OR mes = :mes)
          AND (:borough = 'Todos' OR borough = :borough)

        GROUP BY payment_type

        ORDER BY payment_type;
    """

    parametros = {
        "mes": mes,
        "borough": borough
    }

    return ejecutar_consulta(consulta, parametros)


