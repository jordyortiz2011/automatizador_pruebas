"""
Step Definitions BDD - Contable Contador SQL 2026
==================================================
Conecta los escenarios Gherkin con el motor de automatizacion existente.
Solo los datos del feature reemplazan datos_prueba en casos_prueba.json.
"""

import os
import copy
import logging
from behave import given, when, then

import pyautogui
import numpy as np

from automatizacion_pruebas import ResultadoPrueba

logger = logging.getLogger('behave')


@given('que el sistema esta conectado al modulo "{modulo_id}"')
def step_sistema_conectado_modulo(context, modulo_id):
    """Verifica conexion y establece el modulo activo."""
    assert context.conectado, \
        "No se pudo conectar a la aplicacion Contable Contador SQL 2026"
    context.modulo_id = modulo_id


@when('ejecuto la prueba "{prueba_id}" con los siguientes datos:')
def step_ejecutar_prueba_con_datos(context, prueba_id):
    """Reemplaza datos_prueba en el JSON y ejecuta la prueba."""
    # Construir diccionario de datos desde la tabla del feature
    datos_override = {}
    for row in context.table:
        datos_override[row['campo']] = row['valor']

    # Acceder a la prueba en el JSON cargado en memoria
    modulo = context.automatizador.casos_prueba['casos_prueba'][context.modulo_id]
    prueba = modulo['pruebas'][prueba_id]

    # Guardar datos originales y reemplazar solo los campos del feature
    datos_original = copy.deepcopy(prueba.get('datos_prueba', {}))
    prueba['datos_prueba'].update(datos_override)

    try:
        context.resultado = context.automatizador.ejecutar_prueba(
            context.modulo_id, prueba_id
        )
        context.automatizador.resultados.append(context.resultado)
    finally:
        # Restaurar datos originales para no afectar otros escenarios
        prueba['datos_prueba'] = datos_original


@when('ejecuto la prueba "{prueba_id}" sin datos')
def step_ejecutar_prueba_sin_datos(context, prueba_id):
    """Ejecuta una prueba sin sobreescribir datos."""
    context.resultado = context.automatizador.ejecutar_prueba(
        context.modulo_id, prueba_id
    )
    context.automatizador.resultados.append(context.resultado)


@when('ejecuto la prueba "{prueba_id}" con archivo "{nombre_archivo}"')
def step_ejecutar_prueba_con_archivo(context, prueba_id, nombre_archivo):
    """Compone ruta completa desde la carpeta del .feature + nombre_archivo y ejecuta la prueba."""
    # Componer ruta completa: carpeta del .feature actual + nombre_archivo
    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta_completa = os.path.join(feature_dir, nombre_archivo)

    # Acceder a la prueba en el JSON cargado en memoria
    modulo = context.automatizador.casos_prueba['casos_prueba'][context.modulo_id]
    prueba = modulo['pruebas'][prueba_id]

    # Guardar datos originales y sobreescribir con ruta completa
    datos_original = copy.deepcopy(prueba.get('datos_prueba', {}))
    prueba['datos_prueba']['ruta_completa'] = ruta_completa
    prueba['datos_prueba']['nombre_archivo'] = nombre_archivo

    try:
        context.resultado = context.automatizador.ejecutar_prueba(
            context.modulo_id, prueba_id
        )
        context.automatizador.resultados.append(context.resultado)
    finally:
        # Restaurar datos originales para no afectar otros escenarios
        prueba['datos_prueba'] = datos_original


def _obtener_conn(context, usar_dinamica=False):
    """Obtiene la conexion a BD correspondiente."""
    from environment import obtener_conexion_bd
    return obtener_conexion_bd(context, usar_dinamica=usar_dinamica)


@then('en la tabla "{tabla}" existe un registro con "{columna}" igual a "{valor}"')
def step_verificar_registro_en_bd(context, tabla, columna, valor):
    """Verifica que exista al menos un registro en la BD con el valor indicado."""
    conn = _obtener_conn(context)
    cursor = conn.cursor()
    try:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE "{columna}" = %s',
            (valor,)
        )
        count = cursor.fetchone()[0]
        assert count > 0, (
            f"No se encontro ningun registro en '{tabla}' "
            f"donde '{columna}' = '{valor}'"
        )
    finally:
        cursor.close()


@then('en la bd dinamica en la tabla "{tabla}" existe un registro con "{columna}" igual a "{valor}"')
def step_verificar_registro_en_bd_dinamica(context, tabla, columna, valor):
    """Verifica registro en la BD dinamica (DB_DATABASE_DINAMICA del .env)."""
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE "{columna}" = %s',
            (valor,)
        )
        count = cursor.fetchone()[0]
        assert count > 0, (
            f"No se encontro ningun registro en '{tabla}' "
            f"donde '{columna}' = '{valor}' (BD dinamica)"
        )
    finally:
        cursor.close()


@then('en la tabla "{tabla}" existe un registro con:')
def step_verificar_registro_multiples_campos(context, tabla):
    """Verifica que exista un registro que coincida con todos los campos de la tabla del feature."""
    conn = _obtener_conn(context)
    cursor = conn.cursor()
    try:
        condiciones = []
        valores = []
        for row in context.table:
            condiciones.append(f'"{row["columna"]}" = %s')
            valores.append(row['valor'])

        where_clause = ' AND '.join(condiciones)
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE {where_clause}',
            valores
        )
        count = cursor.fetchone()[0]
        campos_str = ', '.join(
            f"{row['columna']}={row['valor']}" for row in context.table
        )
        assert count > 0, (
            f"No se encontro ningun registro en '{tabla}' con: {campos_str}"
        )
    finally:
        cursor.close()


@then('en la bd dinamica en la tabla "{tabla}" existe un registro con:')
def step_verificar_registro_multiples_campos_dinamica(context, tabla):
    """Verifica registro con multiples campos en la BD dinamica."""
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        condiciones = []
        valores = []
        for row in context.table:
            condiciones.append(f'"{row["columna"]}" = %s')
            valores.append(row['valor'])

        where_clause = ' AND '.join(condiciones)
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE {where_clause}',
            valores
        )
        count = cursor.fetchone()[0]
        campos_str = ', '.join(
            f"{row['columna']}={row['valor']}" for row in context.table
        )
        assert count > 0, (
            f"No se encontro ningun registro en '{tabla}' con: {campos_str} (BD dinamica)"
        )
    finally:
        cursor.close()


@then('en la tabla "{tabla}" no existe un registro con "{columna}" igual a "{valor}"')
def step_verificar_registro_no_existe(context, tabla, columna, valor):
    """Verifica que NO exista un registro en la BD con el valor indicado."""
    conn = _obtener_conn(context)
    cursor = conn.cursor()
    try:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE "{columna}" = %s',
            (valor,)
        )
        count = cursor.fetchone()[0]
        assert count == 0, (
            f"Se encontraron {count} registro(s) en '{tabla}' "
            f"donde '{columna}' = '{valor}', pero no deberian existir"
        )
    finally:
        cursor.close()


@given('Verifico que no existe un registro de venta en la tabla "{tabla}" con anio "{anio}" mes "{mes}" y tipo "{tipo}"')
def step_verificar_registro_venta_no_existe(context, tabla, anio, mes, tipo):
    """Verifica que NO exista un registro en la BD con el valor indicado."""
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:

        print(f'SELECT COUNT(*) FROM {tabla} WHERE "cper" = %s AND "cmes" = %s AND CREGIS = %s')

        cursor.execute(
            f'SELECT COUNT(*) FROM {tabla} WHERE "cper" = %s AND "cmes" = %s AND CREGIS = %s',
            (anio, mes, tipo)
        )
        count = cursor.fetchone()[0]
        assert count == 0, (
            f"Se encontraron {count} registro(s) en '{tabla}' "
            f"donde anio = '{anio}' y mes = '{mes}', pero no deberian existir"
        )
    finally:
        cursor.close()

