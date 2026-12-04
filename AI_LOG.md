Registro de uso de inteligencia artificial

Herramientas utilizadas

ChatGPT: asistente de apoyo durante el análisis, desarrollo y documentación del proyecto.

Uso durante el desarrollo

- Revisión de la documentación inicial del proyecto.
- Apoyo en la comprensión de los sistemas de coordenadas y las transformaciones geográficas.
- Orientación en el uso de Shapely y Pyproj.
- Apoyo en la organización y revisión del código de cálculos geográficos.

Errores y limitaciones detectados en la IA

- ChatGPT recomendó utilizar shapely.ops.transform() para transformar las coordenadas de una geometría, sin tener en cuenta que esta función está obsoleta en la versión instalada de Shapely (2.2.0).

- Duplicación innecesaria de código
ChatGPT propuso crear una nueva función para consultar parcelas por referencia catastral en el ejercicio 3.
Al revisar el código, observé que podía reutilizarse la función de consulta del ejercicio 2, ya que únicamente cambiaban los parámetros de la petición HTTP.

Este apartado se actualizará durante el desarrollo, documentando los casos detectados, cómo se identificaron y qué solución se adoptó.