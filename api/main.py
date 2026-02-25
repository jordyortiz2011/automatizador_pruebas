"""
API de Automatización de Pruebas - Contable Contador SQL 2026

FastAPI para ejecutar pruebas automatizadas del sistema contable.
Estructura de endpoints respeta la jerarquía del menú original.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import os

from .models import PruebaRequest, PruebaResponse, HealthResponse, EstadoPrueba
from .services.test_executor import (
    ejecutar_prueba,
    obtener_modulos_disponibles,
    obtener_pruebas_modulo,
    listar_reportes,
    leer_reporte,
    cargar_casos_prueba
)

# Importar routers con estructura de menú
from .routers.menu_archivos import router as router_archivos
from .routers.menu_otros import (
    router_proceso,
    router_gestion_financiera,
    router_gestion_contable,
    router_reportes_sunat,
    router_utilitarios,
    router_ayuda
)

# Crear aplicación FastAPI con tags ordenados
tags_metadata = [
    {"name": "0. Sistema", "description": "Endpoints del sistema (health, info)"},
    {"name": "0. Reportes", "description": "Gestión de reportes de pruebas"},
    {"name": "1. Archivos", "description": "Menú Archivos (Alt+A)"},
    {"name": "1.1. Empresas", "description": "Archivos > Empresas (Submenú)"},
    {"name": "1.2. Usuarios", "description": "Archivos > Usuarios"},
    {"name": "1.3. Tipo de Cambio", "description": "Archivos > Tipo de Cambio"},
    {"name": "1.4. Plan Contable", "description": "Archivos > Plan Contable General Empresarial"},
    {"name": "1.5. Entidades", "description": "Archivos > Entidades (Submenú)"},
    {"name": "1.6. Subdiarios", "description": "Archivos > Subdiarios (Submenú)"},
    {"name": "1.7. Documentos", "description": "Archivos > Documentos (Submenú)"},
    {"name": "1.8. Formatos Balance", "description": "Archivos > Formatos Balance (Submenú)"},
    {"name": "1.9. Centro de Costos", "description": "Archivos > Centro de Costos (Submenú)"},
    {"name": "1.10. Motivos Nota Crédito", "description": "Archivos > Motivos de Nota de Crédito"},
    {"name": "1.11. Presupuestos", "description": "Archivos > Presupuestos"},
    {"name": "1.12. Activos", "description": "Archivos > Activos (Submenú)"},
    {"name": "1.13. Otros Conceptos", "description": "Archivos > Otros Conceptos Análisis por Documentos"},
    {"name": "1.14. Base Conocimientos", "description": "Archivos > Base de Conocimientos (Submenú)"},
    {"name": "1.15. Tablas SUNAT", "description": "Archivos > Tablas SUNAT (Submenú)"},
    {"name": "1.16. Otros", "description": "Archivos > Otros (Submenú)"},
    {"name": "1.17. Salir", "description": "Archivos > Salir"},
    {"name": "2. Proceso", "description": "Menú Proceso (Alt+P)"},
    {"name": "3. Gestión Financiera", "description": "Menú Gestión Financiera"},
    {"name": "4. Gestión Contable", "description": "Menú Gestión Contable"},
    {"name": "5. Reportes SUNAT", "description": "Menú Reportes SUNAT (Alt+R)"},
    {"name": "6. Utilitarios", "description": "Menú Utilitarios (Alt+U)"},
    {"name": "7. Ayuda", "description": "Menú Ayuda (?)"},
]

app = FastAPI(
    title="API Automatización Pruebas - Contable Contador SQL 2026",
    description="""
API para ejecutar pruebas automatizadas del sistema **Contable Contador SQL 2026**.

## Estructura del Menú

La API sigue la estructura jerárquica del menú de la aplicación:

### Pruebas Implementadas:
- **1.1. Empresas**: Crear, modificar, eliminar empresas
- **1.1. Propiedades Empresa**: Modificar dirección
- **1.2. Usuarios**: Crear, modificar, eliminar usuarios
- **1.3. Tipo de Cambio**: Crear tipo de cambio

### Endpoints Pendientes:
Los demás endpoints están definidos como esqueleto (retornan 501).

## Uso
```
POST /api/v1/1-archivos/1-empresas/1-empresas/crear
POST /api/v1/1-archivos/2-usuarios/ejecutar
GET  /api/v1/reportes
```
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=tags_metadata
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# INCLUIR ROUTERS EN ORDEN DE MENÚ
# ============================================================================

# 1. Archivos (con todos sus submenús)
app.include_router(router_archivos, prefix="/api/v1")

# 2. Proceso
app.include_router(router_proceso, prefix="/api/v1")

# 3. Gestión Financiera
app.include_router(router_gestion_financiera, prefix="/api/v1")

# 4. Gestión Contable
app.include_router(router_gestion_contable, prefix="/api/v1")

# 5. Reportes SUNAT
app.include_router(router_reportes_sunat, prefix="/api/v1")

