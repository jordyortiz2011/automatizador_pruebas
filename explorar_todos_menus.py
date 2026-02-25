"""
Explorador Completo de Menús - Contable Contador SQL 2026
Descubre automáticamente las opciones de cada menú usando OCR.
"""

import sys
import time
import os
from datetime import datetime

try:
    import win32gui
    import win32con
    import win32api
    import pyautogui
    from PIL import Image
    import easyocr
except ImportError as e:
    print(f"Error: {e}")
    print("Instala: pip install pywin32 pyautogui Pillow easyocr")
    sys.exit(1)

pyautogui.FAILSAFE = False

# Configuración para explorar ventanas de opciones
EXPLORAR_VENTANAS = False  # Cambiar a False para solo explorar menús

# Opciones que requieren cerrar con botón "Cerrar" (no responden a Escape)
# Formato: lista de patrones a buscar en el nombre de la opción (case insensitive)
OPCIONES_CERRAR_CON_BOTON = [
    # Reportes Sunat > Renta Anual > Casillas
    "casilla 361", "casilla 362", "casilla 364", "casilla 365", "casilla 367",
    "casilla 404", "casilla 405", "casilla 407", "casilla 408",
]

# Opciones que muestran diálogo de Atención y hay que presionar "No" y luego saltar
OPCIONES_DIALOGO_NO = [
    "actualizar datos generales",
]

# Opciones que se deben SALTAR (no explorar) porque tardan mucho o causan problemas
OPCIONES_SALTAR = [
    "verificar estructuras bd",
    "verificar estructuras",
    "casilla 361", "casilla 362", "casilla 364", "casilla 365", "casilla 367",
    "casilla 404", "casilla 405", "casilla 407", "casilla 408",
]

# Opciones que SIEMPRE tienen submenú (forzar exploración aunque no se detecte flecha)
# Estas opciones abren una ventana con listado al presionar Enter
# NOTA: Solo se exploran si EXPLORAR_VENTANAS = True
OPCIONES_CON_SUBMENU_FORZADO = [
    "libros tributarios",
    "resolución 234",
    "resolucion 234",
    "libros electr",  # Libros Electrónicos - abre ventana con panel lateral
]

# Opciones de submenú que tienen sub-submenú pero OCR no detecta la flecha
# Estas se fuerzan a explorar como submenú normal (con Right arrow)
SUBOPCIONES_CON_SUBSUBMENU_FORZADO = [
    "ecpn tributario",
    "ecpn niif",
    "estados financieros tributarios",
    "estados financieros niif",
]


def tiene_subsubmenu_forzado(nombre_opcion):
    """Verifica si la subopción tiene sub-submenú conocido que debe explorarse."""
    if not nombre_opcion:
        return False
    nombre_lower = nombre_opcion.lower()
    nombre_lower = nombre_lower.replace('ó', 'o').replace('í', 'i').replace('á', 'a').replace('é', 'e').replace('ú', 'u')
    for patron in SUBOPCIONES_CON_SUBSUBMENU_FORZADO:
        patron_norm = patron.replace('ó', 'o').replace('í', 'i').replace('á', 'a').replace('é', 'e').replace('ú', 'u')
        if patron_norm in nombre_lower:
            print(f"    [DEBUG] Sub-submenú forzado detectado: '{nombre_opcion}'")
            return True
    return False


def tiene_submenu_forzado(nombre_opcion):
    """Verifica si la opción tiene submenú conocido que debe explorarse."""
    if not nombre_opcion:
        return False
    nombre_lower = nombre_opcion.lower()
    # Normalizar caracteres especiales
    nombre_lower = nombre_lower.replace('ó', 'o').replace('í', 'i').replace('á', 'a').replace('é', 'e').replace('ú', 'u')
    for patron in OPCIONES_CON_SUBMENU_FORZADO:
        patron_norm = patron.replace('ó', 'o').replace('í', 'i').replace('á', 'a').replace('é', 'e').replace('ú', 'u')
        if patron_norm in nombre_lower:
            print(f"    [DEBUG] Submenú forzado detectado: '{nombre_opcion}'")
            return True
    return False


def requiere_cerrar_con_boton(nombre_opcion):
    """Verifica si la opción requiere cerrarse con botón Cerrar."""
    if not nombre_opcion:
        return False
    nombre_lower = nombre_opcion.lower()
    for patron in OPCIONES_CERRAR_CON_BOTON:
        if patron in nombre_lower:
            return True
    return False


def requiere_dialogo_no(nombre_opcion):
    """Verifica si la opción muestra diálogo de Atención donde hay que presionar No."""
    if not nombre_opcion:
        return False
    nombre_lower = nombre_opcion.lower()
    for patron in OPCIONES_DIALOGO_NO:
        if patron in nombre_lower:
            return True
    return False


def debe_saltar_opcion(nombre_opcion):
    """Verifica si la opción debe saltarse (no explorar)."""
    if not nombre_opcion:
        return False
    nombre_lower = nombre_opcion.lower()
    for patron in OPCIONES_SALTAR:
        if patron in nombre_lower:
            return True
    return False


def es_ventana_pantalla_completa(hwnd_ventana):
    """Detecta si la ventana ocupa la pantalla completa o casi completa."""
    try:
        rect = win32gui.GetWindowRect(hwnd_ventana)
        x, y, x2, y2 = rect
        width = x2 - x
        height = y2 - y

        # Obtener tamaño de pantalla
        screen_width = pyautogui.size()[0]
        screen_height = pyautogui.size()[1]

        # Si la ventana ocupa más del 80% de la pantalla, es pantalla completa
        ratio_width = width / screen_width
        ratio_height = height / screen_height

        return ratio_width > 0.8 and ratio_height > 0.8
    except:
        return False


def expandir_panel_lateral(hwnd_ventana):
    """Expande el panel lateral izquierdo arrastrando el borde hacia la derecha."""
    try:
        rect = win32gui.GetWindowRect(hwnd_ventana)
        x, y, x2, y2 = rect
        width = x2 - x
        height = y2 - y

        print(f"      === EXPANDIENDO PANEL LATERAL ===")
        print(f"      Ventana en: ({x}, {y}) - tamaño: {width}x{height}")

        # El borde del panel está aproximadamente a 215 pixels desde el inicio de la ventana
        borde_x = x + 215
        borde_y = y + int(height / 2)

        print(f"      Paso 1: Moviendo mouse a ({borde_x}, {borde_y})...")
        pyautogui.moveTo(borde_x, borde_y)
        time.sleep(2.0)  # Esperar más para que el usuario vea

        print(f"      Paso 2: Presionando botón izquierdo...")
        pyautogui.mouseDown(button='left')
        time.sleep(1.0)

        destino_x = borde_x + 350
        print(f"      Paso 3: Arrastrando a ({destino_x}, {borde_y})...")
        pyautogui.moveTo(destino_x, borde_y, duration=2.0)
        time.sleep(1.0)

        print(f"      Paso 4: Soltando botón...")
        pyautogui.mouseUp(button='left')
        time.sleep(2.0)

        # Hacer clic dentro del panel para darle foco
        panel_centro_x = x + 250
        panel_centro_y = y + int(height / 2)
        print(f"      Paso 5: Clic en panel ({panel_centro_x}, {panel_centro_y})...")
        pyautogui.click(panel_centro_x, panel_centro_y)
        time.sleep(1.0)

        # Usar teclas Home para ir al inicio horizontal
        print(f"      Paso 6: Presionando Home para scroll horizontal...")
        pyautogui.press('home')
        time.sleep(1.0)

        print(f"      === PANEL EXPANDIDO ===")
        return True
    except Exception as e:
        print(f"      Error expandiendo panel: {e}")
        import traceback
        traceback.print_exc()
        return False


def extraer_arbol_lateral_izquierdo(hwnd_ventana, reader):
    """Extrae las opciones del árbol lateral izquierdo de una ventana de pantalla completa."""
    import numpy as np

    arbol_opciones = []

    try:
        # Primero expandir el panel lateral
        expandir_panel_lateral(hwnd_ventana)

        rect = win32gui.GetWindowRect(hwnd_ventana)
        x, y, x2, y2 = rect
        width = x2 - x
        height = y2 - y

        # Hacer scroll hacia arriba en el árbol para empezar desde el inicio
        panel_x = x + 200
        panel_y = y + int(height / 2)
        pyautogui.click(panel_x, panel_y)  # Clic para dar foco al panel
        time.sleep(0.3)

        # Scroll hacia arriba para ir al inicio del árbol
        pyautogui.scroll(10)  # Scroll arriba
        time.sleep(0.3)

        # Capturar la zona izquierda (ahora más grande: 500-600 pixels después de expandir)
        ancho_arbol = min(600, int(width * 0.5))
        alto_arbol = height - 100  # Excluir barra de título y pie

        img_arbol = pyautogui.screenshot(region=(x + 5, y + 60, ancho_arbol, alto_arbol))

        # Guardar imagen del árbol para debug
        img_arbol.save("screenshots_menus/arbol_lateral_debug.png")
        print(f"      Imagen del árbol guardada en arbol_lateral_debug.png")

        img_array = np.array(img_arbol)

        # OCR del árbol
        resultados = reader.readtext(img_array, detail=1, paragraph=False)

        # Recolectar textos con sus posiciones Y para ordenar
        textos_con_y = []
        for resultado in resultados:
            bbox = resultado[0]
            texto = resultado[1].strip()
            confianza = resultado[2]

            if len(texto) < 2 or confianza < 0.4:
                continue

            y_centro = (bbox[0][1] + bbox[2][1]) / 2
            x_inicio = bbox[0][0]

            textos_con_y.append({
                'texto': texto,
                'y': y_centro,
                'x': x_inicio,
                'nivel': 0  # Se calculará basado en indentación
            })

        # Ordenar por Y (de arriba a abajo)
        textos_con_y.sort(key=lambda t: t['y'])

        # Calcular nivel de indentación basado en X
        if textos_con_y:
            x_min = min(t['x'] for t in textos_con_y)
            for t in textos_con_y:
                # Cada 20 pixels de indentación = 1 nivel
                t['nivel'] = int((t['x'] - x_min) / 20)
                arbol_opciones.append({
                    'texto': t['texto'],
                    'nivel': t['nivel']
                })

        print(f"      Árbol lateral detectado: {len(arbol_opciones)} opciones")

    except Exception as e:
        print(f"      Error extrayendo árbol lateral: {e}")

    return arbol_opciones


def cerrar_ventana_con_boton_cerrar(hwnd_principal):
    """Cierra la ventana actual de casilla con múltiples intentos."""
    try:
        hwnd_activa = win32gui.GetForegroundWindow()
        if hwnd_activa == hwnd_principal:
            return True

        # Obtener coordenadas de la ventana activa
        rect = win32gui.GetWindowRect(hwnd_activa)
        x, y, x2, y2 = rect
        width = x2 - x
        height = y2 - y

        print(f"      Cerrando ventana de casilla (tamaño: {width}x{height})...")

        # Método 0: Enviar mensaje WM_CLOSE directamente a la ventana
        try:
            win32gui.PostMessage(hwnd_activa, win32con.WM_CLOSE, 0, 0)
            time.sleep(0.8)
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd_principal:
                print(f"      Cerrada con WM_CLOSE")
                return True
        except:
            pass

        # Método 1: Escape múltiples veces
        for intento in range(5):
            pyautogui.press('escape')
            time.sleep(0.3)

            try:
                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual == hwnd_principal:
                    print(f"      Cerrada con Escape (intento {intento + 1})")
                    return True
            except:
                pass

        # Método 2: Alt+F4
        pyautogui.hotkey('alt', 'F4')
        time.sleep(0.5)

        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd_principal:
                print(f"      Cerrada con Alt+F4")
                return True
        except:
            pass

        # Método 3: Clic en X de la barra de título (varias posiciones)
        posiciones_x = [
            (x + width - 15, y + 15),   # Esquina superior derecha
            (x + width - 20, y + 12),
            (x + width - 25, y + 18),
            (x + width - 10, y + 10),
        ]

        for pos_x, pos_y in posiciones_x:
            pyautogui.click(pos_x, pos_y)
            time.sleep(0.4)

            try:
                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual == hwnd_principal:
                    print(f"      Cerrada con clic en X")
                    return True
            except:
                pass

        # Método 4: Clic en botón Cerrar (zona inferior)
        posiciones_boton = [
            (x + width - 60, y + height - 30),
            (x + width - 80, y + height - 35),
            (x + width - 100, y + height - 40),
            (x + int(width * 0.85), y + height - 35),
            (x + int(width * 0.75), y + height - 35),
            (x + int(width * 0.5), y + height - 35),  # Centro abajo
        ]

        for pos_x, pos_y in posiciones_boton:
            pyautogui.click(pos_x, pos_y)
            time.sleep(0.4)

            try:
                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual == hwnd_principal:
                    print(f"      Cerrada con clic en botón")
                    return True
            except:
                pass

        # Método 5: Tab + Enter
        for tabs in range(1, 15):
            pyautogui.press('tab')
            time.sleep(0.1)
            pyautogui.press('enter')
            time.sleep(0.3)

            try:
                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual == hwnd_principal:
                    print(f"      Cerrada con Tab+Enter ({tabs} tabs)")
                    return True
            except:
                pass

        # Método 6: Destruir ventana forzadamente
        try:
            hwnd_activa = win32gui.GetForegroundWindow()
            if hwnd_activa != hwnd_principal:
                win32gui.DestroyWindow(hwnd_activa)
                time.sleep(0.5)
                print(f"      Cerrada con DestroyWindow")
                return True
        except:
            pass

        print(f"      ADVERTENCIA: No se pudo cerrar la ventana")
        return False

    except Exception as e:
        print(f"      Error cerrando ventana: {e}")
        return False


