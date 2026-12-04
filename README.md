# demo-gestion-forestal
Plataforma de gestión forestal basado en datos reales el catastro

Objetivo

Desarrollar una aplicación que permita dar de alta fincas, calcular su superficie, identificar las parcelas catastrales que ocupan y visualizar los resultados sobre un mapa.

Estructura del proyecto

backend/: cálculos geográficos y API.

frontend/: interfaz de usuario.

RESULTADOS.md: explicación y comprobación de los resultados del análisis geográfico y catastral.

AI_LOG.md: registro del uso de herramientas de inteligencia artificial.

# Decisiones técnicas

Se han seleccionado las librerías Shapely para el tratamiento de geometrías y PyProj para la transformación entre sistemas de coordenadas.
Los cálculos se realizan mediante proyecciones UTM, utilizando coordenadas en metros para obtener superficies en unidades reales.
Se ha separado el código en módulos según sus responsabilidades para facilitar su mantenimiento y reutilización.
Las consultas al Catastro se realizan mediante Requests y las respuestas XML se procesan mediante ElementTree.
Las geometrías inválidas o sin CRS se rechazan sin intentar repararlas automáticamente.

# Ejecutar la Parte A
python resultados.py



