const API_URL = 'http://127.0.0.1:8000'

// Realiza una petición a la API y comprueba su respuesta.
async function realizarPeticion(ruta, opciones, mensajeError) {
  const respuesta = await fetch(`${API_URL}${ruta}`, opciones)

  const datos = await respuesta.json()

  if (!respuesta.ok) {
    throw new Error(datos.detail || mensajeError)
  }

  return datos
}

// Recupera el listado de fincas registradas.
export function listarFincas() {
  return realizarPeticion(
    '/fincas',
    {},
    'No se han podido recuperar las fincas.'
  )
}

// Recupera el detalle de una finca mediante su identificador.
export function obtenerFinca(id) {
  return realizarPeticion(
    `/fincas/${id}`,
    {},
    'No se ha podido recuperar la finca.'
  )
}

// Registra una nueva finca.
export function registrarFinca(finca) {
  return realizarPeticion(
    '/fincas',
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(finca)
    },
    'No se ha podido registrar la finca.'
  )
}