def presionar_boton_no_en_dialogo(hwnd_principal):
    """Presiona el botón No en un diálogo de Atención."""
    try:
        # Esperar hasta 2 segundos a que aparezca el diálogo
        for _ in range(4):
            time.sleep(0.5)
            hwnd_activa = win32gui.GetForegroundWindow()
            if hwnd_activa != hwnd_principal:
                break

        if hwnd_activa == hwnd_principal:
            print(f"      No se detectó diálogo de Atención")
            return True

        print(f"      Diálogo detectado, presionando No...")

        # Obtener coordenadas de la ventana del diálogo
        rect = win32gui.GetWindowRect(hwnd_activa)
        x, y, x2, y2 = rect
        width = x2 - x
        height = y2 - y

        # En diálogos de Atención, el botón "No" suele estar a la derecha del "Sí"
        # Típicamente en el centro-derecha de la parte inferior
        boton_no_x = x + int(width * 0.6)  # 60% desde la izquierda
        boton_no_y = y + height - 40  # 40 pixels desde abajo

        pyautogui.click(boton_no_x, boton_no_y)
        time.sleep(0.5)

        # Verificar si se cerró
        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd_principal:
                return True
        except:
            pass

        # Método alternativo: presionar tecla 'N' para No
        pyautogui.press('n')
        time.sleep(0.3)

        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd_principal:
                return True
        except:
            pass

        # Método alternativo: Tab hasta No y Enter
        pyautogui.press('tab')
        time.sleep(0.1)
        pyautogui.press('enter')
        time.sleep(0.3)

        return True
    except Exception as e:
        print(f"      Error presionando No: {e}")
        return False


# Configuración de menús (nombre y método de acceso)
MENUS_CONFIG = [
    {"nombre": "Archivos", "tecla": "a", "explorar_submenus": True},
    {"nombre": "Proceso", "tecla": "p", "explorar_submenus": True},
    {"nombre": "Gestion_Financiera", "nav_pasos": 2, "explorar_submenus": True},
    {"nombre": "Gestion_Contable", "nav_pasos": 3, "explorar_submenus": True},
    {"nombre": "Reportes_Sunat", "tecla": "r", "explorar_submenus": True},
    {"nombre": "Utilitarios", "tecla": "u", "explorar_submenus": True},
    {"nombre": "Ayuda", "nav_pasos": 6},
]

# Inicializar OCR (se hace una sola vez)
print("Inicializando OCR (esto puede tardar la primera vez)...")
ocr_reader = None


def inicializar_ocr():
    """Inicializa el lector OCR."""
    global ocr_reader
    if ocr_reader is None:
        ocr_reader = easyocr.Reader(['es', 'en'], gpu=False, verbose=False)
    return ocr_reader


def encontrar_ventana():
    """Encuentra la ventana de Contable Contador SQL."""
    resultado = [None, None]

    def callback(hwnd, _):
        titulo = win32gui.GetWindowText(hwnd)
        if "Contable Contador SQL" in titulo:
            resultado[0] = hwnd
            resultado[1] = titulo
        return True

    win32gui.EnumWindows(callback, None)
    return resultado[0], resultado[1]


def activar_ventana(hwnd):
    """Activa y da foco a la ventana."""
    try:
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            time.sleep(0.3)
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.3)
        return True
    except:
        return False


def enviar_alt_tecla(hwnd, tecla):
    """Envía Alt+tecla a la ventana."""
    try:
        vk = ord(tecla.upper())
        win32api.PostMessage(hwnd, win32con.WM_SYSKEYDOWN, 0x12, 0x20380001)
        time.sleep(0.03)
        win32api.PostMessage(hwnd, win32con.WM_SYSKEYDOWN, vk, 0x20000001)
        time.sleep(0.03)
        win32api.PostMessage(hwnd, win32con.WM_SYSKEYUP, vk, 0xC0000001)
        time.sleep(0.03)
        win32api.PostMessage(hwnd, win32con.WM_KEYUP, 0x12, 0xC0380001)
        return True
    except:
        return False


def enviar_tecla(hwnd, vk):
    """Envía una tecla."""
    win32api.PostMessage(hwnd, win32con.WM_KEYDOWN, vk, 0)
    time.sleep(0.05)
    win32api.PostMessage(hwnd, win32con.WM_KEYUP, vk, 0)


def cerrar_menu(hwnd):
    """Cierra el menú enviando Escape."""
    win32api.PostMessage(hwnd, win32con.WM_KEYDOWN, 0x1B, 0)
    time.sleep(0.05)
    win32api.PostMessage(hwnd, win32con.WM_KEYUP, 0x1B, 0)


def buscar_popup_acb():
    """Busca popups ACBPopupBar visibles y retorna su rectángulo."""
    popups = []

    def callback(hwnd, _):
        try:
            if win32gui.IsWindowVisible(hwnd):
                clase = win32gui.GetClassName(hwnd)
                if 'ACBPopupBar' in clase:
                    rect = win32gui.GetWindowRect(hwnd)
                    popups.append({'hwnd': hwnd, 'rect': rect})
        except:
            pass
        return True

    win32gui.EnumWindows(callback, None)
    return popups


def obtener_ventanas_visibles():
    """Obtiene lista de ventanas visibles con sus títulos y handles."""
    ventanas = []

    def callback(hwnd, _):
        try:
            if win32gui.IsWindowVisible(hwnd):
                titulo = win32gui.GetWindowText(hwnd)
                if titulo and len(titulo) > 1:
                    rect = win32gui.GetWindowRect(hwnd)
                    ventanas.append({
                        'hwnd': hwnd,
                        'titulo': titulo,
                        'rect': rect
                    })
        except:
            pass
        return True

    win32gui.EnumWindows(callback, None)
    return ventanas


def detectar_nueva_ventana(ventanas_antes, ventanas_despues, hwnd_principal):
    """Detecta si se abrió una nueva ventana después de una acción."""
    titulos_antes = {v['titulo'] for v in ventanas_antes}
    hwnds_antes = {v['hwnd'] for v in ventanas_antes}

    # Buscar ventanas nuevas que pertenezcan a la aplicación Contable
    for v in ventanas_despues:
        if v['hwnd'] not in hwnds_antes:
            rect = v['rect']
            width = rect[2] - rect[0]
            height = rect[3] - rect[1]
            # Verificar tamaño razonable y que sea de la aplicación
            if width > 150 and height > 100:
                # Verificar que sea una ventana de Contable o tenga título relevante
                titulo = v['titulo'].lower()
                if 'contable' in titulo or width > 300:
                    return v

    # Buscar la ventana activa (en primer plano) que no sea la principal
    try:
        hwnd_activa = win32gui.GetForegroundWindow()
        if hwnd_activa != hwnd_principal:
            titulo = win32gui.GetWindowText(hwnd_activa)
            if titulo and len(titulo) > 1:
                rect = win32gui.GetWindowRect(hwnd_activa)
                width = rect[2] - rect[0]
                height = rect[3] - rect[1]
                if width > 150 and height > 100:
                    return {
                        'hwnd': hwnd_activa,
                        'titulo': titulo,
                        'rect': rect
                    }
    except:
        pass

    return None


def manejar_dialogo_atencion(hwnd_principal):
    """Detecta y cierra diálogos de Atención/Confirmación.
    - Diálogos de 'Atención' → presiona 'No'
    - Diálogos de confirmación de salida → presiona 'Sí'
    """
    try:
        hwnd_activa = win32gui.GetForegroundWindow()
        if hwnd_activa != hwnd_principal:
            titulo = win32gui.GetWindowText(hwnd_activa).lower()

            # Detectar diálogos de atención (presionar No)
            palabras_atencion = ['atención', 'atencion', 'advertencia', 'aviso', 'error']
            es_atencion = any(palabra in titulo for palabra in palabras_atencion)

            # Detectar diálogos de confirmación de salida (presionar Sí)
            palabras_confirmacion = ['confirmación', 'confirmacion', 'confirmar', 'salir',
                                     'cerrar', 'seguro', 'información', 'informacion']
            es_confirmacion_salida = any(palabra in titulo for palabra in palabras_confirmacion)

            if es_atencion:
                # Presionar "No" para diálogos de atención
                time.sleep(0.3)
                pyautogui.press('n')
                time.sleep(0.3)

                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual != hwnd_principal:
                    pyautogui.press('tab')
                    time.sleep(0.1)
                    pyautogui.press('enter')
                    time.sleep(0.3)

                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual != hwnd_principal:
                    pyautogui.press('escape')
                    time.sleep(0.3)

                return True

            elif es_confirmacion_salida:
                # Presionar "Sí" para confirmaciones de salida
                time.sleep(0.3)
                pyautogui.press('s')  # S para Sí
                time.sleep(0.3)

                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual != hwnd_principal:
                    # Intentar Enter (el botón Sí suele estar seleccionado)
                    pyautogui.press('enter')
                    time.sleep(0.3)

                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual != hwnd_principal:
                    # Intentar con Tab + Enter
                    pyautogui.press('tab')
                    time.sleep(0.1)
                    pyautogui.press('enter')
                    time.sleep(0.3)

                return True

            else:
                # Diálogo desconocido, intentar Escape o Enter
                time.sleep(0.3)
                pyautogui.press('enter')  # Aceptar por defecto
                time.sleep(0.3)

                hwnd_actual = win32gui.GetForegroundWindow()
                if hwnd_actual != hwnd_principal:
                    pyautogui.press('escape')
                    time.sleep(0.3)

                return True
    except:
        pass
    return False


def cerrar_ventana_actual(hwnd_principal, max_intentos=5):
    """Cierra la ventana actual (no principal) manejando diálogos."""
    for intento in range(max_intentos):
        # Primero verificar si hay un diálogo de atención
        if manejar_dialogo_atencion(hwnd_principal):
            time.sleep(0.3)
            continue

        # Verificar si estamos en la ventana principal
        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd_principal:
                return True
        except:
            pass

        # Intentar cerrar con Escape
        pyautogui.press('escape')
        time.sleep(0.4)

        # Verificar si apareció un diálogo de confirmación al cerrar
        if manejar_dialogo_atencion(hwnd_principal):
            time.sleep(0.3)
            continue

        # Verificar de nuevo si ya estamos en la principal
        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd_principal:
                return True
        except:
            pass

    # Último intento: forzar activación de la ventana principal
    try:
        activar_ventana(hwnd_principal)
        time.sleep(0.3)
    except:
        pass

    return False


def capturar_ventana(hwnd):
    """Captura screenshot de una ventana específica."""
    try:
        rect = win32gui.GetWindowRect(hwnd)
        x, y, x2, y2 = rect
        x = max(0, x)
        y = max(0, y)
        width = x2 - x
        height = y2 - y

        if width > 0 and height > 0:
            return pyautogui.screenshot(region=(x, y, width, height)), rect
    except:
        pass
    return None, None


def extraer_elementos_ventana(imagen, reader):
    """Extrae botones y pestañas de una ventana usando OCR."""
    import numpy as np

    elementos = {
        'botones': [],
        'pestanas': [],
        'etiquetas': []
    }

    try:
        img_array = np.array(imagen)
        img_height, img_width = img_array.shape[:2]

        # Leer todo el texto de la imagen
        resultados = reader.readtext(
            img_array,
            detail=1,
            paragraph=False,
            min_size=8,
            text_threshold=0.4
        )

        if not resultados:
            return elementos

        # Palabras clave para botones comunes
        palabras_boton = [
            'nuevo', 'modificar', 'grabar', 'guardar', 'eliminar', 'borrar',
            'imprimir', 'cerrar', 'salir', 'cancelar', 'aceptar', 'ok',
            'buscar', 'agregar', 'quitar', 'actualizar', 'refrescar',
            'exportar', 'importar', 'generar', 'procesar', 'calcular',
            'ver', 'editar', 'copiar', 'pegar', 'deshacer', 'rehacer',
            'siguiente', 'anterior', 'primero', 'ultimo', 'ayuda',
            'configurar', 'opciones', 'filtrar', 'limpiar', 'restaurar'
        ]

        # Palabras a ignorar (ruido de otras ventanas/terminal)
        palabras_ignorar = [
            'bash', 'cmd', 'python', 'exe', 'import', 'print', 'def', 'class',
            'syntax', 'error', 'warning', 'tokens', 'thinking', 'ctrl', 'esc',
            'interrupt', 'tasks', 'menu', 'capture', 'code', 'claude', 'venv',
            'scripts', 'cd', 'tar', 'tar_', 'vez', 'roosting', 'explorar'
        ]

        for resultado in resultados:
            bbox = resultado[0]
            texto = resultado[1].strip()
            confianza = resultado[2]

            if len(texto) < 2 or confianza < 0.4:
                continue

            texto_lower = texto.lower().strip()

            # Filtrar palabras de ruido
            es_ruido = False
            for ignorar in palabras_ignorar:
                if ignorar in texto_lower:
                    es_ruido = True
                    break
            if es_ruido:
                continue

            # Filtrar textos que parecen código o rutas
            if '\\' in texto or '/' in texto or '(' in texto or ')' in texto:
                if not texto_lower in ['(backup)', '(resumen)']:
                    continue

            # Posición Y del texto
            y_centro = (bbox[0][1] + bbox[2][1]) / 2
            x_centro = (bbox[0][0] + bbox[2][0]) / 2
            altura_texto = bbox[2][1] - bbox[0][1]

            # Detectar si es un botón (por palabra clave)
            es_boton = False
            for palabra in palabras_boton:
                if palabra in texto_lower or texto_lower == palabra:
                    es_boton = True
                    break

            # Los botones suelen estar en la parte inferior y son texto corto
            if es_boton and len(texto) < 20:
                if texto not in elementos['botones']:
                    elementos['botones'].append(texto)

            # Detectar pestañas (generalmente en la parte superior, texto corto)
            elif y_centro < img_height * 0.2 and 3 < len(texto) < 25 and altura_texto < 25:
                if texto not in elementos['pestanas']:
                    # Filtrar textos que no parecen pestañas
                    if texto[0].isupper() and not any(c.isdigit() for c in texto[:2]):
                        elementos['pestanas'].append(texto)

            # Etiquetas importantes (campos del formulario)
            elif ':' in texto or texto.endswith(':'):
                texto_limpio = texto.rstrip(':').strip()
                if len(texto_limpio) > 2 and texto_limpio[0].isupper():
                    elementos['etiquetas'].append(texto_limpio)

        # Limpiar duplicados y ordenar
        elementos['botones'] = list(dict.fromkeys(elementos['botones']))
        elementos['pestanas'] = list(dict.fromkeys(elementos['pestanas']))
        elementos['etiquetas'] = list(dict.fromkeys(elementos['etiquetas']))[:10]

    except Exception as e:
        print(f"      Error extrayendo elementos: {e}")

    return elementos


