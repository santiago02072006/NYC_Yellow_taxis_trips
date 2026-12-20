import streamlit as st


def mostrar_kpi(titulo, valor, detalle):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-accent"></div>
            <div class="kpi-title">{titulo}</div>
            <div class="kpi-value">{valor}</div>
            <div class="kpi-detail">{detalle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )
