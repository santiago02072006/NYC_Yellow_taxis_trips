# ARCHIVO REFACTORIZADO PARCIALMENTE MEDIANTE IA
import plotly.graph_objects as go
import plotly.express as px


# Muestra como cambian los viajes de un mes a otro
def grafico_viajes_mensuales(datos):
    meses = datos["mes"].tolist()
    viajes = datos["total_viajes"].tolist()

    figura = go.Figure()

    if not viajes:
        return figura

    indice_maximo = viajes.index(max(viajes))

    colores = [
        "#DC2626" if i == indice_maximo else "#172554"
        for i in range(len(viajes))
    ]

    figura.add_trace(go.Bar(
        x=meses,
        y=viajes,
        marker_color=colores,
        text=[
            f"{valor:,.0f}".replace(",", ".")
            for valor in viajes
        ],
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Viajes: %{y:,.0f}"
            "<extra></extra>"
        )
    ))

    figura.update_layout(
        height=390,
        autosize=True,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#172554",
            size=12
        ),
        margin=dict(l=75, r=35, t=45, b=45),
        showlegend=False,
        dragmode="zoom",
        hovermode="closest",

        xaxis=dict(
            title=None,
            showgrid=False,
            tickfont=dict(color="#475569", size=12),
            fixedrange=False,
            automargin=True
        ),

        yaxis=dict(
            title=dict(
                text="Cantidad de viajes",
                font=dict(color="#475569", size=12)
            ),
            tickfont=dict(color="#475569", size=11),
            gridcolor="#E5E7EB",
            zeroline=False,
            rangemode="tozero",
            tickformat=",.0f",
            fixedrange=False,
            automargin=True
        )
    )

    return figura



# Compara el promedio de viajes para cada dia de la semana
def grafico_viajes_por_dia(datos):
    dias = [fila["dia"] for fila in datos]
    valores = [fila["promedio_viajes"] for fila in datos]

    if not valores:
        return go.Figure()

    maximo = max(valores)

    colores = [
        "#DC2626" if valor == maximo else "#172554"
        for valor in valores
    ]

    figura = go.Figure(go.Bar(
        x=dias,
        y=valores,
        marker_color=colores,
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Promedio diario: %{y:,.0f}"
            "<extra></extra>"
        )
    ))

    figura.update_layout(
        height=350,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", color="#172554"),
        margin=dict(l=65, r=20, t=25, b=45),
        showlegend=False,
        xaxis=dict(
            title=None,
            tickfont=dict(color="#475569"),
            showgrid=False
        ),
        yaxis=dict(
            title="Promedio de viajes por día",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569"),
            gridcolor="#E5E7EB",
            rangemode="tozero",
            tickformat=",.0f"
        )
    )

    return figura


# Muestra el promedio de viajes para cada hora del dia
def grafico_viajes_por_hora(datos):
    horas = [fila["hora"] for fila in datos]
    valores = [fila["promedio_viajes"] for fila in datos]

    figura = go.Figure(go.Scatter(
        x=horas,
        y=valores,
        mode="lines+markers",
        line=dict(color="#172554", width=3),
        marker=dict(color="#DC2626", size=7),
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Promedio diario: %{y:,.0f}"
            "<extra></extra>"
        )
    ))

    figura.update_layout(
        height=350,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", color="#172554"),
        margin=dict(l=65, r=20, t=25, b=45),
        showlegend=False,
        xaxis=dict(
            title="Hora del día",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569"),
            showgrid=False,
            tickangle=-45
        ),
        yaxis=dict(
            title="Promedio de viajes por día",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569"),
            gridcolor="#E5E7EB",
            rangemode="tozero",
            tickformat=",.0f"
        )
    )

    return figura