def explorar_opcion_menu(hwnd_principal, nombre_menu, tecla, nav_pasos, posicion_opcion,
                         nombre_opcion, carpeta, reader, prefijo_num=""):
    """Abre una opción del menú y captura los elementos de su ventana."""

    elementos_ventana = {
        'nombre': nombre_opcion,
        'botones': [],
        'pestanas': [],
        'screenshot': None
    }

    # Obtener ventanas antes de abrir la opción
    ventanas_antes = obtener_ventanas_visibles()

    activar_ventana(hwnd_principal)
    time.sleep(0.4)

    # Abrir el menú
    if tecla:
        enviar_alt_tecla(hwnd_principal, tecla)
    else:
        enviar_alt_tecla(hwnd_principal, 'a')
        time.sleep(0.5)
        VK_RIGHT = 0x27
        for _ in range(nav_pasos):
            enviar_tecla(hwnd_principal, VK_RIGHT)
            time.sleep(0.25)

    time.sleep(0.8)

    # Navegar hasta la opción
    for _ in range(posicion_opcion - 1):
        pyautogui.press('down')
        time.sleep(0.08)

    time.sleep(0.3)

    # Abrir la opción con Enter
    pyautogui.press('enter')
    time.sleep(2.0)  # Esperar más tiempo a que se abra la ventana

    # Verificar si esta opción requiere esperar y presionar No en diálogo
    if requiere_dialogo_no(nombre_opcion):
        time.sleep(1.5)  # Esperar que cargue el diálogo
        presionar_boton_no_en_dialogo(hwnd_principal)
        time.sleep(0.3)
        # Reactivar ventana principal y retornar sin explorar
        activar_ventana(hwnd_principal)
        time.sleep(0.3)
        return elementos_ventana

    # Manejar posibles diálogos de atención que aparezcan
    manejar_dialogo_atencion(hwnd_principal)
    time.sleep(0.3)

    # Detectar nueva ventana
    ventanas_despues = obtener_ventanas_visibles()
    nueva_ventana = detectar_nueva_ventana(ventanas_antes, ventanas_despues, hwnd_principal)

    if nueva_ventana:
        # Verificar si es un diálogo de atención y manejarlo
        titulo_ventana = nueva_ventana.get('titulo', '').lower()
        palabras_dialogo = ['atención', 'atencion', 'confirmación', 'confirmacion',
                           'advertencia', 'aviso', 'error']
        es_dialogo = any(palabra in titulo_ventana for palabra in palabras_dialogo)

        if es_dialogo:
            # Es un diálogo, presionar No y salir
            manejar_dialogo_atencion(hwnd_principal)
            time.sleep(0.3)
            if requiere_cerrar_con_boton(nombre_opcion):
                cerrar_ventana_con_boton_cerrar(hwnd_principal)
            else:
                cerrar_ventana_actual(hwnd_principal)
        else:
            # Activar la ventana nueva para asegurar que esté en primer plano
            try:
                win32gui.SetForegroundWindow(nueva_ventana['hwnd'])
                time.sleep(0.5)
            except:
                pass

            # Verificar si es ventana de pantalla completa (tiene árbol lateral)
            if es_ventana_pantalla_completa(nueva_ventana['hwnd']):
                print(f"      Detectada ventana de pantalla completa")
                # Capturar árbol lateral izquierdo
                arbol = extraer_arbol_lateral_izquierdo(nueva_ventana['hwnd'], reader)
                if arbol:
                    elementos_ventana['arbol_lateral'] = arbol

            # Capturar la ventana usando sus coordenadas exactas
            img_ventana, rect = capturar_ventana(nueva_ventana['hwnd'])

            if img_ventana:
                # Verificar que la imagen capturada tenga un tamaño razonable
                if img_ventana.width > 100 and img_ventana.height > 80:
                    # Guardar screenshot
                    nombre_archivo = f"{nombre_menu}_ventana_{prefijo_num}{posicion_opcion}.png"
                    ruta_img = os.path.join(carpeta, nombre_archivo)
                    img_ventana.save(ruta_img)
                    elementos_ventana['screenshot'] = ruta_img

                    # Extraer elementos con OCR
                    elementos = extraer_elementos_ventana(img_ventana, reader)
                    elementos_ventana['botones'] = elementos['botones']
                    elementos_ventana['pestanas'] = elementos['pestanas']

            # Cerrar la ventana usando la función mejorada
            if requiere_cerrar_con_boton(nombre_opcion):
                cerrar_ventana_con_boton_cerrar(hwnd_principal)
            else:
                cerrar_ventana_actual(hwnd_principal)
            time.sleep(0.3)
    else:
        # No se abrió ventana nueva, cerrar menú
        pyautogui.press('escape')
        time.sleep(0.2)

    # Asegurar que todas las ventanas estén cerradas
    for _ in range(3):
        if requiere_cerrar_con_boton(nombre_opcion):
            cerrar_ventana_con_boton_cerrar(hwnd_principal)
        else:
            cerrar_ventana_actual(hwnd_principal)
        time.sleep(0.2)
        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd_principal:
                break
        except:
            pass
        pyautogui.press('escape')
        time.sleep(0.2)

    # Reactivar la ventana principal
    activar_ventana(hwnd_principal)
    time.sleep(0.3)

    return elementos_ventana


def capturar_region_menu(popup_rect):
    """Captura solo la región del menú popup."""
    x, y, x2, y2 = popup_rect
    # Ajustar coordenadas si son negativas
    x = max(0, x)
    y = max(0, y)
    width = x2 - x
    height = y2 - y

    if width > 0 and height > 0:
        screenshot = pyautogui.screenshot(region=(x, y, width, height))
        return screenshot
    return None


def es_atajo_teclado(texto):
    """Detecta si el texto es un atajo de teclado (no una opción de menú)."""
    import re
    texto_upper = texto.upper().strip()

    # Patrones de atajos de teclado
    patrones = [
        r'^CTRL\+',      # Ctrl+algo
        r'^ALT\+',       # Alt+algo
        r'^SHIFT\+',     # Shift+algo
        r'^F\d+$',       # F1, F2, etc.
        r'^ESC$',        # Esc
        r'^TAB$',        # Tab
        r'^ENTER$',      # Enter
        r'^DEL$',        # Del
        r'^INS$',        # Ins
        r'^SUPR$',       # Supr
    ]

    for patron in patrones:
        if re.match(patron, texto_upper):
            return True

    # También detectar si es solo "Ctrl+" o similar (incompleto)
    if texto_upper in ['CTRL+', 'ALT+', 'SHIFT+', 'CTRL', 'ALT']:
        return True

    return False


def detectar_flechas_en_imagen(imagen):
    """Detecta posiciones Y donde hay flechas ► en el borde derecho de la imagen."""
    import numpy as np

    img_array = np.array(imagen.convert('RGB'))
    height, width = img_array.shape[:2]

    # Buscar en la zona derecha de la imagen (últimos 30 pixels)
    zona_derecha = img_array[:, max(0, width - 30):, :]

    # Las flechas suelen ser oscuras sobre fondo claro
    # Convertir a escala de grises y buscar pixels oscuros
    gris = np.mean(zona_derecha, axis=2)

    # Encontrar filas con pixels oscuros (posible flecha)
    filas_con_flecha = []
    for y in range(height):
        # Si hay pixels oscuros en esta fila (valor < 100)
        if np.any(gris[y, :] < 100):
            filas_con_flecha.append(y)

    return filas_con_flecha


def extraer_opciones_ocr(imagen, reader):
    """Extrae las opciones del menú usando OCR. Retorna (opciones, opciones_con_flecha)."""
    import numpy as np

    opciones = []
    opciones_con_flecha = []  # Lista de índices (1-based) de opciones con submenú

    try:
        # Convertir PIL Image a numpy array
        img_array = np.array(imagen)
        img_height, img_width = img_array.shape[:2]

        # Detectar posiciones Y donde hay flechas
        filas_flecha = detectar_flechas_en_imagen(imagen)

        # Leer texto de la imagen
        resultados = reader.readtext(
            img_array,
            detail=1,
            paragraph=False,
            min_size=10,
            text_threshold=0.5
        )

        if not resultados:
            return opciones, opciones_con_flecha

        # Recolectar todos los textos con sus posiciones
        textos_detectados = []
        for resultado in resultados:
            bbox = resultado[0]
            texto = resultado[1].strip()
            confianza = resultado[2]

            if len(texto) < 2 or confianza <= 0.3:
                continue

            # Posición Y central y X inicial del texto
            y_centro = (bbox[0][1] + bbox[2][1]) / 2
            x_inicio = bbox[0][0]
            x_fin = bbox[2][0]

            textos_detectados.append({
                'texto': texto,
                'x_inicio': x_inicio,
                'x_fin': x_fin,
                'y': y_centro
            })

        if not textos_detectados:
            return opciones, opciones_con_flecha

        # Ordenar por Y primero, luego por X
        textos_detectados.sort(key=lambda t: (t['y'], t['x_inicio']))

        # Agrupar textos en líneas usando tolerancia Y de 15 pixels
        tolerancia_y = 15
        lineas = []
        lineas_y = []  # Guardar posición Y de cada línea
        for item in textos_detectados:
            # Buscar línea existente con Y similar
            encontrado = False
            for idx, linea in enumerate(lineas):
                # Calcular Y promedio de la línea
                y_promedio = sum(t['y'] for t in linea) / len(linea)
                if abs(y_promedio - item['y']) <= tolerancia_y:
                    linea.append(item)
                    encontrado = True
                    break

            if not encontrado:
                lineas.append([item])

        # Ordenar líneas por Y promedio (de arriba a abajo)
        lineas_con_y = [(linea, sum(t['y'] for t in linea) / len(linea)) for linea in lineas]
        lineas_con_y.sort(key=lambda x: x[1])

        # Procesar cada línea y construir textos
        textos_lineas = []
        for linea, y_promedio in lineas_con_y:
            # Ordenar textos en la línea por X (izquierda a derecha)
            linea.sort(key=lambda t: t['x_inicio'])

            # Combinar textos de la misma línea, insertando "-" en gaps
            partes = []
            ultimo_x_fin = None
            tiene_flecha_texto = False

            for item in linea:
                texto = item['texto'].replace('|', '').strip()

                # Detectar si el texto es una flecha
                if texto in ['►', '>', '▶', '→', 'D', 'b']:
                    tiene_flecha_texto = True
                    continue

                if texto and not es_atajo_teclado(texto):
                    # Detectar si hay un gap significativo (separador no detectado)
                    if ultimo_x_fin is not None:
                        gap = item['x_inicio'] - ultimo_x_fin
                        if gap > 5:
                            partes.append('-')
                    partes.append(texto)
                    ultimo_x_fin = item['x_fin']

            if partes:
                texto_completo = ' '.join(partes).strip()
                if texto_completo and texto_completo not in ['-', '_', '--', '—', '/']:
                    # Verificar si esta línea tiene flecha (por detección de imagen o texto)
                    tiene_flecha = tiene_flecha_texto

                    # También verificar por posición Y en la detección de imagen
                    if not tiene_flecha and filas_flecha:
                        for fila_y in filas_flecha:
                            if abs(fila_y - y_promedio) < 15:
                                tiene_flecha = True
                                break

                    textos_lineas.append({
                        'texto': texto_completo,
                        'tiene_flecha': tiene_flecha,
                        'y': y_promedio
                    })

        # Construir listas de resultado
        for idx, item in enumerate(textos_lineas):
            opciones.append(item['texto'])
            # Verificar flecha detectada (submenús popup)
            if item['tiene_flecha']:
                opciones_con_flecha.append(idx + 1)  # 1-based index
            # Verificar si está en lista de submenús forzados (ventanas especiales)
            # Solo si EXPLORAR_VENTANAS está activo
            elif EXPLORAR_VENTANAS and tiene_submenu_forzado(item['texto']):
                opciones_con_flecha.append(idx + 1)
                print(f"    [FORZADO] Opción {idx+1}: '{item['texto']}'")

    except Exception as e:
        print(f"    Error en OCR: {e}")

    return opciones, opciones_con_flecha


