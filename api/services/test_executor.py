"""Servicio para ejecutar pruebas automatizadas."""
import subprocess
import sys
import os
import json
import glob
from typing import Optional, Dict, Any, Tuple, List
from datetime import datetime

# Path al directorio raíz del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUTOMATION_SCRIPT = os.path.join(BASE_DIR, "automatizacion_pruebas.py")
CASOS_PRUEBA_FILE = os.path.join(BASE_DIR, "casos_prueba.json")
REPORTES_DIR = os.path.join(BASE_DIR, "reportes")


def cargar_casos_prueba() -> Dict[str, Any]:
    """Carga el archivo de casos de prueba."""
    with open(CASOS_PRUEBA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def obtener_modulos_disponibles() -> List[Dict[str, Any]]:
    """Obtiene la lista de módulos disponibles con sus pruebas."""
    casos = cargar_casos_prueba()
    modulos = []

    for modulo_id, modulo_data in casos.get("casos_prueba", {}).items():
        pruebas = list(modulo_data.get("pruebas", {}).keys())
        modulos.append({
            "id": modulo_id,
            "nombre": modulo_data.get("modulo", modulo_id),
            "descripcion": modulo_data.get("descripcion", ""),
            "ventana_titulo": modulo_data.get("ventana_titulo", ""),
            "pruebas_disponibles": pruebas,
            "tiene_pruebas": len(pruebas) > 0
        })

    return modulos


def obtener_pruebas_modulo(modulo_id: str) -> List[Dict[str, Any]]:
    """Obtiene las pruebas de un módulo específico."""
    casos = cargar_casos_prueba()
    modulo = casos.get("casos_prueba", {}).get(modulo_id, {})
    pruebas = []

    for prueba_id, prueba_data in modulo.get("pruebas", {}).items():
        pruebas.append({
            "id": prueba_id,
            "nombre": prueba_data.get("nombre", prueba_id),
            "descripcion": prueba_data.get("descripcion", ""),
            "tipo": prueba_data.get("tipo", ""),
            "prerequisitos": prueba_data.get("prerequisitos", []),
            "datos_prueba": prueba_data.get("datos_prueba", {})
        })

    return pruebas


def ejecutar_prueba(
    modulo: str,
    prueba: Optional[str] = None,
    timeout: int = 300
) -> Tuple[bool, str, Optional[str]]:
    """
    Ejecuta una prueba usando automatizacion_pruebas.py.

    Args:
        modulo: ID del módulo (ej: "1_1_Empresas")
        prueba: ID de la prueba específica (opcional)
        timeout: Timeout en segundos

    Returns:
        Tuple de (éxito, mensaje, archivo_reporte)
    """
    # Construir comando
    python_exe = sys.executable
    cmd = [python_exe, AUTOMATION_SCRIPT, "--modulo", modulo]

    if prueba:
        cmd.extend(["--prueba", prueba])

    try:
        # Ejecutar el proceso
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=BASE_DIR,
            encoding='utf-8',
            errors='replace'
        )

        # Buscar el último reporte generado
        archivo_reporte = obtener_ultimo_reporte()

        if result.returncode == 0:
            return True, result.stdout, archivo_reporte
        else:
            error_msg = result.stderr or result.stdout or "Error desconocido"
            return False, error_msg, archivo_reporte

    except subprocess.TimeoutExpired:
        return False, f"Timeout: La prueba excedió {timeout} segundos", None
    except Exception as e:
        return False, f"Error ejecutando prueba: {str(e)}", None


def obtener_ultimo_reporte() -> Optional[str]:
    """Obtiene el path del último reporte generado."""
    if not os.path.exists(REPORTES_DIR):
        return None

    reportes = glob.glob(os.path.join(REPORTES_DIR, "reporte_pruebas_*.txt"))
    if not reportes:
        return None

    return max(reportes, key=os.path.getmtime)


def leer_reporte(archivo: str) -> Optional[str]:
    """Lee el contenido de un archivo de reporte."""
    if not archivo or not os.path.exists(archivo):
        return None

    with open(archivo, 'r', encoding='utf-8') as f:
        return f.read()


def listar_reportes(limite: int = 10) -> List[Dict[str, Any]]:
    """Lista los últimos reportes generados."""
    if not os.path.exists(REPORTES_DIR):
        return []

    reportes = glob.glob(os.path.join(REPORTES_DIR, "reporte_pruebas_*.txt"))
    reportes.sort(key=os.path.getmtime, reverse=True)

    resultado = []
    for reporte in reportes[:limite]:
        stat = os.stat(reporte)
        resultado.append({
            "archivo": os.path.basename(reporte),
            "path": reporte,
            "fecha": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "tamaño": stat.st_size
        })

    return resultado
