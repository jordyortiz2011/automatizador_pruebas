# language: es
# Utilitarios > Asistentes > Importar Formato de Compras

Característica: Importar formato de compras
  Como usuario del sistema Contable Contador SQL 2026
  Quiero importar archivos Excel con formato de compras
  Para generar asientos contables de manera automatizada

  Antecedentes:
    Dado que el sistema esta conectado al modulo "6_1_Importar_Formato_Compras"

  @6.1.2_importar_formato_compra @cargar_excel
  Escenario: Importar archivo y generar asientos contables
    Dado guardo el conteo de registros en la bd dinamica en la tabla "cf_diario"
    Cuando ejecuto la prueba "generar_asientos" con archivo "compras/IMPORTADOR_COMPRAS_febrero_2026_4registros.xlsx"
    Entonces la prueba debe ser exitosa
    Y la tabla "cf_diario" en la bd dinamica tiene mas registros que antes

  @6.1.2_importar_formato_compra @IC-001_validar_fecha_documento
  Escenario: Validar que las fechas del documento no superen 12 meses respecto al mes del modulo
    Dado capturo el mes y año del modulo
    Entonces las fechas en la columna "B" del archivo "compras/IMPORTADOR_COMPRAS_IC-001.xlsx" desde la fila "2" no tienen mas de 12 meses de diferencia con el mes del modulo

  @6.1.2_importar_formato_compra @IC-002_validar_codigo_documento
  Escenario: Validar que los codigos de documento existen en la base de datos
    Entonces los valores de la columna "D" del archivo "compras/IMPORTADOR_COMPRAS_IC-002.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccoddoc from cg_doc order by ccoddoc"

  @6.1.2_importar_formato_compra @IC-003_validacion_cserie
  Escenario: Validar formato de serie en archivo de compras
    Entonces los valores de la columna "G" del archivo "compras/IMPORTADOR_COMPRAS_IC-003.xlsx" desde la fila "2" tienen formato serie "[FB]\d{3}"

  @6.1.2_importar_formato_compra @IC-004_validacion_ruc
  Escenario: Validar RUC tiene 11 caracteres numericos cuando tipo de documento es 6
    Entonces los valores de la columna "L" del archivo "compras/IMPORTADOR_COMPRAS_IC-004.xlsx" desde la fila "2" tienen "11" caracteres numericos cuando la columna "K" vale "6"

  @6.1.2_importar_formato_compra @IC-005_validar_tipo_documento
  Escenario: Validar que los tipos de documento existen en la base de datos
    Entonces los valores de la columna "K" del archivo "compras/IMPORTADOR_COMPRAS_IC-005.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ctipdoc from cg_tipdoc order by ctipdoc"

  @6.1.2_importar_formato_compra @IC-006_validacion_fecha_vencimiento
  Escenario: Validar que fecha vencimiento no es menor a fecha de documento
    Entonces la columna "AJ" no es menor a la columna "B" como fechas en el archivo "compras/IMPORTADOR_COMPRAS_IC-006.xlsx" desde la fila "2"

  @6.1.2_importar_formato_compra @IC-007_validacion_moneda
  Escenario: Validar que la moneda solo acepta soles o dolares
    Entonces los valores de la columna "AH" del archivo "compras/IMPORTADOR_COMPRAS_IC-007.xlsx" desde la fila "2" son uno de los valores permitidos sin distinguir mayusculas:
      | valor |
      | S     |
      | D     |

  @6.1.2_importar_formato_compra @IC-008_validacion_tipo_cambio
  Escenario: Validar que el tipo de cambio tiene valor cuando la moneda es dolares
    Entonces cuando la columna "AH" vale "D" la columna "AI" debe tener valor en el archivo "compras/IMPORTADOR_COMPRAS_IC-008.xlsx" desde la fila "2"

  @6.1.2_importar_formato_compra @IC-009_validacion_importe_total
  Escenario: Validar que el importe total es numerico no vacio con formato 15 enteros y 2 decimales
    Entonces los valores de la columna "Y" del archivo "compras/IMPORTADOR_COMPRAS_IC-009.xlsx" desde la fila "2" son numericos no vacios con formato "15,2"

  @6.1.2_importar_formato_compra @IC-010_validacion_cuenta_base_imponible
  Escenario: Validar cuenta base imponible en archivo de ventas
    Entonces los valores de la columna "AL" del archivo "compras/IMPORTADOR_COMPRAS_IC-010.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue,nnivcue from cf_plan where cper = '2026' and nnivcue = 3 order by ccodcue"

  @6.1.2_importar_formato_compra @IC-011_validacion_bloque_referencia
  Escenario: Validar bloque de referencia completo cuando el documento es nota de credito
    Entonces cuando la columna "D" vale "07" el bloque de referencia fecha "AD" documento "AE" serie "AF" numero "AG" es valido en el archivo "compras/IMPORTADOR_COMPRAS_IC-011.xlsx" desde la fila "2"

  @6.1.2_importar_formato_compra @IC-012_validacion_condicion
  Escenario: Validar que la condicion es obligatoria y solo acepta contado o credito
    Entonces los valores de la columna "AK" del archivo "compras/IMPORTADOR_COMPRAS_IC-012.xlsx" desde la fila "2" son obligatorios y uno de los valores permitidos:
      | valor |
      | CON   |
      | CRE   |

  @6.1.2_importar_formato_compra @IC-013_validacion_cuenta_otros_tributos
  Escenario: Validar que la cuenta contable de otros tributos existe en el plan de cuentas cuando tiene valor
    Entonces los valores de la columna "AN" del archivo "compras/IMPORTADOR_COMPRAS_IC-013.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue from cf_plan where cper = '2026' and nnivcue = 3"

  @6.1.2_importar_formato_compra @IC-014_validacion_cuenta_total
  Escenario: Validar que la cuenta contable total es obligatoria y existe en el plan de cuentas
    Entonces los valores de la columna "AO" del archivo "compras/IMPORTADOR_COMPRAS_IC-014.xlsx" desde la fila "2" son obligatorios y existen en la bd dinamica segun la consulta "select ccodcue from cf_plan where cper = '2026' and nnivcue = 3"

  @6.1.2_importar_formato_compra @IC-015_validacion_icbper
  Escenario: Validar cuenta ICBPER existe en plan contable cuando tiene valor
    Entonces los valores de la columna "AM" del archivo "compras/IMPORTADOR_COMPRAS_IC-015.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue,nnivcue from cf_plan where cper = '2026' and nnivcue = 3 order by ccodcue"

  @6.1.2_importar_formato_compra @IC-016_validacion_glosa
  Escenario: Validar glosa no contiene caracteres invalidos
    Entonces los valores de la columna "AZ" del archivo "compras/IMPORTADOR_COMPRAS_IC-016.xlsx" desde la fila "2" no contienen los caracteres:
      | caracter | descripcion     |
      | "        | comillas dobles |

  @6.1.2_importar_formato_compra @IC-017_validacion_centro_costo
  Escenario: Validar centro de costo existe en la tabla de costos cuando tiene valor
    Entonces los valores de la columna "AP" del archivo "compras/IMPORTADOR_COMPRAS_IC-017.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcos from cg_costos order by ccodcos"

  @6.1.2_importar_formato_compra @IC-018_validacion_centro_costo_alterno
  Escenario: Validar centro de costos alterno es excluyente con centro de costo y existe en la tabla
    Entonces si la columna "AQ" tiene valor la columna "AP" debe estar vacia en el archivo "compras/IMPORTADOR_COMPRAS_IC-018.xlsx" desde la fila "2"
    Y los valores de la columna "AQ" del archivo "compras/IMPORTADOR_COMPRAS_IC-018.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select TRIM(ccodcos2) from cg_costos2 where nnivcos2 = 3 order by ccodcos2 asc"

  @6.1.2_importar_formato_compra @IC-019_validacion_presupuesto
  Escenario: Validar presupuesto existe en la tabla de cg_presupuesto cuando tiene valor
    Entonces los valores de la columna "AX" del archivo "compras/IMPORTADOR_COMPRAS_IC-019.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select TRIM(ccodpresu) from  cg_presupuesto WHERE cper = '2026' "


  @6.1.2_importar_formato_compra @IC-020_validacion_porcentaje_igv
  Escenario: Validar que el porcentaje de IGV en columna AY es igual a npigv o npigv2
    Entonces los valores de la columna "AY" del archivo "compras/IMPORTADOR_COMPRAS_IC-020.xlsx" desde la fila "2" son iguales a alguno de los campos de la consulta "select npigv,npigv2 from cg_emppro WHERE cper='2026'"