@then('en la bd dinamica en la tabla "{tabla}" no existe un registro con "{columna}" igual a "{valor}"')
def step_verificar_registro_no_existe_dinamica(context, tabla, columna, valor):
    """Verifica que NO exista un registro en la BD dinamica."""
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE "{columna}" = %s',
            (valor,)
        )
        count = cursor.fetchone()[0]
        assert count == 0, (
            f"Se encontraron {count} registro(s) en '{tabla}' "
            f"donde '{columna}' = '{valor}', pero no deberian existir (BD dinamica)"
        )
    finally:
        cursor.close()


@given('guardo el conteo de registros en la tabla "{tabla}"')
def step_guardar_conteo_registros(context, tabla):
    """Cuenta registros actuales en una tabla y guarda el valor en context."""
    conn = _obtener_conn(context)
    cursor = conn.cursor()
    try:
        cursor.execute(f'SELECT COUNT(*) FROM "{tabla}"')
        context.conteo_antes = cursor.fetchone()[0]
        logger.info(f"[BD] Conteo inicial en '{tabla}': {context.conteo_antes} registros")
    finally:
        cursor.close()


@given('guardo el conteo de registros en la bd dinamica en la tabla "{tabla}"')
def step_guardar_conteo_registros_dinamica(context, tabla):
    """Cuenta registros actuales en una tabla de la BD dinamica."""
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(f'SELECT COUNT(*) FROM "{tabla}"')
        context.conteo_antes = cursor.fetchone()[0]
        logger.info(f"[BD dinamica] Conteo inicial en '{tabla}': {context.conteo_antes} registros")
    finally:
        cursor.close()


@then('la tabla "{tabla}" tiene mas registros que antes')
def step_verificar_nuevos_registros(context, tabla):
    """Verifica que se agregaron nuevos registros comparando con el conteo guardado."""
    assert hasattr(context, 'conteo_antes'), \
        "No se guardo el conteo inicial. Usa el paso 'guardo el conteo de registros' primero."
    conn = _obtener_conn(context)
    cursor = conn.cursor()
    try:
        cursor.execute(f'SELECT COUNT(*) FROM "{tabla}"')
        conteo_despues = cursor.fetchone()[0]
        nuevos = conteo_despues - context.conteo_antes
        logger.info(f"[BD] Validacion en '{tabla}': antes={context.conteo_antes}, despues={conteo_despues}, nuevos={nuevos}")
        assert nuevos > 0, (
            f"No se agregaron registros en '{tabla}'. "
            f"Antes: {context.conteo_antes}, Despues: {conteo_despues}"
        )
    finally:
        cursor.close()


@then('la tabla "{tabla}" en la bd dinamica tiene mas registros que antes')
def step_verificar_nuevos_registros_dinamica(context, tabla):
    """Verifica nuevos registros en la BD dinamica."""
    assert hasattr(context, 'conteo_antes'), \
        "No se guardo el conteo inicial. Usa el paso 'guardo el conteo de registros' primero."
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(f'SELECT COUNT(*) FROM "{tabla}"')
        conteo_despues = cursor.fetchone()[0]
        nuevos = conteo_despues - context.conteo_antes
        logger.info(f"[BD dinamica] Validacion en '{tabla}': antes={context.conteo_antes}, despues={conteo_despues}, nuevos={nuevos}")
        assert nuevos > 0, (
            f"No se agregaron registros en '{tabla}' (BD dinamica). "
            f"Antes: {context.conteo_antes}, Despues: {conteo_despues}"
        )
    finally:
        cursor.close()


@given('guardo el conteo en la bd dinamica en la tabla "{tabla}" con anio "{anio}" mes "{mes}" y tipo "{tipo}"')
def step_guardar_conteo_filtrado(context, tabla, anio, mes, tipo):
    """Cuenta registros filtrados por anio, mes y tipo en la BD dinamica."""
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        logger.info( f'SELECT COUNT(*) FROM "{tabla}" WHERE "cper" = %s AND "cmes" = %s AND "CREGIS" = %s');
        print(f'SELECT COUNT(*) FROM "{tabla}" WHERE "cper" = %s AND "cmes" = %s AND "CREGIS" = %s');

        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE "cper" = %s AND "cmes" = %s AND CREGIS = %s',
            (anio, mes, tipo)
        )
        context.conteo_filtrado_antes = cursor.fetchone()[0]
        logger.info(
            f"[BD dinamica] Conteo inicial en '{tabla}' "
            f"(anio={anio}, mes={mes}, tipo={tipo}): {context.conteo_filtrado_antes} registros"
        )
    finally:
        cursor.close()


@then('en la bd dinamica la tabla "{tabla}" con anio "{anio}" mes "{mes}" y tipo "{tipo}" tiene mas registros que antes')
def step_verificar_nuevos_registros_filtrados(context, tabla, anio, mes, tipo):
    """Verifica que se agregaron registros filtrados por anio, mes y tipo en la BD dinamica."""
    assert hasattr(context, 'conteo_filtrado_antes'), \
        "No se guardo el conteo filtrado inicial. Usa el paso 'guardo el conteo en la bd dinamica ... con anio/mes/tipo' primero."
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE "cper" = %s AND "cmes" = %s AND "CREGIS" = %s',
            (anio, mes, tipo)
        )
        conteo_despues = cursor.fetchone()[0]
        nuevos = conteo_despues - context.conteo_filtrado_antes
        logger.info(
            f"[BD dinamica] Validacion en '{tabla}' (anio={anio}, mes={mes}, tipo={tipo}): "
            f"antes={context.conteo_filtrado_antes}, despues={conteo_despues}, nuevos={nuevos}"
        )
        assert nuevos > 0, (
            f"No se agregaron registros en '{tabla}' con anio='{anio}', mes='{mes}', tipo='{tipo}' (BD dinamica). "
            f"Antes: {context.conteo_filtrado_antes}, Despues: {conteo_despues}"
        )
    finally:
        cursor.close()


@then('en la bd dinamica la tabla "{tabla}" tiene registros con anio "{anio}" mes "{mes}" y tipo "{tipo}"')
def step_verificar_existen_registros_filtrados(context, tabla, anio, mes, tipo):
    """Verifica que existan registros con anio, mes y tipo en la BD dinamica (sin comparar con antes)."""
    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" WHERE "cper" = %s AND "cmes" = %s AND "CREGIS" = %s',
            (anio, mes, tipo)
        )
        count = cursor.fetchone()[0]
        logger.info(
            f"[BD dinamica] Consulta en '{tabla}' (anio={anio}, mes={mes}, tipo={tipo}): {count} registros"
        )
        assert count > 0, (
            f"No se encontraron registros en '{tabla}' con "
            f"anio='{anio}', mes='{mes}', tipo='{tipo}' (BD dinamica)"
        )
    finally:
        cursor.close()


@then('la prueba debe ser exitosa')
def step_prueba_exitosa(context):
    """Verifica que la prueba se ejecuto exitosamente."""
    assert context.resultado.estado == ResultadoPrueba.EXITOSO, \
        f"La prueba fallo: {context.resultado.mensaje}"


def _capturar_region_ocr(context, region=None):
    """Captura pantalla (completa o recortada) y ejecuta OCR.

    Args:
        region: Tupla (x1, y1, x2, y2) para recortar, o None para pantalla completa.
    Returns:
        Lista de resultados OCR con formato [(bbox, texto, confianza), ...].
    """
    screenshot = pyautogui.screenshot()
    if region:
        x1, y1, x2, y2 = region
        screenshot = screenshot.crop((x1, y1, x2, y2))
    img_array = np.array(screenshot)
    return context.automatizador.ocr_reader.readtext(
        img_array, detail=1, paragraph=False, min_size=10, text_threshold=0.5
    )


def _parse_region(region_str):
    """Convierte string 'x1,y1,x2,y2' a tupla de enteros."""
    partes = [int(p.strip()) for p in region_str.split(',')]
    assert len(partes) == 4, f"Region debe tener 4 valores (x1,y1,x2,y2), recibido: {region_str}"
    return tuple(partes)


@then('en pantalla se muestra el texto "{texto}"')
def step_verificar_texto_en_pantalla(context, texto):
    """Verifica mediante OCR que un texto especifico aparece en pantalla completa."""
    _assert_texto_presente(context, texto, region=None)


