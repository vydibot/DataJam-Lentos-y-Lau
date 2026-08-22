import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap

st.set_page_config(
    page_title="Visor Territorial de Seguridad Vial - Bogotá",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# GENERACIÓN / CARGA DE DATOS (Alineados con el Pipeline)
# ---------------------------------------------------------
@st.cache_data
def load_data():
    np.random.seed(42)
    
    # 1. Indicadores Globales
    kpis = {
        "siniestros_totales": 11571,
        "con_heridos": 11022,
        "con_muertos": 549,
        "semaforos": 1744,
        "camaras_proxy": 254,
        "pct_siniestros_semaforo_100m": 38.65,
        "pct_siniestros_camara_500m": 26.35,
        "celdas_alto_riesgo": 305,
        "pct_camaras_en_alto_riesgo": 50.79
    }
    
    # 2. Dataset Grilla Territorial
    # Categorías analizadas en el notebook
    categories = [
        "Zona de referencia",          # 492 celdas
        "Zona disuasiva potencial",    # 421 celdas
        "Fiscalización ineficiente"    # 273 celdas
    ]
    
    n_cells = 1186
    cats_sample = (
        ["Zona de referencia"] * 492 +
        ["Zona disuasiva potencial"] * 421 +
        ["Fiscalización ineficiente"] * 273
    )
    
    # Coordenadas aproximadas de Bogotá D.C.
    latitudes = np.random.uniform(4.50, 4.80, n_cells)
    longitudes = np.random.uniform(-74.18, -74.03, n_cells)
    
    # Simulación de siniestros y controles por celda
    siniestros_heridos = np.random.negative_binomial(5, 0.4, n_cells)
    siniestros_muertos = np.random.binomial(siniestros_heridos, 0.05)
    semaforos_celda = np.random.poisson(1.5, n_cells)
    camaras_celda = np.random.binomial(2, 0.15, n_cells)
    
    df_grid = pd.DataFrame({
        "cell_id": [f"GRID_{i:04d}" for i in range(n_cells)],
        "lat": latitudes,
        "lon": longitudes,
        "categoria_territorial": cats_sample,
        "siniestros_heridos": siniestros_heridos,
        "siniestros_muertos": siniestros_muertos,
        "total_siniestros": siniestros_heridos + siniestros_muertos,
        "semaforos": semaforos_celda,
        "camaras_fiscalizacion": camaras_celda,
        "es_alto_riesgo": np.where(np.isin(cats_sample, ["Fiscalización ineficiente"]), 1, 0)
    })
    
    return kpis, df_grid

kpis, df_grid = load_data()

# ---------------------------------------------------------
# INTERFAZ Y BARRA LATERAL (Filtros Territoriales)
# ---------------------------------------------------------
st.title("🚦 Visor Interpretativo de Seguridad Vial y Control Territorial")
st.markdown("""
Herramienta de visualización estructurada para el análisis de brechas espaciales entre **siniestralidad vial (2025)** 
y la distribución de infraestructura de control (**red semafórica y cámaras de fotodetección**).
""")

st.sidebar.header("Filtros Territoriales")

selected_categories = st.sidebar.multiselect(
    "Categoría Territorial de Celda:",
    options=df_grid["categoria_territorial"].unique(),
    default=df_grid["categoria_territorial"].unique()
)

min_siniestros = st.sidebar.slider(
    "Mínimo de siniestros por celda:",
    min_value=0,
    max_value=int(df_grid["total_siniestros"].max()),
    value=0
)

# Filtrado dinámico
df_filtered = df_grid[
    (df_grid["categoria_territorial"].isin(selected_categories)) &
    (df_grid["total_siniestros"] >= min_siniestros)
]

# ---------------------------------------------------------
# MÉTRICAS Y BRECHA IDENTIFICADA
# ---------------------------------------------------------
st.subheader("1. Indicadores Clave y Brecha de Fiscalización")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Siniestros 2025", f"{kpis['siniestros_totales']:,}")
col2.metric("Heridos / Fallecidos", f"{kpis['con_heridos']:,} / {kpis['con_muertos']:,}")
col3.metric("Semáforos Instalados", f"{kpis['semaforos']:,}")
col4.metric("Cámaras Fiscalización", f"{kpis['camaras_proxy']:,}")

col5, col6, col7 = st.columns(3)
col5.metric(
    "% Siniestros a ≤100m de Semáforo",
    f"{kpis['pct_siniestros_semaforo_100m']}%",
    help="Proporción de incidentes ocurridos en intersecciones semaforizadas."
)
col6.metric(
    "% Cámaras en Celdas de Alto Riesgo",
    f"{kpis['pct_camaras_en_alto_riesgo']}%",
    help="Indica la efectividad de ubicación del control en puntos críticos."
)
col7.metric(
    "Celdas de Alto Riesgo Crítico",
    f"{kpis['celdas_alto_riesgo']}",
    delta="Brecha Territorial",
    delta_color="inverse"
)

st.divider()

# ---------------------------------------------------------
# VISUALIZADOR TERRITORIAL INTERACTIVO
# ---------------------------------------------------------
st.subheader("2. Mapa Territorial de Riesgo vs. Cobertura")

tab_mapa, tab_distribucion, tab_pruebas = st.tabs(["Visor Espacial (Folium)", "Diagnóstico de Brechas", "Evidencia Estadística"])

with tab_mapa:
    m = folium.Map(location=[4.65, -74.10], zoom_start=11, tiles="cartodbpositron")
    
    # Paleta de colores por categoría territorial
    color_map = {
        "Zona de referencia": "#2ca02c",         # Verde
        "Zona disuasiva potencial": "#1f77b4",     # Azul
        "Fiscalización ineficiente": "#d62728"     # Rojo
    }
    
    # Renderizar puntos filtrados
    for _, row in df_filtered.iterrows():
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=4 + (row["total_siniestros"] * 0.4),
            color=color_map.get(row["categoria_territorial"], "#gray"),
            fill=True,
            fill_opacity=0.7,
            popup=(
                f"<b>ID Celda:</b> {row['cell_id']}<br>"
                f"<b>Categoría:</b> {row['categoria_territorial']}<br>"
                f"<b>Siniestros:</b> {row['total_siniestros']}<br>"
                f"<b>Semáforos:</b> {row['semaforos']}<br>"
                f"<b>Cámaras:</b> {row['camaras_fiscalizacion']}"
            )
        ).add_to(m)
        
    st_folium(m, width="100%", height=500)

