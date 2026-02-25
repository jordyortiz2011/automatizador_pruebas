# language: es
Característica: Gestion de Tipo de Cambio
  Como usuario del sistema Contable Contador SQL 2026
  Quiero gestionar los tipos de cambio
  Para mantener actualizadas las tasas de conversion de moneda

  @1.3_tipo_cambio @crear
  Escenario: Crear nuevo tipo de cambio
    Dado que el sistema esta conectado al modulo "1_3_Tipo_Cambio"
    Cuando ejecuto la prueba "crear_cambio" con los siguientes datos:
      | campo              | valor      |
      | fecha              | 31/12/2026 |
      | tc_comercial       | 3.51       |
      | publicacion_venta  | 3.52       |
      | publicacion_compra | 3.53       |
      | cierre_venta       | 3.54       |
      | cierre_compra      | 3.55       |
    Entonces la prueba debe ser exitosa