@then('en la region "{region}" se muestra el texto "{texto}"')
def step_verificar_texto_en_region(context, region, texto):
    """Verifica mediante OCR que un texto aparece en una region especifica."""
    _assert_texto_presente(context, texto, region=_parse_region(region))


def _assert_texto_presente(context, texto, region):
    """Logica comun para verificar que un texto esta presente."""
    resultados = _capturar_region_ocr(context, region)
    for resultado in resultados:
        texto_ocr = resultado[1].strip()
        if texto.lower() in texto_ocr.lower():
            return

    textos_encontrados = [r[1].strip() for r in resultados[:20]]
    region_desc = f" en region {region}" if region else ""
    assert False, (
        f"Texto '{texto}' no encontrado{region_desc}. "
        f"Textos detectados: {textos_encontrados}"
    )


@then('en pantalla no se muestra el texto "{texto}"')
def step_verificar_texto_no_en_pantalla(context, texto):
    """Verifica mediante OCR que un texto NO aparece en pantalla completa."""
    _assert_texto_no_presente(context, texto, region=None)


@then('en la region "{region}" no se muestra el texto "{texto}"')
def step_verificar_texto_no_en_region(context, region, texto):
    """Verifica mediante OCR que un texto NO aparece en una region especifica."""
    _assert_texto_no_presente(context, texto, region=_parse_region(region))


def _assert_texto_no_presente(context, texto, region):
    """Logica comun para verificar que un texto NO esta presente."""
    resultados = _capturar_region_ocr(context, region)
    for resultado in resultados:
        texto_ocr = resultado[1].strip()
        if texto.lower() in texto_ocr.lower():
            region_desc = f" en region {region}" if region else ""
            assert False, f"Texto '{texto}' encontrado{region_desc} pero no deberia estar"


# ── Captura de mes desde ventana principal ────────────────────

_MESES_ES = [
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
]


@given('capturo el mes de la ventana principal')
def step_capturar_mes_ventana(context):
    """Captura el mes mostrado en la barra de herramientas de la ventana principal via OCR."""
    resultados = _capturar_region_ocr(context, region=(0, 30, 500, 100))
    mes_encontrado = None
    for _, texto, _ in resultados:
        texto_lower = texto.strip().lower()
        for mes in _MESES_ES:
            if mes in texto_lower:
                mes_encontrado = mes
                break
        if mes_encontrado:
            break

    assert mes_encontrado, (
        f"No se encontro ningun mes en la ventana principal. "
        f"Textos detectados: {[r[1] for r in resultados]}"
    )
    context.mes_ventana = _MESES_ES.index(mes_encontrado) + 1
    context.mes_ventana_nombre = mes_encontrado
    logger.info(f"[OCR] Mes capturado de ventana principal: {mes_encontrado} ({context.mes_ventana:02d})")


@given('capturo el mes y año del modulo')
def step_capturar_mes_anio_modulo(context):
    """Captura el mes y año del modulo activo via OCR.

    Busca el patron 'MES: NOMBRE_MES - YYYY' en la pantalla completa.
    Almacena: context.mes_ventana (int), context.mes_ventana_nombre (str), context.anio_ventana (int).
    """
    import re
    resultados = _capturar_region_ocr(context, region=None)
    textos = [r[1].strip() for r in resultados]

    mes_encontrado = None
    anio_encontrado = None


    # Paso 1: buscar mes y año en el mismo token (e.g. "FEBRERO - 2026")
    for texto in textos:
        texto_lower = texto.lower()
        for mes in _MESES_ES:
            if mes in texto_lower:
                match = re.search(r'\b(20\d{2})\b', texto)
                if match:
                    mes_encontrado = mes
                    anio_encontrado = int(match.group(1))
                    break
        if mes_encontrado:
            break

    # Paso 2: si no estan en el mismo token, buscarlos por separado
    if not (mes_encontrado and anio_encontrado):
        for texto in textos:
            for mes in _MESES_ES:
                if mes in texto.lower():
                    mes_encontrado = mes
                    break
            if mes_encontrado:
                break
        for texto in textos:
            match = re.search(r'\b(20\d{2})\b', texto)
            if match:
                anio_encontrado = int(match.group(1))
                break

    assert mes_encontrado, (
        f"No se encontro ningun mes en el modulo. "
        f"Textos detectados: {textos[:20]}"
    )
    assert anio_encontrado, (
        f"No se encontro el año en el modulo (mes encontrado: {mes_encontrado}). "
        f"Textos detectados: {textos[:20]}"
    )

    context.mes_ventana = _MESES_ES.index(mes_encontrado) + 1
    context.mes_ventana_nombre = mes_encontrado
    context.anio_ventana = anio_encontrado
    logger.info(f"[OCR] Mes y año capturados del modulo: {mes_encontrado} {anio_encontrado}")


# ── Validacion de datos en archivos Excel ────────────────────

def _leer_columna_excel(context, archivo, columna, fila_inicio):
    """Lee valores de una columna Excel desde una fila de inicio.

    Args:
        archivo: Nombre del archivo Excel (relativo a la carpeta del .feature).
        columna: Letra de la columna (e.g. 'D').
        fila_inicio: Numero de fila donde empiezan los datos.
    Returns:
        Lista de tuplas (fila, valor_str) con valores no vacios.
    """
    import openpyxl
    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila_inicio)
    valores = []
    for row in range(inicio, ws.max_row + 1):
        cell = ws[f'{columna}{row}']
        if cell.value is not None:
            valores.append((row, str(cell.value).strip()))
    wb.close()
    return valores


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son obligatorios')
def step_validar_columna_obligatoria(context, columna, archivo, fila):
    """Valida que ninguna celda de la columna este vacia en filas con datos.

    Falla si alguna fila de datos tiene la columna vacia o nula.
    Filas completamente vacias (toda la fila sin datos) se omiten.
    """
    import openpyxl
    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        if all(ws.cell(row=row, column=c).value is None for c in range(1, ws.max_column + 1)):
            continue
        total += 1
        val = ws[f'{columna}{row}'].value
        if val is None or str(val).strip() == '':
            errores.append(f'  Fila {row}: columna {columna} esta vacia (campo obligatorio)')

    wb.close()
    logger.info(
        f"[Excel] Validacion obligatorio columna {columna} de '{archivo}': "
        f"{total} filas de datos, {len(errores)} con celda vacia"
    )
    assert not errores, (
        f"Columna {columna} tiene celdas vacias en '{archivo}' (campo obligatorio):\n"
        + "\n".join(errores)
    )


