# language: es
# Utilitarios > Asistentes > Importar Formato de Cobranzas

Característica: Importador de Cobranzas - Procesar archivo sin inconsistencias
  Como QA del sistema Contable Financiero SQL 2026
  Quiero validar que el importador de cobranzas procese correctamente un archivo Excel sin inconsistencias
  Para asegurar el registro de cobranzas (parciales o totales) y la generación de asientos contables


  @6.1.6_importar_formato_cobranza @ICO-001_periodo_importacion_invalido
  Escenario: Validar que las fechas del documento corresponden al periodo activo del modulo
    Dado capturo el mes y año del modulo
    Entonces el mes y año de las fechas en la columna "B" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-001.xlsx" desde la fila "2" corresponden al periodo activo del modulo

  @6.1.6_importar_formato_cobranza @ICO-002_documento_cancelacion_no_definido
  Escenario: Validar que el tipo de documento existe en la tabla de documentos
    Entonces los valores de la columna "C" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-002.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccoddoc from cg_doc order by ccoddoc"

  @6.1.6_importar_formato_cobranza @ICO-003_cuenta_cancelacion_no_definida @critico
  Escenario: Validar que las cuentas contables existen en el plan de cuentas
    Entonces los valores de la columna "F" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-003.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue from cf_plan where cper='2026'"

  @6.1.6_importar_formato_cobranza @ICO-004_moneda_invalida
  Escenario: Validar que la moneda es S o D y que ningun numero de asiento tiene mas de una moneda
    Entonces los valores de la columna "G" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-004.xlsx" desde la fila "2" son uno de los valores permitidos:
      | valor |
      | S     |
      | D     |

  @6.1.6_importar_formato_cobranza @ICO-005_importe_cancelacion_negativo
  Escenario: Validar que el numero de asiento no es negativo
    Entonces los valores de la columna "H" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-005.xlsx" desde la fila "2" no son negativos

  @6.1.6_importar_formato_cobranza @ICO-006_validacion_codigo_pago
  Escenario: Validar codigo de medio de pago existe en tipos de pago cuando tiene valor
    Entonces los valores de la columna "J" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-006.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodpago from cg_tippago order by ccodpago"


  @6.1.6_importar_formato_cobranza @ICO-007_documento_cancelado_no_definido
  Escenario: Validar que el tipo de documento existe en la tabla de documentos
    Entonces los valores de la columna "K" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-007.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccoddoc from cg_doc order by ccoddoc"


  @6.1.6_importar_formato_cobranza @ICO-008_ruc_longitud_invalida
  Escenario: Validar que el RUC tiene exactamente 11 digitos numericos
    Entonces los valores de la columna "Q" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-008.xlsx" desde la fila "2" tienen "11" caracteres

  @6.1.6_importar_formato_cobranza @ICO-009_importe_documento_negativo
  Escenario: Validar que el importe soles no es negativo
    Entonces los valores de la columna "S" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-009.xlsx" desde la fila "2" no son negativos

  @6.1.6_importar_formato_cobranza @ICO-010_cuenta_compromiso_no_definida @critico
  Escenario: Validar que las cuentas de compromiso existen en el plan de cuentas
    Entonces los valores de la columna "U" del archivo "cobranza/IMPORTADOR_COBRANZAS_ICO-010.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue from cf_plan where cper='2026'"







  @6.1.6_importar_formato_cobranza @exitoso @general
  Escenario: Importar archivo Excel de cobranzas sin inconsistencias y permitir generar asientos
    Dado que el sistema está conectado al módulo "Utilitarios_Asistentes_Importar Formato de Cobranzas"
    Y que existe un documento registrado previamente en Contasis con estado CRE para cobranza:
      | ccoddoc | cserie | cnumero | ffechadoc   | ccodenti | ccodruc     | crazsoc             | nimportes | nimported |
      | 1       | F025   | 100     | 16/01/2026  | 1        | 20543226239 | KABUKI DISCO S.A.C. | 2360.00   | 0.00      |
    Y que el periodo contable correspondiente a la fecha 19/02/2026 está abierto
    Y que la cuenta de caja/banco 1041101 está habilitada para registrar cobranzas
    Y que la forma de pago 1 es válida en el sistema
    Y que se cuenta con un archivo Excel con hoja "Registro_cobranzas" y estructura válida
    Y que el archivo contiene una cobranza sin inconsistencias con los siguientes datos:
      | ffechacan  | cdoccan | csercan | cnumcan | ccuecan  | cmoncan | nimporcan | ntipcam | ccodpago | cglosa                          |
      | 19/02/2026 | RI      | CB01    | 1902    | 1041101  | S       | 2360.00   | 3.353   | 1        | COBRANZA DE LA FACTURA F025-100 |
    Cuando el usuario selecciona el archivo y ejecuta la opción "Importar"
    Entonces el sistema valida la fila importada y no muestra inconsistencias
    Y el sistema registra la cobranza aplicada al documento (ccoddoc=1, F025-100)
    Y el saldo pendiente del documento se actualiza a 0.00 (cobranza total)
    Y el sistema permite generar el asiento contable de cobranza usando la cuenta 1041101
    Y el sistema muestra el resumen de importación indicando 1 registro importado exitosamente
