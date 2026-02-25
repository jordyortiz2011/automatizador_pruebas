"""
Routers para los menús 2-7
Respeta la jerarquía exacta de menu_estructura.json
"""
from fastapi import APIRouter, HTTPException

# ============================================================================
# 2. PROCESO
# ============================================================================
router_proceso = APIRouter(prefix="/2-proceso", tags=["2. Proceso"])


@router_proceso.post("/ejecutar")
async def proceso_ejecutar():
    """[PENDIENTE] Ejecutar pruebas del menú Proceso."""
    raise HTTPException(status_code=501, detail="Menú Proceso - Pruebas no implementadas")


# ============================================================================
# 3. GESTIÓN FINANCIERA
# ============================================================================
router_gestion_financiera = APIRouter(prefix="/3-gestion-financiera", tags=["3. Gestión Financiera"])


@router_gestion_financiera.post("/ejecutar")
async def gestion_financiera_ejecutar():
    """[PENDIENTE] Ejecutar pruebas del menú Gestión Financiera."""
    raise HTTPException(status_code=501, detail="Menú Gestión Financiera - Pruebas no implementadas")


# ============================================================================
# 4. GESTIÓN CONTABLE
# ============================================================================
router_gestion_contable = APIRouter(prefix="/4-gestion-contable", tags=["4. Gestión Contable"])


@router_gestion_contable.post("/ejecutar")
async def gestion_contable_ejecutar():
    """[PENDIENTE] Ejecutar pruebas del menú Gestión Contable."""
    raise HTTPException(status_code=501, detail="Menú Gestión Contable - Pruebas no implementadas")


# ============================================================================
# 5. REPORTES SUNAT
# ============================================================================
router_reportes_sunat = APIRouter(prefix="/5-reportes-sunat", tags=["5. Reportes SUNAT"])


@router_reportes_sunat.post("/ejecutar")
async def reportes_sunat_ejecutar():
    """[PENDIENTE] Ejecutar pruebas del menú Reportes SUNAT."""
    raise HTTPException(status_code=501, detail="Menú Reportes SUNAT - Pruebas no implementadas")


# ============================================================================
# 6. UTILITARIOS
# ============================================================================
router_utilitarios = APIRouter(prefix="/6-utilitarios", tags=["6. Utilitarios"])


@router_utilitarios.post("/ejecutar")
async def utilitarios_ejecutar():
    """[PENDIENTE] Ejecutar pruebas del menú Utilitarios."""
    raise HTTPException(status_code=501, detail="Menú Utilitarios - Pruebas no implementadas")


# ============================================================================
# 7. AYUDA (?)
# ============================================================================
router_ayuda = APIRouter(prefix="/7-ayuda", tags=["7. Ayuda"])


@router_ayuda.post("/ejecutar")
async def ayuda_ejecutar():
    """[PENDIENTE] Ejecutar pruebas del menú Ayuda."""
    raise HTTPException(status_code=501, detail="Menú Ayuda - Pruebas no implementadas")
