import { useState, useEffect } from 'react'

import FormularioFinca from './FormularioFinca'
import ListadoFincas from './ListadoFincas'
import AnalisisCatastral from './AnalisisCatastral'
import MapaFinca from './MapaFinca'

import {
  listarFincas,
  obtenerFinca,
  registrarFinca
} from './api'

import './App.css'


// Componente principal de la plataforma.
function App() {
  const [fincas, setFincas] = useState([])
  const [error, setError] = useState('')
  const [fincaSeleccionada, setFincaSeleccionada] = useState(null)
  const [mostrarFincas, setMostrarFincas] = useState(false)

  // Carga las fincas al iniciar la aplicación.
  useEffect(() => {
    listarFincas()
      .then(datos => {
        setFincas(datos)
      })
      .catch(error => {
        setError(error.message)
      })
  }, [])

  // Registra una finca y actualiza el listado.
  async function guardarFinca(finca) {
    setError('')

    try {
      const resultado = await registrarFinca(finca)

      setFincas(anteriores => [...anteriores, resultado])

      return true

    } catch (error) {
      setError(error.message)

      return false
    }
  }

  // Recupera el detalle de la finca seleccionada.
  async function seleccionarFinca(id) {
    setError('')

    try {
      const datos = await obtenerFinca(id)

      setFincaSeleccionada(datos)
      setMostrarFincas(false)

    } catch (error) {
      setError(error.message)
    }
  }

  return (
    <>
      <header className="cabecera">
        <h1>Plataforma de Gestión Forestal</h1>
        <p>Gestión y análisis de fincas</p>
      </header>

      <main className="contenedor">
        <FormularioFinca
          guardarFinca={guardarFinca}
          error={!mostrarFincas ? error : ''}
        />

        <ListadoFincas
          fincas={fincas}
          mostrarFincas={mostrarFincas}
          abrirListado={() => setMostrarFincas(true)}
          cerrarListado={() => setMostrarFincas(false)}
          seleccionarFinca={seleccionarFinca}
          error={error}
        />

        <section className="panel panel-mapa">
          <h2>Mapa de la finca</h2>

          <MapaFinca finca={fincaSeleccionada} />

          <h2>Análisis catastral</h2>

          <AnalisisCatastral finca={fincaSeleccionada} />
        </section>
      </main>
    </>
  )
}

export default App