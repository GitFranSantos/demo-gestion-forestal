import pytest
import requests

from fastapi.testclient import TestClient
from pytest_bdd import scenarios, given, when, then, parsers
from psycopg.errors import UniqueViolation

import main
from geometria import leer_geometria, transformar_geometria


scenarios("features/fincas.feature")

cliente = TestClient(main.app)

WKT_VALIDO = "POLYGON ((578000 4456000, 578100 4456000, 578100 4456100, 578000 4456100, 578000 4456000))"

WKT_INVALIDO = "POLYGON ((578000 4456000, 578300 4456300, 578300 4456000, 578000 4456300, 578000 4456000))"


# Prepara los datos y simula las dependencias externas.
@pytest.fixture
def contexto(monkeypatch):

    datos = {
        "entrada": {
            "nombre": "Finca de prueba",
            "geometria": WKT_VALIDO,
            "crs": "EPSG:23030"
        },
        "guardadas": [],
        "respuesta": None
    }

    # Simula el almacenamiento de una finca.
    def guardar_finca(finca):
        registro = {"id": 1, **finca}
        datos["guardadas"].append(registro)
        return registro

    monkeypatch.setattr(
        main, "guardar_finca_bbdd", guardar_finca
    )

    monkeypatch.setattr(
        main, "consultar_parcelas_finca",
        lambda *args: []
    )

    return datos


# Prepara una finca válida para su registro.
@given("una finca válida")
def finca_valida(contexto):
    assert contexto["entrada"]["crs"] == "EPSG:23030"


# Elimina el CRS de la finca.
@given("la finca no tiene CRS")
def finca_sin_crs(contexto):
    contexto["entrada"]["crs"] = None


# Asigna una geometría inválida a la finca.
@given("la finca tiene una geometría inválida")
def finca_invalida(contexto):
    contexto["entrada"]["geometria"] = WKT_INVALIDO


# Simula una respuesta del Catastro con parcelas.
@given("el Catastro devuelve parcelas")
def catastro_disponible(monkeypatch):

    geometria = transformar_geometria(
        leer_geometria(WKT_VALIDO),
        "EPSG:23030",
        "EPSG:4258"
    )

    parcelas = [
        {
            "refcat": "16255A50900025",
            "geometria": geometria,
            "superficie_catastro_m2": 10000
        }
    ]

    monkeypatch.setattr(
        main, "consultar_parcelas_finca",
        lambda *args: parcelas
    )


# Simula una respuesta del Catastro sin parcelas.
@given("el Catastro no devuelve parcelas")
def catastro_vacio(monkeypatch):
    monkeypatch.setattr(
        main, "consultar_parcelas_finca",
        lambda *args: []
    )


# Simula un fallo de conexión con el Catastro.
@given("el Catastro no está disponible")
def catastro_fallido(monkeypatch):

    # Simula un timeout del servicio.
    def simular_fallo(*args):
        raise requests.exceptions.Timeout(
            "Tiempo de espera agotado"
        )

    monkeypatch.setattr(
        main, "consultar_parcelas_finca",
        simular_fallo
    )


# Simula una finca duplicada en PostgreSQL.
@given("la finca ya existe en la base de datos")
def finca_duplicada(monkeypatch):

    # Simula una violación de la restricción UNIQUE.
    def simular_duplicado(finca):
        raise UniqueViolation("Finca duplicada")

    monkeypatch.setattr(
        main, "guardar_finca_bbdd",
        simular_duplicado
    )


# Simula una finca existente en la base de datos.
@given("una finca registrada")
def finca_registrada(monkeypatch):

    finca = {
        "id": 1,
        "nombre": "Finca de prueba",
        "superficie_ha": 1.0,
        "parcelas": [],
        "capas": [
            {
                "capa": "catastro",
                "estado": "vacio",
                "motivo": None
            }
        ]
    }

    monkeypatch.setattr(
        main, "listar_fincas_bbdd",
        lambda: [
            {
                "id": finca["id"],
                "nombre": finca["nombre"],
                "superficie_ha": finca["superficie_ha"]
            }
        ]
    )

    monkeypatch.setattr(
        main, "obtener_finca_bbdd",
        lambda id: finca if id == 1 else None
    )


# Envía una petición POST para registrar una finca.
@when("registro la finca")
def registrar_finca(contexto):
    contexto["respuesta"] = cliente.post(
        "/fincas",
        json=contexto["entrada"]
    )


# Envía una petición GET para listar las fincas.
@when("consulto el listado de fincas")
def listar_fincas(contexto):
    contexto["respuesta"] = cliente.get("/fincas")


# Envía una petición GET para consultar una finca.
@when(parsers.parse("consulto la finca con identificador {id:d}"))
def consultar_finca(contexto, id):
    contexto["respuesta"] = cliente.get(f"/fincas/{id}")


# Comprueba el código HTTP devuelto por la API.
@then(parsers.parse("la respuesta HTTP es {codigo:d}"))
def comprobar_codigo_http(contexto, codigo):
    assert contexto["respuesta"].status_code == codigo


# Comprueba el estado de la capa catastral.
@then(parsers.parse('el estado del Catastro es "{estado}"'))
def comprobar_estado_catastro(contexto, estado):

    resultado = contexto["respuesta"].json()

    assert resultado["capas"][0]["capa"] == "catastro"
    assert resultado["capas"][0]["estado"] == estado

    if estado == "ok":
        assert len(resultado["parcelas"]) == 1
        assert resultado["parcelas"][0]["pct_finca"] == pytest.approx(100)

    if estado in ("vacio", "fallida"):
        assert resultado["parcelas"] == []

    if estado == "fallida":
        assert resultado["capas"][0]["motivo"]


# Comprueba que se ha ejecutado el almacenamiento de la finca.
@then("la finca queda guardada")
def comprobar_finca_guardada(contexto):

    assert len(contexto["guardadas"]) == 1

    finca = contexto["guardadas"][0]

    assert finca["nombre"] == contexto["entrada"]["nombre"]
    assert finca["geometria"] == contexto["entrada"]["geometria"]
    assert finca["crs"] == contexto["entrada"]["crs"]
    assert finca["superficie_ha"] == pytest.approx(1.0, rel=0.001)

    assert "parcelas" in finca
    assert "capas" in finca
    assert "geometria_mapa" in finca


# Comprueba que no se ha almacenado una finca inválida.
@then("la finca no queda guardada")
def comprobar_finca_no_guardada(contexto):
    assert contexto["guardadas"] == []


# Comprueba el contenido del listado de fincas.
@then("el listado contiene una finca")
def comprobar_listado(contexto):

    fincas = contexto["respuesta"].json()

    assert len(fincas) == 1
    assert fincas[0]["id"] == 1
    assert fincas[0]["nombre"] == "Finca de prueba"


# Comprueba los datos devueltos al consultar una finca.
@then("se muestran los datos de la finca")
def comprobar_detalle_finca(contexto):

    finca = contexto["respuesta"].json()

    assert finca["id"] == 1
    assert finca["nombre"] == "Finca de prueba"
    assert finca["superficie_ha"] == 1.0
    assert "parcelas" in finca
    assert "capas" in finca


# Comprueba el contenido del mensaje de error devuelto por la API.
@then(parsers.parse('el mensaje de error contiene "{mensaje}"'))
def comprobar_mensaje_error(contexto, mensaje):

    resultado = contexto["respuesta"].json()

    assert isinstance(resultado["detail"], str)
    assert mensaje in resultado["detail"]