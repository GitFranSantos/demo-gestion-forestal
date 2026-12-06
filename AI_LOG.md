Registro de uso de inteligencia artificial

# Herramientas utilizadas

ChatGPT: asistente de apoyo durante el análisis, desarrollo y documentación del proyecto.

# Uso durante el desarrollo

- Revisión de la documentación inicial del proyecto.
- Apoyo en la comprensión de los sistemas de coordenadas y las transformaciones geográficas.
- Apoyo en la organización y revisión del código de cálculos geográficos.
- Apoyo en el desarrollo y comprension de todas tecnologías utilizadas en proyecto.

# Errores y limitaciones detectados en la IA

- ChatGPT recomendó utilizar shapely.ops.transform() para transformar las coordenadas de una geometría, sin tener en cuenta que esta función está obsoleta en la versión instalada de Shapely (2.2.0).

- Duplicación innecesaria de código
ChatGPT propuso crear una nueva función para consultar parcelas por referencia catastral en el ejercicio 3.
Al revisar el código, observé que podía reutilizarse la función de consulta del ejercicio 2, ya que únicamente cambiaban los parámetros de la petición HTTP.

- Gestión incorrecta de fincas duplicadas
La implementación inicial no gestionaba correctamente la excepción generada por PostgreSQL al intentar registrar una finca duplicada.
Detección: durante las pruebas manuales de la API, el registro de una finca duplicada devolvía un error HTTP 500.
Solución: se añadió el tratamiento de la excepción UniqueViolation, devolviendo un código HTTP 409 y un mensaje comprensible para el usuario.

# Conclusiones

La inteligencia artificial ha servido como herramienta de apoyo para comprender tecnologías, resolver dudas, desarrollar funcionalidades y revisar el código.