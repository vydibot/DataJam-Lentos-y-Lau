# DataJam Bogotá 2026: riesgo vial y cobertura de control

## Descripción del problema abordado

Este proyecto analiza si existe una alineación espacial entre:

- los puntos críticos de siniestralidad vial;
- la infraestructura de regulación representada por la red semafórica; y
- la cobertura disponible de fiscalización mediante ubicaciones aprobadas de fotodetección.

La pregunta principal es:

> ¿Existe una alineación espacial entre la fiscalización y la infraestructura semafórica frente a los puntos críticos de siniestralidad vial en Bogotá durante 2025, o existe una brecha entre dónde se controla y dónde ocurre el riesgo real?

El análisis identifica zonas de referencia, zonas de riesgo latente, puntos ciegos de control, zonas de fiscalización ineficiente y zonas disuasivas potenciales. Los resultados sirven como insumo para priorizar patrullajes, controles preventivos, validación de campo y revisión de infraestructura.

> **Alcance importante:** la fuente disponible de fotodetección contiene ubicaciones aprobadas, no el número histórico de comparendos efectivamente impuestos. Por ello, la fiscalización se analiza como un **proxy de cobertura**, y el ICR calculado es un ICR proxy. Los resultados son asociativos y no demuestran causalidad.

## Fuentes de datos utilizadas

Las fuentes originales se conservan en `data/bronze`.

| Fuente | Archivo | Uso |
| --- | --- | --- |
| Siniestros viales 2025 | `data/bronze/siniestros.csv` | Variable principal de riesgo: ubicación, fecha, gravedad, heridos y muertos. |
| Red semafórica 2025 | `data/bronze/redsemaforica2025.csv` | Infraestructura de regulación e intersecciones. |
| Fotodetección ANSV | `data/bronze/fotodeteccion_ANSV Ubicaciones Aprobadas.csv` | Proxy de cobertura de fiscalización y tecnología instalada/aprobada. |
| Actores viales | `data/bronze/siniestro_actor vial.csv` | Caracterización de actores y condiciones asociadas al siniestro. |
| Vehículos involucrados | `data/bronze/siniestro_vehículos.csv` | Caracterización vehicular. |
| Diccionario de siniestros | `data/bronze/siniestro_diccionario.csv` | Interpretación de atributos de la fuente de siniestros. |
| Lesionados viales | `data/bronze/lesionados_2025.csv` | Perfiles complementarios de lesionados, cuando aplica. |

## Metodología general

El procesamiento sigue una arquitectura medallion:

### 1. Bronze: fuentes originales

Se conservan los archivos públicos descargados, sin modificaciones, para garantizar trazabilidad y permitir repetir la transformación.

### 2. Silver: limpieza y normalización

El notebook principal `code/pipeline_implementation.ipynb` realiza, entre otras, las siguientes tareas:

- lectura de archivos CSV con codificación UTF-8;
- normalización de coordenadas con coma decimal;
- conversión de fechas y campos numéricos;
- estandarización de textos y localidades;
- filtrado territorial de Bogotá y del año 2025;
- validación de coordenadas y generación de `data/silver/quality_report.csv`;
- cálculo de variables de gravedad, heridos, muertos, mes y hora;
- cálculo de distancia geodésica al semáforo y a la ubicación de fiscalización más cercana.

### 3. Gold: integración y análisis

Las capas se integran en una cuadrícula territorial aproximada de `0.005` grados. Para cada celda se calculan:

- número de siniestros, heridos y muertos;
- número de semáforos y semáforos operativos;
- número de ubicaciones de fiscalización proxy;
- cobertura de siniestros a menos de 100 m de un semáforo;
- cobertura de siniestros a menos de 500 m de fiscalización proxy;
- Índice de Control del Riesgo proxy: `ubicaciones de fiscalización proxy / siniestros`;
- clasificación territorial según riesgo, regulación y control.

Se realiza EDA temporal, espacial y descriptivo, incluyendo perfiles por mes, día/franja horaria, sexo y actor vial cuando las fuentes complementarias están disponibles. También se genera una densidad de Kernel para identificar concentraciones espaciales.

### 4. Selección de variables y pruebas de hipótesis

La selección exploratoria de variables se reporta en `data/gold/feature_selection.csv` mediante información mutua sobre la unidad territorial.

Las pruebas estadísticas se documentan en `data/gold/hypothesis_tests.csv`:

