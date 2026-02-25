"""
Router para el menú 1. Archivos
Respeta la jerarquía exacta de menu_estructura.json
"""
from fastapi import APIRouter, HTTPException
from ..models import PruebaResponse, EstadoPrueba
from ..services.test_executor import ejecutar_prueba, obtener_pruebas_modulo

router = APIRouter(prefix="/1-archivos", tags=["1. Archivos"])


# ============================================================================
# 1.1 EMPRESAS (Submenú)
# ============================================================================

# 1.1.1 Empresas
@router.get("/1-empresas/1-empresas/pruebas", tags=["1.1. Empresas"])
async def empresas_listar_pruebas():
    """Lista las pruebas disponibles para Empresas del Sistema."""
    return obtener_pruebas_modulo("1_1_Empresas")


@router.post("/1-empresas/1-empresas/ejecutar", response_model=PruebaResponse, tags=["1.1. Empresas"])
async def empresas_ejecutar_todas():
    """Ejecuta todas las pruebas del módulo Empresas."""
    success, mensaje, reporte = ejecutar_prueba("1_1_Empresas")
    return PruebaResponse(
        success=success, modulo="1_1_Empresas", prueba=None,
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/1-empresas/1-empresas/crear", response_model=PruebaResponse, tags=["1.1. Empresas"])
async def empresas_crear():
    """Ejecuta prueba: Crear Nueva Empresa."""
    success, mensaje, reporte = ejecutar_prueba("1_1_Empresas", "crear_empresa")
    return PruebaResponse(
        success=success, modulo="1_1_Empresas", prueba="crear_empresa",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/1-empresas/1-empresas/modificar", response_model=PruebaResponse, tags=["1.1. Empresas"])
async def empresas_modificar():
    """Ejecuta prueba: Modificar Empresa."""
    success, mensaje, reporte = ejecutar_prueba("1_1_Empresas", "modificar_empresa")
    return PruebaResponse(
        success=success, modulo="1_1_Empresas", prueba="modificar_empresa",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/1-empresas/1-empresas/eliminar", response_model=PruebaResponse, tags=["1.1. Empresas"])
async def empresas_eliminar():
    """Ejecuta prueba: Eliminar Empresa."""
    success, mensaje, reporte = ejecutar_prueba("1_1_Empresas", "eliminar_empresa")
    return PruebaResponse(
        success=success, modulo="1_1_Empresas", prueba="eliminar_empresa",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


# 1.1.2 Propiedades de la Empresa
@router.get("/1-empresas/2-propiedades-empresa/pruebas", tags=["1.1. Empresas"])
async def propiedades_empresa_listar_pruebas():
    """Lista las pruebas disponibles para Propiedades de la Empresa."""
    return obtener_pruebas_modulo("1_2_Propiedades_Empresa")


@router.post("/1-empresas/2-propiedades-empresa/ejecutar", response_model=PruebaResponse, tags=["1.1. Empresas"])
async def propiedades_empresa_ejecutar():
    """Ejecuta todas las pruebas de Propiedades de la Empresa."""
    success, mensaje, reporte = ejecutar_prueba("1_2_Propiedades_Empresa")
    return PruebaResponse(
        success=success, modulo="1_2_Propiedades_Empresa", prueba=None,
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/1-empresas/2-propiedades-empresa/modificar-direccion", response_model=PruebaResponse, tags=["1.1. Empresas"])
async def propiedades_empresa_modificar_direccion():
    """Ejecuta prueba: Modificar Dirección de Empresa."""
    success, mensaje, reporte = ejecutar_prueba("1_2_Propiedades_Empresa", "modificar_direccion")
    return PruebaResponse(
        success=success, modulo="1_2_Propiedades_Empresa", prueba="modificar_direccion",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


# ============================================================================
# 1.2 USUARIOS
# ============================================================================
@router.get("/2-usuarios/pruebas", tags=["1.2. Usuarios"])
async def usuarios_listar_pruebas():
    """Lista las pruebas disponibles para Usuarios del Sistema."""
    return obtener_pruebas_modulo("1_3_Usuarios")


@router.post("/2-usuarios/ejecutar", response_model=PruebaResponse, tags=["1.2. Usuarios"])
async def usuarios_ejecutar_todas():
    """Ejecuta todas las pruebas del módulo Usuarios (crear, modificar, eliminar)."""
    success, mensaje, reporte = ejecutar_prueba("1_3_Usuarios")
    return PruebaResponse(
        success=success, modulo="1_3_Usuarios", prueba=None,
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/2-usuarios/crear", response_model=PruebaResponse, tags=["1.2. Usuarios"])
async def usuarios_crear():
    """Ejecuta prueba: Crear Nuevo Usuario."""
    success, mensaje, reporte = ejecutar_prueba("1_2_Usuarios", "crear_usuario")
    return PruebaResponse(
        success=success, modulo="1_2_Usuarios", prueba="crear_usuario",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/2-usuarios/modificar", response_model=PruebaResponse, tags=["1.2. Usuarios"])
async def usuarios_modificar():
    """Ejecuta prueba: Modificar Usuario."""
    success, mensaje, reporte = ejecutar_prueba("1_3_Usuarios", "modificar_usuario")
    return PruebaResponse(
        success=success, modulo="1_3_Usuarios", prueba="modificar_usuario",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/2-usuarios/eliminar", response_model=PruebaResponse, tags=["1.2. Usuarios"])
async def usuarios_eliminar():
    """Ejecuta prueba: Eliminar Usuario."""
    success, mensaje, reporte = ejecutar_prueba("1_3_Usuarios", "eliminar_usuario")
    return PruebaResponse(
        success=success, modulo="1_3_Usuarios", prueba="eliminar_usuario",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


# ============================================================================
# 1.3 TIPO DE CAMBIO
# ============================================================================
@router.get("/3-tipo-cambio/pruebas", tags=["1.3. Tipo de Cambio"])
async def tipo_cambio_listar_pruebas():
    """Lista las pruebas disponibles para Tipo de Cambio."""
    return obtener_pruebas_modulo("1_4_Tipo_Cambio")


@router.post("/3-tipo-cambio/ejecutar", response_model=PruebaResponse, tags=["1.3. Tipo de Cambio"])
async def tipo_cambio_ejecutar():
    """Ejecuta todas las pruebas del módulo Tipo de Cambio."""
    success, mensaje, reporte = ejecutar_prueba("1_4_Tipo_Cambio")
    return PruebaResponse(
        success=success, modulo="1_4_Tipo_Cambio", prueba=None,
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/3-tipo-cambio/crear", response_model=PruebaResponse, tags=["1.3. Tipo de Cambio"])
async def tipo_cambio_crear():
    """Ejecuta prueba: Crear Nuevo Tipo de Cambio."""
    success, mensaje, reporte = ejecutar_prueba("1_4_Tipo_Cambio", "crear_cambio")
    return PruebaResponse(
        success=success, modulo="1_4_Tipo_Cambio", prueba="crear_cambio",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


# ============================================================================
# 1.4 PLAN CONTABLE GENERAL EMPRESARIAL (Submenú)
# ============================================================================
@router.post("/4-plan-contable/1-plan-contable/ejecutar", tags=["1.4. Plan Contable"])
async def plan_contable_ejecutar():
    # """[PENDIENTE] Ejecutar pruebas de Plan Contable General Empresarial."""
    # raise HTTPException(status_code=501, detail="Pruebas no implementadas")
    success, mensaje, reporte = ejecutar_prueba("1_4_Plan_Contable", "crear_plan")
    return PruebaResponse(
        success=success, modulo="1_4_Plan_Contable", prueba="crear_plan",
        estado=EstadoPrueba.EXITOSO if success else EstadoPrueba.FALLIDO,
        mensaje=mensaje[:500] if mensaje else "Ejecución completada",
        archivo_reporte=reporte
    )


@router.post("/4-plan-contable/2-comparativo-pcge/ejecutar", tags=["1.4. Plan Contable"])
async def comparativo_pcge_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Comparativo PCGE."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.5 ENTIDADES (Submenú)
# ============================================================================
@router.post("/5-entidades/1-entidades/ejecutar", tags=["1.5. Entidades"])
async def entidades_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Entidades."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/2-entidades-tributarias/ejecutar", tags=["1.5. Entidades"])
async def entidades_tributarias_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Entidades Tributarias."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/3-tipo-entidades/ejecutar", tags=["1.5. Entidades"])
async def tipo_entidades_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Tipo de Entidades."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/4-configurar-proceso-automatico/ejecutar", tags=["1.5. Entidades"])
async def configurar_proceso_automatico():
    """[PENDIENTE] Configurar Proceso Automático Actualización Agentes."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/5-actualizar-buenos-contribuyentes/ejecutar", tags=["1.5. Entidades"])
async def actualizar_buenos_contribuyentes():
    """[PENDIENTE] Actualizar Buenos Contribuyentes."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/6-actualizar-agentes-retencion/ejecutar", tags=["1.5. Entidades"])
async def actualizar_agentes_retencion():
    """[PENDIENTE] Actualizar Agentes de Retención."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/7-actualizar-agentes-percepcion/ejecutar", tags=["1.5. Entidades"])
async def actualizar_agentes_percepcion():
    """[PENDIENTE] Actualizar Agentes de Percepción."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/8-actualizar-no-habidos/ejecutar", tags=["1.5. Entidades"])
async def actualizar_no_habidos():
    """[PENDIENTE] Actualizar contribuyentes No Habidos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/5-entidades/9-actualizar-renuncia-igv/ejecutar", tags=["1.5. Entidades"])
async def actualizar_renuncia_igv():
    """[PENDIENTE] Actualizar RUC's que renunciaron a la Exoneración del IGV."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.6 SUBDIARIOS (Submenú)
# ============================================================================
@router.post("/6-subdiarios/1-sub-diarios/ejecutar", tags=["1.6. Subdiarios"])
async def sub_diarios_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Sub Diarios."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/6-subdiarios/2-control-sub-diario/ejecutar", tags=["1.6. Subdiarios"])
async def control_sub_diario_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Control Sub Diario por Usuario."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.7 DOCUMENTOS (Submenú)
# ============================================================================
@router.post("/7-documentos/1-documentos/ejecutar", tags=["1.7. Documentos"])
async def documentos_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Documentos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/7-documentos/2-numeracion-documentos/ejecutar", tags=["1.7. Documentos"])
async def numeracion_documentos_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Numeración de Documentos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/7-documentos/3-cuentas-pagar-cobrar/ejecutar", tags=["1.7. Documentos"])
async def cuentas_pagar_cobrar_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Cuentas por Pagar y Cobrar."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/7-documentos/4-cuentas-caja-chica/ejecutar", tags=["1.7. Documentos"])
async def cuentas_caja_chica_ejecutar():
    """[PENDIENTE] Ejecutar pruebas de Cuentas Caja Chica."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.8 FORMATOS BALANCE (Submenú)
# ============================================================================
@router.post("/8-formatos-balance/1-estados-financieros-tributarios/ejecutar", tags=["1.8. Formatos Balance"])
async def estados_financieros_tributarios():
    """[PENDIENTE] Estados Financieros Tributarios."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/8-formatos-balance/2-estados-financieros-niif/ejecutar", tags=["1.8. Formatos Balance"])
async def estados_financieros_niif():
    """[PENDIENTE] Estados Financieros NIIF Full."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/8-formatos-balance/3-ecpn-tributario/ejecutar", tags=["1.8. Formatos Balance"])
async def ecpn_tributario():
    """[PENDIENTE] ECPN Tributario."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/8-formatos-balance/4-ecpn-niif/ejecutar", tags=["1.8. Formatos Balance"])
async def ecpn_niif():
    """[PENDIENTE] ECPN NIIF."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/8-formatos-balance/5-formato-flujo-efectivo/ejecutar", tags=["1.8. Formatos Balance"])
async def formato_flujo_efectivo():
    """[PENDIENTE] Formato Flujo de Efectivo."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.9 CENTRO DE COSTOS (Submenú)
# ============================================================================
@router.post("/9-centro-costos/1-centro-costos/ejecutar", tags=["1.9. Centro de Costos"])
async def centro_costos_ejecutar():
    """[PENDIENTE] Centro de Costos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/9-centro-costos/2-centro-beneficios/ejecutar", tags=["1.9. Centro de Costos"])
async def centro_beneficios():
    """[PENDIENTE] Centro de Beneficios."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/9-centro-costos/3-centro-costos-alterno/ejecutar", tags=["1.9. Centro de Costos"])
async def centro_costos_alterno():
    """[PENDIENTE] Centro de Costos Alterno."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.10 MOTIVOS DE NOTA DE CRÉDITO
# ============================================================================
@router.post("/10-motivos-nota-credito/ejecutar", tags=["1.10. Motivos Nota Crédito"])
async def motivos_nota_credito():
    """[PENDIENTE] Motivos de Nota de Crédito."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.11 PRESUPUESTOS
# ============================================================================
@router.post("/11-presupuestos/ejecutar", tags=["1.11. Presupuestos"])
async def presupuestos():
    """[PENDIENTE] Presupuestos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.12 ACTIVOS (Submenú)
# ============================================================================
@router.post("/12-activos/1-mantenimiento-depreciacion/ejecutar", tags=["1.12. Activos"])
async def mantenimiento_depreciacion():
    """[PENDIENTE] Mantenimiento Depreciación."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/12-activos/2-control-activos/ejecutar", tags=["1.12. Activos"])
async def control_activos():
    """[PENDIENTE] Control de Activos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.13 OTROS CONCEPTOS ANÁLISIS POR DOCUMENTOS
# ============================================================================
@router.post("/13-otros-conceptos/ejecutar", tags=["1.13. Otros Conceptos"])
async def otros_conceptos():
    """[PENDIENTE] Otros Conceptos Análisis por Documentos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.14 BASE DE CONOCIMIENTOS (Submenú)
# ============================================================================
@router.post("/14-base-conocimientos/1-configuracion/ejecutar", tags=["1.14. Base Conocimientos"])
async def base_conocimientos_config():
    """[PENDIENTE] Base de Conocimientos - Configuración."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/14-base-conocimientos/2-variables/ejecutar", tags=["1.14. Base Conocimientos"])
async def base_conocimientos_variables():
    """[PENDIENTE] Base de Conocimientos - Variables."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.15 TABLAS SUNAT (Submenú)
# ============================================================================
@router.post("/15-tablas-sunat/1-libros-sunat/ejecutar", tags=["1.15. Tablas SUNAT"])
async def libros_sunat():
    """[PENDIENTE] Libros SUNAT."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/2-tipos-medio-pago/ejecutar", tags=["1.15. Tablas SUNAT"])
async def tipos_medio_pago():
    """[PENDIENTE] Tipos de Medio de Pago."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/3-tipos-existencias/ejecutar", tags=["1.15. Tablas SUNAT"])
