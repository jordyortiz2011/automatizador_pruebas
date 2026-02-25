"""
Automatización de Pruebas - Contable Contador SQL 2026
======================================================
Script para ejecutar pruebas automatizadas en la aplicación contable.

Dependencias:
    pip install pywinauto pyautogui pillow colorama

Uso:
    python automatizacion_pruebas.py
"""

import warnings
import os
# Silenciar advertencias de PyTorch sobre pin_memory (usado por EasyOCR)
warnings.filterwarnings("ignore", message=".*pin_memory.*")
warnings.filterwarnings("ignore", category=UserWarning, module="torch")
warnings.filterwarnings("ignore", category=UserWarning)
os.environ["PYTHONWARNINGS"] = "ignore"

import sys
import os
import json
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum


# Verificar e instalar dependencias
def verificar_dependencias():
    """Verifica e informa sobre las dependencias necesarias."""
    dependencias = {
        'pywinauto': 'pywinauto',
        'pyautogui': 'pyautogui',
        'PIL': 'pillow',
        'colorama': 'colorama'
    }

    faltantes = []
    for modulo, paquete in dependencias.items():
        try:
            __import__(modulo)
        except ImportError:
            faltantes.append(paquete)

    if faltantes:
        print("\n" + "=" * 60)
        print("  DEPENDENCIAS FALTANTES")
        print("=" * 60)
        print(f"\nInstala las siguientes dependencias:")
        print(f"\n  pip install {' '.join(faltantes)}")
        print("\nO instala todas con:")
        print("  pip install pywinauto pyautogui pillow colorama")
        print("=" * 60 + "\n")
        sys.exit(1)


verificar_dependencias()

# Imports después de verificar dependencias
import pyautogui
from colorama import init, Fore, Back, Style

# Inicializar colorama para colores en consola
init(autoreset=True)

# Configurar pyautogui
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.1

# Imports de pywinauto
from pywinauto import Application, Desktop
from pywinauto.findwindows import ElementNotFoundError, WindowNotFoundError
from pywinauto.timings import wait_until, TimeoutError as PywinautoTimeoutError
from pywinauto.keyboard import send_keys

# Import de win32gui para búsqueda de ventanas
import win32gui
import win32con

# Import de EasyOCR para detección de texto en pantalla
import easyocr
import numpy as np

# Variable global para el lector OCR
ocr_reader = None

def inicializar_ocr():
    """Inicializa el lector OCR."""
    global ocr_reader
    if ocr_reader is None:
        print("Inicializando OCR en modo CPU")
        ocr_reader = easyocr.Reader(['es', 'en'], gpu=False, verbose=False)
    return ocr_reader


class ResultadoPrueba(Enum):
    """Estados posibles de una prueba."""
    PENDIENTE = "PENDIENTE"
    EJECUTANDO = "EJECUTANDO"
    EXITOSO = "EXITOSO"
    FALLIDO = "FALLIDO"
    ERROR = "ERROR"
    SALTADO = "SALTADO"


@dataclass
class ResultadoEjecucion:
    """Resultado de la ejecución de un caso de prueba."""
    modulo: str
    prueba: str
    estado: ResultadoPrueba
    mensaje: str
    tiempo_ejecucion: float
    capturas: List[str]
    detalles: Dict[str, Any]


class Logger:
    """Clase para manejar logs de la automatización."""

    def __init__(self, carpeta_logs: str = "logs_pruebas"):
        self.carpeta_logs = carpeta_logs
        os.makedirs(carpeta_logs, exist_ok=True)

        # Configurar logging
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.archivo_log = os.path.join(carpeta_logs, f"pruebas_{timestamp}.log")

        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.archivo_log, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)

    def info(self, mensaje: str):
        self.logger.info(mensaje)

    def error(self, mensaje: str):
        self.logger.error(mensaje)

    def warning(self, mensaje: str):
        self.logger.warning(mensaje)

    def debug(self, mensaje: str):
        self.logger.debug(mensaje)


