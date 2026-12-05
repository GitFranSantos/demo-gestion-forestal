Feature: Gestión de fincas forestales

  Scenario: Registrar una finca correctamente
    Given una finca válida
    And el Catastro devuelve parcelas
    When registro la finca
    Then la respuesta HTTP es 201
    And el estado del Catastro es "ok"
    And la finca queda guardada

  Scenario: Registrar una finca sin CRS
    Given una finca válida
    And la finca no tiene CRS
    When registro la finca
    Then la respuesta HTTP es 400
    And el mensaje de error contiene "No se ha indicado el CRS."
    And la finca no queda guardada

  Scenario: Registrar una finca con geometría inválida
    Given una finca válida
    And la finca tiene una geometría inválida
    When registro la finca
    Then la respuesta HTTP es 400
    And el mensaje de error contiene "Geometría no válida"
    And la finca no queda guardada

  Scenario: Registrar una finca duplicada
    Given una finca válida
    And la finca ya existe en la base de datos
    When registro la finca
    Then la respuesta HTTP es 409
    And el mensaje de error contiene "Ya existe una finca registrada"
    And la finca no queda guardada

  Scenario: Registrar una finca sin parcelas catastrales
    Given una finca válida
    And el Catastro no devuelve parcelas
    When registro la finca
    Then la respuesta HTTP es 201
    And el estado del Catastro es "vacio"
    And la finca queda guardada

  Scenario: Registrar una finca cuando falla el Catastro
    Given una finca válida
    And el Catastro no está disponible
    When registro la finca
    Then la respuesta HTTP es 201
    And el estado del Catastro es "fallida"
    And la finca queda guardada

  Scenario: Listar las fincas registradas
    Given una finca registrada
    When consulto el listado de fincas
    Then la respuesta HTTP es 200
    And el listado contiene una finca

  Scenario: Consultar una finca existente
    Given una finca registrada
    When consulto la finca con identificador 1
    Then la respuesta HTTP es 200
    And se muestran los datos de la finca

  Scenario: Consultar una finca inexistente
    Given una finca registrada
    When consulto la finca con identificador 999
    Then la respuesta HTTP es 404
    And el mensaje de error contiene "Finca no encontrada."