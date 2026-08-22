
# Visor Interpretativo de Seguridad Vial

Visor cartográfico interactivo para explorar la relación entre siniestros viales, puntos de fotodetección y red semafórica en Bogotá. La visualización está construida con [Leaflet](https://leafletjs.com/) y utiliza un mapa base claro de CARTO.

## Acceso al visor

Puede consultar el visor directamente en: [https://visualizacionseguridadvial.netlify.app/](https://visualizacionseguridadvial.netlify.app/)

## Cómo abrirlo

El visor no necesita un servidor ni una instalación adicional para consultarse:

1. Abra `index.html` en un navegador web.
2. Espere a que cargue el mapa base. Se requiere conexión a Internet para descargar los recursos de Leaflet y las teselas de CARTO.

También puede iniciarse desde la carpeta `visualizacion` con un servidor local, por ejemplo:

```powershell
python -m http.server 8000
```

Después visite `http://localhost:8000`.

## Qué se visualiza

El mapa inicia centrado en Bogotá y permite acercarse, alejarse y desplazarse por el territorio. En la esquina superior derecha se encuentra el control para activar o desactivar las capas temáticas.

### Malla territorial de brecha y riesgo

La malla divide el territorio en celdas representativas de corredores y zonas de interés:

- **Fiscalización ineficiente:** color rojo. Identifica zonas con siniestros y cobertura de fiscalización insuficiente.
- **Zona disuasiva potencial:** color naranja. Señala lugares donde la infraestructura existente puede tener potencial preventivo.
- **Zona de referencia:** color gris. Sirve como referencia territorial para la lectura del mapa.

Cada celda incluye un tooltip con su categoría y número de siniestros. Al hacer clic se abre un detalle con:

- Siniestros totales.
- Personas heridas.
- Personas fallecidas.
- Cámaras de fotodetección proxy.
- Semáforos registrados.

### Fotodetección proxy

Representada con puntos azules y círculos de influencia de **500 metros**. El punto corresponde a una ubicación proxy de fotodetección y el círculo representa su radio territorial de cobertura.

### Red semafórica

Representada con círculos verdes y un buffer de **100 metros** alrededor de cada ubicación. Esta capa está desactivada inicialmente y puede activarse desde el control de capas.

## Panel de diagnóstico

El panel flotante resume los principales indicadores del análisis:

- **11.571 siniestros** analizados.
- **549 víctimas fatales** y **11.022 personas heridas**.
- **254 ubicaciones** de fotodetección proxy.
- **1.744 semáforos activos**.
- **50,78 %** de las cámaras proxy cubren celdas de alto riesgo.
- **26,35 %** de los siniestros ocurre dentro de 500 metros de una cámara.

El panel también muestra el resultado de la prueba de Mann-Whitney, con rechazo de la hipótesis nula (`p < 0.001`), como evidencia de heterogeneidad espacial.

## Tecnologías

- HTML, CSS y JavaScript.
- [Leaflet 1.9.4](https://leafletjs.com/) para el mapa interactivo.
- [CARTO Positron](https://carto.com/basemaps/) como mapa base.
- Datos y geometrías definidos en el propio `index.html` para esta versión del visor.

## Nota sobre la generación

El archivo `generar_visor.py` contiene un flujo de generación basado en datos procesados y puede producir una versión actualizada del visor. La versión actualmente visible en `index.html` contiene las capas y métricas incorporadas en ese HTML; por eso, cualquier cambio en los archivos de datos no se refleja automáticamente hasta volver a generar el visor.
