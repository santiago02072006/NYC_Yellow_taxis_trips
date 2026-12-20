# ARCHIVO REFACTORIZADO PARCIALMENTE MEDIANTE IA
import streamlit as st
import pandas as pd
from queries import (
    obtener_filtros,
    obtener_kpis,
    obtener_viajes_mensuales,
    obtener_viajes_por_dia,
    obtener_viajes_por_hora,
    obtener_mapa_calor,
    obtener_viajes_por_borough,
    obtener_viajes_por_zona,
    obtener_rutas_frecuentes,
    obtener_distribucion_pasajeros,
    obtener_distribucion_distancias,
    obtener_distribucion_duraciones,
    obtener_kpis_economicos,
    obtener_distribuciones_economicas,
    obtener_viajes_por_pago
)

from components.kpi import mostrar_kpi

from components.charts import (
    grafico_viajes_mensuales,
    grafico_viajes_por_dia,
    grafico_viajes_por_hora,
    grafico_mapa_calor,
    grafico_viajes_por_borough,
    grafico_viajes_por_zona,
    grafico_rutas_frecuentes,
    grafico_distribucion_pasajeros,
    grafico_distribucion_distancias,
    grafico_distribucion_duraciones,
    grafico_distribucion_tarifas,
    grafico_distribucion_importes,
    grafico_viajes_por_pago
)


st.set_page_config(
    page_title="NYC Yellow Taxi Analytics",
    page_icon="🚕",
    layout="wide"
)


# -------------------------
# ESTILOS VISUALES
# -------------------------

st.markdown("""
<style>

.stApp {
    background-color: #F3F4F6;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.hero {
    background-color: #172554;
    padding: 25px 30px;
    border-radius: 12px;
    margin-bottom: 25px;
    color: white;
}

.hero h1 {
    color: white;
    margin-bottom: 5px;
    font-size: 30px;
}

.hero p {
    color: #DCE3F0;
    margin-bottom: 0;
    font-size: 15px;
}

.section-title {
    color: #172554;
    font-size: 22px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 15px;
}

div[data-testid="stSelectbox"] label,
div[data-testid="stSelectbox"] [data-baseweb="select"] {
    color: #172554 !important;
}

.chart-title {
    color: #172554;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 10px;
}

.kpi-card {
    background-color: #FFFFFF;
    border-radius: 10px;
    padding: 17px 15px;
    min-height: 125px;
    box-shadow: 0 2px 7px rgba(0,0,0,0.06);
    position: relative;
    overflow: hidden;
}

.kpi-accent {
    height: 4px;
    background-color: #DC2626;
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
}

.kpi-title {
    color: #64748B;
    font-size: 13px;
    font-weight: 600;
    margin-top: 5px;
}

.kpi-value {
    color: #172554;
    font-size: 23px;
    font-weight: 750;
    margin-top: 13px;
    white-space: nowrap;
}

.kpi-detail {
    color: #94A3B8;
    font-size: 11px;
    margin-top: 5px;
}

.chart-card {
    background-color: white;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 2px 7px rgba(0,0,0,0.05);
}

.insight-card {
    background-color: white;
    border-left: 5px solid #DC2626;
    border-radius: 8px;
    padding: 17px 20px;
    color: #172554;
    margin-top: 15px;
}

</style>
""", unsafe_allow_html=True)


# -------------------------
# ENCABEZADO
# -------------------------

st.markdown("""
<div class="hero">
    <h1>🚕 NYC Yellow Taxi Analytics</h1>
    <p>
        Análisis de los viajes realizados por taxis amarillos
        de Nueva York · Enero - Abril 2026
    </p>
</div>
""", unsafe_allow_html=True)


# -------------------------
# FILTROS
# -------------------------

st.markdown(
    '<div class="section-title">Resumen general</div>',
    unsafe_allow_html=True
)

