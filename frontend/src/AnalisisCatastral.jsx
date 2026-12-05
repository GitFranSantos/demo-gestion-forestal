const MENSAJES_ESTADO = {
  ok: 'Consulta catastral realizada correctamente.',
  vacio: 'No se han encontrado parcelas catastrales.',
  fallida: 'No se ha podido completar la consulta al Catastro.'
}


// Muestra el estado de una capa de información.
function EstadoCapa({ capa }) {
  return (
    <div className={`estado-capa ${capa.estado}`}>
      <p>{MENSAJES_ESTADO[capa.estado]}</p>

      {capa.motivo && <p>{capa.motivo}</p>}
    </div>
  )
}


// Muestra las superficies y porcentajes de las parcelas catastrales.
function TablaParcelas({ parcelas }) {
  if (parcelas.length === 0) {
    return null
  }

  return (
    <table className="tabla-parcelas">
      <thead>
        <tr>
          <th>Referencia catastral</th>
          <th>Superficie (ha)</th>
          <th>% Finca</th>
          <th>% Parcela</th>
        </tr>
      </thead>

      <tbody>
        {parcelas.map(parcela => (
          <tr key={parcela.refcat}>
            <td>{parcela.refcat}</td>
            <td>{parcela.ha_dentro.toFixed(4)}</td>
            <td>{parcela.pct_finca.toFixed(2)} %</td>
            <td>{parcela.pct_parcela.toFixed(2)} %</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}


// Muestra los resultados del análisis catastral de una finca.
function AnalisisCatastral({ finca }) {
  if (!finca) {
    return <p>No hay ninguna finca seleccionada.</p>
  }

  return (
    <div>
      <h3>{finca.nombre}</h3>

      <p>
        Superficie: {finca.superficie_ha.toFixed(4)} ha
      </p>

      <p>
        Parcelas catastrales: {finca.parcelas.length}
      </p>

      {finca.capas.map(capa => (
        <EstadoCapa key={capa.capa} capa={capa} />
      ))}

      <TablaParcelas parcelas={finca.parcelas} />
    </div>
  )
}

export default AnalisisCatastral