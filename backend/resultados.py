import json

from geometria import (
    leer_geometria,
    calcular_superficie_ha,
    transformar_geometria,
    validar_geometria,
    obtener_crs_utm
)

from catastro import (
    consultar_parcelas_finca,
    consultar_parcela_referencia
)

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


# Geometría de la finca dudosa.
WKT_FINCA_DUDOSA = (
    "POLYGON ((578000 4456000, "
    "578300 4456300, "
    "578300 4456000, "
    "578000 4456300, "
    "578000 4456000))"
)

CRS_FINCA_DUDOSA = None


# Referencias catastrales y sistemas de coordenadas del ejercicio 3.
REFERENCIAS = {
    "27023A14100219": "EPSG:25829",
    "38043A01700438": "EPSG:25828"
}


# Imprime la cabecera de un apartado de resultados.
def imprimir_cabecera(titulo):
    print(f"\n{titulo}")
    print("-" * 65)


# Calcula y muestra la superficie de Los Pinarejos.
def ejercicio_1(finca):
    imprimir_cabecera("EJERCICIO 1: SUPERFICIE DE LA FINCA")

    superficie_ha = calcular_superficie_ha(finca)

    print(f"Superficie de Los Pinarejos: {superficie_ha:.4f} ha")

    return superficie_ha


# Muestra la tabla de parcelas catastrales y sus totales.
def imprimir_tabla_parcelas(parcelas):
    print(
        f"{'Referencia catastral':<22} "
        f"{'Ha dentro':>10} "
        f"{'% Finca':>10} "
        f"{'% Parcela':>10}"
    )

    print("-" * 65)

    for parcela in parcelas:
        print(
            f"{parcela['refcat']:<22} "
            f"{parcela['ha_dentro']:>10.4f} "
            f"{parcela['pct_finca']:>10.2f} "
            f"{parcela['pct_parcela']:>10.2f}"
        )

    total_ha = sum(p["ha_dentro"] for p in parcelas)
    total_pct = sum(p["pct_finca"] for p in parcelas)

    print("-" * 65)
    print(f"{'TOTAL':<22} {total_ha:>10.4f} {total_pct:>10.2f}")

    print(f"\nNúmero de parcelas que ocupa la finca: {len(parcelas)}")

    return total_ha


# Compara la superficie de la finca con la suma de las intersecciones.
def comparar_superficies(superficie_ha, total_ha):
    diferencia = abs(total_ha - superficie_ha)

    print("\nComparación con el ejercicio 1:")
    print(f"Superficie de la finca: {superficie_ha:.4f} ha")
    print(f"Superficie de las intersecciones: {total_ha:.4f} ha")
    print(f"Diferencia: {diferencia:.4f} ha")

    if diferencia < 0.0001:
        print("La suma de las superficies coincide con el ejercicio 1.")
    else:
        print("La suma de las superficies no coincide con el ejercicio 1.")


# Calcula las parcelas catastrales que ocupa Los Pinarejos.
def ejercicio_2(finca, superficie_ha):
    imprimir_cabecera("EJERCICIO 2: PARCELAS CATASTRALES")

    crs_utm = obtener_crs_utm(finca, CRS_FINCA_PINAREJOS)

    parcelas = consultar_parcelas_finca(
        finca, CRS_FINCA_PINAREJOS
    )

    finca_utm = transformar_geometria(
        finca, CRS_FINCA_PINAREJOS, crs_utm
    )

    resultados = analizar_parcelas(finca_utm, parcelas, crs_utm)

    total_ha = imprimir_tabla_parcelas(resultados)

    comparar_superficies(superficie_ha, total_ha)

    return resultados


# Muestra la comparación entre la superficie calculada y la catastral.
def imprimir_comparacion_parcela(
    refcat, crs, superficie_m2, superficie_catastro
):
    diferencia_m2 = superficie_m2 - superficie_catastro
    diferencia_pct = diferencia_m2 / superficie_catastro * 100

    print(f"\nReferencia catastral: {refcat}")
    print(f"CRS utilizado: {crs}")
    print(f"Superficie calculada: {superficie_m2:.2f} m²")
    print(f"Superficie Catastro: {superficie_catastro:.2f} m²")
    print(f"Diferencia: {diferencia_m2:.2f} m²")
    print(f"Diferencia porcentual: {diferencia_pct:.4f}%")


# Calcula las superficies de las parcelas de Lugo y Tenerife.
def ejercicio_3():
    imprimir_cabecera("EJERCICIO 3: SUPERFICIE DE OTRAS PARCELAS")

    otras_parcelas = {}

    for refcat, crs in REFERENCIAS.items():
        parcela = consultar_parcela_referencia(refcat)

        geometria_utm = transformar_geometria(
            parcela["geometria"], "EPSG:4258", crs
        )

        superficie_m2 = geometria_utm.area
        superficie_catastro = parcela["superficie_catastro_m2"]

        otras_parcelas[refcat] = {
            "superficie_calculada_m2": superficie_m2,
            "superficie_catastro_m2": superficie_catastro
        }

        imprimir_comparacion_parcela(
            refcat, crs, superficie_m2, superficie_catastro
        )

    return otras_parcelas


# Comprueba si la finca dudosa cumple los requisitos de validación.
def ejercicio_4():
    imprimir_cabecera("EJERCICIO 4: VALIDACIÓN DE FINCA DUDOSA")

    finca_dudosa = leer_geometria(WKT_FINCA_DUDOSA)

    errores = validar_geometria(
        finca_dudosa, CRS_FINCA_DUDOSA
    )

    aceptada = not errores

    print(f"CRS: {CRS_FINCA_DUDOSA}")
    print(f"Geometría válida: {finca_dudosa.is_valid}")
    print(f"Finca aceptada: {aceptada}")

    for error in errores:
        print(f"Motivo: {error}")

    return {
        "aceptada": aceptada,
        "superficie_ha": None,
        "motivo": " ".join(errores)
    }


# Guarda los resultados de los ejercicios en un archivo JSON.
def guardar_resultados(datos_resultados):
    with open("resultados.json", "w", encoding="utf-8") as archivo:
        json.dump(
            datos_resultados,
            archivo,
            indent=2,
            ensure_ascii=False
        )

    imprimir_cabecera("ARCHIVO DE RESULTADOS")
    print("resultados.json generado correctamente.")


# Ejecuta los cuatro ejercicios y genera el archivo de resultados.
def main():
    finca = leer_geometria(WKT_FINCA)

    superficie_ha = ejercicio_1(finca)
    parcelas = ejercicio_2(finca, superficie_ha)
    otras_parcelas = ejercicio_3()
    finca_dudosa = ejercicio_4()

    datos_resultados = {
        "superficie_ha": superficie_ha,
        "parcelas": parcelas,
        "otras_parcelas": otras_parcelas,
        "finca_dudosa": finca_dudosa
    }

    guardar_resultados(datos_resultados)


if __name__ == "__main__":
    main()