async def tipos_existencias():
    """[PENDIENTE] Tipos de Existencias SUNAT."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/4-unidades-medida/ejecutar", tags=["1.15. Tablas SUNAT"])
async def unidades_medida():
    """[PENDIENTE] Unidades de Medida SUNAT."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/5-catalogo-bienes-servicios/ejecutar", tags=["1.15. Tablas SUNAT"])
async def catalogo_bienes_servicios():
    """[PENDIENTE] Catálogo de Bienes y Servicios."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/6-entidades-financieras/ejecutar", tags=["1.15. Tablas SUNAT"])
async def entidades_financieras():
    """[PENDIENTE] Entidades Financieras."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/7-dependencias-aduaneras/ejecutar", tags=["1.15. Tablas SUNAT"])
async def dependencias_aduaneras():
    """[PENDIENTE] Dependencias Aduaneras."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/8-porcentaje-percepcion/ejecutar", tags=["1.15. Tablas SUNAT"])
async def porcentaje_percepcion():
    """[PENDIENTE] Porcentaje de la Percepción."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/9-detraccion/ejecutar", tags=["1.15. Tablas SUNAT"])
async def detraccion():
    """[PENDIENTE] Detracción."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/10-porcentaje-isc/ejecutar", tags=["1.15. Tablas SUNAT"])
async def porcentaje_isc():
    """[PENDIENTE] Porcentaje del ISC."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/11-tipos-documentos/ejecutar", tags=["1.15. Tablas SUNAT"])