# Junta los viajes por dia y hora para ver los momentos con mas actividad
def grafico_mapa_calor(datos):
    nombres_dias = [
        "Lunes", "Martes", "Miércoles", "Jueves",
        "Viernes", "Sábado", "Domingo"
    ]

    matriz = [[0 for _ in range(24)] for _ in range(7)]

    for fila in datos:
        dia = fila["dia_semana"] - 1
        hora = fila["hora"]
        matriz[dia][hora] = fila["promedio_viajes"]

    figura = go.Figure(go.Heatmap(
        z=matriz,
        x=[f"{hora:02d}:00" for hora in range(24)],
        y=nombres_dias,
        colorscale=[
            [0, "#F3F4F6"],
            [0.5, "#64748B"],
            [1, "#DC2626"]
        ],
        colorbar=dict(
            title="Viajes<br>promedio",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569")
        ),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Hora: %{x}<br>"
            "Promedio: %{z:,.0f} viajes"
            "<extra></extra>"
        )
    ))

    figura.update_layout(
        height=390,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", color="#172554"),
        margin=dict(l=85, r=35, t=20, b=65),
        xaxis=dict(
            title="Hora del día",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569"),
            tickangle=-45
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(color="#475569"),
            autorange="reversed"
        )
    )

    return figura



# Compara cuantos viajes empiezan en cada borough
def grafico_viajes_por_borough(datos):
    boroughs = [fila["borough"] for fila in datos]
    valores = [fila["total_viajes"] for fila in datos]

    if not valores:
        return go.Figure()

    colores = [
        "#DC2626" if i == 0 else "#172554"
        for i in range(len(valores))
    ]

    figura = go.Figure(go.Bar(
        x=valores,
        y=boroughs,
        orientation="h",
        marker_color=colores,
        text=[
            f"{valor:,.0f}".replace(",", ".")
            for valor in valores
        ],
        textposition="auto",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Viajes: %{x:,.0f}"
            "<extra></extra>"
        )
    ))

    figura.update_layout(
        height=390,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", color="#172554"),
        margin=dict(l=110, r=35, t=20, b=35),
        showlegend=False,
        xaxis=dict(
            title="Cantidad de viajes",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569"),
            gridcolor="#E5E7EB",
            rangemode="tozero",
            tickformat=",.0f"
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(color="#475569"),
            autorange="reversed"
        )
    )

    return figura


# Muestra las zonas donde empiezan mas viajes
def grafico_viajes_por_zona(datos):
    etiquetas = [
        f'{fila["zona"]} ({fila["borough"]})'
        for fila in datos
    ]

    valores = [fila["total_viajes"] for fila in datos]

    if not valores:
        return go.Figure()

    colores = [
        "#DC2626" if i == 0 else "#172554"
        for i in range(len(valores))
    ]

    figura = go.Figure(go.Bar(
        x=valores,
        y=etiquetas,
        orientation="h",
        marker_color=colores,
        text=[
            f"{valor:,.0f}".replace(",", ".")
            for valor in valores
        ],
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Recogidas: %{x:,.0f}"
            "<extra></extra>"
        )
    ))

    figura.update_layout(
        height=430,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", color="#172554"),
        margin=dict(l=260, r=90, t=20, b=35),
        showlegend=False,
        xaxis=dict(
            title="Cantidad de recogidas",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569"),
            gridcolor="#E5E7EB",
            rangemode="tozero",
            tickformat=",.0f"
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(color="#475569", size=11),
            autorange="reversed"
        )
    )

    return figura


# Muestra las rutas que mas se repiten entre zonas
def grafico_rutas_frecuentes(datos):
    etiquetas = [
        f'{fila["origen"]} → {fila["destino"]}'
        for fila in datos
    ]

    valores = [fila["total_viajes"] for fila in datos]

    if not valores:
        return go.Figure()

    colores = [
        "#DC2626" if i == 0 else "#172554"
        for i in range(len(valores))
    ]

    figura = go.Figure(go.Bar(
        x=valores,
        y=etiquetas,
        orientation="h",
        marker_color=colores,
        text=[
            f"{valor:,.0f}".replace(",", ".")
            for valor in valores
        ],
        textposition="outside",
        cliponaxis=False,
        customdata=[
            [
                fila["borough_origen"],
                fila["borough_destino"]
            ]
            for fila in datos
        ],
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Borough origen: %{customdata[0]}<br>"
            "Borough destino: %{customdata[1]}<br>"
            "Viajes: %{x:,.0f}"
            "<extra></extra>"
        )
    ))

    figura.update_layout(
        height=450,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", color="#172554"),
        margin=dict(l=420, r=90, t=20, b=35),
        showlegend=False,
        xaxis=dict(
            title="Cantidad de viajes",
            tickfont=dict(color="#475569"),
            title_font=dict(color="#475569"),
            gridcolor="#E5E7EB",
            rangemode="tozero",
            tickformat=",.0f"
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(color="#475569", size=10),
            autorange="reversed"
        )
    )

    return figura


