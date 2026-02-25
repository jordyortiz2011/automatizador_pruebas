# language: es
# Utilitarios > Asistentes > Importar Asientos de diario (6.1.8)
#
# Columnas del template Excel (hoja Importador_Asientos):
#   A:(vacío) B:nasiento  C:ccodcue   D:cglosa    E:ndebe     F:nhaber
#   G:ccodenti H:cdesenti  I:ctipdoc   J:ccodruc   K:crazsoc   L:cmoneda
#   M:ntc      N:ffecha    O:ccoddoc   P:cserie    Q:cnumero   R:ccodcos
#   S:ccodcos2 T:ccodpresu U:ncomp     V:cmreg     W:ffechaven
#
# Los archivos Excel de prueba se encuentran en la subcarpeta: diario/
#
# ID-005 y ID-006 (subdiario / libro de registro) son validaciones de campos UI,
# no de columnas Excel. Esos casos están cubiertos en:
#   IMPORTADOR_DIARIO_19022026/Importador_Diario_inconsistencias.feature

Característica: Importar formato de diario
  Como usuario del sistema Contable Contador SQL 2026
  Quiero importar archivos Excel con formato de diario
  Para generar asientos contables de manera automatizada

  Antecedentes:
    Dado que el sistema esta conectado al modulo "6_1_8_Importar_Formato_Diario"

  @6.1.8_importar_formato_diario @ID-002_validar_cuenta_contable
  Escenario: Validar que las cuentas contables existen en el plan de cuentas
    Entonces los valores de la columna "C" del archivo "diario/IMPORTADOR_DIARIO_ID-002.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue from cf_plan where cper='2026'"

  @6.1.8_importar_formato_diario @ID-003_validar_debe_haber_no_cero
  Escenario: Validar que la suma de Debe y Haber no es cero en ninguna linea
    Entonces en el archivo "diario/IMPORTADOR_DIARIO_ID-003.xlsx" desde la fila "2" las columnas "E" y "F" no pueden ser ambas iguales a cero

  @6.1.8_importar_formato_diario @ID-004_validar_fecha_periodo_activo
  Escenario: Validar que las fechas del documento corresponden al periodo activo del modulo
    Dado capturo el mes y año del modulo
    Entonces el mes y año de las fechas en la columna "N" del archivo "diario/IMPORTADOR_DIARIO_ID-004.xlsx" desde la fila "2" corresponden al periodo activo del modulo

  # ID-005 Subdiario no existente:
  #   Validacion de campo UI — el subdiario se selecciona en la pantalla del modulo,
  #   no proviene de columna Excel. Cubierto en Importador_Diario_inconsistencias.feature.
  #
  # ID-006 Libro de Registro no existente:
  #   Validacion de campo UI — el libro de registro se selecciona en pantalla.
  #   Cubierto en Importador_Diario_inconsistencias.feature.

  @6.1.8_importar_formato_diario @ID-007_validar_tipo_documento
  Escenario: Validar que el tipo de documento existe en la tabla de documentos
    Entonces los valores de la columna "O" del archivo "diario/IMPORTADOR_DIARIO_ID-007.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccoddoc from cg_doc order by ccoddoc"

  @6.1.8_importar_formato_diario @ID-008_validar_longitud_serie
  Escenario: Validar que la serie tiene exactamente 20 caracteres
    Entonces los valores de la columna "P" del archivo "diario/IMPORTADOR_DIARIO_ID-008.xlsx" desde la fila "2" tienen "20" caracteres

  @6.1.8_importar_formato_diario @ID-009_validar_longitud_numero
  Escenario: Validar que el numero de documento tiene exactamente 20 caracteres
    Entonces los valores de la columna "Q" del archivo "diario/IMPORTADOR_DIARIO_ID-009.xlsx" desde la fila "2" tienen "20" caracteres

  @6.1.8_importar_formato_diario @ID-010_validar_glosa_caracteres
  Escenario: Validar que la glosa no contiene caracteres especiales invalidos
    Entonces los valores de la columna "D" del archivo "diario/IMPORTADOR_DIARIO_ID-010.xlsx" desde la fila "2" no contienen los caracteres:
      | caracter | descripcion      |
      | "        | comillas dobles  |
      | '        | comillas simples |
      | \|       | barra vertical   |
      | ^        | caret            |
      | ~        | tilde            |
      | >        | mayor que        |

  @6.1.8_importar_formato_diario @ID-011_glosa_excede_longitud_80
  Escenario: Validar que la glosa no supera la longitud maxima de 80 caracteres
    Entonces los valores de la columna "D" del archivo "diario/IMPORTADOR_DIARIO_ID-011.xlsx" desde la fila "2" no superan los "80" caracteres

  @6.1.8_importar_formato_diario @ID-012_ruc_invalido_tipo6
  Escenario: Validar que cuando el tipo de documento es 6 el RUC tiene exactamente 11 digitos numericos
    Entonces los valores de la columna "J" del archivo "diario/IMPORTADOR_DIARIO_ID-012.xlsx" desde la fila "2" tienen "11" caracteres numericos cuando la columna "I" vale "6"

  @6.1.8_importar_formato_diario @ID-013_ruc_invalido_tipo1
  Escenario: Validar que cuando el tipo de documento es 1 el N Doc Cliente tiene exactamente 8 digitos numericos
    Entonces los valores de la columna "J" del archivo "diario/IMPORTADOR_DIARIO_ID-013.xlsx" desde la fila "2" tienen "8" caracteres numericos cuando la columna "I" vale "1"

  @6.1.8_importar_formato_diario @ID-014_ruc_no_existe
  Escenario: Validar que los RUC del archivo existen en el sistema
    Entonces los valores de la columna "J" del archivo "diario/IMPORTADOR_DIARIO_ID-014.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodruc from cg_entitrib"

  @6.1.8_importar_formato_diario @ID-015_codigo_presupuestal_no_existe
  Escenario: Validar que los codigos presupuestales del archivo existen en el sistema
    Entonces los valores de la columna "T" del archivo "diario/IMPORTADOR_DIARIO_ID-015.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodpresu from cg_presupuesto where cper = '2026' "

  @6.1.8_importar_formato_diario @ID-016_asiento_multiple_moneda
  Escenario: Validar que la moneda es S o D y que ningun numero de asiento tiene mas de una moneda
    Entonces los valores de la columna "L" del archivo "diario/IMPORTADOR_DIARIO_ID-016.xlsx" desde la fila "2" son uno de los valores permitidos:
      | valor |
      | S     |
      | D     |
    Y en el archivo "diario/IMPORTADOR_DIARIO_ID-016.xlsx" desde la fila "2" ningun valor de la columna "B" tiene mas de un valor distinto en la columna "L"
    Y en el archivo "diario/IMPORTADOR_DIARIO_ID-016.xlsx" desde la fila "2" ningun valor de la columna "B" tiene mas de un valor distinto en la columna "V"

  @6.1.8_importar_formato_diario @ID-017_centro_costo_no_existe
  Escenario: Validar que los centros de costo del archivo existen en el sistema
    Entonces los valores de la columna "R" del archivo "diario/IMPORTADOR_DIARIO_ID-017.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select TRIM(ccodcos)  from cg_costos where nnivcos = 3"

  @6.1.8_importar_formato_diario @ID-018_fecha_vencimiento_menor_emision
  Escenario: Validar que la fecha de vencimiento no es menor a la fecha de emision
    Entonces la columna "W" no es menor a la columna "N" como fechas en el archivo "diario/IMPORTADOR_DIARIO_ID-018.xlsx" desde la fila "2"

  @6.1.8_importar_formato_diario @ID-019_periodo_contable_cerrado
  Escenario: Validar que las fechas del archivo no pertenecen a un periodo contable cerrado
    Dado capturo el mes y año del modulo
    Entonces las fechas en la columna "N" del archivo "diario/IMPORTADOR_DIARIO_ID-019.xlsx" desde la fila "2" no pertenecen a periodos contables cerrados segun la tabla "cg_emppro"

  @6.1.8_importar_formato_diario @ID-020_numero_asiento_vacio
  Escenario: Validar que el numero de asiento es obligatorio en todas las filas
    Entonces los valores de la columna "B" del archivo "diario/IMPORTADOR_DIARIO_ID-020.xlsx" desde la fila "2" son obligatorios

  @6.1.8_importar_formato_diario @ID-021_numero_asiento_no_numerico
  Escenario: Validar que el numero de asiento es numerico
    Entonces los valores de la columna "B" del archivo "diario/IMPORTADOR_DIARIO_ID-021.xlsx" desde la fila "2" son numericos

  @6.1.8_importar_formato_diario @ID-022_numero_asiento_negativo
  Escenario: Validar que el numero de asiento no es negativo
    Entonces los valores de la columna "B" del archivo "diario/IMPORTADOR_DIARIO_ID-022.xlsx" desde la fila "2" no son negativos

  @6.1.8_importar_formato_diario @ID-023_codigo_entidad_invalido
  Escenario: Validar que el codigo de entidad existe en el sistema
    Entonces los valores de la columna "G" del archivo "diario/IMPORTADOR_DIARIO_ID-023.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodenti from cg_entidad"

  @6.1.8_importar_formato_diario @ID-024_tipo_operacion_invalido
  Escenario: Validar que el tipo de operacion es 0 o 1
    Entonces los valores de la columna "U" del archivo "diario/IMPORTADOR_DIARIO_ID-024.xlsx" desde la fila "2" son uno de los valores permitidos:
      | valor |
      | 0     |
      | 1     |

  @6.1.8_importar_formato_diario @ID-025_registro_duplicado_exacto
  Escenario: Validar que no existen filas duplicadas exactas en el archivo
    Entonces el archivo "diario/IMPORTADOR_DIARIO_ID-025.xlsx" desde la fila "2" no contiene filas duplicadas exactas

  @6.1.8_importar_formato_diario  @exitoso
  Escenario: Importar archivo Excel de diario sin inconsistencias y generar asientos
    Dado guardo el conteo de registros en la bd dinamica en la tabla "cf_diario"
    Cuando ejecuto la prueba "generar_asientos" con archivo "diario/IMPORTADOR_DIARIO_ID-exitoso.xlsx"
    Entonces la prueba debe ser exitosa
    Y la tabla "cf_diario" en la bd dinamica tiene mas registros que antes