@then('el archivo "{archivo}" desde la fila "{fila}" no contiene filas duplicadas exactas')
def step_validar_sin_filas_duplicadas(context, archivo, fila):
    """Valida que no existan dos filas con valores identicos en todos los campos.

    Falla reportando los numeros de fila de cada par duplicado encontrado.
    Filas completamente vacias se omiten.
    """
    import openpyxl
    from collections import defaultdict

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    filas_por_contenido = defaultdict(list)

    for row in range(inicio, ws.max_row + 1):
        valores = tuple(ws.cell(row=row, column=c).value for c in range(1, ws.max_column + 1))
        if all(v is None for v in valores):
            continue
        # Normalizar: convertir a string para comparacion consistente
        clave = tuple(str(v).strip() if v is not None else '' for v in valores)
        filas_por_contenido[clave].append(row)

    wb.close()

    duplicados = {clave: filas for clave, filas in filas_por_contenido.items() if len(filas) > 1}
    logger.info(
        f"[Excel] Validacion sin duplicados en '{archivo}': "
        f"{len(filas_por_contenido)} filas unicas, {len(duplicados)} grupos duplicados"
    )
    assert not duplicados, (
        f"Filas duplicadas exactas encontradas en '{archivo}':\n"
        + "\n".join(
            f"  Filas {filas}: {clave[:5]}{'...' if len(clave) > 5 else ''}"
            for clave, filas in duplicados.items()
        )
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son numericos')
def step_validar_columna_numerica(context, columna, archivo, fila):
    """Valida que todos los valores de la columna sean numericos. Falla si alguno no lo es."""
    from decimal import Decimal, InvalidOperation
    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []
    for row, val in valores:
        try:
            Decimal(val)
        except InvalidOperation:
            errores.append(f'  Fila {row}: "{val}" no es un valor numerico')

    logger.info(
        f"[Excel] Validacion numerica columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} no numericos"
    )
    assert not errores, (
        f"Valores no numericos en columna {columna} de '{archivo}':\n"
        + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" no son negativos')
def step_validar_columna_no_negativa(context, columna, archivo, fila):
    """Valida que todos los valores numericos de la columna sean >= 0. Falla si alguno es negativo."""
    from decimal import Decimal, InvalidOperation
    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []
    for row, val in valores:
        try:
            if Decimal(val) < 0:
                errores.append(f'  Fila {row}: "{val}" es negativo')
        except InvalidOperation:
            pass  # Valores no numericos son responsabilidad de ID-021

    logger.info(
        f"[Excel] Validacion no negativo columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} negativos"
    )
    assert not errores, (
        f"Valores negativos en columna {columna} de '{archivo}':\n"
        + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" tienen "{longitud}" caracteres')
def step_validar_longitud_columna_excel(context, columna, archivo, fila, longitud):
    """Valida que los valores de una columna Excel tengan exactamente N caracteres."""
    valores = _leer_columna_excel(context, archivo, columna, fila)
    esperado = int(longitud)
    errores = []
    for row, val in valores:
        if len(val) != esperado:
            errores.append(f'  Fila {row}: "{val}" tiene {len(val)} caracteres')

    logger.info(
        f"[Excel] Validacion longitud columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} con longitud incorrecta"
    )
    assert not errores, (
        f"Valores con longitud diferente a {esperado} en columna {columna}:\n"
        + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son obligatorios y existen en la bd dinamica segun la consulta "{sql}"')
def step_validar_obligatorio_y_en_bd(context, columna, archivo, fila, sql):
    """Valida que los valores de una columna sean no vacios y existan en BD."""
    import openpyxl

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    vacios = []
    valores = []

    for row in range(inicio, ws.max_row + 1):
        if all(ws.cell(row=row, column=c).value is None for c in range(1, ws.max_column + 1)):
            continue
        cell_val = ws[f'{columna}{row}'].value
        if cell_val is None or str(cell_val).strip() == '':
            vacios.append(f'  Fila {row}: valor vacio (campo obligatorio)')
        else:
            valores.append((row, str(cell_val).strip()))
    wb.close()

    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        valores_bd = set(str(r[0]).strip() for r in cursor.fetchall())
    finally:
        cursor.close()

    no_encontrados = [
        f'  Fila {row}: "{val}" no existe en BD'
        for row, val in valores if val not in valores_bd
    ]
    errores = vacios + no_encontrados
    logger.info(
        f"[Excel->BD] Validacion obligatorio columna {columna} de '{archivo}': "
        f"{len(valores)} con valor, {len(vacios)} vacios, {len(no_encontrados)} no en BD"
    )
    assert not errores, (
        f"Errores en columna {columna} (obligatorio, debe existir en BD):\n"
        + "\n".join(errores)
        + f"\nConsulta: {sql}"
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" existen en la bd dinamica segun la consulta "{sql}"')
def step_validar_valores_excel_en_bd(context, columna, archivo, fila, sql):
    """Valida que los valores de una columna Excel existan en el resultado de una consulta SQL."""
    valores = _leer_columna_excel(context, archivo, columna, fila)
    valores_excel = set(val for _, val in valores)

    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        valores_bd = set(str(row[0]).strip() for row in cursor.fetchall())
    finally:
        cursor.close()

    no_encontrados = valores_excel - valores_bd
    logger.info(
        f"[Excel->BD] Validacion columna {columna} de '{archivo}': "
        f"{len(valores_excel)} valores unicos, {len(no_encontrados)} no encontrados en BD"
    )
    assert not no_encontrados, (
        f"Valores en columna {columna} no encontrados en BD dinamica: {sorted(no_encontrados)}\n"
        f"Consulta: {sql}\n"
        f"Valores disponibles en BD (primeros 20): {sorted(list(valores_bd))[:20]}"
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" tienen formato serie "{patron}"')
def step_validar_formato_serie_excel(context, columna, archivo, fila, patron):
    """Valida que los valores de una columna Excel cumplan con un formato regex.

    Ejemplo de patron: [FB]\\d{3} para series como F001, B002.
    """
    import re
    valores = _leer_columna_excel(context, archivo, columna, fila)
    regex = re.compile(f'^{patron}$')
    errores = []
    for row, val in valores:
        if not regex.match(val):
            errores.append(f'  Fila {row}: "{val}" no cumple el formato {patron}')

    logger.info(
        f"[Excel] Validacion formato columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} con formato incorrecto"
    )
    assert not errores, (
        f"Valores con formato incorrecto en columna {columna} (esperado: {patron}):\n"
        + "\n".join(errores)
    )


def _parse_fecha_excel(valor_str):
    """Intenta parsear una fecha desde string. Soporta dd/mm/yyyy y formatos datetime de openpyxl."""
    from datetime import datetime as dt
    for fmt in ('%d/%m/%Y', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
        try:
            return dt.strptime(valor_str, fmt)
        except ValueError:
            continue
    return None


@then('las fechas en la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" tienen formato valido "dd/mm/yyyy"')
def step_validar_formato_fecha_excel(context, columna, archivo, fila):
    """Valida que las fechas de la columna son validas en formato dd/mm/yyyy."""
    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []
    for row, val in valores:
        if _parse_fecha_excel(val) is None:
            errores.append(f'  Fila {row}: "{val}" no es una fecha valida dd/mm/yyyy')

    logger.info(
        f"[Excel] Validacion fechas columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} invalidos"
    )
    assert not errores, (
        f"Fechas con formato invalido en columna {columna}:\n" + "\n".join(errores)
    )


@then('el mes de las fechas en la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" corresponde al mes de la ventana principal')
def step_validar_mes_fecha_vs_ventana(context, columna, archivo, fila):
    """Valida que el mes de cada fecha corresponde al mes capturado de la ventana principal."""
    assert hasattr(context, 'mes_ventana'), \
        "No se capturo el mes de la ventana. Usa el paso 'capturo el mes de la ventana principal' primero."
    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []
    for row, val in valores:
        fecha = _parse_fecha_excel(val)
        if fecha is None:
            errores.append(f'  Fila {row}: "{val}" no es una fecha valida')
        elif fecha.month != context.mes_ventana:
            errores.append(
                f'  Fila {row}: "{val}" tiene mes {fecha.month:02d}, '
                f'esperado {context.mes_ventana:02d} ({context.mes_ventana_nombre})'
            )

    logger.info(
        f"[Excel] Validacion mes columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} con mes diferente"
    )
    assert not errores, (
        f"Fechas con mes diferente al de la ventana principal ({context.mes_ventana_nombre}):\n"
        + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" no contienen los caracteres:')
def step_validar_caracteres_prohibidos_excel(context, columna, archivo, fila):
    """Valida que los valores de una columna Excel no contengan caracteres prohibidos (definidos en tabla Gherkin)."""
    caracteres_prohibidos = []
    for row in context.table:
        caracteres_prohibidos.append((row['caracter'], row['descripcion']))

    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []
    for fila_num, val in valores:
        for caracter, descripcion in caracteres_prohibidos:
            if caracter in val:
                errores.append(
                    f'  Fila {fila_num}: "{val}" contiene {descripcion} ({caracter})'
                )

    logger.info(
        f"[Excel] Validacion caracteres prohibidos columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} con caracteres invalidos"
    )
    assert not errores, (
        f"Valores con caracteres invalidos en columna {columna}:\n" + "\n".join(errores)
    )


@then('la columna "{col_a}" no es menor a la columna "{col_b}" como fechas en el archivo "{archivo}" desde la fila "{fila}"')
def step_validar_fecha_no_menor(context, col_a, col_b, archivo, fila):
    """Valida que la fecha de col_a no sea menor a la fecha de col_b en cada fila del Excel."""
    import openpyxl
    from datetime import datetime as dt

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        val_a = ws[f'{col_a}{row}'].value
        val_b = ws[f'{col_b}{row}'].value
        if val_a is None or val_b is None:
            continue
        total += 1

        fecha_a = _to_datetime(val_a)
        fecha_b = _to_datetime(val_b)

        if fecha_a is None:
            errores.append(f'  Fila {row}: columna {col_a} "{val_a}" no es una fecha valida')
        elif fecha_b is None:
            errores.append(f'  Fila {row}: columna {col_b} "{val_b}" no es una fecha valida')
        elif fecha_a < fecha_b:
            errores.append(
                f'  Fila {row}: {col_a}={fecha_a.strftime("%d/%m/%Y")} es menor a {col_b}={fecha_b.strftime("%d/%m/%Y")}'
            )

    wb.close()
    print(
        f"[Excel] Validacion {col_a} >= {col_b} en '{archivo}': "
        f"{total} filas, {len(errores)} con error"
    )
    assert not errores, (
        f"Fechas en columna {col_a} menores a columna {col_b}:\n" + "\n".join(errores)
    )


def _to_datetime(valor):
    """Convierte un valor de celda Excel a datetime. Soporta datetime nativo y strings."""
    from datetime import datetime as dt
    if isinstance(valor, dt):
        return valor
    val_str = str(valor).strip()
    return _parse_fecha_excel(val_str)


@then('los valores de la columna "{col_val}" del archivo "{archivo}" desde la fila "{fila}" tienen "{longitud}" caracteres numericos cuando la columna "{col_cond}" vale "{valor_cond}"')
def step_validar_longitud_numerica_condicional(context, col_val, archivo, fila, longitud, col_cond, valor_cond):
    """Valida que col_val tenga exactamente N caracteres numericos, solo en filas donde col_cond == valor_cond."""
    import openpyxl
    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    esperado = int(longitud)
    errores = []
    total_aplican = 0

    for row in range(inicio, ws.max_row + 1):
        cond_val = ws[f'{col_cond}{row}'].value
        if cond_val is None:
            continue
        if str(cond_val).strip() != valor_cond:
            continue

        total_aplican += 1
        cell_val = ws[f'{col_val}{row}'].value
        val = str(cell_val).strip() if cell_val is not None else ''

        if len(val) != esperado:
            errores.append(f'  Fila {row}: "{val}" tiene {len(val)} caracteres (esperado {esperado})')
        elif not val.isdigit():
            errores.append(f'  Fila {row}: "{val}" contiene caracteres no numericos')

    wb.close()
    logger.info(
        f"[Excel] Validacion numerica columna {col_val} (cuando {col_cond}='{valor_cond}') en '{archivo}': "
        f"{total_aplican} filas aplicables, {len(errores)} con error"
    )
    assert not errores, (
        f"Errores en columna {col_val} (cuando {col_cond}='{valor_cond}'):\n" + "\n".join(errores)
    )


@then('la columna "{col_igv}" del archivo "{archivo}" desde la fila "{fila}" es el igv de la columna "{col_base}" segun la consulta "{sql}"')
def step_validar_igv_calculado(context, col_igv, archivo, fila, col_base, sql):
    """Valida que col_igv = col_base * tasa_igv / 100.
    La tasa se obtiene de la BD: prioriza npigv2 sobre npigv si ambas están presentes.
    Tolerancia de 0.01 para diferencias de redondeo.
    """
    import openpyxl
    from decimal import Decimal, ROUND_HALF_UP

    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        row_bd = cursor.fetchone()
    finally:
        cursor.close()

    assert row_bd is not None, f"La consulta no retorno filas: {sql}"
    npigv = row_bd[0]
    npigv2 = row_bd[1] if len(row_bd) > 1 else None
    tasa = Decimal(str(npigv2)) if npigv2 not in (None, '', 0) else Decimal(str(npigv))
    logger.info(f"[IGV] Tasa efectiva: {tasa}% (npigv={npigv}, npigv2={npigv2})")

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        val_base = ws[f'{col_base}{row}'].value
        val_igv = ws[f'{col_igv}{row}'].value
        if val_base is None and val_igv is None:
            continue
        total += 1

        try:
            base = Decimal(str(val_base)).quantize(Decimal('0.01'))
            igv_excel = Decimal(str(val_igv)).quantize(Decimal('0.01'))
        except Exception:
            errores.append(f'  Fila {row}: valor no numerico (base={val_base!r}, igv={val_igv!r})')
            continue

        igv_esperado = (base * tasa / Decimal('100')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        diferencia = abs(igv_excel - igv_esperado)

        if diferencia > Decimal('0.01'):
            errores.append(
                f'  Fila {row}: base={base} * {tasa}% = {igv_esperado}, pero columna {col_igv}={igv_excel} '
                f'(diferencia={diferencia})'
            )

    wb.close()
    logger.info(
        f"[IGV] Validacion columna {col_igv} vs {col_base} en '{archivo}': "
        f"{total} filas, {len(errores)} con error"
    )
    assert not errores, (
        f"Errores de calculo IGV en columna {col_igv} (tasa {tasa}%):\n" + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son uno de los valores permitidos:')
def step_validar_valores_permitidos(context, columna, archivo, fila):
    """Valida que los valores de una columna pertenezcan a un conjunto fijo de valores permitidos.

    La tabla Gherkin debe tener una columna 'valor' con los valores aceptados.
    """
    permitidos = {row['valor'] for row in context.table}
    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []
    for row_num, val in valores:
        if val not in permitidos:
            errores.append(f'  Fila {row_num}: "{val}" no esta en los valores permitidos {sorted(permitidos)}')

    logger.info(
        f"[Excel] Validacion valores permitidos columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} no permitidos"
    )
    assert not errores, (
        f"Valores no permitidos en columna {columna}:\n" + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son uno de los valores permitidos sin distinguir mayusculas:')
def step_validar_valores_permitidos_case_insensitive(context, columna, archivo, fila):
    """Valida que los valores de una columna pertenezcan a un conjunto fijo de valores permitidos,
    sin distinguir entre mayusculas y minusculas.

    La tabla Gherkin debe tener una columna 'valor' con los valores aceptados.
    """
    permitidos = {row['valor'].upper() for row in context.table}
    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []
    for row_num, val in valores:
        if val.upper() not in permitidos:
            errores.append(f'  Fila {row_num}: "{val}" no esta en los valores permitidos {sorted(permitidos)}')

    logger.info(
        f"[Excel] Validacion valores permitidos (case-insensitive) columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} no permitidos"
    )
    assert not errores, (
        f"Valores no permitidos en columna {columna}:\n" + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son obligatorios y uno de los valores permitidos:')
def step_validar_obligatorio_y_valores_permitidos(context, columna, archivo, fila):
    """Valida que los valores de una columna sean no vacios y pertenezcan a un conjunto permitido.

    La tabla Gherkin debe tener una columna 'valor' con los valores aceptados.
    Falla si la celda esta vacia o si el valor no esta en la lista.
    """
    import openpyxl

    permitidos = {row['valor'] for row in context.table}
    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        if all(ws.cell(row=row, column=c).value is None for c in range(1, ws.max_column + 1)):
            continue
        total += 1
        cell_val = ws[f'{columna}{row}'].value
        if cell_val is None or str(cell_val).strip() == '':
            errores.append(f'  Fila {row}: valor vacio (campo obligatorio, valores permitidos: {sorted(permitidos)})')
        elif str(cell_val).strip() not in permitidos:
            errores.append(f'  Fila {row}: "{str(cell_val).strip()}" no esta en los valores permitidos {sorted(permitidos)}')

    wb.close()
    logger.info(
        f"[Excel] Validacion obligatorio+whitelist columna {columna} de '{archivo}': "
        f"{total} filas, {len(errores)} errores"
    )
    assert not errores, (
        f"Errores en columna {columna} (obligatorio, valores: {sorted(permitidos)}):\n"
        + "\n".join(errores)
    )


@then('si la columna "{col_a}" tiene valor la columna "{col_b}" debe estar vacia en el archivo "{archivo}" desde la fila "{fila}"')
def step_validar_exclusion_mutua_columnas(context, col_a, col_b, archivo, fila):
    """Valida que cuando col_a tiene valor, col_b debe estar vacia (son mutuamente excluyentes)."""
    import openpyxl
    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total_aplican = 0

    for row in range(inicio, ws.max_row + 1):
        val_a = ws[f'{col_a}{row}'].value
        if val_a is None or str(val_a).strip() == '':
            continue
        total_aplican += 1
        val_b = ws[f'{col_b}{row}'].value
        if val_b is not None and str(val_b).strip() != '':
            errores.append(
                f'  Fila {row}: columna {col_a}="{str(val_a).strip()}" tiene valor '
                f'pero columna {col_b}="{str(val_b).strip()}" tambien tiene valor (deben ser excluyentes)'
            )

    wb.close()
    logger.info(
        f"[Excel] Validacion exclusion mutua {col_a}/{col_b} en '{archivo}': "
        f"{total_aplican} filas con {col_a} no vacio, {len(errores)} con conflicto"
    )
    assert not errores, (
        f"Columnas {col_a} y {col_b} no deben tener valor simultaneamente:\n" + "\n".join(errores)
    )


@then('las fechas en la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" no tienen mas de 12 meses de diferencia con el mes del modulo')
def step_validar_diferencia_meses_vs_modulo(context, columna, archivo, fila):
    """Valida que las fechas del Excel no superen 12 meses de diferencia respecto al mes del modulo.

    La diferencia se calcula como: (anio_modulo * 12 + mes_modulo) - (anio_doc * 12 + mes_doc).
    Si la diferencia es mayor a 12, la fila falla.

    Ejemplos:
      - doc=17/02/2025, modulo=febrero 2026 → diferencia=12 → OK
      - doc=31/01/2025, modulo=febrero 2026 → diferencia=13 → FALLA
    """
    assert hasattr(context, 'mes_ventana') and hasattr(context, 'anio_ventana'), (
        "No se capturo el mes y año del modulo. "
        "Usa el paso 'capturo el mes y año del modulo' primero."
    )

    valores = _leer_columna_excel(context, archivo, columna, fila)
    mes_modulo = context.mes_ventana
    anio_modulo = context.anio_ventana
    meses_modulo_total = anio_modulo * 12 + mes_modulo

    errores = []
    for row, val in valores:
        fecha = _parse_fecha_excel(val)
        if fecha is None:
            errores.append(f'  Fila {row}: "{val}" no es una fecha valida')
            continue
        meses_doc_total = fecha.year * 12 + fecha.month
        diferencia = meses_modulo_total - meses_doc_total
        if diferencia > 12:
            errores.append(
                f'  Fila {row}: "{val}" tiene {diferencia} meses de diferencia '
                f'con {mes_modulo:02d}/{anio_modulo} (maximo permitido: 12)'
            )

    logger.info(
        f"[Excel] Validacion diferencia de meses columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} con diferencia > 12 meses"
    )
    assert not errores, (
        f"Fechas con mas de 12 meses de diferencia respecto al modulo "
        f"({context.mes_ventana_nombre} {anio_modulo}):\n" + "\n".join(errores)
    )


@then('las fechas en la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" no pertenecen a periodos contables cerrados segun la tabla "{tabla}"')
def step_validar_fechas_no_en_periodo_cerrado(context, columna, archivo, fila, tabla):
    """Valida que ninguna fecha de la columna pertenezca a un periodo contable cerrado.

    Requiere context.anio_ventana (capturado con 'capturo el mes y año del modulo').

    Logica:
      - Consulta {tabla} WHERE cper = '{anio}' para obtener el estado de cierre de cada mes.
      - El estado de cierre del mes M se lee en la columna nfin_cierre{M}
        (nfin_cierre1=enero, ..., nfin_cierre12=diciembre).
      - Falla si alguna fecha tiene nfin_cierre{mes} = 1 (periodo cerrado).
    """
    assert hasattr(context, 'anio_ventana'), (
        "No se capturo el año del modulo. "
        "Usa el paso 'capturo el mes y año del modulo' primero."
    )

    anio = str(context.anio_ventana)

    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(f'SELECT * FROM {tabla} WHERE cper = %s', (anio,))
        row_bd = cursor.fetchone()
        columnas_bd = [desc[0].lower() for desc in cursor.description]
    finally:
        cursor.close()

    assert row_bd is not None, (
        f"No se encontro registro en '{tabla}' para el año {anio}"
    )
    estado_periodo = dict(zip(columnas_bd, row_bd))

    valores = _leer_columna_excel(context, archivo, columna, fila)
    errores = []

    for row_num, val in valores:
        fecha = _parse_fecha_excel(val)
        if fecha is None:
            errores.append(f'  Fila {row_num}: "{val}" no es una fecha valida')
            continue

        if str(fecha.year) != anio:
            continue  # Solo validar fechas del año activo

        col_cierre = f'nfin_cierre{fecha.month}'
        if col_cierre not in estado_periodo:
            errores.append(
                f'  Fila {row_num}: columna "{col_cierre}" no encontrada en {tabla}'
            )
            continue

        if estado_periodo[col_cierre] == 1:
            errores.append(
                f'  Fila {row_num}: "{val}" pertenece al mes {_MESES_ES[fecha.month - 1].upper()} {anio} '
                f'que esta CERRADO ({col_cierre}=1)'
            )

    logger.info(
        f"[Excel->BD] Validacion periodos cerrados columna {columna} de '{archivo}' "
        f"(año {anio}): {len(valores)} fechas, {len(errores)} en periodos cerrados"
    )
    assert not errores, (
        f"Fechas en periodos contables cerrados en columna {columna} de '{archivo}':\n"
        + "\n".join(errores)
    )


@then('el mes y año de las fechas en la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" corresponden al periodo activo del modulo')
def step_validar_fecha_periodo_activo_modulo(context, columna, archivo, fila):
    """Valida que cada fecha coincida exactamente con el mes y año del periodo activo del modulo (capturado por OCR).

    Ejemplo: si el modulo esta en FEBRERO 2026, solo se aceptan fechas con mes=2 y año=2026.
    """
    assert hasattr(context, 'mes_ventana') and hasattr(context, 'anio_ventana'), (
        "No se capturo el mes y año del modulo. "
        "Usa el paso 'capturo el mes y año del modulo' primero."
    )

    valores = _leer_columna_excel(context, archivo, columna, fila)
    mes_modulo = context.mes_ventana
    anio_modulo = context.anio_ventana
    errores = []

    for row, val in valores:
        fecha = _parse_fecha_excel(val)
        if fecha is None:
            errores.append(f'  Fila {row}: "{val}" no es una fecha valida')
            continue
        if fecha.month != mes_modulo or fecha.year != anio_modulo:
            errores.append(
                f'  Fila {row}: "{val}" tiene periodo {fecha.month:02d}/{fecha.year}, '
                f'esperado {mes_modulo:02d}/{anio_modulo} ({context.mes_ventana_nombre} {anio_modulo})'
            )

    logger.info(
        f"[Excel] Validacion periodo activo columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} fuera del periodo {mes_modulo:02d}/{anio_modulo}"
    )
    assert not errores, (
        f"Fechas fuera del periodo activo del modulo "
        f"({context.mes_ventana_nombre} {anio_modulo}):\n" + "\n".join(errores)
    )


@then('cuando la columna "{col_c1}" vale "{val_c1}" y la columna "{col_c2}" vale "{val_c2}" en el archivo "{archivo}" desde la fila "{fila}" las columnas "{cols_req}" tienen valor y la columna "{col_menor}" es menor a la columna "{col_mayor}"')
def step_validar_percepcion_condicional(context, col_c1, val_c1, col_c2, val_c2, archivo, fila, cols_req, col_menor, col_mayor):
    """Valida que cuando col_c1==val_c1 y col_c2==val_c2:
    - Las columnas listadas en cols_req (separadas por coma) deben tener valor.
    - col_menor debe ser estrictamente menor a col_mayor (comparacion numerica).
    Filas que no cumplan ambas condiciones son ignoradas.
    """
    import openpyxl
    from decimal import Decimal

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    requeridas = [c.strip() for c in cols_req.split(',')]
    errores = []
    total_aplican = 0

    for row in range(inicio, ws.max_row + 1):
        v1 = ws[f'{col_c1}{row}'].value
        v2 = ws[f'{col_c2}{row}'].value
        if v1 is None or v2 is None:
            continue
        if str(v1).strip() != val_c1 or str(v2).strip() != val_c2:
            continue

        total_aplican += 1

        # Verificar que todas las columnas requeridas tengan valor
        for col in requeridas:
            val = ws[f'{col}{row}'].value
            if val is None or str(val).strip() == '':
                errores.append(
                    f'  Fila {row}: columna {col} debe tener valor '
                    f'(cuando {col_c1}="{val_c1}" y {col_c2}="{val_c2}")'
                )

        # Verificar que col_menor < col_mayor
        val_men = ws[f'{col_menor}{row}'].value
        val_may = ws[f'{col_mayor}{row}'].value
        if val_men is not None and val_may is not None:
            try:
                if Decimal(str(val_men)) >= Decimal(str(val_may)):
                    errores.append(
                        f'  Fila {row}: {col_menor}={val_men} debe ser menor a {col_mayor}={val_may}'
                    )
            except Exception:
                errores.append(
                    f'  Fila {row}: valores no numericos al comparar {col_menor}={val_men!r} y {col_mayor}={val_may!r}'
                )

    wb.close()
    logger.info(
        f"[Excel] Validacion percepcion (cuando {col_c1}={val_c1}, {col_c2}={val_c2}) en '{archivo}': "
        f"{total_aplican} filas aplicables, {len(errores)} errores"
    )
    assert not errores, (
        f"Errores de validacion percepcion en '{archivo}':\n" + "\n".join(errores)
    )


@then('cuando la columna "{col_cond}" vale "{val_cond}" la columna "{col_req}" debe tener valor en el archivo "{archivo}" desde la fila "{fila}"')
def step_validar_presencia_condicional(context, col_cond, val_cond, col_req, archivo, fila):
    """Valida que col_req tenga valor en todas las filas donde col_cond == val_cond."""
    import openpyxl
    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total_aplican = 0

    for row in range(inicio, ws.max_row + 1):
        val_c = ws[f'{col_cond}{row}'].value
        if val_c is None or str(val_c).strip().upper() != val_cond.upper():
            continue
        total_aplican += 1
        val_r = ws[f'{col_req}{row}'].value
        if val_r is None or str(val_r).strip() == '':
            errores.append(
                f'  Fila {row}: columna {col_req} debe tener valor '
                f'cuando {col_cond}="{val_cond}"'
            )

    wb.close()
    logger.info(
        f"[Excel] Validacion presencia condicional {col_req} (cuando {col_cond}={val_cond}) en '{archivo}': "
        f"{total_aplican} filas aplicables, {len(errores)} sin valor"
    )
    assert not errores, (
        f"Columna {col_req} sin valor cuando {col_cond}=\"{val_cond}\" en '{archivo}':\n"
        + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son numericos no vacios con formato "{precision},{escala}"')
def step_validar_numerico_precision_escala(context, columna, archivo, fila, precision, escala):
    """Valida que los valores de una columna sean numericos, no vacios y respeten precision,escala.

    - precision: maximo de digitos significativos totales
    - escala: maximo de decimales permitidos
    - Valores enteros son validos
    - Celdas vacias fallan
    """
    import openpyxl
    from decimal import Decimal, InvalidOperation

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    max_precision = int(precision)
    max_escala = int(escala)
    errores = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        cell_val = ws[f'{columna}{row}'].value

        # Saltar filas completamente vacias (sin datos en toda la fila)
        if all(ws.cell(row=row, column=c).value is None for c in range(1, ws.max_column + 1)):
            continue
        total += 1

        # Verificar vacio en la columna objetivo
        if cell_val is None or str(cell_val).strip() == '':
            errores.append(f'  Fila {row}: valor vacio (campo requerido)')
            continue

        # Normalizar floats para evitar imprecision de punto flotante
        if isinstance(cell_val, float):
            val_str = f'{cell_val:.{max_escala}f}'.rstrip('0').rstrip('.')
            val_str = val_str or '0'
        else:
            val_str = str(cell_val).strip()

        # Verificar que es numerico
        try:
            d = Decimal(val_str)
        except InvalidOperation:
            errores.append(f'  Fila {row}: "{cell_val}" no es un valor numerico')
            continue

        # Verificar escala (cantidad de decimales)
        sign, digits, exponent = d.as_tuple()
        decimales = max(0, -exponent)
        if decimales > max_escala:
            errores.append(
                f'  Fila {row}: "{cell_val}" tiene {decimales} decimales (maximo permitido: {max_escala})'
            )
            continue

        # Verificar precision (digitos significativos totales)
        n_digits = len(digits)
        if n_digits > max_precision:
            errores.append(
                f'  Fila {row}: "{cell_val}" supera la precision maxima de {max_precision} digitos'
            )

    wb.close()
    logger.info(
        f"[Excel] Validacion numerica ({precision},{escala}) columna {columna} de '{archivo}': "
        f"{total} filas, {len(errores)} errores"
    )
    assert not errores, (
        f"Errores de formato numerico ({precision},{escala}) en columna {columna} de '{archivo}':\n"
        + "\n".join(errores)
    )


@then('cuando la columna "{col_cond}" vale "{val_cond}" el bloque de referencia fecha "{col_fecha}" documento "{col_doc}" serie "{col_serie}" numero "{col_num}" es valido en el archivo "{archivo}" desde la fila "{fila}"')
def step_validar_bloque_referencia_condicional(context, col_cond, val_cond, col_fecha, col_doc, col_serie, col_num, archivo, fila):
    """Valida el bloque de referencia de comprobante cuando col_cond == val_cond.

    Para cada fila donde col_cond == val_cond verifica:
      - col_fecha : no vacio y fecha valida dd/mm/yyyy
      - col_doc   : no vacio y exactamente 2 caracteres
      - col_serie : no vacio y maximo 6 caracteres
      - col_num   : no vacio y maximo 13 caracteres
    """
    import openpyxl

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total_aplican = 0

    for row in range(inicio, ws.max_row + 1):
        val_c = ws[f'{col_cond}{row}'].value
        if val_c is None or str(val_c).strip() != val_cond.strip():
            continue
        total_aplican += 1

        def _get(col):
            v = ws[f'{col}{row}'].value
            return str(v).strip() if v is not None else ''

        # col_fecha: no vacio y fecha dd/mm/yyyy valida
        v_fecha = _get(col_fecha)
        if not v_fecha:
            errores.append(f'  Fila {row}: {col_fecha} (freffec) vacio')
        elif _parse_fecha_excel(v_fecha) is None:
            errores.append(f'  Fila {row}: {col_fecha} (freffec) "{v_fecha}" no es fecha valida dd/mm/yyyy')

        # col_doc: no vacio y exactamente 2 caracteres
        v_doc = _get(col_doc)
        if not v_doc:
            errores.append(f'  Fila {row}: {col_doc} (crefdoc) vacio')
        elif len(v_doc) != 2:
            errores.append(f'  Fila {row}: {col_doc} (crefdoc) "{v_doc}" debe tener exactamente 2 caracteres (tiene {len(v_doc)})')

        # col_serie: no vacio y maximo 6 caracteres
        v_serie = _get(col_serie)
        if not v_serie:
            errores.append(f'  Fila {row}: {col_serie} (crefser) vacio')
        elif len(v_serie) > 6:
            errores.append(f'  Fila {row}: {col_serie} (crefser) "{v_serie}" supera 6 caracteres (tiene {len(v_serie)})')

        # col_num: no vacio y maximo 13 caracteres
        v_num = _get(col_num)
        if not v_num:
            errores.append(f'  Fila {row}: {col_num} (crefnum) vacio')
        elif len(v_num) > 13:
            errores.append(f'  Fila {row}: {col_num} (crefnum) "{v_num}" supera 13 caracteres (tiene {len(v_num)})')

    wb.close()
    logger.info(
        f"[Excel] Validacion bloque referencia (cuando {col_cond}={val_cond}) en '{archivo}': "
        f"{total_aplican} filas aplicables, {len(errores)} errores"
    )
    assert not errores, (
        f"Errores en bloque de referencia (cuando {col_cond}=\"{val_cond}\") en '{archivo}':\n"
        + "\n".join(errores)
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" son iguales a alguno de los campos de la consulta "{sql}"')
def step_validar_valor_igual_a_campo_bd(context, columna, archivo, fila, sql):
    """Valida que cada valor no vacio de la columna coincida con alguno de los campos
    retornados por la consulta (que debe devolver exactamente una fila).

    Los valores de todas las columnas de esa fila forman el conjunto de valores validos.
    La comparacion es numerica (Decimal) para evitar falsos positivos por formato.
    Celdas vacias se omiten (campo considerado opcional).
    """
    import openpyxl
    from decimal import Decimal, InvalidOperation

    conn = _obtener_conn(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        row_bd = cursor.fetchone()
    finally:
        cursor.close()

    assert row_bd is not None, f"La consulta no retorno filas: {sql}"

    valores_validos = set()
    for val in row_bd:
        if val is not None and str(val).strip() != '':
            try:
                valores_validos.add(Decimal(str(val)).normalize())
            except InvalidOperation:
                valores_validos.add(str(val).strip())

    logger.info(f"[Excel->BD] Valores validos del query para columna {columna}: {sorted(str(v) for v in valores_validos)}")

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        if all(ws.cell(row=row, column=c).value is None for c in range(1, ws.max_column + 1)):
            continue

        cell_val = ws[f'{columna}{row}'].value
        if cell_val is None or str(cell_val).strip() == '':
            continue

        total += 1
        try:
            val_decimal = Decimal(str(cell_val)).normalize()
            if val_decimal not in valores_validos:
                errores.append(
                    f'  Fila {row}: {cell_val!r} no es un valor valido '
                    f'(permitidos: {sorted(str(v) for v in valores_validos)})'
                )
        except InvalidOperation:
            errores.append(f'  Fila {row}: {cell_val!r} no es un valor numerico valido')

    wb.close()
    logger.info(
        f"[Excel->BD] Validacion columna {columna} de '{archivo}': "
        f"{total} filas con valor, {len(errores)} con error"
    )
    assert not errores, (
        f"Errores en columna {columna} (debe coincidir con alguno de los campos de la consulta):\n"
        + "\n".join(errores)
        + f"\nConsulta: {sql}"
        + f"\nValores validos: {sorted(str(v) for v in valores_validos)}"
    )


@then('los valores de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" no superan los "{longitud}" caracteres')
def step_validar_no_supera_longitud(context, columna, archivo, fila, longitud):
    """Valida que ningun valor de la columna supere N caracteres. Falla si alguno los excede."""
    valores = _leer_columna_excel(context, archivo, columna, fila)
    maximo = int(longitud)
    errores = [(row, val) for row, val in valores if len(val) > maximo]
    logger.info(
        f"[Excel] Validacion no supera {maximo} chars columna {columna} de '{archivo}': "
        f"{len(valores)} valores, {len(errores)} superan el limite"
    )
    assert not errores, (
        f"Valores en columna {columna} que superan {maximo} caracteres en '{archivo}':\n"
        + "\n".join(f'  Fila {row}: "{val}" tiene {len(val)} caracteres' for row, val in errores)
    )


@then('en el archivo "{archivo}" desde la fila "{fila}" ningun valor de la columna "{col_grupo}" tiene mas de un valor distinto en la columna "{col_val}"')
def step_validar_ningun_grupo_con_multiples_valores(context, archivo, fila, col_grupo, col_val):
    """Valida que cada valor de col_grupo tenga un unico valor en col_val. Falla si hay mas de uno."""
    import openpyxl
    from collections import defaultdict

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    grupos = defaultdict(set)

    for row in range(inicio, ws.max_row + 1):
        v_grupo = ws[f'{col_grupo}{row}'].value
        v_val = ws[f'{col_val}{row}'].value
        if v_grupo is None or v_val is None:
            continue
        grupos[str(v_grupo).strip()].add(str(v_val).strip())

    wb.close()
    multiples = {k: sorted(v) for k, v in grupos.items() if len(v) > 1}
    logger.info(
        f"[Excel] Validacion unicidad {col_val} por {col_grupo} en '{archivo}': "
        f"{len(grupos)} grupos, {len(multiples)} con mas de un valor distinto"
    )
    assert not multiples, (
        f"Valores de columna {col_grupo} con mas de una {col_val} en '{archivo}':\n"
        + "\n".join(f'  {col_grupo}={k}: {col_val}={v}' for k, v in multiples.items())
    )


@then('al menos un valor de la columna "{columna}" del archivo "{archivo}" desde la fila "{fila}" esta vacio')
def step_verificar_al_menos_uno_vacio(context, columna, archivo, fila):
    """Verifica que al menos una celda de la columna este vacia en filas con datos.

    Util para confirmar que el archivo de prueba tiene el campo nasiento vacio.
    """
    import openpyxl

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    vacios = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        if all(ws.cell(row=row, column=c).value is None for c in range(1, ws.max_column + 1)):
            continue
        total += 1
        val = ws[f'{columna}{row}'].value
        if val is None or str(val).strip() == '':
            vacios.append(row)

    wb.close()
    logger.info(
        f"[Excel] Verificacion al menos uno vacio columna {columna} de '{archivo}': "
        f"{total} filas de datos, {len(vacios)} con celda vacia"
    )
    assert vacios, (
        f"Ninguna celda vacia encontrada en columna {columna} de '{archivo}'. "
        f"Filas de datos procesadas: {total}"
    )


@then('en el archivo "{archivo}" desde la fila "{fila}" las columnas "{col_debe}" y "{col_haber}" no pueden ser ambas iguales a cero')
def step_validar_debe_haber_no_cero(context, archivo, fila, col_debe, col_haber):
    """Valida que la suma ndebe + nhaber sea mayor que cero en cada fila.

    Una fila donde ambas columnas valen 0 (o None) es una inconsistencia contable:
    el asiento no tiene movimiento economico.
    Filas completamente vacias se omiten.
    """
    import openpyxl
    from decimal import Decimal, InvalidOperation

    feature_dir = os.path.dirname(os.path.abspath(context.feature.filename))
    ruta = os.path.join(feature_dir, archivo)
    assert os.path.isfile(ruta), f"Archivo no encontrado: {ruta}"

    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    inicio = int(fila)
    errores = []
    total = 0

    for row in range(inicio, ws.max_row + 1):
        if all(ws.cell(row=row, column=c).value is None for c in range(1, ws.max_column + 1)):
            continue
        total += 1

        val_debe = ws[f'{col_debe}{row}'].value
        val_haber = ws[f'{col_haber}{row}'].value

        try:
            debe = Decimal(str(val_debe)) if val_debe is not None else Decimal('0')
            haber = Decimal(str(val_haber)) if val_haber is not None else Decimal('0')
        except InvalidOperation:
            errores.append(
                f'  Fila {row}: valores no numericos (col {col_debe}={val_debe!r}, col {col_haber}={val_haber!r})'
            )
            continue

        if debe + haber == Decimal('0'):
            errores.append(
                f'  Fila {row}: {col_debe}={debe} y {col_haber}={haber} — la suma no puede ser 0'
            )

    wb.close()
    logger.info(
        f"[Excel] Validacion debe+haber>0 columnas {col_debe}/{col_haber} de '{archivo}': "
        f"{total} filas, {len(errores)} con error"
    )
    assert not errores, (
        f"Filas con {col_debe}+{col_haber}=0 en '{archivo}' (inconsistencia contable):\n"
        + "\n".join(errores)
    )
