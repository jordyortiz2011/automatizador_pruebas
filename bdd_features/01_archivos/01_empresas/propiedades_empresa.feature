# language: es
Característica: Propiedades de la Empresa
  Como usuario del sistema Contable Contador SQL 2026
  Quiero modificar las propiedades de la empresa activa
  Para mantener actualizados los datos fiscales y de contacto

  @1.1.2_propiedades_empresa @modificar
  Escenario: Modificar direccion de la empresa
    Dado que el sistema esta conectado al modulo "1_1_Propiedades_Empresa"
    Cuando ejecuto la prueba "modificar_direccion" con los siguientes datos:
      | campo           | valor          |
      | nueva_direccion | CALLE AREQUIPA 123 |
    Entonces la prueba debe ser exitosa
