import { useState } from 'react'


const SISTEMAS_COORDENADAS = [
  { valor: 'EPSG:23030', nombre: 'ED50 / UTM 30' },
  { valor: 'EPSG:25828', nombre: 'ETRS89 / UTM 28' },
  { valor: 'EPSG:25829', nombre: 'ETRS89 / UTM 29' },
  { valor: 'EPSG:25830', nombre: 'ETRS89 / UTM 30' },
  { valor: 'EPSG:25831', nombre: 'ETRS89 / UTM 31' },
  { valor: 'EPSG:4258', nombre: 'ETRS89 geográfico' },
  { valor: 'EPSG:4083', nombre: 'REGCAN95 / UTM 28' },
  { valor: 'EPSG:4326', nombre: 'WGS84 geográfico' }
]


// Muestra el formulario de registro de una finca.
function FormularioFinca({ guardarFinca, error }) {
  const [crsSeleccionado, setCrsSeleccionado] = useState('')

  // Recupera los datos del formulario y solicita el registro.
  async function enviarFormulario(evento) {
    evento.preventDefault()

    const formulario = evento.currentTarget
    const datos = new FormData(formulario)

    const crs = crsSeleccionado === 'otro'
      ? datos.get('otroCrs').trim()
      : crsSeleccionado

    const finca = {
      nombre: datos.get('nombre'),
      geometria: datos.get('geometria'),
      crs: crs || null
    }

    const guardada = await guardarFinca(finca)

    if (guardada) {
      formulario.reset()
      setCrsSeleccionado('')
    }
  }

  return (
    <section className="panel">
      <h2>Alta de finca</h2>

      <form onSubmit={enviarFormulario}>
        <label htmlFor="nombre">
          Nombre de la finca
        </label>

        <input
          id="nombre"
          name="nombre"
          type="text"
          placeholder="Introduce un nombre..."
          required
        />

        <label htmlFor="geometria">
          Geometría WKT
        </label>

        <textarea
          id="geometria"
          name="geometria"
          placeholder="POLYGON ((...))"
          rows={6}
          required
        />

        <label htmlFor="crs">
          Sistema de coordenadas (CRS)
        </label>

        <select
          id="crs"
          name="crs"
          value={crsSeleccionado}
          onChange={evento => setCrsSeleccionado(evento.target.value)}
          required
        >
          <option value="">
            Selecciona un CRS
          </option>

          {SISTEMAS_COORDENADAS.map(crs => (
            <option key={crs.valor} value={crs.valor}>
              {crs.valor} - {crs.nombre}
            </option>
          ))}

          <option value="otro">
            Otro CRS
          </option>
        </select>

        {crsSeleccionado === 'otro' && (
          <>
            <label htmlFor="otroCrs">
              Introduce el CRS
            </label>

            <input
              id="otroCrs"
              name="otroCrs"
              type="text"
              placeholder="EPSG:XXXXX"
              required
            />
          </>
        )}

        <button type="submit">
          Guardar finca
        </button>
      </form>

      {error && <p className="error">{error}</p>}
    </section>
  )
}

export default FormularioFinca