def explorar_submenus(hwnd, nombre_menu, tecla, posiciones_con_flecha, opciones_nombres, carpeta, reader, nivel=1):
    """Explora solo los submenús de opciones que tienen flecha. Soporta hasta 2 niveles."""
    VK_DOWN = 0x28
    VK_RIGHT = 0x27

    submenus_encontrados = {}

    if not posiciones_con_flecha:
        print(f"    No se detectaron opciones con submenú")
        return submenus_encontrados

    print(f"    Explorando {len(posiciones_con_flecha)} submenús detectados (nivel {nivel})...")

    for posicion in posiciones_con_flecha:
        nombre_opcion = opciones_nombres[posicion - 1] if posicion <= len(opciones_nombres) else f"Opción {posicion}"
        print(f"      [{posicion}] {nombre_opcion}...", end=" ", flush=True)

        # Activar ventana
        activar_ventana(hwnd)
        time.sleep(0.5)

        # Abrir el menú principal (reintentar si falla)
        popups_inicial = []
        for intento in range(3):
            enviar_alt_tecla(hwnd, tecla)
            time.sleep(1.2)
            popups_inicial = buscar_popup_acb()
            if popups_inicial:
                break
            time.sleep(0.3)

        if not popups_inicial:
            print("(menú no abrió)")
            cerrar_menu(hwnd)
            time.sleep(0.3)
            continue

        num_popups_inicial = len(popups_inicial)

        # Navegar hacia abajo hasta la opción usando pyautogui (más confiable en menús abiertos)
        for _ in range(posicion - 1):
            pyautogui.press('down')
            time.sleep(0.1)

        time.sleep(0.5)

        # Verificar si esta opción requiere Enter en vez de Right para abrir submenú
        usar_enter = tiene_submenu_forzado(nombre_opcion)

        # Abrir submenú
        submenus_abierto = False
        popups_despues = []

        if usar_enter:
            # Usar Enter para opciones como "Libros Tributarios Resolución 234"
            print(f"(usando Enter)...", end=" ", flush=True)
            pyautogui.press('enter')
            time.sleep(2.0)  # Esperar más tiempo porque abre ventana

            # Verificar si apareció el submenú como popup
            popups_despues = buscar_popup_acb()
            if len(popups_despues) > num_popups_inicial:
                submenus_abierto = True
        else:
            # Usar Right para submenús normales
            pyautogui.press('right')
            time.sleep(1.0)

            popups_despues = buscar_popup_acb()
            if len(popups_despues) > num_popups_inicial:
                submenus_abierto = True

        if submenus_abierto:
            # El submenú es el popup más a la derecha (tiene mayor X)
            popup_submenu = max(popups_despues, key=lambda p: p['rect'][0])

            # Capturar imagen del submenú
            img_submenu = capturar_region_menu(popup_submenu['rect'])

            if img_submenu:
                # Guardar imagen
                ruta_submenu = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion}.png")
                img_submenu.save(ruta_submenu)

                # Extraer opciones con OCR (incluyendo detección de flechas para sub-submenús)
                opciones_submenu, opciones_submenu_con_flecha = extraer_opciones_ocr(img_submenu, reader)

                submenus_encontrados[posicion] = {
                    'posicion': posicion,
                    'nombre_padre': nombre_opcion,
                    'opciones': opciones_submenu,
                    'screenshot': ruta_submenu,
                    'submenus': {}  # Para almacenar sub-submenús
                }

                print(f"-> {len(opciones_submenu)} opciones", end="")

                if opciones_submenu_con_flecha:
                    print(f" ({len(opciones_submenu_con_flecha)} con submenú)")
                else:
                    print()

            # Cerrar menú con escape
            pyautogui.press('escape')
            time.sleep(0.2)
            pyautogui.press('escape')
            time.sleep(0.4)

        else:
            # No se abrió submenú como popup
            print("(sin popup detectado)")
            # Cerrar menú completamente
            pyautogui.press('escape')
            time.sleep(0.2)
            pyautogui.press('escape')
            time.sleep(0.4)

    # Segundo paso: explorar sub-submenús (nivel 2) dinámicamente
    # Intenta abrir cada opción del submenú y verifica si aparece un popup (sub-submenú)
    if nivel == 1:
        for posicion, submenu_info in submenus_encontrados.items():
            opciones_submenu = submenu_info.get('opciones', [])
            if not opciones_submenu:
                continue

            print(f"      Explorando sub-submenús de [{posicion}] {submenu_info['nombre_padre']}...")
            subsubmenus = explorar_subsubmenus_dinamico_tecla(
                hwnd, nombre_menu, tecla, posicion,
                opciones_submenu, carpeta, reader
            )
            if subsubmenus:
                submenus_encontrados[posicion]['submenus'] = subsubmenus

            # Explorar ventanas de opciones del submenú (las que no tienen sub-submenú)
            if EXPLORAR_VENTANAS and opciones_submenu:
                print(f"      Explorando ventanas de opciones en [{posicion}] {submenu_info['nombre_padre']}...")
                opciones_con_subsub = list(subsubmenus.keys()) if subsubmenus else []
                ventanas_submenu = explorar_ventanas_submenu_tecla(
                    hwnd, nombre_menu, tecla, posicion,
                    opciones_submenu, opciones_con_subsub,
                    carpeta, reader
                )
                submenus_encontrados[posicion]['ventanas'] = ventanas_submenu

    return submenus_encontrados


def explorar_subsubmenus_dinamico_tecla(hwnd, nombre_menu, tecla, posicion_padre, opciones_submenu, carpeta, reader):
    """
    Explora dinámicamente cada opción del submenú para detectar si tiene sub-submenú.
    Abre cada opción y verifica si aparece un nuevo popup.
    """
    subsubmenus_encontrados = {}

    for pos_sub, nombre_opcion in enumerate(opciones_submenu, 1):
        # Saltar separadores y opciones vacías
        if not nombre_opcion or nombre_opcion.strip() in ['-', '--', '—']:
            continue

        print(f"        [{posicion_padre}.{pos_sub}] {nombre_opcion}...", end=" ", flush=True)

        # Activar ventana
        activar_ventana(hwnd)
        time.sleep(0.5)

        # Abrir el menú principal
        popups_inicial = []
        for intento in range(3):
            enviar_alt_tecla(hwnd, tecla)
            time.sleep(1.2)
            popups_inicial = buscar_popup_acb()
            if popups_inicial:
                break
            time.sleep(0.3)

        if not popups_inicial:
            print("(menú no abrió)")
            cerrar_menu(hwnd)
            time.sleep(0.3)
            continue

        # Navegar hasta la opción padre (primer nivel)
        for _ in range(posicion_padre - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir primer submenú (con Right)
        pyautogui.press('right')
        time.sleep(0.8)

        popups_nivel1 = buscar_popup_acb()
        num_popups_nivel1 = len(popups_nivel1)

        # Navegar hasta la opción del submenú
        for _ in range(pos_sub - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Intentar abrir sub-submenú (con Right)
        pyautogui.press('right')
        time.sleep(1.0)

        popups_nivel2 = buscar_popup_acb()

        if len(popups_nivel2) > num_popups_nivel1:
            # Hay un nuevo popup = tiene sub-submenú
            popup_subsub = max(popups_nivel2, key=lambda p: p['rect'][0])

            img_subsub = capturar_region_menu(popup_subsub['rect'])

            if img_subsub:
                ruta_subsub = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion_padre}_{pos_sub}.png")
                img_subsub.save(ruta_subsub)

                opciones_subsub, _ = extraer_opciones_ocr(img_subsub, reader)

                subsubmenus_encontrados[pos_sub] = {
                    'posicion': pos_sub,
                    'nombre_padre': nombre_opcion,
                    'opciones': opciones_subsub,
                    'screenshot': ruta_subsub
                }

                print(f"-> {len(opciones_subsub)} opciones")
        else:
            print("(sin sub-submenú)")

        # Cerrar todos los menús
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.4)

    return subsubmenus_encontrados


def explorar_subsubmenus_tecla(hwnd, nombre_menu, tecla, posicion_padre, posiciones_con_flecha, opciones_nombres, carpeta, reader):
    """Explora sub-submenús (nivel 3) para menús accedidos por tecla."""
    subsubmenus_encontrados = {}

    for pos_sub in posiciones_con_flecha:
        nombre_opcion = opciones_nombres[pos_sub - 1] if pos_sub <= len(opciones_nombres) else f"Opción {pos_sub}"
        print(f"        [{posicion_padre}.{pos_sub}] {nombre_opcion}...", end=" ", flush=True)

        # Activar ventana
        activar_ventana(hwnd)
        time.sleep(0.5)

        # Abrir el menú principal
        popups_inicial = []
        for intento in range(3):
            enviar_alt_tecla(hwnd, tecla)
            time.sleep(1.2)
            popups_inicial = buscar_popup_acb()
            if popups_inicial:
                break
            time.sleep(0.3)

        if not popups_inicial:
            print("(menú no abrió)")
            cerrar_menu(hwnd)
            time.sleep(0.3)
            continue

        # Navegar hasta la opción padre (primer nivel)
        for _ in range(posicion_padre - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir primer submenú
        pyautogui.press('right')
        time.sleep(0.8)

        popups_nivel1 = buscar_popup_acb()
        num_popups_nivel1 = len(popups_nivel1)

        # Navegar hasta la opción del submenú
        for _ in range(pos_sub - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir sub-submenú
        pyautogui.press('right')
        time.sleep(1.0)

        popups_nivel2 = buscar_popup_acb()

        if len(popups_nivel2) > num_popups_nivel1:
            # El sub-submenú es el popup más a la derecha
            popup_subsub = max(popups_nivel2, key=lambda p: p['rect'][0])

            img_subsub = capturar_region_menu(popup_subsub['rect'])

            if img_subsub:
                ruta_subsub = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion_padre}_{pos_sub}.png")
                img_subsub.save(ruta_subsub)

                opciones_subsub, _ = extraer_opciones_ocr(img_subsub, reader)

                subsubmenus_encontrados[pos_sub] = {
                    'posicion': pos_sub,
                    'nombre_padre': nombre_opcion,
                    'opciones': opciones_subsub,
                    'screenshot': ruta_subsub
                }

                print(f"-> {len(opciones_subsub)} opciones")
        else:
            print("(sin sub-submenú)")

        # Cerrar todos los menús
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.4)

    return subsubmenus_encontrados


def explorar_menu_tecla(hwnd, nombre, tecla, carpeta, reader, explorar_subs=False, explorar_ventanas=False):
    """Explora un menú usando Alt+tecla. Explora de manera ordenada de arriba hacia abajo."""
    activar_ventana(hwnd)
    time.sleep(0.3)

    # Intentar abrir el menú con reintentos
    max_intentos = 3
    popups = []

    for intento in range(max_intentos):
        enviar_alt_tecla(hwnd, tecla)
        time.sleep(1.0)

        popups = buscar_popup_acb()
        if popups:
            break

        if intento < max_intentos - 1:
            print(f"    Reintentando ({intento + 2}/{max_intentos})...")
            cerrar_menu(hwnd)
            time.sleep(0.3)
            activar_ventana(hwnd)
            time.sleep(0.3)

    encontrado = len(popups) > 0
    opciones = []
    opciones_con_flecha = []

    # Capturar screenshot completa
    ruta = os.path.join(carpeta, f"{nombre}.png")
    pyautogui.screenshot().save(ruta)

    # Si encontramos popup, capturar solo el menú y hacer OCR
    if encontrado and popups:
        popup_rect = popups[0]['rect']
        img_menu = capturar_region_menu(popup_rect)

        if img_menu:
            ruta_menu = os.path.join(carpeta, f"{nombre}_menu.png")
            img_menu.save(ruta_menu)

            print(f"    Analizando con OCR...")
            opciones, opciones_con_flecha = extraer_opciones_ocr(img_menu, reader)

            # Debug: mostrar primera opción y verificar detección
            if opciones:
                print(f"    [DEBUG] Opción 1: '{opciones[0]}'")
                print(f"    [DEBUG] ¿Submenú forzado?: {tiene_submenu_forzado(opciones[0])}")
                print(f"    [DEBUG] 1 en opciones_con_flecha?: {1 in opciones_con_flecha}")

            if opciones_con_flecha:
                print(f"    Detectadas {len(opciones_con_flecha)} opciones con submenú: {opciones_con_flecha}")

    cerrar_menu(hwnd)
    time.sleep(0.4)

    # Explorar TODAS las opciones de manera ordenada (de arriba hacia abajo)
    submenus = {}
    ventanas_opciones = {}

    if opciones and (explorar_subs or explorar_ventanas):
        print(f"    Explorando opciones en orden...")

        for i, opcion in enumerate(opciones, 1):
            # Saltar separadores y opciones problemáticas
            if opcion.strip() in ['-', '--', '—', 'Salir', 'Cerrar']:
                continue
            if debe_saltar_opcion(opcion):
                print(f"      [{i}] {opcion}... (saltado)")
                continue

            # Verificar si esta opción tiene submenú
            if i in opciones_con_flecha:
                if explorar_subs:
                    # Explorar el submenú completo
                    print(f"      [{i}] {opcion} >>")
                    submenu_info = explorar_submenu_individual_tecla(
                        hwnd, nombre, tecla, i, opcion, carpeta, reader
                    )
                    if submenu_info:
                        submenus[i] = submenu_info
            else:
                if explorar_ventanas:
                    # Abrir la ventana de esta opción
                    print(f"      [{i}] {opcion}...", end=" ", flush=True)
                    elementos = explorar_opcion_menu(
                        hwnd, nombre, tecla, None, i, opcion, carpeta, reader, ""
                    )
                    if elementos['botones'] or elementos['pestanas']:
                        ventanas_opciones[i] = elementos
                        info_elementos = []
                        if elementos['botones']:
                            info_elementos.append(f"{len(elementos['botones'])} botones")
                        if elementos['pestanas']:
                            info_elementos.append(f"{len(elementos['pestanas'])} pestañas")
                        print(f"-> {', '.join(info_elementos)}")
                    else:
                        print("(sin elementos detectados)")

    return encontrado, ruta, opciones, submenus, ventanas_opciones


