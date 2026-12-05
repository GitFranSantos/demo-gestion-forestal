import { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'


// Inicializa el mapa con la cartografía de OpenStreetMap.
function inicializarMapa(contenedor) {
  const mapa = L.map(contenedor).setView(
    [40.4168, -3.7038], 6
  )

  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors',
    maxZoom: 19
  }).addTo(mapa)

  return mapa
}


// Representa las intersecciones de las parcelas catastrales.
function dibujarParcelas(mapa, parcelas) {
  parcelas.forEach(parcela => {
    if (parcela.geometria) {
      L.geoJSON(parcela.geometria, {
        style: {
          color: '#d97706',
          weight: 2,
          fillColor: '#fbbf24',
          fillOpacity: 0.4
        }
      })
        .bindPopup(`Referencia: ${parcela.refcat}`)
        .addTo(mapa)
    }
  })
}


// Representa el contorno de la finca y ajusta la vista del mapa.
function dibujarFinca(mapa, geometria) {
  const contorno = L.geoJSON(geometria, {
    interactive: false,
    style: {
      color: '#166534',
      weight: 3,
      fillOpacity: 0
    }
  }).addTo(mapa)

  mapa.fitBounds(contorno.getBounds(), {
    padding: [20, 20]
  })
}


// Representa la finca y sus parcelas catastrales en un mapa.
function MapaFinca({ finca }) {
  const contenedorMapa = useRef(null)

  // Inicializa el mapa y representa la finca seleccionada.
  useEffect(() => {
    const mapa = inicializarMapa(contenedorMapa.current)

    if (finca) {
      dibujarParcelas(mapa, finca.parcelas)
      dibujarFinca(mapa, finca.geometria_mapa)
    }

    return () => {
      mapa.remove()
    }

  }, [finca])

  return <div ref={contenedorMapa} className="mapa" />
}

export default MapaFinca