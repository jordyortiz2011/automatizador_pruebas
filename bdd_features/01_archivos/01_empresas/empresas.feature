# language: es
Característica: Gestion de Empresas
  Como usuario del sistema Contable Contador SQL 2026
  Quiero gestionar empresas en el sistema
  Para mantener el catalogo actualizado

  @1.1.1_empresas @crear
  Escenario: Crear nueva empresa
    Dado que el sistema esta conectado al modulo "1_1_Empresas"
    Cuando ejecuto la prueba "crear_empresa" con los siguientes datos:
      | campo       | valor          |
      | codigo      | 996            |
      | descripcion | EMPRESA SIMULACION 2 |
      | ruc         | 20524917891     |
    Entonces la prueba debe ser exitosa
    Y en la tabla "contasis.cg_contasis" existe un registro con "ccodemp" igual a "996"

  @1.1.1_empresas @modificar
  Escenario: Modificar empresa existente
    Dado que el sistema esta conectado al modulo "1_1_Empresas"
    Cuando ejecuto la prueba "modificar_empresa" con los siguientes datos:
      | campo              | valor              |
      | codigo             | 998                |
      | nueva_descripcion  | EMPRESA MODIFICADA |
    Entonces la prueba debe ser exitosa

  @1.1.1_empresas @eliminar
  Escenario: Eliminar empresa existente
    Dado que el sistema esta conectado al modulo "1_1_Empresas"
    Cuando ejecuto la prueba "eliminar_empresa" con los siguientes datos:
      | campo  | valor |
      | codigo | 998   |
    Entonces la prueba debe ser exitosa