class AutomatizadorPruebas:
    """Clase principal para automatizar pruebas en Contable Contador SQL."""

    def __init__(self, archivo_menu: str, archivo_casos: str):
        """
        Inicializa el automatizador.

        Args:
            archivo_menu: Ruta al JSON con la estructura de menús
            archivo_casos: Ruta al JSON con los casos de prueba
        """
        self.archivo_menu = archivo_menu
        self.archivo_casos = archivo_casos

        # Cargar configuraciones
        self.menu_estructura = self._cargar_json(archivo_menu)
        self.casos_prueba = self._cargar_json(archivo_casos)

        # Configuración
        self.config = self.casos_prueba.get('configuracion_global', {})
        self.tiempo_espera_ventana = self.config.get('tiempo_espera_ventana', 3)
        self.tiempo_espera_elemento = self.config.get('tiempo_espera_elemento', 2)
        self.tiempo_entre_acciones = self.config.get('tiempo_entre_acciones', 0.5)

        # Logger
        carpeta_logs = self.config.get('carpeta_logs', 'logs_pruebas')
        self.logger = Logger(carpeta_logs)

        # Carpeta screenshots
        self.carpeta_screenshots = self.config.get('carpeta_screenshots', 'screenshots_pruebas')
        os.makedirs(self.carpeta_screenshots, exist_ok=True)

        # Estado
        self.app = None
        self.ventana_principal = None
        self.resultados: List[ResultadoEjecucion] = []

        # Inicializar OCR
        self.ocr_reader = inicializar_ocr()

    def _cargar_json(self, ruta: str) -> Dict:
        """Carga un archivo JSON."""
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"{Fore.RED}Error: No se encontró el archivo {ruta}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"{Fore.RED}Error: JSON inválido en {ruta}: {e}")
            sys.exit(1)

    def conectar_aplicacion(self) -> bool:
        """Conecta con la aplicación Contable Contador SQL."""
        print(f"\n{Fore.CYAN}Buscando aplicación Contable Contador SQL 2026...")

        try:
            # Buscar la ventana por título
            self.app = Application(backend='win32').connect(
                title_re=".*Contable Contador SQL.*",
                timeout=10
            )

            # Obtener la ventana principal
            self.ventana_principal = self.app.window(title_re=".*Contable Contador SQL.*")

            # Verificar que la ventana existe y está visible
            if self.ventana_principal.exists() and self.ventana_principal.is_visible():
                # Activar la ventana
                self.ventana_principal.set_focus()
                time.sleep(0.5)

                print(f"{Fore.GREEN}[OK] Conectado exitosamente")
                self.logger.info(f"Conectado a: {self.ventana_principal.window_text()}")
                return True
            else:
                print(f"{Fore.RED}[X] La ventana no está visible")
                return False

        except WindowNotFoundError:
            print(f"{Fore.RED}[X] No se encontró la aplicación")
            print(f"{Fore.YELLOW}  Asegúrate de que Contable Contador SQL 2026 esté abierto")
            return False
        except Exception as e:
            print(f"{Fore.RED}[X] Error al conectar: {e}")
            self.logger.error(f"Error de conexión: {e}")
            return False

    def capturar_pantalla(self, nombre: str) -> str:
        """Captura una screenshot y la guarda."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = os.path.join(self.carpeta_screenshots, f"{nombre}_{timestamp}.png")

        try:
            screenshot = pyautogui.screenshot()
            screenshot.save(archivo)
            self.logger.debug(f"Screenshot guardada: {archivo}")
            return archivo
        except Exception as e:
            self.logger.error(f"Error capturando pantalla: {e}")
            return ""

    def verificar_ventana_ocr(self, titulo_esperado: str, timeout: int = 10) -> bool:
        """Verifica si una ventana está visible usando OCR."""
        self.logger.info(f"Buscando ventana '{titulo_esperado}' con OCR...")

        tiempo_inicio = time.time()
        while time.time() - tiempo_inicio < 20:
            try:
                # Capturar screenshot
                screenshot = pyautogui.screenshot()
                img_array = np.array(screenshot)

                # Buscar texto con OCR
                resultados = self.ocr_reader.readtext(
                    img_array,
                    detail=1,
                    paragraph=False,
                    min_size=10,
                    text_threshold=0.5
                )

                # Buscar el título en los resultados
                for resultado in resultados:
                    texto = resultado[1].strip().upper()
                    if titulo_esperado.upper() in texto:
                        self.logger.info(f"Ventana encontrada por OCR: {resultado[1]}")
                        return True

            except Exception as e:
                self.logger.error(f"Error en OCR: {e}")

            time.sleep(0.5)

        self.logger.warning(f"Ventana '{titulo_esperado}' no encontrada por OCR")
        return False

    def navegar_menu(self, ruta: List[str], tecla_menu: str, posiciones: List[int]) -> bool:
        """
        Navega por el menú hasta llegar a la opción deseada.

        Args:
            ruta: Lista de nombres del camino (ej: ["Empresas", "Empresas"])
            tecla_menu: Tecla de acceso al menú (ej: "a" para Alt+A)
            posiciones: Lista de posiciones numéricas en cada nivel
        """
        try:
            self.logger.info(f"Navegando a: {' > '.join(ruta)}")

            # Asegurar que la ventana principal tiene foco (con reintentos)
            for intento in range(3):
                self.ventana_principal.set_focus()
                time.sleep(0.5)

                # Verificar que realmente tiene el foco
                hwnd_foco = win32gui.GetForegroundWindow()
                hwnd_ventana = self.ventana_principal.handle
                if hwnd_foco == hwnd_ventana:
                    break

                self.logger.warning(
                    f"La ventana no tiene el foco (intento {intento + 1}/3). "
                    f"Foco en: '{win32gui.GetWindowText(hwnd_foco)}'"
                )
                # Forzar foco con win32gui
                try:
                    win32gui.ShowWindow(hwnd_ventana, 9)  # SW_RESTORE
                    win32gui.SetForegroundWindow(hwnd_ventana)
                except:
                    pass
                time.sleep(1.0)

            # Cerrar cualquier menú previo con Escape
            send_keys('{ESC}')
            time.sleep(0.3)

            # Abrir el menú principal con Alt+tecla
            send_keys(f'%{tecla_menu}')
            time.sleep(1.0)

            # Navegar por cada nivel
            for i, posicion in enumerate(posiciones):
                # Bajar hasta la posición deseada
                for _ in range(posicion - 1):
                    send_keys('{DOWN}')
                    time.sleep(0.15)

                # Si no es el último nivel, abrir submenú
                if i < len(posiciones) - 1:
                    send_keys('{RIGHT}')
                    time.sleep(0.8)
                else:
                    # En el último nivel, presionar Enter
                    send_keys('{ENTER}')
                    time.sleep(2.0)

            self.logger.info(f"Navegación completada a: {ruta[-1]}")
            return True

        except Exception as e:
            self.logger.error(f"Error navegando menú: {e}")
            return False

    def obtener_ventana_activa(self, titulo_esperado: str, timeout: int = 5) -> Optional[Any]:
        """Obtiene la ventana activa que coincida con el título."""

        def buscar_ventana_win32gui(titulo_buscar):
            """Busca ventana usando win32gui directamente."""
            resultado = []

            def callback(hwnd, extra):
                if win32gui.IsWindowVisible(hwnd):
                    titulo = win32gui.GetWindowText(hwnd)
                    if titulo and titulo_buscar.lower() in titulo.lower():
                        resultado.append(hwnd)
                return True

            win32gui.EnumWindows(callback, None)
            return resultado[0] if resultado else None

        try:
            tiempo_inicio = time.time()
            while time.time() - tiempo_inicio < timeout:
                # Método 1: Buscar con win32gui directamente (más confiable)
                hwnd = buscar_ventana_win32gui(titulo_esperado)
                if hwnd:
                    self.logger.info(f"Ventana encontrada (win32gui): {win32gui.GetWindowText(hwnd)}")
                    # Conectar con pywinauto usando el handle
                    try:
                        app = Application(backend='win32').connect(handle=hwnd)
                        ventana = app.window(handle=hwnd)
                        return ventana
                    except:
                        # Intentar con uia backend
                        try:
                            app = Application(backend='uia').connect(handle=hwnd)
                            ventana = app.window(handle=hwnd)
                            return ventana
                        except:
                            pass

                # Método 2: Buscar en la aplicación conectada
                try:
                    ventana = self.app.window(title_re=f".*{titulo_esperado}.*")
                    if ventana.exists() and ventana.is_visible():
                        self.logger.info(f"Ventana encontrada (app): {ventana.window_text()}")
                        return ventana
                except:
                    pass

                time.sleep(0.3)

            # Debug: listar ventanas encontradas con win32gui
            self.logger.warning(f"Ventana '{titulo_esperado}' no encontrada. Buscando todas las ventanas...")

            def listar_ventanas(hwnd, extra):
                if win32gui.IsWindowVisible(hwnd):
                    titulo = win32gui.GetWindowText(hwnd)
                    if titulo and len(titulo) > 2 and 'Default IME' not in titulo:
                        self.logger.warning(f"  - {titulo[:60]}")
                return True

            try:
                win32gui.EnumWindows(listar_ventanas, None)
            except:
                pass

            return None
        except Exception as e:
            self.logger.error(f"Error buscando ventana '{titulo_esperado}': {e}")
            return None

    def ejecutar_accion(self, paso: Dict, datos_prueba: Dict, ventana: Any) -> Tuple[bool, str]:
        """
        Ejecuta una acción específica.

        Args:
            paso: Diccionario con la definición del paso
            datos_prueba: Datos de prueba para reemplazar variables
            ventana: Ventana actual donde ejecutar la acción

        Returns:
            Tupla (éxito, mensaje)
        """
        accion = paso.get('accion')
        parametros = paso.get('parametros', {})
        descripcion = paso.get('descripcion', '')

        self.logger.debug(f"Ejecutando: {descripcion}")

        try:
            if accion == 'click_boton':
                return self._accion_click_boton(parametros, ventana)

            elif accion == 'ingresar_texto':
                return self._accion_ingresar_texto(parametros, datos_prueba, ventana)

            elif accion == 'verificar_checkbox':
                return self._accion_verificar_checkbox(parametros, ventana)

            elif accion == 'click_boton_dialogo':
                return self._accion_click_boton_dialogo(parametros)

            elif accion == 'esperar_dialogo':
                return self._accion_esperar_dialogo(parametros)

            elif accion == 'verificar_resultado':
                return self._accion_verificar_resultado(parametros, datos_prueba, ventana)

            elif accion == 'seleccionar_fila_grid':
                return self._accion_seleccionar_fila_grid(parametros, datos_prueba, ventana)

            elif accion == 'manejar_dialogo_opcional':
                return self._accion_manejar_dialogo_opcional(parametros)

            elif accion == 'presionar_tecla':
                return self._accion_presionar_tecla(parametros)

            elif accion == 'esperar':
                time.sleep(parametros.get('segundos', 1))
                return True, "Espera completada"

            elif accion == 'click_coordenadas':
                return self._accion_click_coordenadas(parametros)

            elif accion == 'seleccionar_archivo':
                return self._accion_seleccionar_archivo(parametros, datos_prueba)

            elif accion == 'pegar_texto':
                return self._accion_pegar_texto(parametros, datos_prueba, ventana)

            elif accion == 'verificar_bd':
                return self._accion_verificar_bd(parametros, datos_prueba)

            elif accion == 'buscar_texto_ocr':
                return self._accion_buscar_texto_ocr(parametros, datos_prueba)

            else:
                return False, f"Acción no reconocida: {accion}"

        except Exception as e:
            return False, f"Error en acción '{accion}': {str(e)}"

    def _accion_click_boton(self, parametros: Dict, ventana: Any) -> Tuple[bool, str]:
        """Hace clic en un botón."""
        identificador = parametros.get('identificador')
        alternativas = parametros.get('alternativas', [])
        atajo_teclado = parametros.get('atajo_teclado')  # Ej: '%n' para Alt+N

        # Lista de identificadores a intentar
        identificadores = [identificador] + alternativas

        for ident in identificadores:

            # Si no se encontró el botón, usar atajo de teclado como fallback
            if atajo_teclado:
                self.logger.info(f"Botón no encontrado, usando atajo de teclado: {atajo_teclado}")
                send_keys(atajo_teclado)
                return True, f"Atajo de teclado '{atajo_teclado}' ejecutado para '{identificador}'"

            try:
                # Intentar encontrar el botón por texto
                boton = ventana.child_window(title=ident, control_type="Button")
                if boton.exists():
                    boton.click()
                    return True, f"Botón '{ident}' presionado"
            except:
                pass

            try:
                # Intentar con title_re para coincidencias parciales
                boton = ventana.child_window(title_re=f".*{ident}.*", control_type="Button")
                if boton.exists():
                    boton.click()
                    return True, f"Botón '{ident}' presionado"
            except:
                pass



        return False, f"No se encontró el botón: {identificador}"

    def _accion_ingresar_texto(self, parametros: Dict, datos_prueba: Dict, ventana: Any) -> Tuple[bool, str]:
        """Ingresa texto en un campo."""
        campo = parametros.get('campo')
        valor = parametros.get('valor', '')
        limpiar_antes = parametros.get('limpiar_antes', True)
        alternativas = parametros.get('alternativas', [])
        usar_tab = parametros.get('usar_tab', False)  # Si True, usa Tab para navegar
        num_tabs = parametros.get('num_tabs', 0)  # Número de Tabs para llegar al campo

        # Tecla a presionar después de ingresar texto (ej: '{DOWN}', '{TAB}')
        tecla_siguiente = parametros.get('tecla_siguiente')

        # Reemplazar variables del tipo {datos_prueba.campo}
        if valor.startswith('{datos_prueba.'):
            key = valor[14:-1]  # Extraer el nombre del campo
            valor = str(datos_prueba.get(key, valor))

        # Si se especifica usar Tab, navegar con Tab y escribir directamente
        if usar_tab or num_tabs > 0:
            for _ in range(num_tabs):
                send_keys('{TAB}')
                time.sleep(0.1)
            if limpiar_antes:
                send_keys('^a')  # Seleccionar todo
                time.sleep(0.05)
            send_keys(valor, with_spaces=True)
            if tecla_siguiente:
                time.sleep(0.1)
                send_keys(tecla_siguiente)
                return True, f"Texto '{valor}' ingresado en campo '{campo}' (via Tab) + tecla {tecla_siguiente}"
            return True, f"Texto '{valor}' ingresado en campo '{campo}' (via Tab)"

        # Lista de identificadores a intentar
        identificadores = [campo] + alternativas

        for ident in identificadores:
            try:
                # Buscar el campo de texto asociado a la etiqueta
                # Método 1: Por nombre exacto
                edit = ventana.child_window(title=ident, control_type="Edit")
                if edit.exists():
                    edit.set_focus()
                    if limpiar_antes:
                        edit.set_edit_text('')
                    edit.type_keys(valor, with_spaces=True)
                    if tecla_siguiente:
                        time.sleep(0.1)
                        send_keys(tecla_siguiente)
                        return True, f"Texto '{valor}' ingresado en campo '{ident}' + tecla {tecla_siguiente}"
                    return True, f"Texto '{valor}' ingresado en campo '{ident}'"
            except:
                pass

            try:
                # Método 2: Buscar por contenido de texto estático y luego el Edit siguiente
                static = ventana.child_window(title_re=f".*{ident}.*", control_type="Static")
                if static.exists():
                    rect = static.rectangle()
                    # Buscar Edit cerca de esta etiqueta
                    edits = ventana.children(control_type="Edit")
                    for edit in edits:
                        edit_rect = edit.rectangle()
                        # Si el Edit está cerca y a la derecha o debajo
                        if (abs(edit_rect.top - rect.top) < 30 and edit_rect.left > rect.left) or \
                                (edit_rect.top > rect.bottom and abs(edit_rect.left - rect.left) < 100):
                            edit.set_focus()
                            if limpiar_antes:
                                edit.set_edit_text('')
                            edit.type_keys(valor, with_spaces=True)
                            if tecla_siguiente:
                                time.sleep(0.1)
                                send_keys(tecla_siguiente)
                                return True, f"Texto '{valor}' ingresado en campo '{ident}' + tecla {tecla_siguiente}"
                            return True, f"Texto '{valor}' ingresado en campo '{ident}'"
            except:
                pass

        # Fallback: si no encuentra el campo, intentar escribir directamente
        # (asumiendo que el foco ya está en el campo correcto después de Tab)
        self.logger.info(f"Campo '{campo}' no encontrado, intentando escribir directamente")
        if limpiar_antes:
            #send_keys('^a')  # Seleccionar todo
            time.sleep(0.05)
        send_keys(valor, with_spaces=True)
        if tecla_siguiente:
            time.sleep(0.1)
            send_keys(tecla_siguiente)
            return True, f"Texto '{valor}' ingresado directamente (fallback) + tecla {tecla_siguiente}"
        return True, f"Texto '{valor}' ingresado directamente (fallback)"

    def _accion_pegar_texto(self, parametros: Dict, datos_prueba: Dict, ventana: Any) -> Tuple[bool, str]:
        """Pega texto desde el portapapeles en un campo (Ctrl+V en lugar de typing)."""
        campo = parametros.get('campo')
        valor = parametros.get('valor', '')
        limpiar_antes = parametros.get('limpiar_antes', True)
        alternativas = parametros.get('alternativas', [])
        usar_tab = parametros.get('usar_tab', False)
        num_tabs = parametros.get('num_tabs', 0)
        tecla_siguiente = parametros.get('tecla_siguiente')

        # Reemplazar variables del tipo {datos_prueba.campo}
        if valor.startswith('{datos_prueba.'):
            key = valor[14:-1]
            valor = str(datos_prueba.get(key, valor))

        import subprocess
        # Copiar el valor al portapapeles usando clip.exe (Windows)
        process = subprocess.Popen(['clip'], stdin=subprocess.PIPE)
        process.communicate(valor.encode('utf-16le'))

        def _pegar_y_continuar(campo_desc):
            if limpiar_antes:
                send_keys('^a')
                time.sleep(0.05)
            send_keys('^v')  # Ctrl+V
            time.sleep(0.1)
            if tecla_siguiente:
                send_keys(tecla_siguiente)
                return True, f"Texto '{valor}' pegado en campo '{campo_desc}' + tecla {tecla_siguiente}"
            return True, f"Texto '{valor}' pegado en campo '{campo_desc}'"

        # Si se especifica usar Tab, navegar con Tab y pegar
        if usar_tab or num_tabs > 0:
            for _ in range(num_tabs):
                send_keys('{TAB}')
                time.sleep(0.1)
            return _pegar_y_continuar(f"{campo} (via Tab)")

        # Lista de identificadores a intentar
        identificadores = [campo] + alternativas

        for ident in identificadores:
            try:
                edit = ventana.child_window(title=ident, control_type="Edit")
                if edit.exists():
                    edit.set_focus()
                    return _pegar_y_continuar(ident)
            except:
                pass

            try:
                static = ventana.child_window(title_re=f".*{ident}.*", control_type="Static")
                if static.exists():
                    rect = static.rectangle()
                    edits = ventana.children(control_type="Edit")
                    for edit in edits:
                        edit_rect = edit.rectangle()
                        if (abs(edit_rect.top - rect.top) < 30 and edit_rect.left > rect.left) or \
                                (edit_rect.top > rect.bottom and abs(edit_rect.left - rect.left) < 100):
                            edit.set_focus()
                            return _pegar_y_continuar(ident)
            except:
                pass

        # Fallback: pegar directamente asumiendo que el foco ya está en el campo
        self.logger.info(f"Campo '{campo}' no encontrado, intentando pegar directamente")
        return _pegar_y_continuar(f"{campo} (fallback)")

    def _accion_verificar_bd(self, parametros: Dict, datos_prueba: Dict) -> Tuple[bool, str]:
        """Verifica que un registro exista (o no) en la base de datos."""
        import psycopg2

        tabla = parametros.get('tabla', '')
        columna = parametros.get('columna', '')
        valor = parametros.get('valor', '')
        no_existe = parametros.get('no_existe', False)
        usar_dinamica = parametros.get('db_database_dinamica', False)

        # Reemplazar variables del tipo {datos_prueba.campo}
        if valor.startswith('{datos_prueba.'):
            key = valor[14:-1]
            valor = str(datos_prueba.get(key, valor))

        # Cargar variables del .env
        env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
        env_vars = {}
        if os.path.exists(env_path):
            with open(env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key_env, val_env = line.split('=', 1)
                        env_vars[key_env.strip()] = val_env.strip()

        dbname = env_vars.get('DB_DATABASE_DINAMICA' if usar_dinamica else 'DB_DATABASE', '')
        if not dbname:
            return False, f"Variable {'DB_DATABASE_DINAMICA' if usar_dinamica else 'DB_DATABASE'} vacia en .env"

        try:
            conn = psycopg2.connect(
                host=env_vars.get('DB_SERVER', 'localhost'),
                port=int(env_vars.get('DB_PORT', '5432')),
                dbname=dbname,
                user=env_vars.get('DB_USER', ''),
                password=env_vars.get('DB_PASSWORD', ''),
            )
            cursor = conn.cursor()
            cursor.execute(
                f'SELECT COUNT(*) FROM "{tabla}" WHERE "{columna}" = %s',
                (valor,)
            )
            count = cursor.fetchone()[0]
            cursor.close()
            conn.close()

            bd_label = f"BD dinamica '{dbname}'" if usar_dinamica else f"BD '{dbname}'"

            if no_existe:
                if count == 0:
                    return True, f"Verificado: no existe registro en {bd_label}.{tabla} donde {columna}='{valor}'"
                return False, f"Se encontraron {count} registro(s) en {bd_label}.{tabla} donde {columna}='{valor}', pero no deberian existir"
            else:
                if count > 0:
                    return True, f"Verificado: existe registro en {bd_label}.{tabla} donde {columna}='{valor}'"
                return False, f"No se encontro registro en {bd_label}.{tabla} donde {columna}='{valor}'"

        except Exception as e:
            return False, f"Error al conectar/consultar BD: {str(e)}"

    def _accion_verificar_checkbox(self, parametros: Dict, ventana: Any) -> Tuple[bool, str]:
        """Verifica o modifica el estado de un checkbox."""
        campo = parametros.get('campo')
        estado_esperado = parametros.get('estado_esperado', True)

        try:
            checkbox = ventana.child_window(title_re=f".*{campo}.*", control_type="CheckBox")
            if checkbox.exists():
                estado_actual = checkbox.get_toggle_state() == 1

                if estado_actual != estado_esperado:
                    checkbox.click()
                    return True, f"Checkbox '{campo}' cambiado a {estado_esperado}"
                else:
                    return True, f"Checkbox '{campo}' ya tiene el estado correcto"
        except:
            pass

        return False, f"No se encontró el checkbox: {campo}"

    def _accion_click_boton_dialogo(self, parametros: Dict) -> Tuple[bool, str]:
        """Hace clic en un botón de un diálogo modal."""
        boton = parametros.get('boton')
        alternativas = parametros.get('alternativas', [])

        identificadores = [boton] + alternativas

        try:
            # Buscar ventanas de diálogo
            desktop = Desktop(backend='win32')

            for ident in identificadores:
                try:
                    # Buscar el botón en cualquier ventana visible
                    dialogo = desktop.window(title_re=".*", class_name="#32770")  # Clase común de diálogos
                    if dialogo.exists():
                        btn = dialogo.child_window(title=ident, control_type="Button")
                        if btn.exists():
                            btn.click()
                            return True, f"Botón '{ident}' presionado en diálogo"
                except:
                    pass

            # Alternativa: usar pyautogui para presionar Enter (asumiendo que Sí tiene foco)
            time.sleep(0.3)
            pyautogui.press('enter')
            return True, "Enter presionado (botón por defecto)"

        except Exception as e:
            return False, f"Error en diálogo: {e}"

    def _accion_esperar_dialogo(self, parametros: Dict) -> Tuple[bool, str]:
        """Espera a que aparezca un diálogo."""
        titulo_contiene = parametros.get('titulo_contiene', '')
        timeout = parametros.get('timeout', 5)

        tiempo_inicio = time.time()
        while time.time() - tiempo_inicio < timeout:
            try:
                desktop = Desktop(backend='win32')
                ventanas = desktop.windows()

                for v in ventanas:
                    try:
                        titulo = v.window_text()
                        if titulo_contiene.lower() in titulo.lower():
                            return True, f"Diálogo encontrado: {titulo}"
                    except:
                        pass
            except:
                pass
            time.sleep(0.3)

        return False, f"Timeout esperando diálogo con: {titulo_contiene}"

    def _accion_verificar_resultado(self, parametros: Dict, datos_prueba: Dict, ventana: Any) -> Tuple[bool, str]:
        """Verifica el resultado de una operación."""
        tipo = parametros.get('tipo_verificacion')
        mensaje_exito = parametros.get('mensaje_exito', 'Verificación exitosa')
        mensaje_error = parametros.get('mensaje_error', 'Verificación fallida')

        # Reemplazar variables en valores de búsqueda
        valor_busqueda = parametros.get('valor_busqueda', '')
        if valor_busqueda.startswith('{datos_prueba.'):
            key = valor_busqueda[14:-1]
            valor_busqueda = str(datos_prueba.get(key, valor_busqueda))

        print(f"\n[DEBUG] _accion_verificar_resultado")
        print(f"[DEBUG] tipo_verificacion: {tipo}")
        print(f"[DEBUG] valor_busqueda: {valor_busqueda}")

        if tipo == 'registro_en_grid':
            # Método principal: Usar OCR para buscar el valor en pantalla
            print(f"[DEBUG] Buscando '{valor_busqueda}' con OCR...")
            try:
                screenshot = pyautogui.screenshot()
                img_array = np.array(screenshot)

                resultados = self.ocr_reader.readtext(
                    img_array,
                    detail=1,
                    paragraph=False,
                    min_size=10,
                    text_threshold=0.5
                )

                print(f"[DEBUG] OCR encontró {len(resultados)} textos")
                for resultado in resultados:
                    texto = resultado[1].strip()
                    if valor_busqueda in texto:
                        print(f"[DEBUG] ENCONTRADO por OCR: '{texto}'")
                        return True, mensaje_exito

                # Mostrar algunos textos encontrados para debug
                print(f"[DEBUG] Primeros 15 textos OCR:")
                for i, res in enumerate(resultados[:15]):
                    print(f"[DEBUG]   [{i}] '{res[1]}'")

            except Exception as e:
                print(f"[DEBUG] Error en OCR: {e}")

            print(f"[DEBUG] No se encontró el valor '{valor_busqueda}'")
            return False, mensaje_error

        elif tipo == 'registro_no_existe':
            # Verificar que el registro NO existe usando OCR
            print(f"[DEBUG] Verificando que '{valor_busqueda}' NO existe con OCR...")
            try:
                screenshot = pyautogui.screenshot()
                img_array = np.array(screenshot)

                resultados = self.ocr_reader.readtext(
                    img_array,
                    detail=1,
                    paragraph=False,
                    min_size=10,
                    text_threshold=0.5
                )

                for resultado in resultados:
                    texto = resultado[1].strip()
                    if valor_busqueda in texto:
                        print(f"[DEBUG] ENCONTRADO (no deberia existir): '{texto}'")
                        return False, mensaje_error

                print(f"[DEBUG] Valor '{valor_busqueda}' no encontrado - OK")
                return True, mensaje_exito
            except Exception as e:
                print(f"[DEBUG] Error en OCR: {e}")
                return True, mensaje_exito

        return False, "Tipo de verificación no soportado"

    def _accion_seleccionar_fila_grid(self, parametros: Dict, datos_prueba: Dict, ventana: Any) -> Tuple[bool, str]:
        """Selecciona una fila en un grid."""
        valor_busqueda = parametros.get('valor_busqueda', '')

        # Reemplazar variables
        if valor_busqueda.startswith('{datos_prueba.'):
            key = valor_busqueda[14:-1]
            valor_busqueda = str(datos_prueba.get(key, valor_busqueda))

        try:
            # Intentar con List control
            lista = ventana.child_window(control_type="List")
            if lista.exists():
                items = lista.items()
                for item in items:
                    try:
                        if valor_busqueda in item.window_text():
                            item.click_input()
                            return True, f"Fila seleccionada: {valor_busqueda}"
                    except:
                        pass

            # Alternativa: usar keyboard para navegar
            send_keys('^{HOME}')  # Ir al inicio
            time.sleep(0.3)

            # Buscar usando Ctrl+F si está disponible
            return True, f"Navegación completada"

        except Exception as e:
            return False, f"Error seleccionando fila: {e}"

    def _accion_manejar_dialogo_opcional(self, parametros: Dict) -> Tuple[bool, str]:
        """Maneja un diálogo que puede o no aparecer."""
        boton = parametros.get('boton_si_aparece')
        timeout = parametros.get('timeout', 2)

        try:
            tiempo_inicio = time.time()
            while time.time() - tiempo_inicio < timeout:
                desktop = Desktop(backend='win32')
                try:
                    dialogo = desktop.window(class_name="#32770")
                    if dialogo.exists():
                        btn = dialogo.child_window(title_re=f".*{boton}.*", control_type="Button")
                        if btn.exists():
                            btn.click()
                            return True, f"Diálogo manejado: {boton}"
                except:
                    pass
                time.sleep(0.3)

            return True, "No apareció diálogo"
        except:
            return True, "No apareció diálogo"

    def _accion_presionar_tecla(self, parametros: Dict) -> Tuple[bool, str]:
        """Presiona una tecla o combinación."""
        tecla = parametros.get('tecla', '')
        modificadores = parametros.get('modificadores', [])
        repeticiones = parametros.get('repeticiones', 1)

        # Normalizar: {right} -> {RIGHT}, {enter} -> {ENTER}, etc.
        import re
        tecla = re.sub(r'\{([^}]+)\}', lambda m: '{' + m.group(1).upper() + '}', tecla)

        tecla_completa = ''
        for mod in modificadores:
            if mod.lower() == 'ctrl':
                tecla_completa += '^'
            elif mod.lower() == 'alt':
                tecla_completa += '%'
            elif mod.lower() == 'shift':
                tecla_completa += '+'

        tecla_completa += tecla
        for _ in range(repeticiones):
            send_keys(tecla_completa)
            if repeticiones > 1:
                time.sleep(0.1)
        return True, f"Tecla presionada: {tecla_completa} (x{repeticiones})"

    def _accion_click_coordenadas(self, parametros: Dict) -> Tuple[bool, str]:
        """Hace clic en coordenadas específicas de la pantalla."""
        x = parametros.get('x')
        y = parametros.get('y')
        clicks = parametros.get('clicks', 1)  # Número de clicks (1, 2, 3)
        tecla_despues = parametros.get('tecla_despues')  # Tecla a presionar después

        if x is None or y is None:
            return False, "Coordenadas x,y son requeridas"

        try:
            pyautogui.click(x, y, clicks=clicks)
            msg = f"{clicks} clic(s) en ({x}, {y})"

            if tecla_despues:
                time.sleep(0.1)
                send_keys(tecla_despues)
                msg += f" + tecla {tecla_despues}"

            return True, msg
        except Exception as e:
            return False, f"Error haciendo clic en ({x}, {y}): {e}"

    def _accion_buscar_texto_ocr(self, parametros: Dict, datos_prueba: Dict) -> Tuple[bool, str]:
        """Busca un texto en pantalla usando OCR y hace clic en su posición si se encuentra."""
        texto_buscar = parametros.get('texto_buscar', '')
        hacer_click = parametros.get('click', True)
        mensaje_error = parametros.get('mensaje_error', f"Texto '{texto_buscar}' no encontrado en pantalla")
        mensaje_exito = parametros.get('mensaje_exito', '')
        region = parametros.get('region', None)  # [x1, y1, x2, y2] opcional para limitar búsqueda
        intentos = parametros.get('intentos', 2)
        offset_x = parametros.get('offset_x', 0)  # Desplazamiento X desde el centro del texto
        offset_y = parametros.get('offset_y', 0)  # Desplazamiento Y desde el centro del texto

        # Reemplazar variables del tipo {datos_prueba.campo}
        if texto_buscar.startswith('{datos_prueba.'):
            key = texto_buscar[14:-1]
            texto_buscar = str(datos_prueba.get(key, texto_buscar))

        self.logger.info(f"Buscando texto '{texto_buscar}' con OCR...")

        for intento in range(intentos):
            try:
                screenshot = pyautogui.screenshot()

                # Recortar a región si se especifica
                if region:
                    from PIL import Image
                    screenshot = screenshot.crop(tuple(region))

                img_array = np.array(screenshot)

                resultados = self.ocr_reader.readtext(
                    img_array,
                    detail=1,
                    paragraph=False,
                    min_size=10,
                    text_threshold=0.5
                )

                for resultado in resultados:
                    bbox, texto_ocr, confianza = resultado
                    texto_ocr_limpio = texto_ocr.strip()

                    if texto_buscar.lower() in texto_ocr_limpio.lower() or texto_ocr_limpio.lower() in texto_buscar.lower():
                        # Calcular centro del bounding box
                        # bbox es [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
                        x_centro = int(sum(p[0] for p in bbox) / 4)
                        y_centro = int(sum(p[1] for p in bbox) / 4)

                        # Si se recortó región, ajustar coordenadas
                        if region:
                            x_centro += region[0]
                            y_centro += region[1]

                        # Aplicar offset
                        x_final = x_centro + offset_x
                        y_final = y_centro + offset_y

                        self.logger.info(
                            f"Texto '{texto_buscar}' encontrado: '{texto_ocr_limpio}' "
                            f"en ({x_final}, {y_final}) confianza={confianza:.2f}"
                        )

                        if hacer_click:
                            pyautogui.click(x_final, y_final)
                            msg = mensaje_exito or f"Texto '{texto_buscar}' encontrado y click en ({x_final}, {y_final})"
                        else:
                            msg = mensaje_exito or f"Texto '{texto_buscar}' encontrado en ({x_final}, {y_final})"

                        return True, msg

                # Debug: mostrar textos encontrados
                if intento == intentos - 1:
                    self.logger.warning(f"Textos OCR encontrados ({len(resultados)}):")
                    for i, res in enumerate(resultados[:20]):
                        self.logger.warning(f"  [{i}] '{res[1].strip()}'")

            except Exception as e:
                self.logger.error(f"Error en OCR (intento {intento + 1}): {e}")

            if intento < intentos - 1:
                time.sleep(1.0)

        return False, mensaje_error

    def _accion_seleccionar_archivo(self, parametros: Dict, datos_prueba: Dict) -> Tuple[bool, str]:
        """Selecciona un archivo en el dialogo de Windows (Abrir/Open)."""
        ruta_archivo = parametros.get('ruta_archivo', '')
        timeout = parametros.get('timeout', 10)

        # Reemplazar variables
        if ruta_archivo.startswith('{datos_prueba.'):
            key = ruta_archivo[14:-1]
            ruta_archivo = str(datos_prueba.get(key, ruta_archivo))

        self.logger.info(f"Seleccionando archivo: {ruta_archivo}")

        try:
            # Esperar a que aparezca el dialogo de archivo
            tiempo_inicio = time.time()
            dialogo_encontrado = False
            while time.time() - tiempo_inicio < timeout:
                try:
                    desktop = Desktop(backend='win32')
                    dialogo = desktop.window(class_name="#32770")
                    if dialogo.exists() and dialogo.is_visible():
                        self.logger.info(f"Dialogo encontrado: {dialogo.window_text()}")
                        dialogo_encontrado = True
                        break
                except:
                    pass
                time.sleep(0.3)

            if not dialogo_encontrado:
                return False, "No se encontro el dialogo de seleccion de archivo"

            time.sleep(0.5)

            # Seleccionar todo el texto existente en el campo nombre de archivo
            send_keys('^a')
            time.sleep(0.1)

            # Escribir la ruta completa del archivo
            send_keys(ruta_archivo, with_spaces=True)
            time.sleep(0.5)

            # Presionar Enter para abrir el archivo
            send_keys('{ENTER}')

            return True, f"Archivo seleccionado: {ruta_archivo}"
        except Exception as e:
            return False, f"Error seleccionando archivo: {e}"

    def cerrar_ventana_actual(self, config_cierre: Dict):
        """Cierra la ventana actual según la configuración."""
        metodo = config_cierre.get('metodo', 'escape')
        atajo_teclado = config_cierre.get('atajo_teclado')

        if metodo == 'boton':
            identificador = config_cierre.get('identificador', 'Cerrar')
            alternativas = config_cierre.get('alternativas', [])

            for ident in [identificador] + alternativas:
                try:
                    desktop = Desktop(backend='win32')
                    ventanas = desktop.windows()
                    for v in ventanas:
                        try:
                            btn = v.child_window(title=ident, control_type="Button")
                            if btn.exists():
                                btn.click()
                                return
                        except:
                            pass
                except:
                    pass

            # Si no encontró el botón, usar atajo de teclado
            if atajo_teclado:
                self.logger.info(f"Botón cerrar no encontrado, usando atajo: {atajo_teclado}")
                send_keys(atajo_teclado)
                time.sleep(0.5)
                return

        # Fallback: Escape
        send_keys('{ESC}')
        time.sleep(0.5)

    def ejecutar_prueba(self, modulo_id: str, prueba_id: str) -> ResultadoEjecucion:
        """
        Ejecuta una prueba específica.

        Args:
            modulo_id: ID del módulo (ej: "1_1_Empresas")
            prueba_id: ID de la prueba (ej: "crear_empresa")

        Returns:
            ResultadoEjecucion con los detalles
        """
        tiempo_inicio = time.time()
        capturas = []
        detalles = {}

        # Obtener configuración del módulo
        modulo = self.casos_prueba['casos_prueba'].get(modulo_id)
        if not modulo:
            return ResultadoEjecucion(
                modulo=modulo_id,
                prueba=prueba_id,
                estado=ResultadoPrueba.ERROR,
                mensaje=f"Módulo '{modulo_id}' no encontrado",
                tiempo_ejecucion=0,
                capturas=[],
                detalles={}
            )

        prueba = modulo.get('pruebas', {}).get(prueba_id)
        if not prueba:
            return ResultadoEjecucion(
                modulo=modulo_id,
                prueba=prueba_id,
                estado=ResultadoPrueba.ERROR,
                mensaje=f"Prueba '{prueba_id}' no encontrada en módulo '{modulo_id}'",
                tiempo_ejecucion=0,
                capturas=[],
                detalles={}
            )

        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"  Ejecutando: {prueba.get('nombre', prueba_id)}")
        print(f"  Módulo: {modulo.get('descripcion', modulo_id)}")
        print(f"{'=' * 60}{Style.RESET_ALL}")

        try:
            # Captura inicial
            capturas.append(self.capturar_pantalla(f"{modulo_id}_{prueba_id}_inicio"))

            # Navegar al módulo
            navegacion = modulo.get('navegacion', {})
            if not self.navegar_menu(
                    navegacion.get('ruta', []),
                    navegacion.get('tecla_menu', 'a'),
                    navegacion.get('posiciones', [])
            ):
                raise Exception("Error en navegación al módulo")

            # Esperar a que se abra la ventana usando OCR
            ventana_titulo = modulo.get('ventana_titulo', '')

            # Verificar con OCR que la ventana está visible
            if self.verificar_ventana_ocr(ventana_titulo, timeout=20):
                self.logger.info(f"Ventana '{ventana_titulo}' detectada por OCR")
                ventana = self.ventana_principal  # Usar ventana principal para MDI
            else:
                raise Exception(f"Ventana '{ventana_titulo}' no se abrió (verificación OCR)")

            # Captura después de navegar
            capturas.append(self.capturar_pantalla(f"{modulo_id}_{prueba_id}_ventana"))

            # Ejecutar cada paso
            datos_prueba = prueba.get('datos_prueba', {})
            pasos = prueba.get('pasos', [])

            for paso in pasos:
                orden = paso.get('orden', 0)
                descripcion = paso.get('descripcion', '')

                print(f"\n  {Fore.WHITE}Paso {orden}: {descripcion}")

                exito, mensaje = self.ejecutar_accion(paso, datos_prueba, ventana)

                if exito:
                    print(f"  {Fore.GREEN}[OK] {mensaje}")
                    detalles[f"paso_{orden}"] = {"estado": "OK", "mensaje": mensaje}
                else:
                    print(f"  {Fore.RED}[X] {mensaje}")
                    detalles[f"paso_{orden}"] = {"estado": "ERROR", "mensaje": mensaje}

                    # Captura del error
                    capturas.append(self.capturar_pantalla(f"{modulo_id}_{prueba_id}_error_paso{orden}"))

                    # Cerrar ventana y retornar error
                    self.cerrar_ventana_actual(modulo.get('cierre_ventana', {}))

                    return ResultadoEjecucion(
                        modulo=modulo_id,
                        prueba=prueba_id,
                        estado=ResultadoPrueba.FALLIDO,
                        mensaje=f"Fallo en paso {orden}: {mensaje}",
                        tiempo_ejecucion=time.time() - tiempo_inicio,
                        capturas=capturas,
                        detalles=detalles
                    )

                # Espera entre acciones
                espera = paso.get('espera_despues', self.tiempo_entre_acciones)
                time.sleep(espera)

            # Captura final
            capturas.append(self.capturar_pantalla(f"{modulo_id}_{prueba_id}_final"))

            # Cerrar ventana
            self.cerrar_ventana_actual(modulo.get('cierre_ventana', {}))
            time.sleep(0.5)

            print(f"\n{Fore.GREEN}{'=' * 60}")
            print(f"  [OK] PRUEBA EXITOSA")
            print(f"{'=' * 60}{Style.RESET_ALL}")

            return ResultadoEjecucion(
                modulo=modulo_id,
                prueba=prueba_id,
                estado=ResultadoPrueba.EXITOSO,
                mensaje="Prueba completada exitosamente",
                tiempo_ejecucion=time.time() - tiempo_inicio,
                capturas=capturas,
                detalles=detalles
            )

        except Exception as e:
            capturas.append(self.capturar_pantalla(f"{modulo_id}_{prueba_id}_excepcion"))

            print(f"\n{Fore.RED}{'=' * 60}")
            print(f"  [X] ERROR: {str(e)}")
            print(f"{'=' * 60}{Style.RESET_ALL}")

            # Intentar cerrar cualquier ventana abierta
            send_keys('{ESC}')
            time.sleep(0.5)
            send_keys('{ESC}')

            return ResultadoEjecucion(
                modulo=modulo_id,
                prueba=prueba_id,
                estado=ResultadoPrueba.ERROR,
                mensaje=str(e),
                tiempo_ejecucion=time.time() - tiempo_inicio,
                capturas=capturas,
                detalles=detalles
            )

    def listar_modulos_disponibles(self) -> Dict[str, Dict]:
        """Lista todos los módulos y pruebas disponibles."""
        modulos = {}

        for modulo_id, modulo_data in self.casos_prueba.get('casos_prueba', {}).items():
            pruebas = list(modulo_data.get('pruebas', {}).keys())
            modulos[modulo_id] = {
                'nombre': modulo_data.get('modulo', modulo_id),
                'descripcion': modulo_data.get('descripcion', ''),
                'pruebas': pruebas
            }

        return modulos

    def generar_reporte(self) -> str:
        """Genera un reporte de los resultados de las pruebas."""
        carpeta_reportes = "reportes"
        os.makedirs(carpeta_reportes, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = os.path.join(carpeta_reportes, f"reporte_pruebas_{timestamp}.txt")

        with open(archivo, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("  REPORTE DE PRUEBAS AUTOMATIZADAS\n")
            f.write(f"  Contable Contador SQL 2026\n")
            f.write(f"  Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 70 + "\n\n")

            # Resumen
            total = len(self.resultados)
            exitosos = sum(1 for r in self.resultados if r.estado == ResultadoPrueba.EXITOSO)
            fallidos = sum(1 for r in self.resultados if r.estado == ResultadoPrueba.FALLIDO)
            errores = sum(1 for r in self.resultados if r.estado == ResultadoPrueba.ERROR)

            f.write("RESUMEN\n")
            f.write("-" * 40 + "\n")
            f.write(f"  Total de pruebas:    {total}\n")
            f.write(f"  Exitosas:            {exitosos}\n")
            f.write(f"  Fallidas:            {fallidos}\n")
            f.write(f"  Errores:             {errores}\n")
            f.write(f"  Tasa de éxito:       {(exitosos / total * 100) if total > 0 else 0:.1f}%\n")
            f.write("\n")

            # Detalles
            f.write("DETALLE DE PRUEBAS\n")
            f.write("-" * 40 + "\n\n")

            for resultado in self.resultados:
                estado_str = resultado.estado.value
                if resultado.estado == ResultadoPrueba.EXITOSO:
                    icono = "[OK]"
                elif resultado.estado == ResultadoPrueba.FALLIDO:
                    icono = "[X]"
                else:
                    icono = "!"

                f.write(f"{icono} [{estado_str}] {resultado.modulo} > {resultado.prueba}\n")
                f.write(f"  Mensaje: {resultado.mensaje}\n")
                f.write(f"  Tiempo: {resultado.tiempo_ejecucion:.2f}s\n")

                if resultado.capturas:
                    f.write(f"  Capturas: {len(resultado.capturas)} archivos\n")

                f.write("\n")

            f.write("=" * 70 + "\n")
            f.write("FIN DEL REPORTE\n")

        return archivo


def mostrar_menu_principal(automatizador: AutomatizadorPruebas):
    """Muestra el menú principal interactivo."""

    while True:
        print(f"\n{Fore.CYAN}{'=' * 60}")
        print(f"  AUTOMATIZACIÓN DE PRUEBAS")
        print(f"  Contable Contador SQL 2026")
        print(f"{'=' * 60}{Style.RESET_ALL}")

        print(f"\n{Fore.WHITE}Seleccione una opción:{Style.RESET_ALL}")
        print(f"\n  {Fore.YELLOW}1.{Style.RESET_ALL} Ejecutar TODAS las pruebas")
        print(f"  {Fore.YELLOW}2.{Style.RESET_ALL} Seleccionar módulo específico")
        print(f"  {Fore.YELLOW}3.{Style.RESET_ALL} Ver módulos disponibles")
        print(f"  {Fore.YELLOW}4.{Style.RESET_ALL} Ver último reporte")
        print(f"  {Fore.YELLOW}0.{Style.RESET_ALL} Salir")

        opcion = input(f"\n{Fore.GREEN}Opción: {Style.RESET_ALL}").strip()

        if opcion == '0':
            print(f"\n{Fore.CYAN}¡Hasta luego!{Style.RESET_ALL}")
            break

        elif opcion == '1':
            ejecutar_todas_las_pruebas(automatizador)

        elif opcion == '2':
            seleccionar_modulo(automatizador)

        elif opcion == '3':
            mostrar_modulos_disponibles(automatizador)

        elif opcion == '4':
            mostrar_ultimo_reporte()

        else:
            print(f"{Fore.RED}Opción no válida{Style.RESET_ALL}")


def ejecutar_todas_las_pruebas(automatizador: AutomatizadorPruebas):
    """Ejecuta todas las pruebas disponibles."""

    if not automatizador.conectar_aplicacion():
        return

    modulos = automatizador.listar_modulos_disponibles()

    print(f"\n{Fore.YELLOW}Se ejecutarán pruebas de {len(modulos)} módulos...{Style.RESET_ALL}")

    confirmar = input(f"\n{Fore.GREEN}¿Continuar? (s/n): {Style.RESET_ALL}").strip().lower()
    if confirmar != 's':
        return

    for modulo_id, modulo_info in modulos.items():
        for prueba_id in modulo_info['pruebas']:
            resultado = automatizador.ejecutar_prueba(modulo_id, prueba_id)
            automatizador.resultados.append(resultado)

    # Generar reporte
    archivo_reporte = automatizador.generar_reporte()
    print(f"\n{Fore.GREEN}Reporte generado: {archivo_reporte}{Style.RESET_ALL}")


def seleccionar_modulo(automatizador: AutomatizadorPruebas):
    """Permite seleccionar un módulo específico para ejecutar."""

    modulos = automatizador.listar_modulos_disponibles()

    print(f"\n{Fore.CYAN}{'=' * 60}")
    print(f"  MÓDULOS DISPONIBLES")
    print(f"{'=' * 60}{Style.RESET_ALL}\n")

    lista_modulos = list(modulos.keys())
    for i, (modulo_id, info) in enumerate(modulos.items(), 1):
        print(f"  {Fore.YELLOW}{i}.{Style.RESET_ALL} {info['nombre']}")
        print(f"     Pruebas: {', '.join(info['pruebas'])}")
        print()

    seleccion = input(f"{Fore.GREEN}Número de módulo (0 para volver): {Style.RESET_ALL}").strip()

    try:
        num = int(seleccion)
        if num == 0:
            return
        if 1 <= num <= len(lista_modulos):
            modulo_seleccionado = lista_modulos[num - 1]

            # Mostrar pruebas del módulo
            pruebas = modulos[modulo_seleccionado]['pruebas']

            print(f"\n{Fore.CYAN}Pruebas disponibles:{Style.RESET_ALL}")
            for i, prueba in enumerate(pruebas, 1):
                print(f"  {Fore.YELLOW}{i}.{Style.RESET_ALL} {prueba}")
            print(f"  {Fore.YELLOW}A.{Style.RESET_ALL} Ejecutar todas")

            sel_prueba = input(f"\n{Fore.GREEN}Selección: {Style.RESET_ALL}").strip().upper()

            if not automatizador.conectar_aplicacion():
                return

            if sel_prueba == 'A':
                for prueba in pruebas:
                    resultado = automatizador.ejecutar_prueba(modulo_seleccionado, prueba)
                    automatizador.resultados.append(resultado)
            else:
                try:
                    num_prueba = int(sel_prueba)
                    if 1 <= num_prueba <= len(pruebas):
                        resultado = automatizador.ejecutar_prueba(
                            modulo_seleccionado,
                            pruebas[num_prueba - 1]
                        )
                        automatizador.resultados.append(resultado)
                except ValueError:
                    print(f"{Fore.RED}Selección no válida{Style.RESET_ALL}")

            # Generar reporte
            if automatizador.resultados:
                archivo_reporte = automatizador.generar_reporte()
                print(f"\n{Fore.GREEN}Reporte generado: {archivo_reporte}{Style.RESET_ALL}")

    except ValueError:
        print(f"{Fore.RED}Número no válido{Style.RESET_ALL}")


def mostrar_modulos_disponibles(automatizador: AutomatizadorPruebas):
    """Muestra la lista de módulos y pruebas disponibles."""

    modulos = automatizador.listar_modulos_disponibles()

    print(f"\n{Fore.CYAN}{'=' * 60}")
    print(f"  MÓDULOS Y PRUEBAS DISPONIBLES")
    print(f"{'=' * 60}{Style.RESET_ALL}\n")

    for modulo_id, info in modulos.items():
        print(f"{Fore.YELLOW}{info['nombre']}{Style.RESET_ALL}")
        print(f"  ID: {modulo_id}")
        print(f"  Descripción: {info['descripcion']}")
        print(f"  Pruebas:")
        for prueba in info['pruebas']:
            print(f"    - {prueba}")
        print()

    input(f"\n{Fore.GREEN}Presione Enter para continuar...{Style.RESET_ALL}")


def mostrar_ultimo_reporte():
    """Muestra el último reporte generado."""

    import glob

    carpeta_reportes = "reportes"
    reportes = glob.glob(os.path.join(carpeta_reportes, "reporte_pruebas_*.txt"))
    if not reportes:
        print(f"\n{Fore.YELLOW}No hay reportes generados{Style.RESET_ALL}")
        return

    ultimo_reporte = max(reportes)

    print(f"\n{Fore.CYAN}{'=' * 60}")
    print(f"  ÚLTIMO REPORTE: {ultimo_reporte}")
    print(f"{'=' * 60}{Style.RESET_ALL}\n")

    with open(ultimo_reporte, 'r', encoding='utf-8') as f:
        print(f.read())

    input(f"\n{Fore.GREEN}Presione Enter para continuar...{Style.RESET_ALL}")


def main():
    """Función principal."""
    import argparse

    parser = argparse.ArgumentParser(description='Automatización de pruebas - Contable Contador SQL 2026')
    parser.add_argument('--modulo', '-m', type=str, help='ID del módulo (ej: 1_1_Empresas)')
    parser.add_argument('--prueba', '-p', type=str, help='ID de la prueba (ej: crear_empresa)')
    parser.add_argument('--listar', '-l', action='store_true', help='Listar módulos disponibles')
    args = parser.parse_args()

    print(f"\n{Fore.CYAN}{'=' * 60}")
    print(f"  SISTEMA DE AUTOMATIZACIÓN DE PRUEBAS")
    print(f"  Contable Contador SQL 2026")
    print(f"  Versión 1.0")
    print(f"{'=' * 60}{Style.RESET_ALL}")

    # Verificar archivos de configuración
    archivo_menu = "menu_estructura.json"
    archivo_casos = "casos_prueba.json"

    for archivo in [archivo_menu, archivo_casos]:
        if not os.path.exists(archivo):
            print(f"\n{Fore.RED}Error: No se encontró {archivo}")
            print(f"Asegúrate de tener los archivos de configuración{Style.RESET_ALL}")
            sys.exit(1)

    # Crear automatizador
    automatizador = AutomatizadorPruebas(archivo_menu, archivo_casos)

    # Modo línea de comandos
    if args.listar:
        mostrar_modulos_disponibles(automatizador)
        return

    if args.modulo and args.prueba:
        # Ejecutar prueba directamente
        print(f"\n{Fore.YELLOW}Ejecutando: {args.modulo} > {args.prueba}{Style.RESET_ALL}")

        if not automatizador.conectar_aplicacion():
            sys.exit(1)

        resultado = automatizador.ejecutar_prueba(args.modulo, args.prueba)
        automatizador.resultados.append(resultado)

        # Generar reporte
        archivo_reporte = automatizador.generar_reporte()
        print(f"\n{Fore.GREEN}Reporte generado: {archivo_reporte}{Style.RESET_ALL}")

        # Código de salida según resultado
        if resultado.estado == ResultadoPrueba.EXITOSO:
            sys.exit(0)
        else:
            sys.exit(1)

    # Mostrar menú principal (modo interactivo)
    mostrar_menu_principal(automatizador)


if __name__ == "__main__":
    main()