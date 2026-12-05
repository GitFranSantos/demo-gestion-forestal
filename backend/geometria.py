from pyproj import CRS, Transformer
from pyproj.exceptions import CRSError
from shapely import wkt, transform
from shapely.errors import GEOSException
from shapely.validation import explain_validity


# Convierte una cadena WKT en una geometría de Shapely.
def leer_geometria(geometria_wkt):
    try:
        return wkt.loads(geometria_wkt)
    except GEOSException:
        raise ValueError("El formato WKT de la geometría no es válido.")


# Calcula la superficie en hectáreas de una geometría proyectada en metros.
def calcular_superficie_ha(geometria):
    return geometria.area / 10000


# Transforma una geometría de un sistema de coordenadas a otro.
def transformar_geometria(geometria, crs_origen, crs_destino):
    transformador = Transformer.from_crs(
        crs_origen, crs_destino, always_xy=True
    )

    return transform(
        geometria,
        transformador.transform,
        interleaved=False
    )


# Comprueba el sistema de coordenadas y la validez de una geometría.
def validar_geometria(geometria, crs):
    errores = []

    if not crs:
        errores.append("No se ha indicado el CRS.")
    else:
        try:
            CRS.from_user_input(crs)
        except CRSError:
            errores.append("El CRS indicado no es válido.")

    if geometria.geom_type not in ("Polygon", "MultiPolygon"):
        errores.append("La geometría debe ser un polígono o multipolígono.")

    if geometria.is_empty:
        errores.append("La geometría está vacía.")

    if not geometria.is_valid:
        errores.append(
            f"Geometría no válida: {explain_validity(geometria)}."
        )

    return errores


# Determina el CRS proyectado adecuado según la ubicación de la finca.
def obtener_crs_utm(geometria, crs):
    geometria_geografica = transformar_geometria(
        geometria, crs, "EPSG:4258"
    )

    centroide = geometria_geografica.centroid
    longitud = centroide.x
    latitud = centroide.y

    huso = int((longitud + 180) // 6) + 1

    if huso == 28 and 27 <= latitud <= 30:
        return "EPSG:4083"

    return f"EPSG:{25800 + huso}"