import pytest
from shapely.geometry import box

from geometria import transformar_geometria
from analisis import analizar_parcelas

CRS_UTM = "EPSG:25830"

FINCA = box(578000, 4456000, 578100, 4456100)


# Crea una parcela catastral simulada en coordenadas ETRS89.
def crear_parcela(geometria):
    return {
        "refcat": "16255A50900025",
        "geometria": transformar_geometria(
            geometria, CRS_UTM, "EPSG:4258"
        ),
        "superficie_catastro_m2": geometria.area
    }


# Comprueba una parcela completamente dentro de la finca.
def test_parcela_interior():
    parcela = crear_parcela(
        box(578000, 4456000, 578050, 4456100)
    )

    resultados = analizar_parcelas(
        FINCA, [parcela], CRS_UTM
    )

    assert len(resultados) == 1
    assert resultados[0]["refcat"] == "16255A50900025"
    assert resultados[0]["ha_dentro"] == pytest.approx(0.5)
    assert resultados[0]["pct_finca"] == pytest.approx(50)
    assert resultados[0]["pct_parcela"] == pytest.approx(100)


# Comprueba una parcela parcialmente dentro de la finca.
def test_parcela_parcial():
    parcela = crear_parcela(
        box(578050, 4456000, 578150, 4456100)
    )

    resultados = analizar_parcelas(
        FINCA, [parcela], CRS_UTM
    )

    assert len(resultados) == 1
    assert resultados[0]["ha_dentro"] == pytest.approx(0.5)
    assert resultados[0]["pct_finca"] == pytest.approx(50)
    assert resultados[0]["pct_parcela"] == pytest.approx(50)


# Comprueba que se descartan las parcelas exteriores.
def test_parcela_exterior():
    parcela = crear_parcela(
        box(578200, 4456000, 578300, 4456100)
    )

    resultados = analizar_parcelas(
        FINCA, [parcela], CRS_UTM
    )

    assert resultados == []


# Comprueba el análisis cuando no existen parcelas catastrales.
def test_sin_parcelas():
    resultados = analizar_parcelas(
        FINCA, [], CRS_UTM
    )

    assert resultados == []

# Comprueba que se incluye la geometría recortada para el mapa.
def test_incluir_geometria():
    parcela = crear_parcela(
        box(578050, 4456000, 578150, 4456100)
    )

    resultados = analizar_parcelas(
        FINCA, [parcela], CRS_UTM, incluir_geometria=True
    )

    assert len(resultados) == 1
    assert "geometria" in resultados[0]

    geometria = resultados[0]["geometria"]

    assert geometria["type"] == "Polygon"

    interseccion = FINCA.intersection(
        box(578050, 4456000, 578150, 4456100)
    )

    geometria_esperada = transformar_geometria(
        interseccion, CRS_UTM, "EPSG:4326"
    )

    from shapely.geometry import shape

    assert shape(geometria).bounds == pytest.approx(
        geometria_esperada.bounds, abs=1e-8
    )