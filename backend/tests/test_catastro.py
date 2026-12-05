import xml.etree.ElementTree as ET

import pytest
import requests

from catastro import consultar_catastro, extraer_parcelas


XML_VALIDO = """
<wfs:FeatureCollection
    xmlns:wfs="http://www.opengis.net/wfs/2.0"
    xmlns:cp="http://inspire.ec.europa.eu/schemas/cp/4.0"
    xmlns:gml="http://www.opengis.net/gml/3.2">

    <wfs:member>
        <cp:CadastralParcel>
            <cp:nationalCadastralReference>
                16255A50900025
            </cp:nationalCadastralReference>
            <cp:areaValue>10000</cp:areaValue>

            <cp:geometry>
                <gml:Surface>
                    <gml:patches>
                        <gml:PolygonPatch>
                            <gml:exterior>
                                <gml:LinearRing>
                                    <gml:posList>
                                        40.25 -2.08
                                        40.25 -2.07
                                        40.26 -2.07
                                        40.26 -2.08
                                        40.25 -2.08
                                    </gml:posList>
                                </gml:LinearRing>
                            </gml:exterior>
                        </gml:PolygonPatch>
                    </gml:patches>
                </gml:Surface>
            </cp:geometry>

        </cp:CadastralParcel>
    </wfs:member>

</wfs:FeatureCollection>
"""

XML_VACIO = """
<ExceptionReport>
    <Exception>
        <ExceptionText>No records founded</ExceptionText>
    </Exception>
</ExceptionReport>
"""

XML_ERROR = """
<ExceptionReport>
    <Exception>
        <ExceptionText>Error interno del servicio</ExceptionText>
    </Exception>
</ExceptionReport>
"""


# Comprueba la extracción de una parcela catastral.
def test_extraer_parcelas():
    parcelas = extraer_parcelas(XML_VALIDO)

    assert len(parcelas) == 1
    assert parcelas[0]["refcat"].strip() == "16255A50900025"
    assert parcelas[0]["superficie_catastro_m2"] == 10000
    assert parcelas[0]["geometria"].is_valid

    assert parcelas[0]["geometria"].bounds == pytest.approx(
        (-2.08, 40.25, -2.07, 40.26)
    )


# Comprueba una respuesta sin parcelas catastrales.
def test_catastro_vacio():
    parcelas = extraer_parcelas(XML_VACIO)

    assert parcelas == []


# Comprueba una respuesta de error del servicio.
def test_catastro_exception_report():
    with pytest.raises(ValueError):
        extraer_parcelas(XML_ERROR)


# Comprueba una respuesta con formato XML incorrecto.
def test_catastro_xml_invalido():
    with pytest.raises(ET.ParseError):
        extraer_parcelas("XML INCORRECTO")


# Comprueba una consulta HTTP correcta.
def test_consultar_catastro_correctamente(monkeypatch):

    respuesta = requests.Response()
    respuesta.status_code = 200
    respuesta._content = XML_VALIDO.encode("utf-8")

    monkeypatch.setattr(
        requests, "get", lambda *args, **kwargs: respuesta
    )

    resultado = consultar_catastro({})

    assert resultado == XML_VALIDO


# Comprueba una respuesta HTTP de error.
def test_catastro_error_http(monkeypatch):

    respuesta = requests.Response()
    respuesta.status_code = 503

    monkeypatch.setattr(
        requests, "get", lambda *args, **kwargs: respuesta
    )

    with pytest.raises(ValueError, match="503"):
        consultar_catastro({})


# Comprueba que se detecta un timeout del servicio.
def test_catastro_timeout(monkeypatch):

    # Simula una petición que supera el tiempo de espera.
    def simular_timeout(*args, **kwargs):
        raise requests.exceptions.Timeout("Tiempo de espera agotado")

    monkeypatch.setattr(requests, "get", simular_timeout)

    with pytest.raises(requests.exceptions.Timeout):
        consultar_catastro({})

# Comprueba una colección de elementos sin parcelas catastrales.
def test_catastro_coleccion_vacia():
    xml = """
    <wfs:FeatureCollection
        xmlns:wfs="http://www.opengis.net/wfs/2.0">
    </wfs:FeatureCollection>
    """

    assert extraer_parcelas(xml) == []