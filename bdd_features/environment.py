"""
Environment BDD - Hooks de Behave para Contable Contador SQL 2026
=================================================================
Inicializa el motor de automatizacion una sola vez y gestiona el ciclo
de vida de la conexion con la aplicacion.
"""

import os
import sys

# Parchear DataLoader de PyTorch para evitar el warning de pin_memory sin GPU.
# Se hace aqui porque behave usa warnings.catch_warnings() internamente,
# lo que resetea cualquier filtro de warnings dentro de cada escenario.
try:
    import torch.utils.data as _tud
    _orig_dl_init = _tud.DataLoader.__init__
    def _dl_init_no_pin(self, *args, **kwargs):
        import torch
        if not torch.cuda.is_available():
            kwargs['pin_memory'] = False
        _orig_dl_init(self, *args, **kwargs)
    _tud.DataLoader.__init__ = _dl_init_no_pin
except Exception:
    pass

# Agregar raiz del proyecto al path para importar automatizacion_pruebas
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)

import psycopg2
from automatizacion_pruebas import AutomatizadorPruebas


def _cargar_env():
    """Carga variables del archivo .env del proyecto."""
    env_path = os.path.join(PROJECT_ROOT, '.env')
    env_vars = {}
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    return env_vars


def _conectar_bd(env_vars, usar_dinamica=False):
    """Crea conexion a PostgreSQL.

    Args:
        env_vars: Variables cargadas del .env.
        usar_dinamica: Si True, usa DB_DATABASE_DINAMICA en lugar de DB_DATABASE.
    """
    if usar_dinamica:
        dbname = env_vars.get('DB_DATABASE_DINAMICA', '')
    else:
        dbname = env_vars.get('DB_DATABASE', '')

    if not dbname:
        raise ValueError(
            f"No se especifico base de datos "
            f"({'DB_DATABASE_DINAMICA' if usar_dinamica else 'DB_DATABASE'} esta vacia)"
        )

    return psycopg2.connect(
        host=env_vars.get('DB_SERVER', 'localhost'),
        port=int(env_vars.get('DB_PORT', '5432')),
        dbname=dbname,
        user=env_vars.get('DB_USER', ''),
        password=env_vars.get('DB_PASSWORD', ''),
    )


def obtener_conexion_bd(context, usar_dinamica=False):
    """Obtiene la conexion a BD correspondiente (por defecto o dinamica).

    Si la conexion no existe aun, la crea y la almacena en el context.
    """
    if usar_dinamica:
        attr = 'db_conn_dinamica'
    else:
        attr = 'db_conn'

    conn = getattr(context, attr, None)
    if conn and not conn.closed:
        return conn

    # Crear nueva conexion
    env_vars = _cargar_env()
    conn = _conectar_bd(env_vars, usar_dinamica=usar_dinamica)
    setattr(context, attr, conn)
    db_name = env_vars.get('DB_DATABASE_DINAMICA' if usar_dinamica else 'DB_DATABASE')
    print(f"Conexion a BD '{db_name}' ({'dinamica' if usar_dinamica else 'por defecto'}) establecida")
    return conn


def before_all(context):
    """Inicializa el motor de automatizacion y la conexion a BD."""
    archivo_menu = os.path.join(PROJECT_ROOT, "menu_estructura.json")
    archivo_casos = os.path.join(PROJECT_ROOT, "casos_prueba.json")
    context.automatizador = AutomatizadorPruebas(archivo_menu, archivo_casos)
    context.conectado = context.automatizador.conectar_aplicacion()

    # Conexion por defecto a base de datos
    env_vars = _cargar_env()
    try:
        context.db_conn = _conectar_bd(env_vars)
        print(f"Conexion a BD '{env_vars.get('DB_DATABASE')}' establecida")
    except Exception as e:
        context.db_conn = None
        print(f"Advertencia: No se pudo conectar a la BD: {e}")

    # Conexion dinamica se crea bajo demanda
    context.db_conn_dinamica = None

    # Rastreo de fallos para ejecucion condicional
    context.fallo_6_1_6 = False
    context.fallo_6_1_8 = False


def _escenario_fallo(scenario):
    """Comprueba si el escenario fallo, compatible con enum y string de behave."""
    status = scenario.status
    # behave >= 1.2.6 usa Status enum; versiones antiguas usan string directamente
    name = getattr(status, 'name', None) or str(status)
    return 'failed' in name


def before_scenario(context, scenario):
    """Omite el escenario @exitoso si algun escenario del mismo modulo fallo."""
    if '6.1.6_importar_formato_cobranza' in scenario.tags and 'exitoso' in scenario.tags:
        if getattr(context, 'fallo_6_1_6', False):
            scenario.skip(
                "Omitido: uno o mas escenarios @6.1.6_importar_formato_cobranza fallaron"
            )
    if '6.1.8_importar_formato_diario' in scenario.tags and 'exitoso' in scenario.tags:
        if getattr(context, 'fallo_6_1_8', False):
            scenario.skip(
                "Omitido: uno o mas escenarios @6.1.8_importar_formato_diario fallaron"
            )


def after_scenario(context, scenario):
    """Registra si algun escenario de validacion fallo (para bloquear @exitoso)."""
    if '6.1.6_importar_formato_cobranza' in scenario.tags and 'exitoso' not in scenario.tags:
        if _escenario_fallo(scenario):
            context.fallo_6_1_6 = True
    if '6.1.8_importar_formato_diario' in scenario.tags and 'exitoso' not in scenario.tags:
        if _escenario_fallo(scenario):
            context.fallo_6_1_8 = True


def after_all(context):
    """Genera reporte final y cierra conexiones a BD."""
    if hasattr(context, 'automatizador') and context.automatizador.resultados:
        archivo_reporte = context.automatizador.generar_reporte()
        print(f"\nReporte generado: {archivo_reporte}")

    # Cerrar conexiones a BD
    for attr in ('db_conn', 'db_conn_dinamica'):
        conn = getattr(context, attr, None)
        if conn and not conn.closed:
            conn.close()
            print(f"Conexion a BD ({attr}) cerrada")
