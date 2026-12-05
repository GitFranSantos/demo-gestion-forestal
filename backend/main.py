from math import isfinite

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from shapely.geometry import mapping
from psycopg.errors import UniqueViolation

from bbdd import (
    listar_fincas_bbdd,
    obtener_finca_bbdd,
    guardar_finca_bbdd
)

from geometria import (
    leer_geometria,
    validar_geometria,
    obtener_crs_utm,
    transformar_geometria,
    calcular_superficie_ha
)

from catastro import consultar_parcelas_finca
from analisis import analizar_parcelas


app = FastAPI(title="API de Gestión Forestal")


# Permite las peticiones procedentes del frontend de React.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)


# Devuelve un mensaje comprensible cuando los datos de la petición son incorrectos.
@app.exception_handler(RequestValidationError)
def manejar_error_validacion(request: Request, error: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Los datos introducidos son incompletos o incorrectos."
        }
    )


# Define los datos necesarios para registrar una finca.
class FincaEntrada(BaseModel):
    nombre: str
    geometria: str
    crs: str | None = None


# Lee y valida la geometría y el CRS de una finca.
def validar_finca(finca):
    try:
        geometria = leer_geometria(finca.geometria)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    errores = validar_geometria(geometria, finca.crs)

    if errores:
        raise HTTPException(
            status_code=400,
            detail=" ".join(errores)
        )

    return geometria


# Proyecta la finca y calcula su superficie en hectáreas.
def calcular_datos_geometricos(geometria, crs):
    try:
        crs_utm = obtener_crs_utm(geometria, crs)

        finca_utm = transformar_geometria(
            geometria, crs, crs_utm
        )

        superficie_ha = calcular_superficie_ha(finca_utm)

        if not isfinite(superficie_ha) or superficie_ha <= 0:
            raise ValueError("Superficie incorrecta.")

        geometria_mapa = mapping(
            transformar_geometria(
                geometria, crs, "EPSG:4326"
            )
        )

        return finca_utm, crs_utm, superficie_ha, geometria_mapa

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="No se puede calcular la superficie con las coordenadas y el CRS indicados."
        )


# Consulta y analiza las parcelas catastrales de una finca.
def analizar_catastro(geometria, crs, finca_utm, crs_utm):
    try:
        parcelas = consultar_parcelas_finca(geometria, crs)

        resultados = analizar_parcelas(
            finca_utm,
            parcelas,
            crs_utm,
            incluir_geometria=True
        )

        estado = "ok" if parcelas else "vacio"
        motivo = None

    except Exception as error:
        resultados = []
        estado = "fallida"
        motivo = str(error)

    capas = [{
        "capa": "catastro",
        "estado": estado,
        "motivo": motivo
    }]

    return resultados, capas


# Guarda una finca y gestiona los registros duplicados.
def guardar_finca(datos_finca):
    try:
        return guardar_finca_bbdd(datos_finca)

    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="Ya existe una finca registrada con esta geometría y CRS."
        )


# Devuelve el listado de fincas.
@app.get("/fincas")
def listar_fincas():
    return listar_fincas_bbdd()


# Devuelve el detalle de una finca por su identificador.
@app.get("/fincas/{id}")
def obtener_finca(id: int):
    finca = obtener_finca_bbdd(id)

    if finca is None:
        raise HTTPException(
            status_code=404,
            detail="Finca no encontrada."
        )

    return finca


# Registra una nueva finca.
@app.post("/fincas", status_code=201)
def crear_finca(finca: FincaEntrada):
    geometria = validar_finca(finca)

    finca_utm, crs_utm, superficie_ha, geometria_mapa = (
        calcular_datos_geometricos(geometria, finca.crs)
    )

    resultados, capas = analizar_catastro(
        geometria, finca.crs, finca_utm, crs_utm
    )

    datos_finca = {
        "nombre": finca.nombre,
        "geometria": finca.geometria,
        "crs": finca.crs,
        "superficie_ha": superficie_ha,
        "parcelas": resultados,
        "capas": capas,
        "geometria_mapa": geometria_mapa
    }

    return guardar_finca(datos_finca)