from shapely.geometry import mapping

from geometria import transformar_geometria, calcular_superficie_ha


# Calcula la superficie y los porcentajes de una intersección.
def calcular_resultado_parcela(refcat, interseccion, area_finca, area_parcela):
    area_interseccion = interseccion.area

    return {
        "refcat": refcat,
        "ha_dentro": calcular_superficie_ha(interseccion),
        "pct_finca": area_interseccion / area_finca * 100,
        "pct_parcela": area_interseccion / area_parcela * 100
    }


# Analiza las parcelas catastrales que intersectan con la finca.
def analizar_parcelas(finca, parcelas, crs_utm, incluir_geometria=False):
    resultados = []
    area_finca = finca.area

    for parcela in parcelas:
        geometria = transformar_geometria(
            parcela["geometria"], "EPSG:4258", crs_utm
        )

        interseccion = finca.intersection(geometria)

        if interseccion.area <= 0:
            continue

        resultado = calcular_resultado_parcela(
            parcela["refcat"],
            interseccion,
            area_finca,
            geometria.area
        )

        if incluir_geometria:
            resultado["geometria"] = mapping(
                transformar_geometria(
                    interseccion, crs_utm, "EPSG:4326"
                )
            )

        resultados.append(resultado)

    return resultados