- chi-cuadrado para fatalidad y proximidad a semáforos de 100 m;
- chi-cuadrado para independencia entre riesgo alto y control proxy alto;
- Mann-Whitney para comparar la distribución de siniestros entre celdas reguladas y no reguladas.

Se usa un nivel de significancia de `alpha = 0.05`. La interpretación considera los límites de cobertura, exposición al tráfico, calidad de las coordenadas y ausencia de comparendos observados.

## Resultados principales

Los indicadores consolidados se encuentran en `data/gold/key_indicators.csv` y el diagnóstico territorial en `data/gold/grid_risk_control_2025.csv`.

- 11.571 siniestros viales analizados.
- 1.744 registros de la red semafórica.
- 254 ubicaciones válidas de fotodetección usadas como proxy.
- 38,65% de los siniestros a 100 m o menos de un semáforo.
- 26,35% de los siniestros a 500 m o menos de una ubicación de fiscalización proxy.
- 50,79% de las ubicaciones proxy en celdas clasificadas como de alto riesgo.
- 30 puntos ciegos de control.
- 261 zonas de riesgo latente.
- 12 zonas de fiscalización ineficiente.

Las figuras disponibles son:

- `outputs/diagnostico_espacial_2025.png`
- `outputs/kernel_siniestros_semaforos_2025.png`
- `outputs/lesionados_heatmap_dia_franja_2025.png`
- `outputs/lesionados_profile_2025.png`

La nota técnica de integración se encuentra en `docs/nota_tecnica_integracion.md`.

## Instrucciones de despliegue

El proyecto es un análisis local reproducible y no requiere un servidor web. Se recomienda Python 3.11 o superior.

### Opción A: entorno virtual

Desde la raíz del repositorio, donde se encuentra el notebook principal `code/pipeline_implementation.ipynb`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

En Windows, active el entorno con:

```powershell
.venv\Scripts\Activate.ps1
```

### Opción B: entorno existente

Si ya dispone de un entorno con las dependencias anteriores, selecciónelo como kernel de Jupyter en VS Code. El notebook no requiere servicios externos ni credenciales.

## Instrucciones de ejecución

1. Abra una terminal en la raíz del repositorio.
2. Active el entorno virtual.
3. Inicie Jupyter:

```bash
jupyter lab
```

4. Abra el notebook principal `code/pipeline_implementation.ipynb`.
5. Seleccione el kernel del entorno configurado.
6. Ejecute las celdas en orden.

También puede ejecutar el notebook sin interfaz gráfica:

```bash
jupyter nbconvert --to notebook --execute code/pipeline_implementation.ipynb --output pipeline_implementation_ejecutado.ipynb
```

La ejecución genera o actualiza:

- `data/silver/`: datasets limpiados y reporte de calidad;
- `data/gold/`: features, indicadores, pruebas y clasificación territorial;
- `outputs/`: figuras y visualizaciones;
- `docs/nota_tecnica_integracion.md`: nota técnica sobre integración y limitaciones.

Para revisar los resultados principales:

```bash
python - <<'PY'
import pandas as pd

print(pd.read_csv('data/gold/key_indicators.csv').T)
print(pd.read_csv('data/gold/hypothesis_tests.csv'))
print(pd.read_csv('data/gold/grid_risk_control_2025.csv')['zone_category'].value_counts())
PY
```

## Estructura del repositorio

```text
DataJam/
├── README.md
├── requirements.txt                    # Dependencias reproducibles
├── code/
│   └── pipeline_implementation.ipynb    # Notebook principal y pipeline reproducible
├── data/
│   ├── bronze/                         # Fuentes originales
│   ├── silver/                         # Datos limpios y validados
│   └── gold/                           # Features, indicadores y resultados
├── docs/
│   └── nota_tecnica_integracion.md     # Nota técnica de integración
├── outputs/                            # Figuras y productos analíticos
└── Otros/                              # Material de acompañamiento del DataJam
```

## Reproducibilidad y control de cambios

El archivo `data/gold/run_manifest.json` registra el periodo analizado, la arquitectura de carpetas, el tamaño de la cuadrícula y la definición del proxy de fiscalización. Antes de compartir el repositorio, verifique que las fuentes bronze estén disponibles, que las rutas sean relativas cuando se ejecute fuera de este equipo y que el repositorio tenga permisos de acceso para los evaluadores.
