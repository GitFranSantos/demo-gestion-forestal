from geometria import transformar_geometria, calcular_superficie_ha


# Calcula las superficies y porcentajes de las parcelas que ocupa la finca.
def analizar_parcelas(finca, parcelas):
    resultados = []

    for parcela in parcelas:
        geometria = transformar_geometria(
            parcela["geometria"], "EPSG:4258", "EPSG:25830"
        )

        interseccion = finca.intersection(geometria)

        if interseccion.area > 0:
            resultados.append({
                "refcat": parcela["refcat"],
                "ha_dentro": calcular_superficie_ha(interseccion),
                "pct_finca": interseccion.area / finca.area * 100,
                "pct_parcela": interseccion.area / geometria.area * 100
            })

    return resultados