# Agrupa los viajes segun la cantidad de pasajeros
def grafico_distribucion_pasajeros(df):
    fig = px.bar(
        df,
        x="total_viajes",
        y="categoria",
        orientation="h",
        title="Distribución de viajes por cantidad de pasajeros",
        labels={
            "total_viajes": "Cantidad de viajes",
            "categoria": "Pasajeros registrados"
        },
        color_discrete_sequence=["#172554"]
    )

    fig.update_yaxes(autorange="reversed")
    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=420,
        margin=dict(l=20, r=30, t=60, b=20),
        title_font=dict(color="#FFFFFF")
    )

    return fig


# Agrupa los viajes segun la distancia recorrida
def grafico_distribucion_distancias(df):
    fig = px.bar(
        df,
        x="total_viajes",
        y="categoria",
        orientation="h",
        title="Distribución de viajes por distancia",
        labels={
            "total_viajes": "Cantidad de viajes",
            "categoria": "Distancia recorrida"
        },
        color_discrete_sequence=["#172554"]
    )

    fig.update_yaxes(autorange="reversed")
    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=420,
        margin=dict(l=20, r=30, t=60, b=20),
        title_font=dict(color="#FFFFFF")
    )

    return fig


# Agrupa los viajes segun cuanto duran
def grafico_distribucion_duraciones(df):
    fig = px.bar(
        df,
        x="total_viajes",
        y="categoria",
        orientation="h",
        title="Distribución de viajes por duración",
        labels={
            "total_viajes": "Cantidad de viajes",
            "categoria": "Duración del viaje"
        },
        color_discrete_sequence=["#172554"]
    )

    fig.update_yaxes(autorange="reversed")
    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=420,
        margin=dict(l=20, r=30, t=60, b=20),
        title_font=dict(color="#FFFFFF")
    )

    return fig


# Agrupa los viajes segun el valor de la tarifa
def grafico_distribucion_tarifas(df):
    figura = px.bar(
        df,
        x="total_viajes",
        y="categoria",
        orientation="h",
        text="total_viajes",
        color_discrete_sequence=["#172554"],
        labels={
            "total_viajes": "Cantidad de viajes",
            "categoria": "Rango de tarifa"
        }
    )

    figura.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    figura.update_layout(
        template="plotly_white",
        height=420,
        yaxis={"autorange": "reversed"},
        margin=dict(l=20, r=60, t=20, b=40)
    )

    return figura


# Agrupa los viajes segun el importe total
def grafico_distribucion_importes(df):
    figura = px.bar(
        df,
        x="total_viajes",
        y="categoria",
        orientation="h",
        text="total_viajes",
        color_discrete_sequence=["#DC2626"],
        labels={
            "total_viajes": "Cantidad de viajes",
            "categoria": "Rango de importe total"
        }
    )

    figura.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    figura.update_layout(
        template="plotly_white",
        height=420,
        yaxis={"autorange": "reversed"},
        margin=dict(l=20, r=60, t=20, b=40)
    )

    return figura


# Compara cuantos viajes se pagaron con cada medio de pago
def grafico_viajes_por_pago(df):
    figura = px.bar(
        df,
        x="tipo_pago",
        y="total_viajes",
        text="total_viajes",
        color_discrete_sequence=["#172554"],
        labels={
            "tipo_pago": "Medio de pago",
            "total_viajes": "Cantidad de viajes"
        }
    )

    figura.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    figura.update_layout(
        template="plotly_white",
        height=420,
        margin=dict(l=20, r=30, t=20, b=80),
        xaxis_tickangle=-20
    )

    return figura


