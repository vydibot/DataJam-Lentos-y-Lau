"""
DataJam 2026 - Módulo de Visualización Territorial
Generador de Visor Interactivo (HTML / Leaflet / Folium)
"""

import os
import pandas as pd
import geopandas as gpd
import folium
from folium import LayerControl
from folium.plugins import HeatMap


def construir_visor():
    # Rutas relativas del proyecto
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "..", "data")
    output_html = os.path.join(base_dir, "index.html")

    print("[1/5] Cargando capas de datos espaciales...")
    # Carga de datasets procesados (Gold / Silver)
    gdf_grid = gpd.read_file(os.path.join(data_dir, "gold_grid.geojson"))
    df_camaras = pd.read_csv(os.path.join(data_dir, "fotodeteccion_proxy.csv"))
    df_semaforos = pd.read_csv(os.path.join(data_dir, "semaforos.csv"))
    df_siniestros = pd.read_csv(os.path.join(data_dir, "siniestros_2025.csv"))

    print("[2/5] Inicializando mapa base (Bogotá)...")
    m = folium.Map(
        location=[4.65, -74.10],
        zoom_start=12,
        tiles="CartoDB positron",
        control_scale=True,
    )

    # Configuración de estilos para la malla territorial
    color_map = {
        "Fiscalización ineficiente": "#d9534f",   # Rojo
        "Zona disuasiva potencial": "#f0ad4e",    # Amarillo / Naranja
        "Zona de referencia": "#6c757d",          # Gris
    }

    print("[3/5] Integrando capas temáticas...")
    # 1. Capa: Malla Territorial de Brecha y Riesgo
    fg_grid = folium.FeatureGroup(name="Malla Territorial (Categorías de Brecha)", show=True)
    for _, row in gdf_grid.iterrows():
        cat = row.get("category", "Zona de referencia")
        col = color_map.get(cat, "#6c757d")

        popup_html = f"""
        <div style="font-family: Arial, sans-serif; font-size: 12px; width: 220px;">
            <h4 style="margin: 0 0 6px 0; color: {col};"><b>{cat}</b></h4>
            <hr style="margin: 4px 0;">
            <b>Siniestros totales:</b> {int(row.get('siniestros', 0))}<br>
            <b>Heridos:</b> {int(row.get('heridos', 0))} | <b>Fallecidos:</b> {int(row.get('muertos', 0))}<br>
            <b>Cámaras (proxy):</b> {int(row.get('fiscalizacion_proxy', 0))}<br>
            <b>Semáforos:</b> {int(row.get('semaforos', 0))}
        </div>
        """

        folium.GeoJson(
            row.geometry.__geo_interface__,
            style_function=lambda x, c=col: {
                "fillColor": c,
                "color": c,
                "weight": 1.2,
                "fillOpacity": 0.45,
            },
            tooltip=f"{cat} - {int(row.get('siniestros', 0))} siniestros",
            popup=folium.Popup(popup_html, max_width=250),
        ).add_to(fg_grid)
    fg_grid.add_to(m)

    # 2. Capa: Fotodetección Proxy + Buffer de influencia (500m)
    fg_camaras = folium.FeatureGroup(name="Fotodetección Proxy (Buffer 500m)", show=True)
    for _, row in df_camaras.iterrows():
        folium.Circle(
            location=[row["latitud"], row["longitud"]],
            radius=500,
            color="#0275d8",
            fill=True,
            fill_opacity=0.15,
            weight=1,
            tooltip="Radio 500m Fiscalización",
        ).add_to(fg_camaras)

        folium.CircleMarker(
            location=[row["latitud"], row["longitud"]],
            radius=3.5,
            color="#0275d8",
            fill=True,
            fillColor="#0275d8",
            popup="Punto de Fotodetección (Proxy)",
        ).add_to(fg_camaras)
    fg_camaras.add_to(m)

    # 3. Capa: Semáforos (Buffer 100m)
    fg_semaforos = folium.FeatureGroup(name="Red Semafórica (Buffer 100m)", show=False)
    for _, row in df_semaforos.iterrows():
        folium.Circle(
            location=[row["latitud"], row["longitud"]],
            radius=100,
            color="#5cb85c",
            fill=True,
            fill_opacity=0.1,
            weight=1,
        ).add_to(fg_semaforos)
    fg_semaforos.add_to(m)

    # 4. Capa: Densidad de Siniestros (HeatMap)
    heat_coords = df_siniestros[["latitud", "longitud"]].dropna().values.tolist()
    fg_heat = folium.FeatureGroup(name="Mapa de Calor (Densidad Siniestros)", show=False)
    HeatMap(heat_coords, radius=11, blur=14, max_zoom=13).add_to(fg_heat)
    fg_heat.add_to(m)

    print("[4/5] Añadiendo panel de diagnóstico y control de capas...")
    # Tarjeta flotante interactiva institucional
    panel_diagnostico = """
    <div style="position: fixed; 
                bottom: 25px; left: 25px; width: 320px; 
                background-color: rgba(255, 255, 255, 0.96); 
                border: 1px solid #bcbcbc; z-index: 9999; font-family: Arial, sans-serif;
                font-size: 11.5px; padding: 12px; border-radius: 6px; 
                box-shadow: 0 2px 8px rgba(0,0,0,0.25);">
        <h4 style="margin: 0 0 6px 0; color: #111; font-size: 13px;"><b>Visor: Diagnóstico de Seguridad Vial</b></h4>
        <div style="color: #444; line-height: 1.4;">
            <b>Siniestros analizados (2025):</b> 11,571<br>
            <b>Severidad:</b> 11,022 heridos | 549 víctimas fatales<br>
            <b>Cámaras en celdas de alto riesgo:</b> 50.78%
        </div>
        <hr style="margin: 6px 0; border: 0; border-top: 1px solid #ddd;">
        <b>Clasificación Territorial (Malla):</b><br>
        <div style="margin-top: 3px; line-height: 1.5;">
            <span style="color: #d9534f; font-weight: bold;">■</span> <b>Fiscalización ineficiente:</b> 273 celdas<br>
            <span style="color: #f0ad4e; font-weight: bold;">■</span> <b>Zona disuasiva potencial:</b> 421 celdas<br>
            <span style="color: #6c757d; font-weight: bold;">■</span> <b>Zona de referencia:</b> 492 celdas
        </div>
        <hr style="margin: 6px 0; border: 0; border-top: 1px solid #ddd;">
        <span style="font-size: 10px; color: #666;">
            Prueba Mann-Whitney: <i>H<sub>0</sub> rechazada (p &lt; 0.001)</i>
        </span>
    </div>
    """
    m.get_root().html.add_child(folium.Element(panel_diagnostico))
    LayerControl(collapsed=False).add_to(m)

    print(f"[5/5] Exportando archivo HTML a: {output_html}")
    m.save(output_html)
    print("✓ Visor generado exitosamente.")


if __name__ == "__main__":
    construir_visor()