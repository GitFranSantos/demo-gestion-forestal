describe('Gestión de fincas forestales', () => {

  const finca = {
    id: 1,
    nombre: 'Finca de prueba',
    geometria: 'POLYGON ((578300 4456000, 578500 4456000, 578500 4456200, 578300 4456200, 578300 4456000))',
    crs: 'EPSG:23030',
    superficie_ha: 4,
    parcelas: [
      {
        refcat: '16255A50900025',
        ha_dentro: 4,
        pct_finca: 100,
        pct_parcela: 50,
        geometria: {
          type: 'Polygon',
          coordinates: [
            [
              [-2.08, 40.25],
              [-2.07, 40.25],
              [-2.07, 40.26],
              [-2.08, 40.26],
              [-2.08, 40.25]
            ]
          ]
        }
      }
    ],
    capas: [
      {
        capa: 'catastro',
        estado: 'ok',
        motivo: null
      }
    ],
    geometria_mapa: {
      type: 'Polygon',
      coordinates: [
        [
          [-2.08, 40.25],
          [-2.07, 40.25],
          [-2.07, 40.26],
          [-2.08, 40.26],
          [-2.08, 40.25]
        ]
      ]
    }
  }

  // Comprueba el registro correcto de una finca.
  it('Registra correctamente una finca con respuesta 201', () => {

    cy.intercept('GET', '**/fincas', {
      statusCode: 200,
      body: []
    }).as('listarFincas')

    cy.intercept('POST', '**/fincas', {
      statusCode: 201,
      body: finca
    }).as('guardarFinca')

    cy.visit('http://localhost:5173')
    cy.wait('@listarFincas')

    cy.get('#nombre').type(finca.nombre)
    cy.get('#geometria').type(finca.geometria)
    cy.get('#crs').select(finca.crs)

    cy.contains('Guardar finca').click()

    cy.wait('@guardarFinca').then(intercepcion => {
      expect(intercepcion.response.statusCode).to.equal(201)

      expect(intercepcion.request.body).to.deep.equal({
        nombre: finca.nombre,
        geometria: finca.geometria,
        crs: finca.crs
      })
    })

    cy.contains('Total de fincas: 1').should('be.visible')

    cy.get('#nombre').should('have.value', '')
    cy.get('#geometria').should('have.value', '')
    cy.get('#crs').should('have.value', '')

    cy.get('.error').should('not.exist')

    cy.contains('Mostrar fincas').click()

    cy.get('.modal-contenido').should('be.visible')
    cy.get('.finca-item').should('contain.text', finca.nombre)
  })

  // Comprueba el rechazo de una finca con geometría incorrecta.
  it('Rechaza el registro de una finca con respuesta 400', () => {

    cy.intercept('GET', '**/fincas', {
      statusCode: 200,
      body: []
    }).as('listarFincas')

    cy.intercept('POST', '**/fincas', {
      statusCode: 400,
      body: {
        detail: 'El formato WKT de la geometría no es válido.'
      }
    }).as('guardarFinca')

    cy.visit('http://localhost:5173')
    cy.wait('@listarFincas')

    cy.get('#nombre').type('Finca incorrecta')
    cy.get('#geometria').type('POLYGON INCORRECTO')
    cy.get('#crs').select('EPSG:23030')

    cy.contains('Guardar finca').click()

    cy.wait('@guardarFinca').then(intercepcion => {
      expect(intercepcion.response.statusCode).to.equal(400)
    })

    cy.get('.error')
      .should('be.visible')
      .and('contain.text', 'El formato WKT de la geometría no es válido.')

    cy.contains('Total de fincas: 0').should('be.visible')

    cy.get('#nombre').should('have.value', 'Finca incorrecta')
    cy.get('#geometria').should('have.value', 'POLYGON INCORRECTO')
    cy.get('#crs').should('have.value', 'EPSG:23030')
  })

  // Comprueba la selección de una finca y su análisis catastral.
  it('Muestra el análisis catastral al seleccionar la primera finca', () => {

    cy.intercept('GET', '**/fincas', {
      statusCode: 200,
      body: [
        {
          id: finca.id,
          nombre: finca.nombre,
          superficie_ha: finca.superficie_ha
        }
      ]
    }).as('listarFincas')

    cy.intercept('GET', '**/fincas/1', {
      statusCode: 200,
      body: finca
    }).as('obtenerFinca')

    cy.visit('http://localhost:5173')
    cy.wait('@listarFincas')

    cy.contains('Mostrar fincas').click()

    cy.get('.modal-contenido').should('be.visible')

    cy.get('.finca-item')
      .first()
      .should('contain.text', finca.nombre)
      .click()

    cy.wait('@obtenerFinca').then(intercepcion => {
      expect(intercepcion.response.statusCode).to.equal(200)
    })

    cy.get('.modal-contenido').should('not.exist')

    cy.get('.panel-mapa').within(() => {

      cy.contains('Análisis catastral').should('be.visible')
      cy.contains(finca.nombre).should('be.visible')
      cy.contains('Superficie: 4.0000 ha').should('be.visible')
      cy.contains('Parcelas catastrales: 1').should('be.visible')

      cy.contains('Consulta catastral realizada correctamente.')
        .should('be.visible')

      cy.get('.tabla-parcelas').should('be.visible')

      cy.get('.tabla-parcelas tbody tr')
        .should('have.length', 1)
        .and('contain.text', '16255A50900025')
        .and('contain.text', '4.0000')
        .and('contain.text', '100.00 %')
        .and('contain.text', '50.00 %')

      cy.get('.leaflet-container').should('be.visible')

      cy.get('.leaflet-overlay-pane path')
        .should('have.length', 2)
    })
  })

})