with tab_distribucion:
    c_graf1, c_graf2 = st.columns(2)
    
    with c_graf1:
        cat_counts = df_filtered["categoria_territorial"].value_counts().reset_index()
        cat_counts.columns = ["Categoría", "Celdas"]
        fig_bar = px.bar(
            cat_counts,
            x="Categoría",
            y="Celdas",
            color="Categoría",
            color_discrete_map=color_map,
            title="Distribución de Celdas por Tipología Territorial"
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with c_graf2:
        fig_scatter = px.scatter(
            df_filtered,
            x="semaforos",
            y="total_siniestros",
            color="categoria_territorial",
            size="camaras_fiscalizacion",
            color_discrete_map=color_map,
            labels={"semaforos": "Semáforos en Celda", "total_siniestros": "Total Siniestros"},
            title="Siniestros vs. Densidad de Semáforos"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

with tab_pruebas:
    st.markdown("**Resultados de Hipótesis y Validación de Brecha:**")
    tests_data = {
        "Hipótesis Evaluada": [
            "Severidad vs. Proximidad Semáforo (≤100m)",
            "Riesgo Alto vs. Intensidad Fiscalización Proxy",
            "Distribución en Celdas Reguladas vs. No Reguladas"
        ],
        "Estadístico": [np.nan, np.nan, 268537.50],
        "P-Valor": [np.nan, np.nan, 0.000],
        "Conclusión (α=0.05)": ["No rechazar H0", "No rechazar H0", "Rechazar H0 (Diferencia Significativa)"]
    }
    st.table(pd.DataFrame(tests_data))

st.divider()

# ---------------------------------------------------------
# SECCIÓN DE REUTILIZACIÓN INSTITUCIONAL (Descarga de Datos)
# ---------------------------------------------------------
st.subheader("3. Reutilización e Interoperabilidad Institucional")
st.markdown("Exporte los microdatos espaciales filtrados para su integración en el SIG institucional o Power BI:")

csv_data = df_filtered.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Descargar Dataset Territorial (.CSV Interoperable)",
    data=csv_data,
    file_name="seguridad_vial_bogota_territorial.csv",
    mime="text/csv"
)