def explorar_submenu_individual_tecla(hwnd, nombre_menu, tecla, posicion, nombre_opcion, carpeta, reader):
    """Explora un submenú individual y todas sus opciones de manera ordenada."""
    submenu_info = {
        'posicion': posicion,
        'nombre_padre': nombre_opcion,
        'opciones': [],
        'screenshot': None,
        'submenus': {},
        'ventanas': {}
    }

    # Abrir menú y navegar al submenú
    activar_ventana(hwnd)
    time.sleep(0.5)

    popups_inicial = []
    for intento in range(3):
        enviar_alt_tecla(hwnd, tecla)
        time.sleep(1.2)
        popups_inicial = buscar_popup_acb()
        if popups_inicial:
            break
        time.sleep(0.3)

    if not popups_inicial:
        print(f"        (menú no abrió)")
        cerrar_menu(hwnd)
        return None

    num_popups_inicial = len(popups_inicial)

    # Navegar hasta la opción con submenú
    for _ in range(posicion - 1):
        pyautogui.press('down')
        time.sleep(0.1)

    time.sleep(0.5)

    # Verificar si esta opción requiere Enter en vez de Right
    usar_enter = tiene_submenu_forzado(nombre_opcion)

    # Abrir submenú
    if usar_enter:
        print(f"(usando Enter)...", end=" ", flush=True)

        # Guardar ventanas antes de presionar Enter
        ventanas_antes = obtener_ventanas_visibles()

        pyautogui.press('enter')
        time.sleep(2.5)

        # Verificar ventana activa
        hwnd_activa = win32gui.GetForegroundWindow()

        # Caso 1: Ventana nueva diferente a la principal
        if hwnd_activa != hwnd:
            print(f"\n        Ventana activa diferente detectada")

            # Intentar extraer árbol lateral
            arbol = extraer_arbol_lateral_izquierdo(hwnd_activa, reader)

            if arbol:
                submenu_info['opciones'] = [item['texto'] for item in arbol]
                submenu_info['arbol_lateral'] = arbol
                print(f"        -> {len(arbol)} opciones en árbol lateral")

            # Cerrar la ventana
            if requiere_cerrar_con_boton(nombre_opcion):
                cerrar_ventana_con_boton_cerrar(hwnd)
            else:
                cerrar_ventana_actual(hwnd)
            time.sleep(0.5)

            return submenu_info

        # Caso 2: La ventana principal sigue activa (puede ser MDI interno)
        # Intentar extraer árbol lateral de la ventana principal
        print(f"\n        Buscando panel lateral en ventana principal...")
        arbol = extraer_arbol_lateral_izquierdo(hwnd, reader)

        if arbol:
            submenu_info['opciones'] = [item['texto'] for item in arbol]
            submenu_info['arbol_lateral'] = arbol
            print(f"        -> {len(arbol)} opciones en árbol lateral")

            # Cerrar con Escape
            pyautogui.press('escape')
            time.sleep(0.5)

            return submenu_info

        # Caso 3: Buscar ventana nueva en la lista
        ventanas_despues = obtener_ventanas_visibles()
        nueva_ventana = detectar_nueva_ventana(ventanas_antes, ventanas_despues, hwnd)

        if nueva_ventana:
            print(f"\n        Ventana detectada: {nueva_ventana.get('titulo', 'Sin título')}")

            try:
                win32gui.SetForegroundWindow(nueva_ventana['hwnd'])
                time.sleep(0.5)
            except:
                pass

            # Intentar extraer árbol lateral (funciona para cualquier ventana con panel izquierdo)
            arbol = extraer_arbol_lateral_izquierdo(nueva_ventana['hwnd'], reader)

            if arbol:
                submenu_info['opciones'] = [item['texto'] for item in arbol]
                submenu_info['arbol_lateral'] = arbol
                print(f"        -> {len(arbol)} opciones en árbol lateral")
            else:
                # Si no hay árbol lateral, capturar screenshot y hacer OCR general
                img_ventana, rect = capturar_ventana(nueva_ventana['hwnd'])

                if img_ventana:
                    ruta_img = os.path.join(carpeta, f"{nombre_menu}_ventana_{posicion}.png")
                    img_ventana.save(ruta_img)
                    submenu_info['screenshot'] = ruta_img

                    # Extraer texto con OCR
                    opciones_ventana, _ = extraer_opciones_ocr(img_ventana, reader)
                    if opciones_ventana:
                        submenu_info['opciones'] = opciones_ventana
                        print(f"        -> {len(opciones_ventana)} opciones extraídas")

            # Cerrar la ventana
            if requiere_cerrar_con_boton(nombre_opcion):
                cerrar_ventana_con_boton_cerrar(hwnd)
            else:
                cerrar_ventana_actual(hwnd)
            time.sleep(0.5)

            return submenu_info
    else:
        pyautogui.press('right')
        time.sleep(1.0)

    popups_despues = buscar_popup_acb()

    if len(popups_despues) > num_popups_inicial:
        popup_submenu = max(popups_despues, key=lambda p: p['rect'][0])
        img_submenu = capturar_region_menu(popup_submenu['rect'])

        if img_submenu:
            ruta_submenu = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion}.png")
            img_submenu.save(ruta_submenu)

            opciones_submenu, opciones_submenu_con_flecha = extraer_opciones_ocr(img_submenu, reader)

            submenu_info['opciones'] = opciones_submenu
            submenu_info['screenshot'] = ruta_submenu

            print(f"        -> {len(opciones_submenu)} opciones")

            # Cerrar el menú para luego explorar cada opción del submenú
            pyautogui.press('escape')
            time.sleep(0.2)
            pyautogui.press('escape')
            time.sleep(0.4)

            # Explorar cada opción del submenú de manera ordenada
            if EXPLORAR_VENTANAS and opciones_submenu:
                for j, sub_opcion in enumerate(opciones_submenu, 1):
                    if sub_opcion.strip() in ['-', '--', '—', 'Salir', 'Cerrar']:
                        continue
                    if debe_saltar_opcion(sub_opcion):
                        print(f"          [{posicion}.{j}] {sub_opcion}... (saltado)")
                        continue

                    if j in opciones_submenu_con_flecha:
                        # Esta opción tiene sub-submenú
                        print(f"          [{posicion}.{j}] {sub_opcion} >>")
                        subsubmenu_info = explorar_subsubmenu_individual_tecla(
                            hwnd, nombre_menu, tecla, posicion, j, sub_opcion,
                            opciones_submenu_con_flecha, carpeta, reader
                        )
                        if subsubmenu_info:
                            submenu_info['submenus'][j] = subsubmenu_info
                    else:
                        # Abrir ventana de esta opción del submenú
                        print(f"          [{posicion}.{j}] {sub_opcion}...", end=" ", flush=True)
                        elementos = explorar_opcion_submenu_tecla(
                            hwnd, nombre_menu, tecla, posicion, j, sub_opcion, carpeta, reader
                        )
                        if elementos and (elementos.get('botones') or elementos.get('pestanas')):
                            submenu_info['ventanas'][j] = elementos
                            info = []
                            if elementos.get('botones'):
                                info.append(f"{len(elementos['botones'])} botones")
                            if elementos.get('pestanas'):
                                info.append(f"{len(elementos['pestanas'])} pestañas")
                            print(f"-> {', '.join(info)}")
                        else:
                            print("(sin elementos)")

            return submenu_info
    else:
        print(f"        (sin submenú visible)")

    pyautogui.press('escape')
    time.sleep(0.2)
    pyautogui.press('escape')
    time.sleep(0.4)

    return submenu_info if submenu_info['opciones'] else None


def explorar_opcion_submenu_tecla(hwnd, nombre_menu, tecla, pos_submenu, pos_opcion, nombre_opcion, carpeta, reader):
    """Abre una opción específica dentro de un submenú y captura su ventana."""
    elementos = {
        'nombre': nombre_opcion,
        'botones': [],
        'pestanas': [],
        'screenshot': None
    }

    ventanas_antes = obtener_ventanas_visibles()

    activar_ventana(hwnd)
    time.sleep(0.4)

    # Abrir menú
    for intento in range(3):
        enviar_alt_tecla(hwnd, tecla)
        time.sleep(1.0)
        popups = buscar_popup_acb()
        if popups:
            break
        cerrar_menu(hwnd)
        time.sleep(0.3)

    if not popups:
        return elementos

    # Navegar a la opción con submenú
    for _ in range(pos_submenu - 1):
        pyautogui.press('down')
        time.sleep(0.08)

    time.sleep(0.3)

    # Abrir submenú
    pyautogui.press('right')
    time.sleep(0.8)

    # Navegar a la opción dentro del submenú
    for _ in range(pos_opcion - 1):
        pyautogui.press('down')
        time.sleep(0.08)

    time.sleep(0.3)

    # Abrir la opción
    pyautogui.press('enter')
    time.sleep(2.0)

    # Manejar diálogos
    manejar_dialogo_atencion(hwnd)
    time.sleep(0.3)

    # Detectar nueva ventana
    ventanas_despues = obtener_ventanas_visibles()
    nueva_ventana = detectar_nueva_ventana(ventanas_antes, ventanas_despues, hwnd)

    if nueva_ventana:
        titulo_ventana = nueva_ventana.get('titulo', '').lower()
        palabras_dialogo = ['atención', 'atencion', 'confirmación', 'confirmacion',
                           'advertencia', 'aviso', 'error']
        es_dialogo = any(palabra in titulo_ventana for palabra in palabras_dialogo)

        if es_dialogo:
            manejar_dialogo_atencion(hwnd)
        else:
            try:
                win32gui.SetForegroundWindow(nueva_ventana['hwnd'])
                time.sleep(0.5)
            except:
                pass

            img_ventana, rect = capturar_ventana(nueva_ventana['hwnd'])

            if img_ventana and img_ventana.width > 100 and img_ventana.height > 80:
                nombre_archivo = f"{nombre_menu}_ventana_{pos_submenu}_{pos_opcion}.png"
                ruta_img = os.path.join(carpeta, nombre_archivo)
                img_ventana.save(ruta_img)
                elementos['screenshot'] = ruta_img

                elems = extraer_elementos_ventana(img_ventana, reader)
                elementos['botones'] = elems['botones']
                elementos['pestanas'] = elems['pestanas']

            # Cerrar ventana: usar botón si es necesario (casillas de Renta Anual)
            if requiere_cerrar_con_boton(nombre_opcion):
                cerrar_ventana_con_boton_cerrar(hwnd)
            else:
                cerrar_ventana_actual(hwnd)
            time.sleep(0.3)

    # Asegurar cierre completo de todas las ventanas
    for _ in range(3):
        if requiere_cerrar_con_boton(nombre_opcion):
            cerrar_ventana_con_boton_cerrar(hwnd)
        else:
            cerrar_ventana_actual(hwnd)
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.2)
        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd:
                break
        except:
            pass

    activar_ventana(hwnd)
    time.sleep(0.3)

    return elementos


def explorar_subsubmenu_individual_tecla(hwnd, nombre_menu, tecla, pos_submenu, pos_opcion, nombre_opcion,
                                          opciones_con_flecha, carpeta, reader):
    """Explora un sub-submenú y sus opciones."""
    subsubmenu_info = {
        'posicion': pos_opcion,
        'nombre_padre': nombre_opcion,
        'opciones': [],
        'screenshot': None
    }

    activar_ventana(hwnd)
    time.sleep(0.5)

    # Abrir menú
    popups = []
    for intento in range(3):
        enviar_alt_tecla(hwnd, tecla)
        time.sleep(1.2)
        popups = buscar_popup_acb()
        if popups:
            break
        time.sleep(0.3)

    if not popups:
        return None

    # Navegar al submenú
    for _ in range(pos_submenu - 1):
        pyautogui.press('down')
        time.sleep(0.08)

    time.sleep(0.3)
    pyautogui.press('right')
    time.sleep(0.8)

    popups_nivel1 = buscar_popup_acb()
    num_popups_nivel1 = len(popups_nivel1)

    # Navegar a la opción con sub-submenú
    for _ in range(pos_opcion - 1):
        pyautogui.press('down')
        time.sleep(0.08)

    time.sleep(0.3)
    pyautogui.press('right')
    time.sleep(1.0)

    popups_nivel2 = buscar_popup_acb()

    if len(popups_nivel2) > num_popups_nivel1:
        popup_subsub = max(popups_nivel2, key=lambda p: p['rect'][0])
        img_subsub = capturar_region_menu(popup_subsub['rect'])

        if img_subsub:
            ruta_subsub = os.path.join(carpeta, f"{nombre_menu}_sub_{pos_submenu}_{pos_opcion}.png")
            img_subsub.save(ruta_subsub)

            opciones_subsub, _ = extraer_opciones_ocr(img_subsub, reader)

            subsubmenu_info['opciones'] = opciones_subsub
            subsubmenu_info['screenshot'] = ruta_subsub

            print(f"            -> {len(opciones_subsub)} opciones")

    # Cerrar menús
    pyautogui.press('escape')
    time.sleep(0.15)
    pyautogui.press('escape')
    time.sleep(0.15)
    pyautogui.press('escape')
    time.sleep(0.4)

    return subsubmenu_info if subsubmenu_info['opciones'] else None


def explorar_submenus_navegacion(hwnd, nombre_menu, nav_pasos, posiciones_con_flecha, opciones_nombres, carpeta, reader, nivel=1):
    """Explora submenús de un menú que se abre por navegación. Soporta hasta 2 niveles."""
    VK_RIGHT = 0x27
    submenus_encontrados = {}

    if not posiciones_con_flecha:
        print(f"    No se detectaron opciones con submenú")
        return submenus_encontrados

    print(f"    Explorando {len(posiciones_con_flecha)} submenús detectados (nivel {nivel})...")

    for posicion in posiciones_con_flecha:
        nombre_opcion = opciones_nombres[posicion - 1] if posicion <= len(opciones_nombres) else f"Opción {posicion}"
        print(f"      [{posicion}] {nombre_opcion}...", end=" ", flush=True)

        # Activar ventana
        activar_ventana(hwnd)
        time.sleep(0.5)

        # Abrir menú por navegación usando el mismo método que explorar_menu_navegacion
        popups_menu = []
        for intento in range(3):
            enviar_alt_tecla(hwnd, 'a')
            time.sleep(0.7)

            # Navegar horizontalmente hasta el menú
            for _ in range(nav_pasos):
                enviar_tecla(hwnd, VK_RIGHT)
                time.sleep(0.3)

            time.sleep(0.8)
            popups_menu = buscar_popup_acb()
            if popups_menu:
                break
            cerrar_menu(hwnd)
            time.sleep(0.4)

        if not popups_menu:
            print("(menú no abrió)")
            cerrar_menu(hwnd)
            time.sleep(0.3)
            continue

        # Contar popups iniciales (puede haber más de 1 por la barra de menú)
        num_popups_antes = len(popups_menu)

        # Navegar hacia abajo hasta la opción usando pyautogui
        for _ in range(posicion - 1):
            pyautogui.press('down')
            time.sleep(0.1)

        time.sleep(0.5)

        # Abrir submenú con flecha derecha
        pyautogui.press('right')
        time.sleep(1.0)

        # Verificar si apareció el submenú
        popups_despues = buscar_popup_acb()

        if len(popups_despues) > num_popups_antes:
            # El submenú es el popup más a la derecha
            popup_submenu = max(popups_despues, key=lambda p: p['rect'][0])

            # Capturar imagen del submenú
            img_submenu = capturar_region_menu(popup_submenu['rect'])

            if img_submenu:
                ruta_submenu = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion}.png")
                img_submenu.save(ruta_submenu)

                opciones_submenu, opciones_submenu_con_flecha = extraer_opciones_ocr(img_submenu, reader)

                submenus_encontrados[posicion] = {
                    'posicion': posicion,
                    'nombre_padre': nombre_opcion,
                    'opciones': opciones_submenu,
                    'screenshot': ruta_submenu,
                    'submenus': {}  # Para almacenar sub-submenús
                }

                print(f"-> {len(opciones_submenu)} opciones", end="")

                if opciones_submenu_con_flecha:
                    print(f" ({len(opciones_submenu_con_flecha)} con submenú)")
                else:
                    print()
        else:
            print("(sin submenú)")

        # Cerrar menú completamente
        pyautogui.press('escape')
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.3)

    # Segundo paso: explorar sub-submenús (nivel 2) dinámicamente
    if nivel == 1:
        for posicion, submenu_info in submenus_encontrados.items():
            opciones_submenu = submenu_info.get('opciones', [])
            if not opciones_submenu:
                continue

            print(f"      Explorando sub-submenús de [{posicion}] {submenu_info['nombre_padre']}...")
            subsubmenus = explorar_subsubmenus_dinamico_navegacion(
                hwnd, nombre_menu, nav_pasos, posicion,
                opciones_submenu, carpeta, reader
            )
            if subsubmenus:
                submenus_encontrados[posicion]['submenus'] = subsubmenus

            # Explorar ventanas de opciones del submenú (las que no tienen sub-submenú)
            if EXPLORAR_VENTANAS and opciones_submenu:
                print(f"      Explorando ventanas de opciones en [{posicion}] {submenu_info['nombre_padre']}...")
                opciones_con_subsub = list(subsubmenus.keys()) if subsubmenus else []
                ventanas_submenu = explorar_ventanas_submenu_navegacion(
                    hwnd, nombre_menu, nav_pasos, posicion,
                    opciones_submenu, opciones_con_subsub,
                    carpeta, reader
                )
                submenus_encontrados[posicion]['ventanas'] = ventanas_submenu

    return submenus_encontrados


