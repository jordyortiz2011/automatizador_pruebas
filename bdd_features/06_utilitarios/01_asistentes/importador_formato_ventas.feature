# language: es
# Utilitarios > Asistentes > Importar Formato de Ventas

Característica: Importar formato de ventas
  Como usuario del sistema Contable Contador SQL 2026
  Quiero importar archivos Excel con formato de ventas
  Para generar asientos contables de ventas de manera automatizada

  Antecedentes:
    Dado que el sistema esta conectado al modulo "6_1_Importar_Formato_Ventas"

  @6.1.4_importar_formato_ventas @cargar_excel
  Escenario: Importar archivo de ventas y generar asientos contables
    Dado guardo el conteo de registros en la bd dinamica en la tabla "cf_diario"
    Dado Verifico que no existe un registro de venta en la tabla "cf_diariol" con anio "2026" mes "02" y tipo "V"
    Cuando ejecuto la prueba "generar_asientos" con archivo "ventas/IMPORTADOR_VENTAS_FEBRERO_2026-EXITOSO.xlsx"
    Entonces la prueba debe ser exitosa
    Y la tabla "cf_diario" en la bd dinamica tiene mas registros que antes
    #Y en la bd dinamica la tabla "cf_diario" con anio "2026" mes "02" y tipo "V" tiene mas registros que antes

  @6.1.4_solo_importar @importar_ventas
  Escenario: Importar archivo Excel de ventas sin generar asientos
    Cuando ejecuto la prueba "importar_archivo" con archivo "ventas/IMPORTADOR_VENTAS_FEBRERO_2026.xlsx"
    Entonces la prueba debe ser exitosa

  @6.1.4_importar_formato_ventas @validacion_fechas
  Escenario: Validar formato de fechas y mes correspondiente en archivo de ventas
    Dado capturo el mes de la ventana principal
    Entonces las fechas en la columna "B" del archivo "ventas/IMPORTADOR_VENTAS_IV-001.xlsx" desde la fila "2" tienen formato valido "dd/mm/yyyy"
    Y el mes de las fechas en la columna "B" del archivo "ventas/IMPORTADOR_VENTAS_IV-001.xlsx" desde la fila "2" corresponde al mes de la ventana principal

  @6.1.4_importar_formato_ventas @validacion_ccoddoc
  Escenario: Validar codigos de documento en archivo de ventas
    Entonces los valores de la columna "D" del archivo "ventas/IMPORTADOR_VENTAS_IV-002.xlsx" desde la fila "2" tienen "2" caracteres
    Y los valores de la columna "D" del archivo "ventas/IMPORTADOR_VENTAS_IV-002.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccoddoc from cg_doc order by ccoddoc"

  @6.1.4_importar_formato_ventas @validacion_cserie
  Escenario: Validar formato de serie en archivo de ventas
    Entonces los valores de la columna "E" del archivo "ventas/IMPORTADOR_VENTAS_IV-003.xlsx" desde la fila "2" tienen formato serie "[FB]\d{3}"

  @6.1.4_importar_formato_ventas @validacion_ctipdoc
  Escenario: Validar tipo de documento del cliente en archivo de ventas
    Entonces los valores de la columna "I" del archivo "ventas/IMPORTADOR_VENTAS_IV-004.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ctipdoc from cg_tipdoc order by ctipdoc"

  @6.1.4_importar_formato_ventas @validacion_ruc
  Escenario: Validar RUC tiene 11 caracteres numericos cuando tipo de documento es 6
    Entonces los valores de la columna "J" del archivo "ventas/IMPORTADOR_VENTAS_IV-005.xlsx" desde la fila "2" tienen "11" caracteres numericos cuando la columna "I" vale "6"

  @6.1.4_importar_formato_ventas @validacion_razon_social
  Escenario: Validar razon social no contiene caracteres invalidos
    Entonces los valores de la columna "K" del archivo "ventas/IMPORTADOR_VENTAS_IV-006.xlsx" desde la fila "2" no contienen los caracteres:
      | caracter | descripcion        |
      | "        | comillas dobles    |
      #| \|       | barra vertical     |

  @6.1.4_importar_formato_ventas @validacion_fecha_ven2
  Escenario: Validar que fecha ven2 no es menor a fecha de documento
    Entonces la columna "AB" no es menor a la columna "B" como fechas en el archivo "ventas/IMPORTADOR_VENTAS_IV-007.xlsx" desde la fila "2"

  @6.1.4_importar_formato_ventas @validacion_centro_costo
  Escenario: Validar centro de costo existe en la tabla de costos cuando tiene valor
    Entonces los valores de la columna "AD" del archivo "ventas/IMPORTADOR_VENTAS_IV-008.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcos from cg_costos order by ccodcos"


  @6.1.4_importar_formato_ventas @validacion_cuenta_base_imponible
  Escenario: Validar cuenta base imponible en archivo de ventas
    Entonces los valores de la columna "AF" del archivo "ventas/IMPORTADOR_VENTAS_IV-009.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue,nnivcue from cf_plan where cper = '2026' and nnivcue = 3 order by ccodcue"


  @6.1.4_importar_formato_ventas @validacion_centro_costo_alterno
  Escenario: Validar centro de costos alterno es excluyente con centro de costo y existe en la tabla
    Entonces si la columna "AE" tiene valor la columna "AD" debe estar vacia en el archivo "ventas/IMPORTADOR_VENTAS_IV-010.xlsx" desde la fila "2"
    Y los valores de la columna "AE" del archivo "ventas/IMPORTADOR_VENTAS_IV-010.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select TRIM(ccodcos2) from cg_costos2 where nnivcos2 = 3 order by ccodcos2 asc"


  @6.1.4_importar_formato_ventas @validacion_icbper
  Escenario: Validar cuenta ICBPER existe en plan contable cuando tiene valor
    Entonces los valores de la columna "AG" del archivo "ventas/IMPORTADOR_VENTAS_IV-011.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue,nnivcue from cf_plan where cper = '2026' and nnivcue = 3 order by ccodcue"


  @6.1.4_importar_formato_ventas @validacion_otros_atributos
  Escenario: Validar cuenta contable de otros atributos existe en plan contable cuando tiene valor
    Entonces los valores de la columna "AH" del archivo "ventas/IMPORTADOR_VENTAS_IV-012.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue,nnivcue from cf_plan where cper = '2026' and nnivcue = 3 order by ccodcue"


  @6.1.4_importar_formato_ventas @validacion_cuenta_total
  Escenario: Validar cuenta contable total existe en plan contable
    Entonces los valores de la columna "AI" del archivo "ventas/IMPORTADOR_VENTAS_IV-013.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue,nnivcue from cf_plan where cper = '2026' and nnivcue = 3 order by ccodcue"

  @6.1.4_importar_formato_ventas @validacion_glosa
  Escenario: Validar glosa no contiene caracteres invalidos
    Entonces los valores de la columna "AR" del archivo "ventas/IMPORTADOR_VENTAS_IV-014.xlsx" desde la fila "2" no contienen los caracteres:
      | caracter | descripcion     |
      | "        | comillas dobles |

  @6.1.4_importar_formato_ventas @validacion_codigo_pago
  Escenario: Validar codigo de pago existe en tipos de pago cuando tiene valor
    Entonces los valores de la columna "AS" del archivo "ventas/IMPORTADOR_VENTAS_IV-015.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodpago from cg_tippago order by ccodpago"


  @6.1.4_importar_formato_ventas @validacion_igv
  Escenario: Validar que el IGV de columna Q corresponde al porcentaje calculado sobre columna M
    Entonces la columna "Q" del archivo "ventas/IMPORTADOR_VENTAS_IV-016.xlsx" desde la fila "2" es el igv de la columna "M" segun la consulta "select npigv,npigv2 from cg_emppro WHERE cper='2026'"

  @6.1.4_importar_formato_ventas @validacion_moneda
  Escenario: Validar que la moneda solo acepta soles o dolares
    Entonces los valores de la columna "Z" del archivo "ventas/IMPORTADOR_VENTAS_IV-017.xlsx" desde la fila "2" son uno de los valores permitidos sin distinguir mayusculas:
      | valor |
      | S     |
      | D     |

  @6.1.4_importar_formato_ventas @validacion_condicion
  Escenario: Validar que la condicion de pago solo contiene valores permitidos
    Entonces los valores de la columna "AC" del archivo "ventas/IMPORTADOR_VENTAS_IV-018.xlsx" desde la fila "2" son uno de los valores permitidos:
      | valor |
      | C     |
      | CRE   |

  @6.1.4_importar_formato_ventas @validacion_regimen
  Escenario: Validar que el regimen contiene un valor permitido cuando tiene valor
    Entonces los valores de la columna "AJ" del archivo "ventas/IMPORTADOR_VENTAS_IV-019.xlsx" desde la fila "2" son uno de los valores permitidos:
      | valor |
      | 1     |
      | 2     |
      | 3     |
      | 4     |

  @6.1.4_importar_formato_ventas @validacion_percepcion
  Escenario: Validar datos de percepcion cuando regimen especial es 2 y condicion de percepcion es 0
    Entonces cuando la columna "AJ" vale "2" y la columna "AT" vale "0" en el archivo "ventas/IMPORTADOR_VENTAS_IV-020.xlsx" desde la fila "2" las columnas "AK,AL,AM,AN,AO,AU" tienen valor y la columna "AL" es menor a la columna "AU"