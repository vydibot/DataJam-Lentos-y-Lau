# Nota técnica: integración de datos públicos

## Fuentes y disponibilidad
Se integraron 11571 siniestros viales 2025, 1744 registros de la red semafórica y 254 ubicaciones de fotodetección aprobadas como proxy de fiscalización.

## Integración y calidad
Las coordenadas fueron convertidas desde texto con coma decimal, se eliminaron registros fuera del envolvente territorial de Bogotá y se conservaron los reportes de faltantes en `data/silver/quality_report.csv`. La comparación espacial usa una cuadrícula de aproximadamente 0.005 grados y distancias geodésicas al elemento más cercano.

## Limitaciones
La fuente de fotodetección no contiene comparendos efectivamente impuestos, fecha de cada sanción ni intensidad de operación. Por ello, el ICR y el porcentaje de control en puntos críticos son indicadores de cobertura proxy, no de productividad sancionatoria. La cuadrícula permite comparar capas con distinta granularidad, pero no prueba causalidad.

## Recomendaciones
Publicar un histórico anonimizado de comparendos con fecha, coordenadas, infracción y estado; homologar identificadores territoriales; y documentar periodicidad, vigencia y calidad de cada capa. Priorizar validación de campo en celdas clasificadas como puntos ciegos o riesgo latente.
