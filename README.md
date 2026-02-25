# Automatización BDD — Contable Contador SQL 2026

Sistema de automatización de pruebas de comportamiento (BDD) para la aplicación de escritorio Windows **Contable Contador SQL 2026**. Combina un motor de automatización GUI, un framework BDD con Behave, una API REST y una interfaz web para gestionar y ejecutar pruebas de forma visual.

---

## Tabla de contenidos

1. [Descripción general](#descripción-general)
2. [Arquitectura](#arquitectura)
3. [Requisitos previos](#requisitos-previos)
4. [Instalación](#instalación)
5. [Configuración](#configuración)
6. [Cómo ejecutar](#cómo-ejecutar)
7. [Interfaz web (BDD Test Runner)](#interfaz-web-bdd-test-runner)
8. [Estructura de pruebas BDD](#estructura-de-pruebas-bdd)
9. [Crear nuevos features y steps](#crear-nuevos-features-y-steps)
10. [Motor de automatización](#motor-de-automatización)
11. [API REST](#api-rest)
12. [Estructura del proyecto](#estructura-del-proyecto)
13. [Tecnologías](#tecnologías)

---

## Descripción general

Este proyecto automatiza las pruebas funcionales de **Contable Contador SQL 2026** mediante:

- **Scraping de menús** con OCR (EasyOCR) para descubrir y mapear toda la estructura de la aplicación.
- **Pruebas BDD** escritas en Gherkin (español) que validan comportamiento de módulos contables.
- **Importación y validación de archivos Excel** usados como datos de entrada en los asistentes del sistema.
- **Verificación de base de datos** PostgreSQL para confirmar que las operaciones persisten correctamente.
- **Interfaz web** para explorar, editar y ejecutar las pruebas desde el navegador.

> **Nota:** La aplicación Contable Contador SQL 2026 debe estar abierta en Windows antes de ejecutar cualquier prueba que interactúe con la UI.

---

## Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                      Interfaz Web (Flask)                   │
│          BDD Test Runner — http://localhost:5000            │
│  Explorador de features · Editor · Cola · Consola · Reporte │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP / SSE
┌───────────────────────────▼─────────────────────────────────┐
│                     Framework BDD (Behave)                  │
│           bdd_features/**/*.feature  +  steps/              │
│      environment.py — hooks de ciclo de vida de pruebas     │
└───────────────────────────┬─────────────────────────────────┘
                            │ Python
┌───────────────────────────▼─────────────────────────────────┐
│              Motor de Automatización (Python)               │
│   automatizacion_pruebas.py + casos_prueba.json             │
│   pywinauto · pyautogui · EasyOCR · Win32 API               │
└───────────────────────────┬─────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                                       ▼
┌───────────────┐                    ┌──────────────────────┐
│  Contable     │                    │  PostgreSQL           │
│  Contador SQL │                    │  Base de datos        │
│  2026 (GUI)   │                    │  del sistema          │
└───────────────┘                    └──────────────────────┘
```

También se incluye una **API REST (FastAPI)** en `api/` que expone los módulos de prueba como endpoints HTTP, respetando la jerarquía de menús de la aplicación.

---

## Requisitos previos

| Requisito | Detalle |
|-----------|---------|
| Sistema operativo | Windows 10/11 (64-bit) |
| Python | 3.10 o superior |
| Contable Contador SQL 2026 | Instalado y con licencia activa |
| PostgreSQL | Accesible en red (para validaciones de BD) |
| RAM recomendada | 8 GB o más (EasyOCR carga modelos ML) |

---

## Instalación

```bash
# 1. Clonar o descomprimir el proyecto
cd C:\proyectos\automatizacion_bdd

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar entorno virtual
venv\Scripts\activate

# 4. Instalar dependencias
pip install -r requirements.txt
```

---

## Configuración

### Variables de entorno — `.env`

Crea o edita el archivo `.env` en la raíz del proyecto:

```env
# Conexión a base de datos principal
DB_SERVER=localhost
DB_PORT=5432
DB_DATABASE=nombre_base_datos
DB_USER=usuario
DB_PASSWORD=contraseña

# Base de datos dinámica (módulos de importación)
DB_DATABASE_DINAMICA=nombre_bd_dinamica
```

### Configuración de Behave — `behave.ini`

```ini
[behave]
paths = bdd_features
format = pretty
color = true
show_timings = true
junit = true
junit_directory = reports/junit
default_tags = ~@ejemplo
stderr_capture = false
stdout_capture = false
```

El tag `@ejemplo` se usa para escenarios de muestra que se excluyen por defecto.

---

## Cómo ejecutar

### Opción 1 — Acceso directo (recomendado)

Haz doble clic en el acceso directo **"BDD Test Runner"** creado en el Escritorio.
Esto activa el entorno virtual, inicia Flask y abre el navegador automáticamente.

### Opción 2 — Batch manual

```bat
iniciar_web_bdd.bat
```

### Opción 3 — Línea de comandos

```bash
# Activar venv
venv\Scripts\activate

# Iniciar servidor web
python web_bdd\app.py
```

Luego abre `http://localhost:5000` en el navegador.

### Opción 4 — Ejecutar Behave directamente

```bash
# Todas las pruebas
behave

# Un feature específico
behave bdd_features/06_utilitarios/01_asistentes/importar_formato_diario.feature

# Por tag
behave --tags @6.1.8_importar_formato_diario

# API REST
python run_api.py   # disponible en http://localhost:8000
```

---

## Interfaz web (BDD Test Runner)

Accede en `http://localhost:5000` tras iniciar el servidor.

```
┌──────────────┬──────────────────────────────────┬──────────────────────┐
│  Explorador  │         Editor de Feature         │      Consola         │
│              │                                  │                      │
│  árbol de    │  sintaxis resaltada · edición     │  salida en tiempo    │
│  .feature    │  en vivo                          │  real (SSE)          │
│              │                                  ├──────────────────────┤
│  ☑ checks    ├──────────────────────────────────┤   Reporte            │
│  por archivo │      Escenarios del feature       │                      │
│  y carpeta   │  (click para agregar a la cola)   │  TOTAL · EXITOSAS    │
│              ├──────────────────────────────────┤  FALLIDAS · OMITIDAS │
│              │   Cola de ejecución + botones     │  (click para filtrar)│
│              │   Ejecutar · Detener · Vaciar     │                      │
└──────────────┴──────────────────────────────────┴──────────────────────┘
```

### Funcionalidades principales

| Función | Descripción |
|---------|-------------|
| **Explorador de árbol** | Navega y selecciona features y carpetas con checkboxes |
| **Editor con resaltado** | Edita Gherkin con colores por tipo de keyword |
| **Cola de ejecución** | Agrega/quita escenarios individuales antes de correr |
| **Ejecución en tiempo real** | Output de Behave por streaming (Server-Sent Events) |
| **Cargar Excel** | Reemplaza el Excel de referencia para todas las pruebas del feature activo |
| **Reporte interactivo** | Cards clicables que filtran: fallas con detalle, exitosas, omitidas |
| **Modo @exitoso** | El escenario marcado con `@exitoso` corre solo si todas las validaciones pasan |
| **Tema claro/oscuro** | Persistido en localStorage |
| **Paneles redimensionables** | Arrastra los separadores horizontal y vertical |

### Flujo de ejecución con `@exitoso`

Si un feature tiene escenarios de validación y un escenario marcado con `@exitoso`:

```
Pasada 1: ejecuta SOLO los escenarios de validación
    ├── Alguno falla → @exitoso aparece como OMITIDO en el reporte
    └── Todos pasan → Pasada 2: ejecuta SOLO @exitoso
```

Esto garantiza que el escenario de "caso exitoso completo" no corra si las validaciones previas tienen problemas.

---

## Estructura de pruebas BDD

Los features están organizados por módulo de la aplicación:

```
bdd_features/
├── 01_archivos/
│   ├── 01_empresas/
│   │   ├── empresas.feature              # CRUD de empresas
│   │   └── propiedades_empresa.feature   # Modificar propiedades
│   ├── 02_usuarios/
│   │   └── usuarios.feature
│   └── 03_tipo_cambio/
│       └── tipo_cambio.feature
├── 06_utilitarios/
│   └── 01_asistentes/
│       ├── importar_formato_diario.feature     # 23 escenarios
│       ├── importar_formato_compra.feature
│       ├── importador_formato_ventas.feature
│       └── importador_formato_cobranzas.feature
├── steps/
│   └── steps_automatizacion.py          # Implementación de steps
└── environment.py                        # Hooks de Behave
```

### Convención de tags

| Tag | Significado |
|-----|-------------|
| `@6.1.8_importar_formato_diario` | Identifica el módulo al que pertenece el escenario |
| `@ID-002_validar_cuenta_contable` | ID único del caso de prueba |
| `@exitoso` | Escenario de flujo completo — corre solo si todas las validaciones pasan |
| `@ejemplo` | Escenario de muestra — excluido por defecto en `behave.ini` |

### Ejemplo de feature

```gherkin
# language: es
Característica: Importar formato de diario

  Antecedentes:
    Dado que el sistema esta conectado al modulo "6_1_8_Importar_Formato_Diario"

  @6.1.8_importar_formato_diario @ID-002_validar_cuenta_contable
  Escenario: Validar que las cuentas contables existen en el plan de cuentas
    Entonces los valores de la columna "C" del archivo "diario/IMPORTADOR_DIARIO_ID-002.xlsx"
      desde la fila "2" existen en la bd dinamica segun la consulta
      "select ccodcue from cf_plan where cper='2026'"

  @6.1.8_importar_formato_diario @exitoso
  Escenario: Importar archivo Excel de diario sin inconsistencias y generar asientos
    Dado guardo el conteo de registros en la bd dinamica en la tabla "cf_diario"
    Cuando ejecuto la prueba "generar_asientos" con archivo "diario/IMPORTADOR_DIARIO_ID-exitoso.xlsx"
    Entonces la prueba debe ser exitosa
    Y la tabla "cf_diario" en la bd dinamica tiene mas registros que antes
```

---

## Crear nuevos features y steps

### 1. Crear un nuevo feature

#### Paso 1 — Carpeta y archivo

Crea la carpeta del módulo dentro de `bdd_features/` siguiendo la numeración existente y añade el archivo `.feature`:

```
bdd_features/
└── 07_mi_modulo/
    └── 01_sub_modulo/
        ├── mi_modulo.feature       ← archivo de pruebas
        └── datos/                  ← carpeta opcional para archivos Excel
            ├── MI_MODULO_ID-001.xlsx
            └── MI_MODULO_ID-exitoso.xlsx
```

#### Paso 2 — Estructura mínima del feature

```gherkin
# language: es
# Modulo > Sub-módulo > Nombre (X.Y.Z)
Característica: Descripción breve del módulo

  Como usuario del sistema Contable Contador SQL 2026
  Quiero <acción>
  Para <beneficio>

  Antecedentes:
    Dado que el sistema esta conectado al modulo "ID_DEL_MODULO"

  @mi_modulo @ID-001_descripcion_breve
  Escenario: Descripción clara del caso de prueba
    Entonces <verificación>

  @mi_modulo @exitoso
  Escenario: Flujo completo exitoso
    Dado <precondición>
    Cuando ejecuto la prueba "nombre_prueba" con archivo "datos/MI_MODULO_ID-exitoso.xlsx"
    Entonces la prueba debe ser exitosa
```

> El valor de `"ID_DEL_MODULO"` en `Antecedentes` debe coincidir con la clave en `casos_prueba.json`. Si el módulo solo hace validaciones de Excel/BD (sin interacción GUI), puede omitirse el Antecedentes.

#### Paso 3 — Convención de tags

```
@nombre_modulo           → identifica el módulo (sin espacios, guion bajo)
@ID-001_descripcion      → ID único del escenario (correlativo)
@exitoso                 → escenario de flujo completo (se ejecuta al final, solo si todo pasa)
```

---

### 2. Steps disponibles (sin necesidad de escribir código nuevo)

Todos los steps siguientes están implementados en `bdd_features/steps/steps_automatizacion.py` y están disponibles para usar directamente en cualquier feature.

#### Conexión al módulo

```gherkin
Dado que el sistema esta conectado al modulo "ID_MODULO"
```
Verifica que la aplicación esté abierta y establece el módulo activo para el escenario.

---

#### Ejecución de pruebas GUI

```gherkin
# Sin datos extra
Cuando ejecuto la prueba "nombre_prueba" sin datos

# Con datos desde tabla Gherkin
Cuando ejecuto la prueba "nombre_prueba" con los siguientes datos:
  | campo       | valor      |
  | codigo      | 999        |
  | descripcion | TEST       |

# Con un archivo Excel específico
Cuando ejecuto la prueba "nombre_prueba" con archivo "datos/MI_ARCHIVO.xlsx"

# Verificar que la prueba pasó
Entonces la prueba debe ser exitosa
```

El `nombre_prueba` debe existir en `casos_prueba.json` bajo el módulo activo.

---

#### Verificación en base de datos principal

```gherkin
# Existe un registro
Entonces en la tabla "nombre_tabla" existe un registro con "columna" igual a "valor"

# No existe
Entonces en la tabla "nombre_tabla" no existe un registro con "columna" igual a "valor"

# Múltiples condiciones
Entonces en la tabla "nombre_tabla" existe un registro con:
  | columna | valor |
  | ccodcue | 1011  |
  | cper    | 2026  |

# Contar registros antes y después
Dado guardo el conteo de registros en la tabla "nombre_tabla"
# ... acción que inserta datos ...
Entonces la tabla "nombre_tabla" tiene mas registros que antes
```

---

#### Verificación en base de datos dinámica

Igual que los steps anteriores pero apuntan a `DB_DATABASE_DINAMICA` del `.env`:

```gherkin
Entonces en la bd dinamica en la tabla "cf_diario" existe un registro con "ccodcue" igual a "1011"

Entonces en la bd dinamica en la tabla "cf_diario" no existe un registro con "nasiento" igual a "0"

Entonces en la bd dinamica en la tabla "cf_diario" existe un registro con:
  | columna  | valor |
  | ccodcue  | 1011  |
  | cmoneda  | S     |

Dado guardo el conteo de registros en la bd dinamica en la tabla "cf_diario"
Entonces la tabla "cf_diario" en la bd dinamica tiene mas registros que antes

# Con filtro por año, mes y tipo
Dado guardo el conteo en la bd dinamica en la tabla "cf_ventas" con anio "2026" mes "02" y tipo "VT"
Entonces en la bd dinamica la tabla "cf_ventas" con anio "2026" mes "02" y tipo "VT" tiene mas registros que antes
Entonces en la bd dinamica la tabla "cf_ventas" tiene registros con anio "2026" mes "02" y tipo "VT"
```

---

#### Validación de archivos Excel

Estos steps leen directamente el archivo Excel **sin abrir la aplicación**. La ruta del archivo es relativa a la carpeta del `.feature`.

```gherkin
# Columna obligatoria (no puede estar vacía)
Entonces los valores de la columna "B" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" son obligatorios

# Valores numéricos
Entonces los valores de la columna "E" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" son numericos

# Sin negativos
Entonces los valores de la columna "E" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" no son negativos

# Longitud exacta de caracteres
Entonces los valores de la columna "P" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" tienen "20" caracteres

# Longitud máxima
Entonces los valores de la columna "D" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" no superan los "80" caracteres

# Sin filas duplicadas
Entonces el archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" no contiene filas duplicadas exactas

# Valores permitidos (lista)
Entonces los valores de la columna "L" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" son uno de los valores permitidos:
  | valor |
  | S     |
  | D     |

# Sin caracteres inválidos
Entonces los valores de la columna "D" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" no contienen los caracteres:
  | caracter | descripcion     |
  | "        | comillas dobles |
  | '        | comillas simples|

# Valores existen en BD dinámica
Entonces los valores de la columna "C" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" existen en la bd dinamica segun la consulta "select ccodcue from cf_plan where cper='2026'"

# Valores numéricos condicionales (columna A cuando columna B vale X)
Entonces los valores de la columna "J" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" tienen "11" caracteres numericos cuando la columna "I" vale "6"

# Columna no menor que otra (fechas)
Entonces la columna "W" no es menor a la columna "N" como fechas en el archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2"

# Fechas corresponden al período activo del módulo
Dado capturo el mes y año del modulo
Entonces el mes y año de las fechas en la columna "N" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" corresponden al periodo activo del modulo

# Fechas no pertenecen a períodos cerrados
Entonces las fechas en la columna "N" del archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" no pertenecen a periodos contables cerrados segun la tabla "cg_emppro"

# Ningún valor de columna A tiene más de un valor distinto en columna B
Y en el archivo "datos/MI_ARCHIVO.xlsx" desde la fila "2" ningun valor de la columna "B" tiene mas de un valor distinto en la columna "L"
```

---

#### Verificación visual con OCR

```gherkin
# Texto visible en pantalla completa
Entonces en pantalla se muestra el texto "Ingreso Exitoso"
Entonces en pantalla no se muestra el texto "Error"

# Texto en región específica (x1,y1,x2,y2 en píxeles)
Entonces en la region "0,30,500,100" se muestra el texto "FEBRERO"
Entonces en la region "0,30,500,100" no se muestra el texto "Error"

# Capturar período del módulo activo
Dado capturo el mes y año del modulo
Dado capturo el mes de la ventana principal
```

---

### 3. Crear un step nuevo

Si ningún step existente cubre tu necesidad, agrega el tuyo al final de `bdd_features/steps/steps_automatizacion.py`.

#### Estructura de un step

```python
from behave import given, when, then

@then('mi nuevo step con "{parametro}"')
def step_mi_nuevo_step(context, parametro):
    """Descripción de lo que hace este step."""
    # context.automatizador   → motor de automatización
    # context.modulo_id       → ID del módulo activo
    # context.db_conn         → conexión BD principal
    # context.db_conn_dinamica → conexión BD dinámica (creada bajo demanda)
    # context.resultado       → resultado de la última prueba ejecutada
    assert condicion, f"Mensaje de error claro con detalles: {parametro}"
```

#### Decoradores disponibles

| Decorador | Uso en Gherkin |
|-----------|----------------|
| `@given`  | `Dado` / `Y` (en bloque Dado) |
| `@when`   | `Cuando` / `Y` (en bloque Cuando) |
| `@then`   | `Entonces` / `Y` (en bloque Entonces) |

Behave mapea `Y` y `Pero` automáticamente al decorador del paso anterior, por lo que no necesitas registrar variantes.

#### Ejemplo: step que verifica un valor en la BD

```python
@then('el campo "{columna}" en la tabla "{tabla}" de la bd dinamica vale "{valor_esperado}"')
def step_verificar_valor_campo(context, columna, tabla, valor_esperado):
    """Verifica el valor exacto de un campo en la BD dinámica."""
    from environment import obtener_conexion_bd
    conn = obtener_conexion_bd(context, usar_dinamica=True)
    cursor = conn.cursor()
    try:
        cursor.execute(f'SELECT "{columna}" FROM "{tabla}" LIMIT 1')
        fila = cursor.fetchone()
        assert fila is not None, f"La tabla '{tabla}' está vacía"
        assert str(fila[0]).strip() == valor_esperado, (
            f"Se esperaba '{valor_esperado}' en {tabla}.{columna}, "
            f"pero se encontró '{fila[0]}'"
        )
    finally:
        cursor.close()
```

Luego úsalo en cualquier feature sin importar nada más:

```gherkin
Entonces el campo "cper" en la tabla "cg_emppro" de la bd dinamica vale "2026"
```

---

### 4. Checklist para un feature nuevo

```
☐ Carpeta creada en bdd_features/ con la numeración correcta
☐ Archivo .feature con # language: es en la primera línea
☐ Antecedentes con el ID de módulo correcto (si usa GUI)
☐ Tags en cada escenario: @modulo y @ID-XXX_descripcion
☐ Escenario @exitoso al final (si aplica)
☐ Archivos Excel de prueba en subcarpeta datos/ (si aplica)
☐ Feature visible en el explorador de la interfaz web (recargar árbol)
☐ Steps usados existen en steps_automatizacion.py o se han creado
☐ Prueba ejecutada al menos una vez en la interfaz web para verificar
```

---

## Motor de automatización

El archivo `automatizacion_pruebas.py` es el núcleo del sistema. Lee `casos_prueba.json` y ejecuta secuencias de acciones sobre la GUI de la aplicación.

### Tipos de acciones disponibles

| Acción | Descripción |
|--------|-------------|
| `click_boton` | Clic en botón por nombre, con fallback a atajo de teclado |
| `ingresar_texto` | Escribe en un campo de texto (con opción de limpiar antes) |
| `click_coordenadas` | Clic en coordenadas absolutas de pantalla |
| `esperar_ventana` | Espera a que aparezca una ventana con OCR |
| `verificar_texto_ocr` | Verifica texto en pantalla mediante EasyOCR |
| `navegar_menu` | Abre un menú de la aplicación via Alt+tecla |
| `cerrar_ventana` | Cierra la ventana activa (Escape o atajo configurado) |

### Estructura de `casos_prueba.json`

```json
{
  "configuracion_global": {
    "tiempo_espera_ventana": 3,
    "tiempo_espera_elemento": 2,
    "reintentos_maximos": 3,
    "capturar_screenshots": true
  },
  "casos_prueba": {
    "1_1_Empresas": {
      "modulo": "Archivos > Empresas > Empresas",
      "ventana_titulo": "EMPRESAS DEL SISTEMA",
      "navegacion": { "menu": "Archivos", "tecla_menu": "a" },
      "pruebas": {
        "crear_empresa": {
          "pasos": [
            { "accion": "click_boton", "parametros": { "identificador": "Nuevo", "atajo_teclado": "%n" } }
          ]
        }
      }
    }
  }
}
```

---

## API REST

La API en `api/` expone los módulos como endpoints REST, útil para integración con otros sistemas o CI/CD.

```
http://localhost:8000
├── GET  /health              → Estado del servidor
├── GET  /api/modulos         → Lista módulos disponibles
├── POST /api/ejecutar        → Ejecuta una prueba específica
└── /docs                    → Documentación interactiva (Swagger UI)
```

Iniciar: `python run_api.py`

---

## Estructura del proyecto

```
automatizacion_bdd/
│
├── 📄 automatizacion_pruebas.py   # Motor principal de automatización
├── 📄 casos_prueba.json           # Definición de casos de prueba
├── 📄 menu_estructura.json        # Mapa de menús de la aplicación
├── 📄 behave.ini                  # Configuración de Behave
├── 📄 requirements.txt            # Dependencias Python
├── 📄 run_api.py                  # Arrancar API FastAPI
├── 📄 run_bdd.py                  # Arrancar Behave directamente
├── 📄 iniciar_web_bdd.bat         # Script de arranque rápido
├── 📄 crear_acceso_directo.vbs    # Genera acceso directo en Escritorio
├── 📄 .env                        # Variables de entorno (no versionar)
│
├── 📁 bdd_features/               # Features Gherkin y steps
│   ├── 01_archivos/
│   ├── 06_utilitarios/
│   ├── steps/
│   └── environment.py
│
├── 📁 web_bdd/                    # Interfaz web Flask
│   ├── app.py
│   ├── static/
│   │   ├── app.js
│   │   └── style.css
│   └── templates/
│       └── index.html
│
├── 📁 api/                        # API REST FastAPI
│   ├── main.py
│   ├── models.py
│   ├── routers/
│   └── services/
│
├── 📁 reportes/                   # Reportes de ejecución generados
├── 📁 reports/                    # JUnit XML (generados por Behave)
├── 📁 logs_pruebas/               # Logs de ejecución
├── 📁 screenshots_pruebas/        # Capturas de pantalla de pruebas
└── 📁 venv/                       # Entorno virtual Python
```

---

## Tecnologías

| Categoría | Tecnología | Versión |
|-----------|-----------|---------|
| BDD Framework | [Behave](https://behave.readthedocs.io/) | 1.3.3 |
| Web UI | [Flask](https://flask.palletsprojects.com/) | 3.1.3 |
| API REST | [FastAPI](https://fastapi.tiangolo.com/) | 0.133.0 |
| GUI Automation | [pywinauto](https://pywinauto.readthedocs.io/) | 0.6.9 |
| Screen Control | [pyautogui](https://pyautogui.readthedocs.io/) | 0.9.54 |
| OCR | [EasyOCR](https://github.com/JaidedAI/EasyOCR) | 1.7.2 |
| Win32 API | [pywin32](https://github.com/mhammond/pywin32) | 311 |
| Image Processing | [Pillow](https://pillow.readthedocs.io/) | 12.0.0 |
| Base de datos | [psycopg2](https://www.psycopg.org/) | 2.9.x |
| Deep Learning | [PyTorch](https://pytorch.org/) (CPU) | 2.10.0 |
| Data Validation | [Pydantic](https://docs.pydantic.dev/) | 2.12.5 |

---

## Notas de desarrollo

- El archivo `.env` **no debe versionarse** — contiene credenciales de base de datos.
- Los directorios `reportes/`, `reports/`, `screenshots_*/` y `logs_pruebas/` son generados automáticamente.
- La primera ejecución con EasyOCR descarga los modelos de idioma (~200 MB); las siguientes usan caché.
- Flask corre en modo `debug=True` por defecto — **no usar en producción**.
- Para agregar pruebas a nuevos módulos, crear el `.feature` en la carpeta correspondiente dentro de `bdd_features/` y usar `@exitoso` en el escenario de flujo completo.
