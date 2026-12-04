import requests
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, MultiPolygon


URL_CATASTRO = "http://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx"


# Realiza una consulta al Catastro con los parámetros indicados.
def consultar_catastro(parametros):
    respuesta = requests.get(URL_CATASTRO, params=parametros, timeout=30)
    respuesta.raise_for_status()

    return respuesta.text


# Extrae las referencias, geometrías y superficies catastrales del XML.
def extraer_parcelas(xml):
    raiz = ET.fromstring(xml)

    ns = {
        "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
        "gml": "http://www.opengis.net/gml/3.2"
    }

    parcelas = []

    for parcela in raiz.findall(".//cp:CadastralParcel", ns):
        refcat = parcela.findtext(
            "cp:nationalCadastralReference", namespaces=ns
        )
        superficie_catastro = float(
            parcela.findtext("cp:areaValue", namespaces=ns)
        )

        poligonos = []

        for patch in parcela.findall(".//gml:PolygonPatch", ns):
            exterior = patch.findtext(
                "gml:exterior//gml:posList", namespaces=ns
            )

            valores = list(map(float, exterior.split()))

            coordenadas = [
                (valores[i + 1], valores[i])
                for i in range(0, len(valores), 2)
            ]

            huecos = []

            for interior in patch.findall("gml:interior//gml:posList", ns):
                valores = list(map(float, interior.text.split()))

                huecos.append([
                    (valores[i + 1], valores[i])
                    for i in range(0, len(valores), 2)
                ])

            poligonos.append(Polygon(coordenadas, huecos))

        geometria = MultiPolygon(poligonos)

        parcelas.append({
            "refcat": refcat,
            "geometria": geometria,
            "superficie_catastro_m2": superficie_catastro
        })

    return parcelas