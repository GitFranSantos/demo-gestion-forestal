// Muestra el listado de fincas registradas y su ventana modal.
function ListadoFincas({
  fincas,
  mostrarFincas,
  abrirListado,
  cerrarListado,
  seleccionarFinca,
  error
}) {
  return (
    <section className="panel">
      <h2>Fincas registradas</h2>

      <p>Total de fincas: {fincas.length}</p>

      <button onClick={abrirListado}>
        Mostrar fincas
      </button>

      {mostrarFincas && (
        <div className="modal-fondo">
          <div
            className="modal-contenido"
            role="dialog"
            aria-modal="true"
            aria-labelledby="titulo-modal"
          >
            <h2 id="titulo-modal">
              Fincas registradas
            </h2>

            {fincas.length === 0 && !error && (
              <p>No hay fincas registradas.</p>
            )}

            {fincas.map(finca => (
              <button
                key={finca.id}
                className="finca-item"
                onClick={() => seleccionarFinca(finca.id)}
              >
                <strong>{finca.nombre}</strong>

                <span>
                  Superficie: {finca.superficie_ha.toFixed(4)} ha
                </span>
              </button>
            ))}

            {error && <p className="error">{error}</p>}

            <button onClick={cerrarListado}>
              Cerrar
            </button>
          </div>
        </div>
      )}
    </section>
  )
}

export default ListadoFincas