def explorar_subsubmenus_dinamico_navegacion(hwnd, nombre_menu, nav_pasos, posicion_padre, opciones_submenu, carpeta, reader):
    """
    Explora dinámicamente cada opción del submenú para detectar si tiene sub-submenú.
    Versión para menús accedidos por navegación.
    """
    VK_RIGHT = 0x27
    subsubmenus_encontrados = {}

    for pos_sub, nombre_opcion in enumerate(opciones_submenu, 1):
        # Saltar separadores y opciones vacías
        if not nombre_opcion or nombre_opcion.strip() in ['-', '--', '—']:
            continue

        print(f"        [{posicion_padre}.{pos_sub}] {nombre_opcion}...", end=" ", flush=True)

        # Activar ventana
        activar_ventana(hwnd)
        time.sleep(0.5)

        # Abrir menú por navegación
        popups_menu = []
        for intento in range(3):
            enviar_alt_tecla(hwnd, 'a')
            time.sleep(0.7)

            for _ in range(nav_pasos):
                enviar_tecla(hwnd, VK_RIGHT)
                time.sleep(0.3)

            time.sleep(0.8)
            popups_menu = buscar_popup_acb()
            if popups_menu:
                break
            cerrar_menu(hwnd)
            time.sleep(0.3)

        if not popups_menu:
            print("(menú no abrió)")
            cerrar_menu(hwnd)
            time.sleep(0.3)
            continue

        # Navegar hasta la opción padre (primer nivel)
        for _ in range(posicion_padre - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir primer submenú (con Right)
        pyautogui.press('right')
        time.sleep(0.8)

        popups_nivel1 = buscar_popup_acb()
        num_popups_nivel1 = len(popups_nivel1)

        # Navegar hasta la opción del submenú
        for _ in range(pos_sub - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Intentar abrir sub-submenú (con Right)
        pyautogui.press('right')
        time.sleep(1.0)

        popups_nivel2 = buscar_popup_acb()

        if len(popups_nivel2) > num_popups_nivel1:
            # Hay un nuevo popup = tiene sub-submenú
            popup_subsub = max(popups_nivel2, key=lambda p: p['rect'][0])

            img_subsub = capturar_region_menu(popup_subsub['rect'])

            if img_subsub:
                ruta_subsub = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion_padre}_{pos_sub}.png")
                img_subsub.save(ruta_subsub)

                opciones_subsub, _ = extraer_opciones_ocr(img_subsub, reader)

                subsubmenus_encontrados[pos_sub] = {
                    'posicion': pos_sub,
                    'nombre_padre': nombre_opcion,
                    'opciones': opciones_subsub,
                    'screenshot': ruta_subsub
                }

                print(f"-> {len(opciones_subsub)} opciones")
        else:
            print("(sin sub-submenú)")

        # Cerrar todos los menús
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.4)

    return subsubmenus_encontrados


def explorar_subsubmenus_navegacion(hwnd, nombre_menu, nav_pasos, posicion_padre, posiciones_con_flecha, opciones_nombres, carpeta, reader):
    """Explora sub-submenús (nivel 3) para menús accedidos por navegación."""
    VK_RIGHT = 0x27
    subsubmenus_encontrados = {}

    for pos_sub in posiciones_con_flecha:
        nombre_opcion = opciones_nombres[pos_sub - 1] if pos_sub <= len(opciones_nombres) else f"Opción {pos_sub}"
        print(f"        [{posicion_padre}.{pos_sub}] {nombre_opcion}...", end=" ", flush=True)

        # Activar ventana
        activar_ventana(hwnd)
        time.sleep(0.5)

        # Abrir menú por navegación
        popups_menu = []
        for intento in range(3):
            enviar_alt_tecla(hwnd, 'a')
            time.sleep(0.7)

            for _ in range(nav_pasos):
                enviar_tecla(hwnd, VK_RIGHT)
                time.sleep(0.3)

            time.sleep(0.8)
            popups_menu = buscar_popup_acb()
            if popups_menu:
                break
            cerrar_menu(hwnd)
            time.sleep(0.4)

        if not popups_menu:
            print("(menú no abrió)")
            cerrar_menu(hwnd)
            time.sleep(0.3)
            continue

        # Navegar hasta la opción padre (primer nivel de submenú)
        for _ in range(posicion_padre - 1):
            pyautogui.press('down')
            time.sleep(0.1)

        time.sleep(0.3)

        # Abrir primer submenú
        pyautogui.press('right')
        time.sleep(0.8)

        popups_nivel1 = buscar_popup_acb()
        num_popups_nivel1 = len(popups_nivel1)

        # Navegar hasta la opción del submenú
        for _ in range(pos_sub - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir sub-submenú
        pyautogui.press('right')
        time.sleep(1.0)

        popups_nivel2 = buscar_popup_acb()

        if len(popups_nivel2) > num_popups_nivel1:
            popup_subsub = max(popups_nivel2, key=lambda p: p['rect'][0])

            img_subsub = capturar_region_menu(popup_subsub['rect'])

            if img_subsub:
                ruta_subsub = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion_padre}_{pos_sub}.png")
                img_subsub.save(ruta_subsub)

                opciones_subsub, _ = extraer_opciones_ocr(img_subsub, reader)

                subsubmenus_encontrados[pos_sub] = {
                    'posicion': pos_sub,
                    'nombre_padre': nombre_opcion,
                    'opciones': opciones_subsub,
                    'screenshot': ruta_subsub
                }

                print(f"-> {len(opciones_subsub)} opciones")
        else:
            print("(sin sub-submenú)")

        # Cerrar todos los menús
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.15)
        pyautogui.press('escape')
        time.sleep(0.4)

    return subsubmenus_encontrados


def explorar_ventanas_submenu_tecla(hwnd, nombre_menu, tecla, posicion_submenu, opciones_submenu,
                                     opciones_con_flecha_submenu, carpeta, reader):
    """Explora las ventanas de las opciones dentro de un submenú (para menús con tecla)."""
    ventanas_encontradas = {}

    for i, opcion in enumerate(opciones_submenu, 1):
        # Saltar opciones que tienen sub-submenú o son separadores
        if i in opciones_con_flecha_submenu:
            continue
        if opcion.strip() in ['-', '--', '—', 'Salir', 'Cerrar']:
            continue
        if debe_saltar_opcion(opcion):
            print(f"          Ventana [{posicion_submenu}.{i}] {opcion}... (saltado)")
            continue

        print(f"          Ventana [{posicion_submenu}.{i}] {opcion}...", end=" ", flush=True)

        # Obtener ventanas antes
        ventanas_antes = obtener_ventanas_visibles()

        activar_ventana(hwnd)
        time.sleep(0.4)

        # Abrir menú principal
        for intento in range(3):
            enviar_alt_tecla(hwnd, tecla)
            time.sleep(1.0)
            popups = buscar_popup_acb()
            if popups:
                break
            cerrar_menu(hwnd)
            time.sleep(0.3)

        if not popups:
            print("(menú no abrió)")
            continue

        # Navegar hasta la opción con submenú
        for _ in range(posicion_submenu - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir submenú
        pyautogui.press('right')
        time.sleep(0.8)

        # Navegar hasta la opción dentro del submenú
        for _ in range(i - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir la opción con Enter
        pyautogui.press('enter')
        time.sleep(2.0)

        # Manejar diálogos de atención
        manejar_dialogo_atencion(hwnd)
        time.sleep(0.3)

        # Detectar nueva ventana
        ventanas_despues = obtener_ventanas_visibles()
        nueva_ventana = detectar_nueva_ventana(ventanas_antes, ventanas_despues, hwnd)

        elementos_ventana = {
            'nombre': opcion,
            'botones': [],
            'pestanas': [],
            'screenshot': None
        }

        if nueva_ventana:
            titulo_ventana = nueva_ventana.get('titulo', '').lower()
            palabras_dialogo = ['atención', 'atencion', 'confirmación', 'confirmacion',
                               'advertencia', 'aviso', 'error']
            es_dialogo = any(palabra in titulo_ventana for palabra in palabras_dialogo)

            if es_dialogo:
                manejar_dialogo_atencion(hwnd)
            else:
                try:
                    win32gui.SetForegroundWindow(nueva_ventana['hwnd'])
                    time.sleep(0.5)
                except:
                    pass

                img_ventana, rect = capturar_ventana(nueva_ventana['hwnd'])

                if img_ventana and img_ventana.width > 100 and img_ventana.height > 80:
                    nombre_archivo = f"{nombre_menu}_ventana_{posicion_submenu}_{i}.png"
                    ruta_img = os.path.join(carpeta, nombre_archivo)
                    img_ventana.save(ruta_img)
                    elementos_ventana['screenshot'] = ruta_img

                    elementos = extraer_elementos_ventana(img_ventana, reader)
                    elementos_ventana['botones'] = elementos['botones']
                    elementos_ventana['pestanas'] = elementos['pestanas']

                    if elementos_ventana['botones'] or elementos_ventana['pestanas']:
                        ventanas_encontradas[i] = elementos_ventana
                        info = []
                        if elementos_ventana['botones']:
                            info.append(f"{len(elementos_ventana['botones'])} botones")
                        if elementos_ventana['pestanas']:
                            info.append(f"{len(elementos_ventana['pestanas'])} pestañas")
                        print(f"-> {', '.join(info)}")
                    else:
                        print("(sin elementos)")

        if not nueva_ventana or not elementos_ventana['screenshot']:
            print("(sin ventana)")

        # Cerrar todo: usar botón si es necesario (casillas de Renta Anual)
        if requiere_cerrar_con_boton(opcion):
            cerrar_ventana_con_boton_cerrar(hwnd)
        else:
            cerrar_ventana_actual(hwnd)
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.3)

        activar_ventana(hwnd)
        time.sleep(0.3)

    return ventanas_encontradas


def explorar_ventanas_submenu_navegacion(hwnd, nombre_menu, nav_pasos, posicion_submenu, opciones_submenu,
                                          opciones_con_flecha_submenu, carpeta, reader):
    """Explora las ventanas de las opciones dentro de un submenú (para menús por navegación)."""
    VK_RIGHT = 0x27
    ventanas_encontradas = {}

    for i, opcion in enumerate(opciones_submenu, 1):
        # Saltar opciones que tienen sub-submenú o son separadores
        if i in opciones_con_flecha_submenu:
            continue
        if opcion.strip() in ['-', '--', '—', 'Salir', 'Cerrar']:
            continue
        if debe_saltar_opcion(opcion):
            print(f"          Ventana [{posicion_submenu}.{i}] {opcion}... (saltado)")
            continue

        print(f"          Ventana [{posicion_submenu}.{i}] {opcion}...", end=" ", flush=True)

        # Obtener ventanas antes
        ventanas_antes = obtener_ventanas_visibles()

        activar_ventana(hwnd)
        time.sleep(0.4)

        # Abrir menú por navegación
        popups = []
        for intento in range(3):
            enviar_alt_tecla(hwnd, 'a')
            time.sleep(0.7)

            for _ in range(nav_pasos):
                enviar_tecla(hwnd, VK_RIGHT)
                time.sleep(0.3)

            time.sleep(0.8)
            popups = buscar_popup_acb()
            if popups:
                break
            cerrar_menu(hwnd)
            time.sleep(0.4)

        if not popups:
            print("(menú no abrió)")
            continue

        # Navegar hasta la opción con submenú
        for _ in range(posicion_submenu - 1):
            pyautogui.press('down')
            time.sleep(0.1)

        time.sleep(0.3)

        # Abrir submenú
        pyautogui.press('right')
        time.sleep(0.8)

        # Navegar hasta la opción dentro del submenú
        for _ in range(i - 1):
            pyautogui.press('down')
            time.sleep(0.08)

        time.sleep(0.3)

        # Abrir la opción con Enter
        pyautogui.press('enter')
        time.sleep(2.0)

        # Manejar diálogos de atención
        manejar_dialogo_atencion(hwnd)
        time.sleep(0.3)

        # Detectar nueva ventana
        ventanas_despues = obtener_ventanas_visibles()
        nueva_ventana = detectar_nueva_ventana(ventanas_antes, ventanas_despues, hwnd)

        elementos_ventana = {
            'nombre': opcion,
            'botones': [],
            'pestanas': [],
            'screenshot': None
        }

        if nueva_ventana:
            titulo_ventana = nueva_ventana.get('titulo', '').lower()
            palabras_dialogo = ['atención', 'atencion', 'confirmación', 'confirmacion',
                               'advertencia', 'aviso', 'error']
            es_dialogo = any(palabra in titulo_ventana for palabra in palabras_dialogo)

            if es_dialogo:
                manejar_dialogo_atencion(hwnd)
            else:
                try:
                    win32gui.SetForegroundWindow(nueva_ventana['hwnd'])
                    time.sleep(0.5)
                except:
                    pass

                img_ventana, rect = capturar_ventana(nueva_ventana['hwnd'])

                if img_ventana and img_ventana.width > 100 and img_ventana.height > 80:
                    nombre_archivo = f"{nombre_menu}_ventana_{posicion_submenu}_{i}.png"
                    ruta_img = os.path.join(carpeta, nombre_archivo)
                    img_ventana.save(ruta_img)
                    elementos_ventana['screenshot'] = ruta_img

                    elementos = extraer_elementos_ventana(img_ventana, reader)
                    elementos_ventana['botones'] = elementos['botones']
                    elementos_ventana['pestanas'] = elementos['pestanas']

                    if elementos_ventana['botones'] or elementos_ventana['pestanas']:
                        ventanas_encontradas[i] = elementos_ventana
                        info = []
                        if elementos_ventana['botones']:
                            info.append(f"{len(elementos_ventana['botones'])} botones")
                        if elementos_ventana['pestanas']:
                            info.append(f"{len(elementos_ventana['pestanas'])} pestañas")
                        print(f"-> {', '.join(info)}")
                    else:
                        print("(sin elementos)")

        if not nueva_ventana or not elementos_ventana['screenshot']:
            print("(sin ventana)")

        # Cerrar todo: usar botón si es necesario (casillas de Renta Anual)
        if requiere_cerrar_con_boton(opcion):
            cerrar_ventana_con_boton_cerrar(hwnd)
        else:
            cerrar_ventana_actual(hwnd)
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.3)

        activar_ventana(hwnd)
        time.sleep(0.3)

    return ventanas_encontradas