async def tipos_documentos():
    """[PENDIENTE] Tipos de Documentos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/12-tipos-transaccion/ejecutar", tags=["1.15. Tablas SUNAT"])
async def tipos_transaccion():
    """[PENDIENTE] Tipos de Transacción (Reg. Esp.)."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/13-paises/ejecutar", tags=["1.15. Tablas SUNAT"])
async def paises():
    """[PENDIENTE] Países."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/14-convenios/ejecutar", tags=["1.15. Tablas SUNAT"])
async def convenios():
    """[PENDIENTE] Convenios para evitar la doble tributación."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/15-tipo-renta/ejecutar", tags=["1.15. Tablas SUNAT"])
async def tipo_renta():
    """[PENDIENTE] Tipo de Renta."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/16-clasificacion-bienes/ejecutar", tags=["1.15. Tablas SUNAT"])
async def clasificacion_bienes():
    """[PENDIENTE] Clasificación de bienes y servicios adquiridos."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/17-catalogo-estados-financieros/ejecutar", tags=["1.15. Tablas SUNAT"])
async def catalogo_estados_financieros():
    """[PENDIENTE] Catálogo de Estados Financieros."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


@router.post("/15-tablas-sunat/18-tipos-moneda/ejecutar", tags=["1.15. Tablas SUNAT"])
async def tipos_moneda():
    """[PENDIENTE] Tipos de Moneda."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.16 OTROS (Submenú)
# ============================================================================
@router.post("/16-otros/1-configuracion-reporte-gerencial/ejecutar", tags=["1.16. Otros"])
async def configuracion_reporte_gerencial():
    """[PENDIENTE] Configuración de Reporte Gerencial."""
    raise HTTPException(status_code=501, detail="Pruebas no implementadas")


# ============================================================================
# 1.17 SALIR
# ============================================================================
@router.post("/17-salir/ejecutar", tags=["1.17. Salir"])
async def salir():
    """[PENDIENTE] Salir del sistema."""
    raise HTTPException(status_code=501, detail="Acción no automatizable")