try:
    boroughs = obtener_filtros()

    col_mes, col_borough = st.columns(2)

    with col_mes:
        mes = st.selectbox(
            "Periodo de análisis",
            [
                "Todos",
                "2026-01",
                "2026-02",
                "2026-03",
                "2026-04"
            ],
            format_func=lambda x: {
                "Todos": "Todos los meses",
                "2026-01": "Enero 2026",
                "2026-02": "Febrero 2026",
                "2026-03": "Marzo 2026",
                "2026-04": "Abril 2026"
            }[x]
        )

    with col_borough:
        borough = st.selectbox(
            "Borough de recogida",
            ["Todos"] + boroughs
        )


    # -------------------------
    # INDICADORES KPI
    # -------------------------

    kpis = obtener_kpis(mes, borough)

    def numero(valor):
        return f"{valor:,.0f}".replace(",", ".")

    def decimal(valor):
        return (
            f"{valor:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

    dias = (
        120 if mes == "Todos"
        else int(
            __import__("calendar").monthrange(
                2026, int(mes[-2:])
            )[1]
        )
    )

    st.markdown(
        '<div class="section-title">Indicadores principales</div>',
        unsafe_allow_html=True
    )

    columnas = st.columns(5)

    indicadores = [
        (
            "Total de viajes",
            numero(kpis["total_viajes"]),
            "Viajes registrados"
        ),
        (
            "Promedio diario",
            decimal(kpis["promedio_diario"]),
            "Viajes por día calendario"
        ),
        (
            "Distancia promedio",
            f'{decimal(kpis["distancia_promedio"])} mi',
            "Solo distancias válidas"
        ),
        (
            "Duración promedio",
            f'{decimal(kpis["duracion_promedio"])} min',
            "Solo duraciones válidas"
        ),
        (
            "Importe promedio",
            f'US$ {decimal(kpis["importe_promedio"])}',
            "Importes no negativos"
        )
    ]

    for columna, indicador in zip(columnas, indicadores):
        with columna:
            mostrar_kpi(*indicador)


    # -------------------------
    # GRAFICO MENSUAL
    # -------------------------

    st.markdown(
        '<div class="section-title">Comportamiento mensual</div>',
        unsafe_allow_html=True
    )

    datos_mensuales = pd.DataFrame(
        obtener_viajes_mensuales(borough, mes)
    )

    if not datos_mensuales.empty:
        figura = grafico_viajes_mensuales(datos_mensuales)

        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        
        st.plotly_chart(
            figura,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "scrollZoom": False,
                "doubleClick": "reset"
            }
        )

        st.markdown('</div>', unsafe_allow_html=True)

        mes_maximo = datos_mensuales.loc[
            datos_mensuales["total_viajes"].idxmax()
        ]

        st.markdown(
            f"""
            <div class="insight-card">
                <b>Dato destacado:</b>
                {mes_maximo["mes"]} presenta el mayor volumen
                de viajes dentro de la selección actual,
                con {numero(mes_maximo["total_viajes"])} viajes.
            </div>
            """,
            unsafe_allow_html=True
        )
 
        # ANÁLISIS TEMPORAL

        st.markdown(
            '<div class="section-title">Análisis temporal</div>',
            unsafe_allow_html=True
        )

        # Distribución por día y hora
        col_dia, col_hora = st.columns(2)

        with col_dia:
            st.markdown(
                '<div class="chart-title">Actividad por día de la semana</div>',
                unsafe_allow_html=True
            )

            datos_dia = obtener_viajes_por_dia(borough, mes)

            figura_dia = grafico_viajes_por_dia(datos_dia)

            st.plotly_chart(
                figura_dia,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "displaylogo": False,
                    "scrollZoom": False,
                    "doubleClick": "reset"
                }
            )

        with col_hora:
            st.markdown(
                '<div class="chart-title">Actividad por hora del día</div>',
                unsafe_allow_html=True
            )

            datos_hora = obtener_viajes_por_hora(borough, mes)

            figura_hora = grafico_viajes_por_hora(datos_hora)

            st.plotly_chart(
                figura_hora,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "displaylogo": False,
                    "scrollZoom": False,
                    "doubleClick": "reset"
                }
            )

        # Mapa de calor
        st.markdown(
            '<div class="chart-title">Distribución de viajes por día y hora</div>',
            unsafe_allow_html=True
        )

        datos_calor = obtener_mapa_calor(borough, mes)

        figura_calor = grafico_mapa_calor(datos_calor)

        st.plotly_chart(
            figura_calor,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "scrollZoom": False,
                "doubleClick": "reset"
            }
        )
        
        
        # ANÁLISIS GEOGRÁFICO

        st.markdown(
            '<div class="section-title">Análisis geográfico</div>',
            unsafe_allow_html=True
        )

        # Distribución por borough
        st.markdown(
            '<div class="chart-title">Distribución de viajes por borough de recogida</div>',
            unsafe_allow_html=True
        )

        datos_borough = obtener_viajes_por_borough(borough, mes)

        figura_borough = grafico_viajes_por_borough(datos_borough)

        st.plotly_chart(
            figura_borough,
            use_container_width=True,
            key="grafico_geografico_borough",
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "scrollZoom": False,
                "doubleClick": "reset"
            }
        )

        # Ranking de zonas
        st.markdown(
            '<div class="chart-title">Top 10 zonas de recogida</div>',
            unsafe_allow_html=True
        )

        datos_zonas = obtener_viajes_por_zona(
            borough, mes, limite=10
        )

        figura_zonas = grafico_viajes_por_zona(datos_zonas)

        st.plotly_chart(
            figura_zonas,
            use_container_width=True,
            key="grafico_geografico_zonas",
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "scrollZoom": False,
                "doubleClick": "reset"
            }
        )

        # Rutas más frecuentes
        st.markdown(
            '<div class="chart-title">Top 10 rutas entre zonas de origen y destino</div>',
            unsafe_allow_html=True
        )

        datos_rutas = obtener_rutas_frecuentes(
            borough, mes, limite=10
        )

        figura_rutas = grafico_rutas_frecuentes(datos_rutas)

        st.plotly_chart(
            figura_rutas,
            use_container_width=True,
            key="grafico_geografico_rutas",
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "scrollZoom": False,
                "doubleClick": "reset"
            }
        )
        
        
        # -------------------------
        # ANALISIS OPERATIVO
        # -------------------------

        st.markdown(
            '<div class="section-title">Análisis operativo</div>',
            unsafe_allow_html=True
        )

        # Distribución de pasajeros
        st.markdown(
            '<div class="chart-title">Distribución por cantidad de pasajeros</div>',
            unsafe_allow_html=True
        )

        datos_pasajeros = obtener_distribucion_pasajeros(
            borough, mes
        )

        figura_pasajeros = grafico_distribucion_pasajeros(
            datos_pasajeros
        )

        st.plotly_chart(
            figura_pasajeros,
            use_container_width=True,
            key="grafico_operativo_pasajeros",
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "scrollZoom": False,
                "doubleClick": "reset"
            }
        )

        # Distribuciones de distancia y duración
        col_distancia, col_duracion = st.columns(2)

        with col_distancia:
            st.markdown(
                '<div class="chart-title">Distribución por distancia recorrida</div>',
                unsafe_allow_html=True
            )

            datos_distancias = obtener_distribucion_distancias(
                borough, mes
            )

            figura_distancias = grafico_distribucion_distancias(
                datos_distancias
            )

            st.plotly_chart(
                figura_distancias,
                use_container_width=True,
                key="grafico_operativo_distancias",
                config={
                    "displayModeBar": True,
                    "displaylogo": False,
                    "scrollZoom": False,
                    "doubleClick": "reset"
                }
            )

        with col_duracion:
            st.markdown(
                '<div class="chart-title">Distribución por duración del viaje</div>',
                unsafe_allow_html=True
            )

            datos_duraciones = obtener_distribucion_duraciones(
                borough, mes
            )

            figura_duraciones = grafico_distribucion_duraciones(
                datos_duraciones
            )

            st.plotly_chart(
                figura_duraciones,
                use_container_width=True,
                key="grafico_operativo_duraciones",
                config={
                    "displayModeBar": True,
                    "displaylogo": False,
                    "scrollZoom": False,
                    "doubleClick": "reset"
                }
            )
            
            
        # -------------------------
        # ANALISIS ECONOMICO
        # -------------------------

        st.markdown(
            '<div class="section-title">Análisis económico</div>',
            unsafe_allow_html=True
        )

        # Indicadores económicos
        datos_kpis_economicos = obtener_kpis_economicos(
            borough, mes
        )

        kpis_economicos = datos_kpis_economicos.iloc[0]

        tarifa_promedio = (
            kpis_economicos["suma_tarifas"]
            / kpis_economicos["cantidad_tarifas"]
        )

        propina_promedio = (
            kpis_economicos["suma_propinas"]
            / kpis_economicos["cantidad_propinas"]
        )

        importe_promedio = (
            kpis_economicos["suma_importes"]
            / kpis_economicos["cantidad_importes"]
        )

        col_tarifa, col_propina, col_importe = st.columns(3)

        with col_tarifa:
            mostrar_kpi(
                "Tarifa promedio",
                f"${tarifa_promedio:,.2f}",
                "USD por viaje"
            )

        with col_propina:
            mostrar_kpi(
                "Propina promedio",
                f"${propina_promedio:,.2f}",
                "Propina registrada"
            )

        with col_importe:
            mostrar_kpi(
                "Importe total promedio",
                f"${importe_promedio:,.2f}",
                "USD por viaje"
            )

        # Distribuciones económicas
        col_tarifas, col_importes = st.columns(2)

        with col_tarifas:
            
            st.markdown(
                '<div class="chart-title">Distribución de tarifas</div>',
                unsafe_allow_html=True
            )

            datos_tarifas = obtener_distribuciones_economicas(
                "Tarifa", borough, mes
            )

            figura_tarifas = grafico_distribucion_tarifas(
                datos_tarifas
            )

            st.plotly_chart(
                figura_tarifas,
                use_container_width=True,
                key="grafico_economico_tarifas"
            )

        with col_importes:
            st.markdown(
                '<div class="chart-title">Distribución de importes totales</div>',
                unsafe_allow_html=True
            )

            datos_importes = obtener_distribuciones_economicas(
                "Importe total", borough, mes
            )

            figura_importes = grafico_distribucion_importes(
                datos_importes
            )

            st.plotly_chart(
                figura_importes,
                use_container_width=True,
                key="grafico_economico_importes"
            )

        # Medios de pago
        
        st.markdown(
            '<div class="chart-title">Distribución por medio de pago</div>',
            unsafe_allow_html=True
        )

        datos_pago = obtener_viajes_por_pago(
            borough, mes
        )

        figura_pago = grafico_viajes_por_pago(
            datos_pago
        )

        st.plotly_chart(
            figura_pago,
            use_container_width=True,
            key="grafico_economico_pagos"
        )

        # Tabla de promedios por medio de pago
        st.markdown(
                    '<div class="chart-title">Indicadores económicos por medio de pago</div>',
                    unsafe_allow_html=True
                )

        tabla_pago = datos_pago[
            [
                "tipo_pago",
                "total_viajes",
                "tarifa_promedio",
                "propina_promedio",
                "importe_promedio"
            ]
        ].copy()

        tabla_pago.columns = [
            "Medio de pago",
            "Viajes",
            "Tarifa promedio (USD)",
            "Propina promedio (USD)",
            "Importe promedio (USD)"
        ]

        st.dataframe(
            tabla_pago,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Viajes": st.column_config.NumberColumn(
                    format="%d"
                ),
                "Tarifa promedio (USD)": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "Propina promedio (USD)": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "Importe promedio (USD)": st.column_config.NumberColumn(
                    format="$%.2f"
                )
            }
        )



    
    else:
        st.info("No hay datos para los filtros seleccionados.")

except Exception as error:
    st.error("No fue posible cargar el dashboard.")
    st.exception(error)