def explorar_menu_navegacion(hwnd, nombre, pasos, carpeta, reader, explorar_subs=False, explorar_ventanas=False):
    """Explora un menú navegando con flechas desde Archivos. Explora de manera ordenada."""
    max_intentos = 3
    popups = []
    VK_RIGHT = 0x27

    for intento in range(max_intentos):
        activar_ventana(hwnd)
        time.sleep(0.3)

        enviar_alt_tecla(hwnd, 'a')
        time.sleep(0.7)

        for i in range(pasos):
            enviar_tecla(hwnd, VK_RIGHT)
            time.sleep(0.3)

        time.sleep(0.8)
        popups = buscar_popup_acb()

        if popups:
            break

        if intento < max_intentos - 1:
            print(f"    Reintentando ({intento + 2}/{max_intentos})...")
            cerrar_menu(hwnd)
            time.sleep(0.4)

    encontrado = len(popups) > 0
    opciones = []
    opciones_con_flecha = []

    ruta = os.path.join(carpeta, f"{nombre}.png")
    pyautogui.screenshot().save(ruta)

    if encontrado and popups:
        popup_rect = popups[0]['rect']
        img_menu = capturar_region_menu(popup_rect)

        if img_menu:
            ruta_menu = os.path.join(carpeta, f"{nombre}_menu.png")
            img_menu.save(ruta_menu)

            print(f"    Analizando con OCR...")
            opciones, opciones_con_flecha = extraer_opciones_ocr(img_menu, reader)

            if opciones_con_flecha:
                print(f"    Detectadas {len(opciones_con_flecha)} opciones con submenú: {opciones_con_flecha}")

    cerrar_menu(hwnd)
    time.sleep(0.5)

    # Explorar TODAS las opciones de manera ordenada
    submenus = {}
    ventanas_opciones = {}

    if opciones and (explorar_subs or explorar_ventanas):
        print(f"    Explorando opciones en orden...")

        for i, opcion in enumerate(opciones, 1):
            if opcion.strip() in ['-', '--', '—', 'Salir', 'Cerrar']:
                continue
            if debe_saltar_opcion(opcion):
                print(f"      [{i}] {opcion}... (saltado)")
                continue

            if i in opciones_con_flecha:
                if explorar_subs:
                    print(f"      [{i}] {opcion} >>")
                    submenu_info = explorar_submenu_individual_navegacion(
                        hwnd, nombre, pasos, i, opcion, carpeta, reader
                    )
                    if submenu_info:
                        submenus[i] = submenu_info
            else:
                if explorar_ventanas:
                    print(f"      [{i}] {opcion}...", end=" ", flush=True)
                    elementos = explorar_opcion_menu(
                        hwnd, nombre, None, pasos, i, opcion, carpeta, reader, ""
                    )
                    if elementos['botones'] or elementos['pestanas']:
                        ventanas_opciones[i] = elementos
                        info_elementos = []
                        if elementos['botones']:
                            info_elementos.append(f"{len(elementos['botones'])} botones")
                        if elementos['pestanas']:
                            info_elementos.append(f"{len(elementos['pestanas'])} pestañas")
                        print(f"-> {', '.join(info_elementos)}")
                    else:
                        print("(sin elementos detectados)")

    return encontrado, ruta, opciones, submenus, ventanas_opciones


def explorar_submenu_individual_navegacion(hwnd, nombre_menu, nav_pasos, posicion, nombre_opcion, carpeta, reader):
    """Explora un submenú individual para menús por navegación."""
    VK_RIGHT = 0x27
    submenu_info = {
        'posicion': posicion,
        'nombre_padre': nombre_opcion,
        'opciones': [],
        'screenshot': None,
        'submenus': {},
        'ventanas': {}
    }

    activar_ventana(hwnd)
    time.sleep(0.5)

    popups_menu = []
    for intento in range(3):
        enviar_alt_tecla(hwnd, 'a')
        time.sleep(0.7)

        for _ in range(nav_pasos):
            enviar_tecla(hwnd, VK_RIGHT)
            time.sleep(0.3)

        time.sleep(0.8)
        popups_menu = buscar_popup_acb()
        if popups_menu:
            break
        cerrar_menu(hwnd)
        time.sleep(0.4)

    if not popups_menu:
        print(f"        (menú no abrió)")
        return None

    num_popups_antes = len(popups_menu)

    for _ in range(posicion - 1):
        pyautogui.press('down')
        time.sleep(0.1)

    time.sleep(0.3)
    pyautogui.press('right')
    time.sleep(1.0)

    popups_despues = buscar_popup_acb()

    if len(popups_despues) > num_popups_antes:
        popup_submenu = max(popups_despues, key=lambda p: p['rect'][0])
        img_submenu = capturar_region_menu(popup_submenu['rect'])

        if img_submenu:
            ruta_submenu = os.path.join(carpeta, f"{nombre_menu}_sub_{posicion}.png")
            img_submenu.save(ruta_submenu)

            opciones_submenu, opciones_submenu_con_flecha = extraer_opciones_ocr(img_submenu, reader)

            submenu_info['opciones'] = opciones_submenu
            submenu_info['screenshot'] = ruta_submenu

            print(f"        -> {len(opciones_submenu)} opciones")

            pyautogui.press('escape')
            time.sleep(0.2)
            pyautogui.press('escape')
            time.sleep(0.2)
            pyautogui.press('escape')
            time.sleep(0.4)

            # Explorar opciones del submenú de manera ordenada
            if EXPLORAR_VENTANAS and opciones_submenu:
                for j, sub_opcion in enumerate(opciones_submenu, 1):
                    if sub_opcion.strip() in ['-', '--', '—', 'Salir', 'Cerrar']:
                        continue
                    if debe_saltar_opcion(sub_opcion):
                        print(f"          [{posicion}.{j}] {sub_opcion}... (saltado)")
                        continue

                    if j in opciones_submenu_con_flecha:
                        print(f"          [{posicion}.{j}] {sub_opcion} >>")
                        # Sub-submenú (nivel 3)
                        subsubmenu_info = explorar_subsubmenu_individual_navegacion(
                            hwnd, nombre_menu, nav_pasos, posicion, j, sub_opcion, carpeta, reader
                        )
                        if subsubmenu_info:
                            submenu_info['submenus'][j] = subsubmenu_info
                    else:
                        print(f"          [{posicion}.{j}] {sub_opcion}...", end=" ", flush=True)
                        elementos = explorar_opcion_submenu_navegacion(
                            hwnd, nombre_menu, nav_pasos, posicion, j, sub_opcion, carpeta, reader
                        )
                        if elementos and (elementos.get('botones') or elementos.get('pestanas')):
                            submenu_info['ventanas'][j] = elementos
                            info = []
                            if elementos.get('botones'):
                                info.append(f"{len(elementos['botones'])} botones")
                            if elementos.get('pestanas'):
                                info.append(f"{len(elementos['pestanas'])} pestañas")
                            print(f"-> {', '.join(info)}")
                        else:
                            print("(sin elementos)")

            return submenu_info
    else:
        print(f"        (sin submenú)")

    pyautogui.press('escape')
    time.sleep(0.2)
    pyautogui.press('escape')
    time.sleep(0.2)
    pyautogui.press('escape')
    time.sleep(0.4)

    return submenu_info if submenu_info['opciones'] else None


def explorar_opcion_submenu_navegacion(hwnd, nombre_menu, nav_pasos, pos_submenu, pos_opcion, nombre_opcion, carpeta, reader):
    """Abre una opción de un submenú para menús por navegación."""
    VK_RIGHT = 0x27
    elementos = {
        'nombre': nombre_opcion,
        'botones': [],
        'pestanas': [],
        'screenshot': None
    }

    ventanas_antes = obtener_ventanas_visibles()

    activar_ventana(hwnd)
    time.sleep(0.4)

    popups = []
    for intento in range(3):
        enviar_alt_tecla(hwnd, 'a')
        time.sleep(0.7)

        for _ in range(nav_pasos):
            enviar_tecla(hwnd, VK_RIGHT)
            time.sleep(0.3)

        time.sleep(0.8)
        popups = buscar_popup_acb()
        if popups:
            break
        cerrar_menu(hwnd)
        time.sleep(0.4)

    if not popups:
        return elementos

    for _ in range(pos_submenu - 1):
        pyautogui.press('down')
        time.sleep(0.1)

    time.sleep(0.3)
    pyautogui.press('right')
    time.sleep(0.8)

    for _ in range(pos_opcion - 1):
        pyautogui.press('down')
        time.sleep(0.08)

    time.sleep(0.3)
    pyautogui.press('enter')
    time.sleep(2.0)

    manejar_dialogo_atencion(hwnd)
    time.sleep(0.3)

    ventanas_despues = obtener_ventanas_visibles()
    nueva_ventana = detectar_nueva_ventana(ventanas_antes, ventanas_despues, hwnd)

    if nueva_ventana:
        titulo_ventana = nueva_ventana.get('titulo', '').lower()
        palabras_dialogo = ['atención', 'atencion', 'confirmación', 'confirmacion',
                           'advertencia', 'aviso', 'error']
        es_dialogo = any(palabra in titulo_ventana for palabra in palabras_dialogo)

        if es_dialogo:
            manejar_dialogo_atencion(hwnd)
        else:
            try:
                win32gui.SetForegroundWindow(nueva_ventana['hwnd'])
                time.sleep(0.5)
            except:
                pass

            img_ventana, rect = capturar_ventana(nueva_ventana['hwnd'])

            if img_ventana and img_ventana.width > 100 and img_ventana.height > 80:
                nombre_archivo = f"{nombre_menu}_ventana_{pos_submenu}_{pos_opcion}.png"
                ruta_img = os.path.join(carpeta, nombre_archivo)
                img_ventana.save(ruta_img)
                elementos['screenshot'] = ruta_img

                elems = extraer_elementos_ventana(img_ventana, reader)
                elementos['botones'] = elems['botones']
                elementos['pestanas'] = elems['pestanas']

            cerrar_ventana_actual(hwnd)
            time.sleep(0.3)

    # Asegurar cierre completo de todas las ventanas
    for _ in range(3):
        cerrar_ventana_actual(hwnd)
        time.sleep(0.2)
        pyautogui.press('escape')
        time.sleep(0.2)
        try:
            hwnd_actual = win32gui.GetForegroundWindow()
            if hwnd_actual == hwnd:
                break
        except:
            pass

    activar_ventana(hwnd)
    time.sleep(0.3)

    return elementos


def explorar_subsubmenu_individual_navegacion(hwnd, nombre_menu, nav_pasos, pos_submenu, pos_opcion, nombre_opcion, carpeta, reader):
    """Explora un sub-submenú para menús por navegación."""
    VK_RIGHT = 0x27
    subsubmenu_info = {
        'posicion': pos_opcion,
        'nombre_padre': nombre_opcion,
        'opciones': [],
        'screenshot': None
    }

    activar_ventana(hwnd)
    time.sleep(0.5)

    popups = []
    for intento in range(3):
        enviar_alt_tecla(hwnd, 'a')
        time.sleep(0.7)

        for _ in range(nav_pasos):
            enviar_tecla(hwnd, VK_RIGHT)
            time.sleep(0.3)

        time.sleep(0.8)
        popups = buscar_popup_acb()
        if popups:
            break
        cerrar_menu(hwnd)
        time.sleep(0.4)

    if not popups:
        return None

    for _ in range(pos_submenu - 1):
        pyautogui.press('down')
        time.sleep(0.1)

    time.sleep(0.3)
    pyautogui.press('right')
    time.sleep(0.8)

    popups_nivel1 = buscar_popup_acb()
    num_popups_nivel1 = len(popups_nivel1)

    for _ in range(pos_opcion - 1):
        pyautogui.press('down')
        time.sleep(0.08)

    time.sleep(0.3)
    pyautogui.press('right')
    time.sleep(1.0)

    popups_nivel2 = buscar_popup_acb()

    if len(popups_nivel2) > num_popups_nivel1:
        popup_subsub = max(popups_nivel2, key=lambda p: p['rect'][0])
        img_subsub = capturar_region_menu(popup_subsub['rect'])

        if img_subsub:
            ruta_subsub = os.path.join(carpeta, f"{nombre_menu}_sub_{pos_submenu}_{pos_opcion}.png")
            img_subsub.save(ruta_subsub)

            opciones_subsub, _ = extraer_opciones_ocr(img_subsub, reader)

            subsubmenu_info['opciones'] = opciones_subsub
            subsubmenu_info['screenshot'] = ruta_subsub

            print(f"            -> {len(opciones_subsub)} opciones")

    pyautogui.press('escape')
    time.sleep(0.15)
    pyautogui.press('escape')
    time.sleep(0.15)
    pyautogui.press('escape')
    time.sleep(0.15)
    pyautogui.press('escape')
    time.sleep(0.4)

    return subsubmenu_info if subsubmenu_info['opciones'] else None


