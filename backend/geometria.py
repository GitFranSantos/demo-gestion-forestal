from shapely import wkt
from shapely.ops import transform
from pyproj import Transformer
from shapely.validation import explain_validity


# Convierte una cadena WKT en una geometría de Shapely.
def leer_geometria(geometria_wkt):
    return wkt.loads(geometria_wkt)


# Calcula la superficie en hectáreas de una geometría proyectada en metros.
def calcular_superficie_ha(geometria):
    return geometria.area / 10000


# Transforma una geometría de un sistema de coordenadas a otro.
def transformar_geometria(geometria, crs_origen, crs_destino):
    transformador = Transformer.from_crs(
        crs_origen, crs_destino, always_xy=True
    )

    return transform(transformador.transform, geometria)

# Comprueba el sistema de coordenadas y la validez de una geometría.
def validar_geometria(geometria, crs):
    errores = []

    if not crs:
        errores.append("No se ha indicado el CRS.")

    if not geometria.is_valid:
        errores.append(
            f"Geometría no válida: {explain_validity(geometria)}."
        )

    return errores