# 6. Utilitarios
app.include_router(router_utilitarios, prefix="/api/v1")

# 7. Ayuda
app.include_router(router_ayuda, prefix="/api/v1")


# ============================================================================
# ENDPOINTS DEL SISTEMA
# ============================================================================

@app.get("/", tags=["0. Sistema"])
async def root():
    """Endpoint raíz con información de la API."""
    return {
        "nombre": "API Automatización Pruebas",
        "aplicacion": "Contable Contador SQL 2026",
        "version": "1.0.0",
        "documentacion": "/docs",
        "openapi": "/openapi.json",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["0. Sistema"])
async def health_check():
    """Verifica el estado de la API y cuenta los módulos/pruebas disponibles."""
    modulos = obtener_modulos_disponibles()
    total_pruebas = sum(len(m["pruebas_disponibles"]) for m in modulos)

    return HealthResponse(
        status="healthy",
        version="1.0.0",
        aplicacion_destino="Contable Contador SQL 2026",
        modulos_disponibles=len(modulos),
        pruebas_totales=total_pruebas
    )


@app.get("/api/v1/modulos", tags=["0. Sistema"])
async def listar_modulos():
    """Lista todos los módulos de prueba disponibles en casos_prueba.json."""
    return obtener_modulos_disponibles()


@app.get("/api/v1/modulos/{modulo_id}", tags=["0. Sistema"])
async def obtener_modulo(modulo_id: str):
    """Obtiene información detallada de un módulo específico."""
    modulos = obtener_modulos_disponibles()
    for modulo in modulos:
        if modulo["id"] == modulo_id:
            modulo["pruebas"] = obtener_pruebas_modulo(modulo_id)
            return modulo
    raise HTTPException(status_code=404, detail=f"Módulo '{modulo_id}' no encontrado")


@app.get("/api/v1/modulos/{modulo_id}/pruebas", tags=["0. Sistema"])
async def listar_pruebas_modulo(modulo_id: str):
    """Lista las pruebas disponibles de un módulo."""
    pruebas = obtener_pruebas_modulo(modulo_id)
    if not pruebas:
        raise HTTPException(status_code=404, detail=f"Módulo '{modulo_id}' no encontrado o sin pruebas")
    return pruebas


@app.post("/api/v1/ejecutar", response_model=PruebaResponse, tags=["0. Sistema"])
async def ejecutar_prueba_generica(request: PruebaRequest):
    """
    Ejecuta una prueba específica o todas las pruebas de un módulo.

    - **modulo**: ID del módulo (ej: "1_1_Empresas", "1_3_Usuarios")
    - **prueba**: ID de la prueba específica (opcional, si no se especifica ejecuta todas)
    """
    modulos = obtener_modulos_disponibles()
    modulo_existe = any(m["id"] == request.modulo for m in modulos)
    if not modulo_existe:
        raise HTTPException(status_code=404, detail=f"Módulo '{request.modulo}' no encontrado")

    success, mensaje, reporte = ejecutar_prueba(request.modulo, request.prueba)

    return PruebaResponse(
        success=success,
        modulo=request.modulo,
        prueba=request.prueba,
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:1000] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


# ============================================================================
# ENDPOINTS DE REPORTES
# ============================================================================

@app.get("/api/v1/reportes", tags=["0. Reportes"])
async def obtener_reportes(limite: int = 10):
    """Lista los últimos reportes de pruebas generados."""
    return listar_reportes(limite)


@app.get("/api/v1/reportes/ultimo", tags=["0. Reportes"])
async def obtener_ultimo_reporte():
    """Obtiene el contenido del último reporte generado."""
    reportes = listar_reportes(1)
    if not reportes:
        raise HTTPException(status_code=404, detail="No hay reportes disponibles")

    contenido = leer_reporte(reportes[0]["path"])
    return {
        "archivo": reportes[0]["archivo"],
        "fecha": reportes[0]["fecha"],
        "contenido": contenido
    }


@app.get("/api/v1/reportes/{nombre_archivo}", tags=["0. Reportes"])
async def obtener_reporte_por_nombre(nombre_archivo: str):
    """Obtiene el contenido de un reporte específico por nombre."""
    reportes = listar_reportes(100)
    for reporte in reportes:
        if reporte["archivo"] == nombre_archivo:
            contenido = leer_reporte(reporte["path"])
            return {
                "archivo": reporte["archivo"],
                "fecha": reporte["fecha"],
                "contenido": contenido
            }
    raise HTTPException(status_code=404, detail=f"Reporte '{nombre_archivo}' no encontrado")


@app.get("/api/v1/menu", tags=["0. Sistema"])
async def obtener_estructura_menu():
    """Obtiene la estructura completa del menú de la aplicación (menu_estructura.json)."""
    menu_file = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "menu_estructura.json"
    )
    if os.path.exists(menu_file):
        import json
        with open(menu_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    raise HTTPException(status_code=404, detail="Archivo de estructura de menú no encontrado")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
