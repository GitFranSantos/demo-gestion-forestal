import os

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://forestal:forestal@127.0.0.1:5433/forestal"
)


# Establece una conexión con la base de datos PostgreSQL.
def obtener_conexion():
    return psycopg.connect(
        DATABASE_URL,
        connect_timeout=5,
        row_factory=dict_row
    )


# Recupera el listado de fincas registradas en la base de datos.
def listar_fincas_bbdd():
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, superficie_ha FROM fincas ORDER BY id"
            )

            return cursor.fetchall()


# Recupera una finca de la base de datos mediante su identificador.
def obtener_finca_bbdd(id_finca):
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM fincas WHERE id = %s",
                (id_finca,)
            )

            return cursor.fetchone()


# Guarda una finca y los resultados de su análisis en la base de datos.
def guardar_finca_bbdd(finca):
    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO fincas (
                    nombre,
                    geometria,
                    crs,
                    superficie_ha,
                    parcelas,
                    capas,
                    geometria_mapa
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING *
                """,
                (
                    finca["nombre"],
                    finca["geometria"],
                    finca["crs"],
                    finca["superficie_ha"],
                    Jsonb(finca["parcelas"]),
                    Jsonb(finca["capas"]),
                    Jsonb(finca["geometria_mapa"])
                )
            )

            return cursor.fetchone()