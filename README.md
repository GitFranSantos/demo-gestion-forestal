# demo-gestion-forestal
Plataforma de gestión forestal basado en datos reales el catastro

Objetivo

Desarrollar una aplicación que permita dar de alta fincas, calcular su superficie, identificar las parcelas catastrales que ocupan y visualizar los resultados sobre un mapa.

# Estructura del proyecto

backend/: cálculos geográficos, consultas al Catastro y API REST.

backend/tests/: pruebas automatizadas del backend.

frontend/: interfaz de usuario y representación cartográfica.

frontend/cypress/: pruebas automatizadas del frontend.

bbdd/: script de inicialización de la base de datos.

docker-compose.yml: configuración del contenedor PostgreSQL.

RESULTADOS.md: explicación y comprobación de los resultados de la parte A.

resultados.json: resultados del análisis geográfico y catastral.

AI_LOG.md: registro del uso de herramientas de inteligencia artificial.

# Decisiones técnicas

Decisiones técnicas

Shapely y PyProj: se han seleccionado por ser librerías especializadas en el tratamiento de geometrías y la transformación de coordenadas, evitando implementar manualmente operaciones geográficas complejas.

Python y FastAPI para la API: se ha elegido Python frente a Node.js para reutilizar directamente los cálculos desarrollados en la parte A. FastAPI permite construir una API REST de forma sencilla, con validación de datos y documentación automática mediante Swagger.

Requests y ElementTree: se han utilizado por su sencillez para realizar peticiones HTTP al Catastro y procesar las respuestas XML sin incorporar dependencias adicionales innecesarias.

Psycopg: se ha optado por realizar consultas SQL directamente, sin utilizar un ORM, debido a la sencillez del modelo de datos.

JSONB: se ha utilizado para almacenar los resultados del análisis catastral y las geometrías destinadas al mapa, evitando crear tablas adicionales para una aplicación de alcance reducido.

Docker Compose: se ha elegido para facilitar la instalación y configuración de PostgreSQL en otros equipos y garantizar la persistencia de los datos mediante un volumen.

Vite: se ha utilizado para simplificar la configuración, ejecución y compilación del frontend.

Leaflet: se ha elegido frente a MapLibre por su sencillez y facilidad para representar polígonos GeoJSON sobre la cartografía de OpenStreetMap.

Pytest y Pytest-BDD: se han seleccionado para comprobar los cálculos geográficos y definir escenarios de comportamiento de la API mediante Gherkin.

Cypress: se ha elegido para comprobar los principales flujos de la interfaz desde el navegador, simulando las respuestas de la API.

# Para ejecutar el proyecto es necesario tener instalado:

Git.

Python (versión utilizada: 3.14.10).

Node.js (versión utilizada: 22.13.0).

Docker y Docker Compose.

# Instalación del backend

Una vez clonado el repositorio, acceder al directorio backend y crear un entorno virtual:

cd backend
python -m venv .venv

# Activar el entorno virtual en Windows mediante Git Bash:

source .venv/Scripts/activate

# Instalar las dependencias:

python -m pip install -r requirements.txt

# Ejecución de la parte A

Desde el directorio backend, con el entorno virtual activado, ejecutar:

python resultados.py

El programa muestra por consola los resultados de los cuatro ejercicios y genera el fichero resultados.json.

# Ejecución de la parte B

Para utilizar la aplicación completa se necesitan tres terminales.

Terminal 1: Base de datos

Con Docker iniciado, ejecutar desde la raíz del proyecto:

docker compose up -d

La base de datos PostgreSQL y la tabla de fincas se crean automáticamente durante la primera inicialización.

Terminal 2: Backend

Desde el directorio backend, con el entorno virtual activado:

uvicorn main:app --reload

La API estará disponible en http://127.0.0.1:8000 y su documentación Swagger en http://127.0.0.1:8000/docs.

Terminal 3: Frontend

Desde la raíz del proyecto:

cd frontend
npm ci (Clean Install) instala las dependencias del frontend utilizando exactamente las versiones registradas en el fichero package-lock.json.
npm run dev

Acceder a la aplicación desde el navegador mediante:
http://localhost:5173

# Ejecutar los tests automatizados

Backend

Desde el directorio backend, con el entorno virtual activado, ejecutar:

python -m pytest tests -v

Frontend

Con el frontend iniciado mediante npm run dev, abrir otra terminal en el directorio frontend y ejecutar:

npx cypress run (para ejecutar las pruebas mediante la consola)

Para ejecutar las pruebas mediante la interfaz gráfica de Cypress:

npx cypress open

# Limitaciones

El análisis catastral depende de la disponibilidad del servicio WFS del Catastro.

La detección de fincas duplicadas se basa en la coincidencia del WKT y del CRS, sin comprobar su equivalencia geométrica.

Con más tiempo de desarrollo se podrían incorporar las siguientes mejoras:

Edición y eliminación de fincas registradas.

Búsqueda y filtrado de fincas.

Gestión de usuarios y autenticación.

Ampliación de la cobertura de las pruebas automatizadas.

# Tiempo empleado

Backend 3 horas

Frontend 2 horas

Tests automatizados 1 hora 

Documentación 1 hora

Total 7 horas

He necesitado 7 horas para realizar toda la prueba porque me he tenido que informar de algunas tecnologías con las que no tenía ninguna experiencia.






