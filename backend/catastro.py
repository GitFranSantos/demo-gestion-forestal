import os
import xml.etree.ElementTree as ET

import requests
from shapely.geometry import Polygon, MultiPolygon

from geometria import transformar_geometria


URL_CATASTRO = os.getenv(
    "CATASTRO_WFS_URL",
    "http://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx"
)

PARAMETROS_CATASTRO = {
    "service": "wfs",
    "version": "2",
    "request": "getfeature",
    "srsname": "EPSG::4258"
}

NS = {
    "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
    "gml": "http://www.opengis.net/gml/3.2"
}


# Realiza una consulta al Catastro con los parámetros indicados.
def consultar_catastro(parametros):
    respuesta = requests.get(
        URL_CATASTRO,
        params=parametros,
        timeout=30
    )

    if respuesta.status_code != 200:
        raise ValueError(
            f"Error HTTP del Catastro: {respuesta.status_code}"
        )

    return respuesta.text


# Comprueba si la respuesta XML es válida o no contiene registros.
def validar_respuesta_catastro(raiz):
    if raiz.tag.endswith("ExceptionReport"):
        mensaje = " ".join(raiz.itertext()).strip()

        if "no records founded" in mensaje.lower():
            return False

        raise ValueError(f"Error del Catastro: {mensaje}")

    if not raiz.tag.endswith("FeatureCollection"):
        raise ValueError("Respuesta del Catastro no reconocida.")

    return True


# Convierte las coordenadas GML de latitud-longitud a longitud-latitud.
def extraer_coordenadas(pos_list):
    valores = list(map(float, pos_list.split()))

    return [
        (valores[i + 1], valores[i])
        for i in range(0, len(valores), 2)
    ]


# Construye un polígono a partir de su contorno exterior y sus huecos.
def extraer_poligono(patch):
    exterior = patch.findtext(
        "gml:exterior//gml:posList", namespaces=NS
    )

    coordenadas = extraer_coordenadas(exterior)

    huecos = [
        extraer_coordenadas(interior.text)
        for interior in patch.findall(
            "gml:interior//gml:posList", NS
        )
    ]

    return Polygon(coordenadas, huecos)


# Extrae los datos y la geometría de una parcela catastral.
def extraer_parcela(parcela):
    refcat = parcela.findtext(
        "cp:nationalCadastralReference", namespaces=NS
    )

    superficie_catastro = float(
        parcela.findtext("cp:areaValue", namespaces=NS)
    )

    poligonos = [
        extraer_poligono(patch)
        for patch in parcela.findall(".//gml:PolygonPatch", NS)
    ]

    geometria = MultiPolygon(poligonos)

    if not refcat or geometria.is_empty:
        raise ValueError("Parcela catastral incompleta.")

    return {
        "refcat": refcat,
        "geometria": geometria,
        "superficie_catastro_m2": superficie_catastro
    }


# Extrae todas las parcelas catastrales de una respuesta XML.
def extraer_parcelas(xml):
    raiz = ET.fromstring(xml)

    if not validar_respuesta_catastro(raiz):
        return []

    return [
        extraer_parcela(parcela)
        for parcela in raiz.findall(".//cp:CadastralParcel", NS)
    ]


# Obtiene las parcelas catastrales situadas en el entorno de una finca.
def consultar_parcelas_finca(finca, crs):
    finca_etrs89 = transformar_geometria(
        finca, crs, "EPSG:4258"
    )

    lon_min, lat_min, lon_max, lat_max = finca_etrs89.bounds

    parametros = {
        **PARAMETROS_CATASTRO,
        "typenames": "cp:CadastralParcel",
        "bbox": f"{lat_min},{lon_min},{lat_max},{lon_max}"
    }

    xml = consultar_catastro(parametros)

    return extraer_parcelas(xml)


# Consulta una parcela catastral mediante su referencia.
def consultar_parcela_referencia(refcat):
    parametros = {
        **PARAMETROS_CATASTRO,
        "STOREDQUERIE_ID": "GetParcel",
        "refcat": refcat
    }

    xml = consultar_catastro(parametros)
    parcelas = extraer_parcelas(xml)

    for parcela in parcelas:
        if parcela["refcat"] == refcat:
            return parcela

    raise ValueError(f"No se ha encontrado la parcela {refcat}.")