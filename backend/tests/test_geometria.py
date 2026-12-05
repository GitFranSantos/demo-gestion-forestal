import pytest
from geometria import (
    leer_geometria,
    calcular_superficie_ha,
    validar_geometria,
    transformar_geometria,
    obtener_crs_utm
)

WKT_VALIDO = "POLYGON ((578000 4456000, 578100 4456000, 578100 4456100, 578000 4456100, 578000 4456000))"

WKT_INVALIDO = "POLYGON ((578000 4456000, 578300 4456300, 578300 4456000, 578000 4456300, 578000 4456000))"

CRS = "EPSG:23030"


# Comprueba que se interpreta correctamente una geometría WKT.
def test_leer_geometria():
    geometria = leer_geometria(WKT_VALIDO)

    assert geometria.geom_type == "Polygon"
    assert geometria.is_valid


# Comprueba que se rechaza un formato WKT incorrecto.
def test_leer_geometria_incorrecta():
    with pytest.raises(ValueError):
        leer_geometria("POLYGON INCORRECTO")


# Comprueba que se calcula correctamente la superficie en hectáreas.
def test_calcular_superficie_ha():
    geometria = leer_geometria(WKT_VALIDO)

    superficie = calcular_superficie_ha(geometria)

    assert superficie == pytest.approx(1.0)


# Comprueba que se acepta una geometría válida con CRS.
def test_validar_geometria_correcta():
    geometria = leer_geometria(WKT_VALIDO)

    errores = validar_geometria(geometria, CRS)

    assert errores == []


# Comprueba que se rechaza una geometría sin CRS.
def test_validar_geometria_sin_crs():
    geometria = leer_geometria(WKT_VALIDO)

    errores = validar_geometria(geometria, None)

    assert "No se ha indicado el CRS." in errores


# Comprueba que se rechaza un CRS inexistente.
def test_validar_crs_incorrecto():
    geometria = leer_geometria(WKT_VALIDO)

    errores = validar_geometria(geometria, "EPSG:999999")

    assert "El CRS indicado no es válido." in errores


# Comprueba que se rechaza una geometría con autointersecciones.
def test_validar_geometria_invalida():
    geometria = leer_geometria(WKT_INVALIDO)

    errores = validar_geometria(geometria, CRS)

    assert any("Self-intersection" in error for error in errores)


# Comprueba la transformación de coordenadas entre sistemas de referencia.
def test_transformar_geometria():
    geometria = leer_geometria(WKT_VALIDO)

    resultado = transformar_geometria(
        geometria, CRS, "EPSG:4258"
    )

    assert resultado.is_valid
    assert -3 < resultado.centroid.x < -1
    assert 39 < resultado.centroid.y < 41


# Comprueba que se selecciona correctamente el huso UTM.
def test_obtener_crs_utm():
    geometria = leer_geometria(WKT_VALIDO)

    resultado = obtener_crs_utm(geometria, CRS)

    assert resultado == "EPSG:25830"

# Comprueba que se rechaza una geometría que no es un polígono.
def test_validar_geometria_no_poligonal():
    geometria = leer_geometria("POINT (578000 4456000)")

    errores = validar_geometria(geometria, CRS)

    assert "La geometría debe ser un polígono o multipolígono." in errores


# Comprueba que se rechaza una geometría vacía.
def test_validar_geometria_vacia():
    geometria = leer_geometria("POLYGON EMPTY")

    errores = validar_geometria(geometria, CRS)

    assert "La geometría está vacía." in errores