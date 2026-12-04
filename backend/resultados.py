import json

from geometria import (
    leer_geometria,
    calcular_superficie_ha,
    transformar_geometria,
    validar_geometria
)
from catastro import consultar_catastro, extraer_parcelas
from analisis import analizar_parcelas


# Geometría de la finca Los Pinarejos.
WKT_FINCA = (
    "POLYGON ((577778.48 4455865.50, "
    "578228.48 4455865.50, "
    "578228.48 4456065.50, "
    "578008.48 4456065.50, "
    "578008.48 4456265.50, "
    "577778.48 4456265.50, "
    "577778.48 4455865.50))"
)

CRS_FINCA_PINAREJOS = "EPSG:23030"


# Parámetros comunes de las consultas al Catastro.
PARAMETROS_CATASTRO = {
    "service": "wfs",
    "version": "2",
    "request": "getfeature",
    "srsname": "EPSG::4258"
}


# ==============================================================
# EJERCICIO 1: Superficie de la finca.
# ==============================================================

finca = leer_geometria(WKT_FINCA)
superficie_ha = calcular_superficie_ha(finca)

print("\nEJERCICIO 1: SUPERFICIE DE LA FINCA")
print("-" * 65)
print(f"Superficie de Los Pinarejos: {superficie_ha:.4f} ha")


# ==============================================================
# EJERCICIO 2: Parcelas catastrales que ocupa la finca.
# ==============================================================

finca_etrs89 = transformar_geometria(
    finca, CRS_FINCA_PINAREJOS, "EPSG:4258"
)

lon_min, lat_min, lon_max, lat_max = finca_etrs89.bounds

parametros_ej2 = {
    **PARAMETROS_CATASTRO,
    "typenames": "cp:CadastralParcel",
    "bbox": f"{lat_min},{lon_min},{lat_max},{lon_max}"
}

xml = consultar_catastro(parametros_ej2)
parcelas = extraer_parcelas(xml)

finca_utm = transformar_geometria(
    finca, CRS_FINCA_PINAREJOS, "EPSG:25830"
)

resultados = analizar_parcelas(finca_utm, parcelas)

print("\nEJERCICIO 2: PARCELAS CATASTRALES")
print("-" * 65)

print(
    f"{'Referencia catastral':<22} "
    f"{'Ha dentro':>10} "
    f"{'% Finca':>10} "
    f"{'% Parcela':>10}"
)

print("-" * 65)

for parcela in resultados:
    print(
        f"{parcela['refcat']:<22} "
        f"{parcela['ha_dentro']:>10.4f} "
        f"{parcela['pct_finca']:>10.2f} "
        f"{parcela['pct_parcela']:>10.2f}"
    )

total_ha = sum(p["ha_dentro"] for p in resultados)
total_pct = sum(p["pct_finca"] for p in resultados)

print("-" * 65)
print(f"{'TOTAL':<22} {total_ha:>10.4f} {total_pct:>10.2f}")

print(f"\nNúmero de parcelas que ocupa la finca: {len(resultados)}")

# Comparación con la superficie del ejercicio 1.
diferencia = abs(total_ha - superficie_ha)

print("\nComparación con el ejercicio 1:")
print(f"Superficie de la finca: {superficie_ha:.4f} ha")
print(f"Superficie de las intersecciones: {total_ha:.4f} ha")
print(f"Diferencia: {diferencia:.4f} ha")

if diferencia < 0.0001:
    print("La suma de las superficies coincide con el ejercicio 1.")
else:
    print("La suma de las superficies no coincide con el ejercicio 1.")


# ==============================================================
# EJERCICIO 3: Superficie de las parcelas de Lugo y Tenerife.
# ==============================================================

print("\nEJERCICIO 3: SUPERFICIE DE OTRAS PARCELAS")
print("-" * 65)

referencias = {
    "27023A14100219": "EPSG:25829",
    "38043A01700438": "EPSG:25828"
}

otras_parcelas = {}

for refcat, crs in referencias.items():
    parametros_ej3 = {
        **PARAMETROS_CATASTRO,
        "STOREDQUERIE_ID": "GetParcel",
        "refcat": refcat
    }

    xml_parcela = consultar_catastro(parametros_ej3)
    parcela = extraer_parcelas(xml_parcela)[0]

    geometria = parcela["geometria"]

    geometria_utm = transformar_geometria(
        geometria, "EPSG:4258", crs
    )

    superficie_m2 = geometria_utm.area
    superficie_catastro = parcela["superficie_catastro_m2"]

    diferencia_m2 = superficie_m2 - superficie_catastro
    diferencia_pct = diferencia_m2 / superficie_catastro * 100

    otras_parcelas[refcat] = {
        "superficie_calculada_m2": superficie_m2,
        "superficie_catastro_m2": superficie_catastro
    }

    print(f"\nReferencia catastral: {refcat}")
    print(f"CRS utilizado: {crs}")
    print(f"Superficie calculada: {superficie_m2:.2f} m²")
    print(f"Superficie Catastro: {superficie_catastro:.2f} m²")
    print(f"Diferencia: {diferencia_m2:.2f} m²")
    print(f"Diferencia porcentual: {diferencia_pct:.4f}%")


# ==============================================================
# EJERCICIO 4: Validación de una finca dudosa.
# ==============================================================

print("\nEJERCICIO 4: VALIDACIÓN DE FINCA DUDOSA")
print("-" * 65)

WKT_FINCA_DUDOSA = (
    "POLYGON ((578000 4456000, "
    "578300 4456300, "
    "578300 4456000, "
    "578000 4456300, "
    "578000 4456000))"
)

CRS_FINCA_DUDOSA = None

finca_dudosa = leer_geometria(WKT_FINCA_DUDOSA)

errores = validar_geometria(finca_dudosa, CRS_FINCA_DUDOSA)

aceptada = not errores

print(f"CRS: {CRS_FINCA_DUDOSA}")
print(f"Geometría válida: {finca_dudosa.is_valid}")
print(f"Finca aceptada: {aceptada}")

for error in errores:
    print(f"Motivo: {error}")


# ==============================================================
# GENERACIÓN DEL ARCHIVO RESULTADOS.JSON
# ==============================================================

datos_resultados = {
    "superficie_ha": superficie_ha,
    "parcelas": resultados,
    "otras_parcelas": otras_parcelas,
    "finca_dudosa": {
        "aceptada": aceptada,
        "superficie_ha": None,
        "motivo": " ".join(errores)
    }
}

with open("resultados.json", "w", encoding="utf-8") as archivo:
    json.dump(
        datos_resultados,
        archivo,
        indent=2,
        ensure_ascii=False
    )

print("\nARCHIVO DE RESULTADOS")
print("-" * 65)
print("resultados.json generado correctamente.")