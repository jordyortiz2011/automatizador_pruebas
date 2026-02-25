"""Modelos Pydantic para la API de pruebas."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from enum import Enum


class EstadoPrueba(str, Enum):
    PENDIENTE = "pendiente"
    EJECUTANDO = "ejecutando"
    EXITOSO = "exitoso"
    FALLIDO = "fallido"
    ERROR = "error"


class PruebaRequest(BaseModel):
    """Request para ejecutar una prueba específica."""
    modulo: str
    prueba: Optional[str] = None  # Si es None, ejecuta todas las pruebas del módulo
    datos_override: Optional[Dict[str, Any]] = None  # Para sobreescribir datos_prueba


class PruebaResponse(BaseModel):
    """Response de ejecución de prueba."""
    success: bool
    modulo: str
    prueba: Optional[str]
    estado: EstadoPrueba
    mensaje: str
    tiempo_ejecucion: Optional[float] = None
    archivo_reporte: Optional[str] = None
    capturas: Optional[List[str]] = None
    detalles: Optional[Dict[str, Any]] = None


class ModuloInfo(BaseModel):
    """Información de un módulo de pruebas."""
    id: str
    nombre: str
    descripcion: str
    ventana_titulo: str
    pruebas_disponibles: List[str]
    tiene_pruebas: bool


class MenuOption(BaseModel):
    """Opción del menú de la aplicación."""
    id: str
    nombre: str
    tiene_submenu: bool
    tiene_pruebas: bool
    subopciones: Optional[List["MenuOption"]] = None


class HealthResponse(BaseModel):
    """Response del health check."""
    status: str
    version: str
    aplicacion_destino: str
    modulos_disponibles: int
    pruebas_totales: int