def generar_reporte(resultados, archivo_salida):
    """Genera el reporte de menús en formato texto."""

    with open(archivo_salida, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("  REPORTE DE MENUS - CONTABLE CONTADOR SQL 2026\n")
        f.write(f"  Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("  (Opciones descubiertas automaticamente con OCR)\n")
        f.write("=" * 80 + "\n\n")

        f.write("BARRA DE MENU PRINCIPAL:\n")
        f.write("  Archivos | Proceso | Gestion Financiera | Gestion Contable | ")
        f.write("Reportes Sunat | Utilitarios | ?\n\n")

        num_menu = 1
        total_opciones = 0

        for res in resultados:
            nombre = res['nombre']
            tecla = res.get('tecla')
            nav_pasos = res.get('nav_pasos')
            opciones = res.get('opciones', [])

            f.write("=" * 80 + "\n")

            tecla_info = ""
            if tecla:
                tecla_info = f" (Alt+{tecla.upper()})"
            elif nav_pasos:
                tecla_info = " (navegacion con flechas)"

            f.write(f"  {num_menu}. MENU: {nombre.replace('_', ' ').upper()}{tecla_info}\n")
            f.write("=" * 80 + "\n")

            if opciones:
                submenus = res.get('submenus', {})
                ventanas = res.get('ventanas', {})
                for i, opcion in enumerate(opciones, 1):
                    # Verificar si esta opción tiene submenú
                    if i in submenus:
                        f.write(f"  {num_menu}.{i}.  {opcion}  ►\n")
                        # Listar opciones del submenú
                        sub_opts = submenus[i].get('opciones', [])
                        subsubmenus = submenus[i].get('submenus', {})
                        ventanas_submenu = submenus[i].get('ventanas', {})
                        for j, sub_opt in enumerate(sub_opts, 1):
                            # Verificar si esta sub-opción tiene sub-submenú
                            if j in subsubmenus:
                                f.write(f"        {num_menu}.{i}.{j}  {sub_opt}  ►\n")
                                # Listar opciones del sub-submenú
                                subsub_opts = subsubmenus[j].get('opciones', [])
                                for k, subsub_opt in enumerate(subsub_opts, 1):
                                    f.write(f"              {num_menu}.{i}.{j}.{k}  {subsub_opt}\n")
                                total_opciones += len(subsub_opts)
                            else:
                                f.write(f"        {num_menu}.{i}.{j}  {sub_opt}\n")
                                # Mostrar elementos de la ventana del submenú si existen
                                if j in ventanas_submenu:
                                    v = ventanas_submenu[j]
                                    if v.get('pestanas'):
                                        f.write(f"              Pestañas: {' | '.join(v['pestanas'])}\n")
                                    if v.get('botones'):
                                        f.write(f"              Botones: {' | '.join(v['botones'])}\n")
                        total_opciones += len(sub_opts)
                    else:
                        f.write(f"  {num_menu}.{i}.  {opcion}\n")
                        # Mostrar elementos de la ventana si existen
                        if i in ventanas:
                            v = ventanas[i]
                            if v.get('pestanas'):
                                f.write(f"        Pestañas: {' | '.join(v['pestanas'])}\n")
                            if v.get('botones'):
                                f.write(f"        Botones: {' | '.join(v['botones'])}\n")
                total_opciones += len(opciones)
            else:
                f.write("  (No se detectaron opciones - ver screenshot)\n")
                f.write(f"  Screenshot: {res.get('screenshot', 'N/A')}\n")

            f.write("\n")
            num_menu += 1

        # Resumen
        f.write("=" * 80 + "\n")
        f.write("  RESUMEN\n")
        f.write("=" * 80 + "\n")
        f.write(f"  Total de menus explorados: {len(resultados)}\n")
        f.write(f"  Total de opciones descubiertas: {total_opciones}\n")
        f.write("\n")

        # Teclas de acceso
        f.write("=" * 80 + "\n")
        f.write("  TECLAS DE ACCESO RAPIDO\n")
        f.write("=" * 80 + "\n")
        for res in resultados:
            if res.get('tecla'):
                f.write(f"  Alt+{res['tecla'].upper()}  ->  {res['nombre'].replace('_', ' ')}\n")
        f.write("\n")

        # Notas
        f.write("=" * 80 + "\n")
        f.write("  NOTAS\n")
        f.write("=" * 80 + "\n")
        f.write("  - Opciones extraidas automaticamente con OCR (EasyOCR)\n")
        f.write("  - Gestion Financiera y Gestion Contable requieren navegacion\n")
        f.write("  - Screenshots guardadas en: screenshots_menus/\n")
        f.write("=" * 80 + "\n")

    return archivo_salida


def generar_reporte_arbol(resultados, archivo_salida):
    """Genera el reporte de menús en formato de árbol jerárquico."""

    with open(archivo_salida, 'w', encoding='utf-8') as f:
        f.write("REPORTE DE MENUS - CONTABLE CONTADOR SQL 2026\n")
        f.write(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("Formato: Árbol jerárquico\n")
        f.write("=" * 60 + "\n\n")

        for res in resultados:
            nombre_menu = res['nombre'].replace('_', ' ')
            opciones = res.get('opciones', [])
            submenus = res.get('submenus', {})
            ventanas = res.get('ventanas', {})

            # Escribir nombre del menú principal
            f.write(f"{nombre_menu}\n")

            if not opciones:
                f.write("└── (Sin opciones detectadas)\n")
                f.write("\n")
                continue

            # Procesar cada opción del menú
            for i, opcion in enumerate(opciones, 1):
                es_ultimo_menu = (i == len(opciones))
                prefijo_menu = "└── " if es_ultimo_menu else "├── "
                cont_menu = "    " if es_ultimo_menu else "│   "

                # Verificar si es separador
                if opcion == '-':
                    f.write(f"{prefijo_menu}───────\n")
                    continue

                # Verificar si tiene submenú
                if i in submenus:
                    f.write(f"{prefijo_menu}{opcion}\n")

                    # Procesar submenú
                    sub_opts = submenus[i].get('opciones', [])
                    subsubmenus = submenus[i].get('submenus', {})
                    ventanas_submenu = submenus[i].get('ventanas', {})

                    for j, sub_opt in enumerate(sub_opts, 1):
                        es_ultimo_sub = (j == len(sub_opts))
                        prefijo_sub = "└── " if es_ultimo_sub else "├── "
                        cont_sub = "    " if es_ultimo_sub else "│   "

                        # Verificar si es separador
                        if sub_opt == '-':
                            f.write(f"{cont_menu}{prefijo_sub}───────\n")
                            continue

                        # Verificar si tiene sub-submenú
                        if j in subsubmenus:
                            f.write(f"{cont_menu}{prefijo_sub}{sub_opt}\n")

                            # Procesar sub-submenú
                            subsub_opts = subsubmenus[j].get('opciones', [])
                            ventanas_subsub = subsubmenus[j].get('ventanas', {})

                            for k, subsub_opt in enumerate(subsub_opts, 1):
                                es_ultimo_subsub = (k == len(subsub_opts))
                                prefijo_subsub = "└── " if es_ultimo_subsub else "├── "
                                cont_subsub = "    " if es_ultimo_subsub else "│   "

                                # Verificar si es separador
                                if subsub_opt == '-':
                                    f.write(f"{cont_menu}{cont_sub}{prefijo_subsub}───────\n")
                                    continue

                                # Verificar si tiene ventana con pestañas/botones
                                if k in ventanas_subsub:
                                    v = ventanas_subsub[k]
                                    _escribir_opcion_con_ventana(f, subsub_opt, v,
                                        f"{cont_menu}{cont_sub}", prefijo_subsub, cont_subsub)
                                else:
                                    f.write(f"{cont_menu}{cont_sub}{prefijo_subsub}{subsub_opt}\n")
                        else:
                            # Sub-opción sin sub-submenú
                            if j in ventanas_submenu:
                                v = ventanas_submenu[j]
                                _escribir_opcion_con_ventana(f, sub_opt, v,
                                    cont_menu, prefijo_sub, cont_sub)
                            else:
                                f.write(f"{cont_menu}{prefijo_sub}{sub_opt}\n")
                else:
                    # Opción sin submenú
                    if i in ventanas:
                        v = ventanas[i]
                        _escribir_opcion_con_ventana(f, opcion, v, "", prefijo_menu, cont_menu)
                    else:
                        f.write(f"{prefijo_menu}{opcion}\n")

            f.write("\n")

    return archivo_salida


def _escribir_opcion_con_ventana(f, nombre_opcion, ventana, prefijo_padre, prefijo_actual, cont_actual):
    """Escribe una opción con su ventana (pestañas, botones, árbol lateral) en formato árbol."""
    pestanas = ventana.get('pestanas', [])
    botones = ventana.get('botones', [])
    arbol_lateral = ventana.get('arbol_lateral', [])

    # Filtrar pestañas y botones vacíos
    pestanas = [p for p in pestanas if p and p.strip()]
    botones = [b for b in botones if b and b.strip()]

    f.write(f"{prefijo_padre}{prefijo_actual}{nombre_opcion}\n")

    # Si tiene árbol lateral (ventana de pantalla completa), mostrarlo
    if arbol_lateral:
        for idx, item in enumerate(arbol_lateral):
            es_ultimo = (idx == len(arbol_lateral) - 1)
            nivel = item.get('nivel', 0)
            texto = item.get('texto', '')

            # Crear indentación según nivel
            indent = "    " * nivel
            prefijo_item = "└── " if es_ultimo else "├── "

            f.write(f"{prefijo_padre}{cont_actual}{indent}{prefijo_item}{texto}\n")

    # Si tiene pestañas, mostrarlas como subniveles
    elif pestanas:
        for idx, pestana in enumerate(pestanas):
            es_ultimo = (idx == len(pestanas) - 1) and not botones
            prefijo_pest = "└── " if es_ultimo else "├── "
            cont_pest = "    " if es_ultimo else "│   "

            f.write(f"{prefijo_padre}{cont_actual}{prefijo_pest}{pestana}\n")

        # Mostrar botones al final si existen
        if botones:
            botones_str = "\\".join(botones)
            f.write(f"{prefijo_padre}{cont_actual}└── {botones_str}\n")

    # Si NO tiene pestañas pero sí botones, mostrar botones unidos con \
    elif botones:
        botones_str = "\\".join(botones)
        f.write(f"{prefijo_padre}{cont_actual}└── {botones_str}\n")


def main():
    print("=" * 70)
    print("  EXPLORADOR COMPLETO DE MENUS (con OCR)")
    print("  Contable Contador SQL 2026")
    print("=" * 70)

    # Inicializar OCR
    reader = inicializar_ocr()
    print("OCR inicializado.\n")

    # Buscar ventana
    hwnd, titulo = encontrar_ventana()
    if not hwnd:
        print("\n[ERROR] No se encontro la aplicacion Contable Contador SQL.")
        print("Asegurate de que este abierta.")
        return

    print(f"Ventana: {titulo}")
    print(f"Handle: {hwnd}")

    # Crear carpeta para screenshots
    carpeta = "screenshots_menus"
    if not os.path.exists(carpeta):
        os.makedirs(carpeta)

    print(f"\nScreenshots se guardaran en: {carpeta}/")

    # Explorar cada menú
    print("\n" + "-" * 70)
    print("  EXPLORANDO MENUS...")
    print("-" * 70)

    resultados = []

    for config in MENUS_CONFIG:
        nombre = config['nombre']

        # Saltar todos los menús excepto Reportes_Sunat
        # if nombre != "Reportes_Sunat":
        #     continue

        tecla = config.get('tecla')
        nav_pasos = config.get('nav_pasos')
        explorar_subs = config.get('explorar_submenus', False)

        if tecla:
            print(f"\n  [{nombre}] Usando Alt+{tecla.upper()}...")
            ok, ruta, opciones, submenus, ventanas = explorar_menu_tecla(
                hwnd, nombre, tecla, carpeta, reader,
                explorar_subs=explorar_subs, explorar_ventanas=EXPLORAR_VENTANAS
            )

        elif nav_pasos:
            print(f"\n  [{nombre}] Navegando {nav_pasos} pasos...")
            ok, ruta, opciones, submenus, ventanas = explorar_menu_navegacion(
                hwnd, nombre, nav_pasos, carpeta, reader,
                explorar_subs=explorar_subs, explorar_ventanas=EXPLORAR_VENTANAS
            )
        else:
            ok, ruta, opciones, submenus, ventanas = False, None, [], {}, {}

        status = "OK" if ok else "??"
        print(f"    [{status}] {len(opciones)} opciones encontradas")

        if submenus:
            print(f"    [{len(submenus)}] submenús con flecha detectados")

        if ventanas:
            print(f"    [{len(ventanas)}] ventanas exploradas")

        resultados.append({
            'nombre': nombre,
            'tecla': tecla,
            'nav_pasos': nav_pasos,
            'encontrado': ok,
            'screenshot': ruta,
            'opciones': opciones,
            'submenus': submenus,
            'ventanas': ventanas
        })

    # Generar reporte
    print("\n" + "-" * 70)
    print("  GENERANDO REPORTE...")
    print("-" * 70)

    archivo_reporte = "REPORTE_MENUS.txt"
    generar_reporte(resultados, archivo_reporte)
    print(f"\n  Reporte guardado: {archivo_reporte}")

    archivo_reporte_arbol = "REPORTE_MENUS_ARBOL.txt"
    generar_reporte_arbol(resultados, archivo_reporte_arbol)
    print(f"  Reporte árbol guardado: {archivo_reporte_arbol}")

    # Mostrar resumen
    print("\n" + "=" * 70)
    print("  RESUMEN")
    print("=" * 70)

    total = 0
    print(f"\n  {'Menu':<25} {'Metodo':<15} {'Opciones':<10}")
    print("  " + "-" * 50)

    for res in resultados:
        if res['tecla']:
            metodo = f"Alt+{res['tecla'].upper()}"
        else:
            metodo = "Navegacion"
        num_opts = len(res['opciones'])
        total += num_opts
        print(f"  {res['nombre']:<25} {metodo:<15} {num_opts:<10}")

    print("  " + "-" * 50)
    print(f"  {'TOTAL':<25} {'':<15} {total:<10}")

    print("\n" + "=" * 70)
    print("  ARCHIVOS GENERADOS")
    print("=" * 70)
    print(f"\n  Reporte: {archivo_reporte}")
    print(f"  Reporte árbol: {archivo_reporte_arbol}")
    print(f"  Screenshots: {carpeta}/")
    print()


if __name__ == "__main__":
    main()
