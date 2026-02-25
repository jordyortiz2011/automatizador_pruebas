"""
Flask BDD Test Runner - Web UI
==============================
Interfaz web para explorar, editar y ejecutar pruebas BDD.
Lee la configuracion de behave.ini para obtener el path de features.
"""

import os
import re
import sys
import json
import uuid
import shutil
import tempfile
import subprocess
import threading
import configparser
import xml.etree.ElementTree as ET
from pathlib import Path
from queue import Queue, Empty

from flask import Flask, render_template, jsonify, request, Response

# Directorio raiz del proyecto (un nivel arriba de flask/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__)

# Almacen de ejecuciones activas: {run_id: {"process", "queue", "finished"}}
active_runs = {}

# Reportes generados: {run_id: report_dict}  (se mantienen para consulta post-ejecucion)
run_reports = {}

# Excel cargado por feature: {feature_path: {"filename": str, "data": bytes}}
uploaded_excels = {}


def _parse_junit_reports(junit_dir):
    """Parsea los archivos JUnit XML generados por behave y retorna un resumen."""
    total = passed = failed = skipped = 0
    duration = 0.0
    failures = []
    passed_scenarios = []

    for xml_path in sorted(Path(junit_dir).glob('*.xml')):
        try:
            tree = ET.parse(str(xml_path))
            root = tree.getroot()
            suites = [root] if root.tag == 'testsuite' else root.findall('testsuite')

            for suite in suites:
                for tc in suite.findall('testcase'):
                    name = tc.get('name', '')
                    classname = tc.get('classname', '')
                    tc_time = float(tc.get('time', '0') or '0')
                    duration += tc_time

                    fail_el    = tc.find('failure')
                    err_el     = tc.find('error')
                    skip_el    = tc.find('skipped')
                    status_att = tc.get('status', '')

                    # Nombre de feature: ultimo segmento del classname
                    feature_name = classname.rsplit('.', 1)[-1].replace('_', ' ') if classname else ''

                    if fail_el is not None or err_el is not None:
                        total += 1
                        failed += 1
                        el = fail_el if fail_el is not None else err_el
                        err_msg = (el.get('message') or el.text or '').strip()

                        # Extraer tags y paso fallido del system-out
                        sys_out = tc.find('system-out')
                        tags = []
                        failed_step = None
                        if sys_out is not None and sys_out.text:
                            text = sys_out.text
                            # Linea de tags: "@tag1 @tag2 ..."
                            tag_m = re.search(r'^\s{2,}(@[\w.@_ -]+)\s*$', text, re.M)
                            if tag_m:
                                tags = re.findall(r'@([\w._-]+)', tag_m.group(1))
                            # Paso que fallo: linea con "... failed in"
                            step_m = re.search(r'^\s+(.+?)\s+\.\.\. failed', text, re.M)
                            if step_m:
                                failed_step = step_m.group(1).strip()
                                # Quitar referencia al archivo "#steps/...:N"
                                failed_step = re.sub(r'\s*#\s*\S+:\d+\s*$', '', failed_step).strip()

                        failures.append({
                            'feature': feature_name,
                            'scenario': name,
                            'tags': tags,
                            'step': failed_step,
                            'error': err_msg,
                            'duration': round(tc_time, 2),
                        })

                    elif skip_el is not None or status_att == 'skipped':
                        total += 1
                        skipped += 1
                    else:
                        total += 1
                        passed += 1
                        passed_scenarios.append({
                            'feature': feature_name,
                            'scenario': name,
                            'duration': round(tc_time, 2),
                        })

        except Exception:
            pass

    return {
        'total': total,
        'passed': passed,
        'failed': failed,
        'skipped': skipped,
        'duration': round(duration, 2),
        'failures': failures,
        'passed_scenarios': passed_scenarios,
        'omitted_scenarios': [],
    }


def _extract_exitoso_scenarios(features):
    """Extrae nombres de escenarios marcados con @exitoso de los contenidos de features."""
    result = []
    sc_pattern = re.compile(
        r'^(Escenario|Scenario|Esquema del Escenario|Scenario Outline)\s*:\s*', re.I
    )
    for feat in features:
        feature_name = os.path.splitext(os.path.basename(feat['path']))[0].replace('_', ' ')
        lines = feat['content'].split('\n')
        pending = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('@') and re.search(r'\bexitoso\b', stripped, re.I):
                pending = True
            elif pending and sc_pattern.match(stripped):
                name = sc_pattern.sub('', stripped).strip()
                result.append({'scenario': name, 'feature': feature_name})
                pending = False
            elif stripped and not stripped.startswith('@') and not stripped.startswith('#'):
                pending = False
    return result


def _filter_exitoso_content(content, keep_exitoso):
    """Retorna el contenido del feature conservando solo los escenarios deseados.

    Args:
        content: texto completo del feature.
        keep_exitoso: True → solo escenarios @exitoso; False → solo escenarios SIN @exitoso.
    """
    sc_pattern = re.compile(
        r'^\s*(Escenario|Scenario|Esquema del Escenario|Scenario Outline)\s*:', re.I
    )
    lines = content.split('\n')

    # Detectar inicio de cada bloque escenario (desde su primera etiqueta)
    scenarios = []
    for i, line in enumerate(lines):
        if sc_pattern.match(line):
            tag_start = i
            for j in range(i - 1, -1, -1):
                if lines[j].strip().startswith('@'):
                    tag_start = j
                else:
                    break
            tags_text = ' '.join(lines[tag_start:i])
            is_exitoso = bool(re.search(r'(?<!\w)exitoso(?!\w)', tags_text, re.I))
            scenarios.append({'tag_start': tag_start, 'is_exitoso': is_exitoso})

    # Cabecera: todo antes del primer bloque
    header_end = scenarios[0]['tag_start'] if scenarios else len(lines)
    keep_lines = set(range(header_end))

    for idx, sc in enumerate(scenarios):
        if sc['is_exitoso'] != keep_exitoso:
            continue
        start = sc['tag_start']
        end = scenarios[idx + 1]['tag_start'] if idx < len(scenarios) - 1 else len(lines)
        keep_lines.update(range(start, end))

    return '\n'.join(lines[i] for i in sorted(keep_lines))


def extract_excel_paths(content):
    """Extrae todas las rutas de archivos Excel referenciadas en el contenido de un feature."""
    paths = re.findall(r'"([^"]*\.xlsx)"', content, re.IGNORECASE)
    paths += re.findall(r'"([^"]*\.xls)"', content, re.IGNORECASE)
    return list(set(paths))


def get_features_path():
    """Lee behave.ini y retorna el path absoluto de features."""
    config = configparser.ConfigParser()
    config.read(os.path.join(PROJECT_ROOT, 'behave.ini'))
    rel_path = config.get('behave', 'paths', fallback='bdd_features')
    return os.path.join(PROJECT_ROOT, rel_path)


def build_tree(base_path):
    """Construye arbol jerarquico de archivos .feature."""
    base = Path(base_path)
    if not base.exists():
        return []

    def walk(directory):
        items = []
        try:
            entries = sorted(directory.iterdir(), key=lambda e: (not e.is_dir(), e.name))
        except PermissionError:
            return items

        for entry in entries:
            if entry.name.startswith('.') or entry.name == '__pycache__':
                continue
            if entry.name == 'steps' or entry.name == 'environment.py':
                continue
            if entry.is_dir():
                children = walk(entry)
                if children:
                    items.append({
                        'name': entry.name,
                        'type': 'directory',
                        'path': entry.relative_to(base).as_posix(),
                        'children': children,
                    })
            elif entry.suffix == '.feature':
                items.append({
                    'name': entry.name,
                    'type': 'file',
                    'path': entry.relative_to(base).as_posix(),
                })
        return items

    return walk(base)


def _patch_environment_py(env_path, real_project_root):
    """Reemplaza la linea PROJECT_ROOT en environment.py para apuntar al proyecto real."""
    with open(env_path, 'r', encoding='utf-8') as f:
        content = f.read()

    content = content.replace(
        "PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))",
        f'PROJECT_ROOT = r"{real_project_root}"'
    )

    with open(env_path, 'w', encoding='utf-8') as f:
        f.write(content)


# ── Rutas de pagina ──────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


# ── API ──────────────────────────────────────────────────────────

@app.route('/api/tree')
def api_tree():
    features_path = get_features_path()
    tree = build_tree(features_path)
    return jsonify(tree)


@app.route('/api/feature/<path:filepath>')
def api_feature(filepath):
    features_path = get_features_path()
    full_path = os.path.normpath(os.path.join(features_path, filepath))

    # Seguridad: verificar que no salga del directorio de features
    if not full_path.startswith(os.path.normpath(features_path)):
        return jsonify({'error': 'Ruta no permitida'}), 403

    if not os.path.isfile(full_path):
        return jsonify({'error': 'Archivo no encontrado'}), 404

    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()

    return jsonify({'path': filepath, 'content': content})


@app.route('/api/run', methods=['POST'])
def api_run():
    """Inicia ejecucion de pruebas BDD en un directorio temporal."""
    data = request.get_json()
    features = data.get('features', [])
    tags = data.get('tags', '')

    if not features:
        return jsonify({'error': 'No se enviaron features'}), 400

    run_id = str(uuid.uuid4())[:8]
    queue = Queue()

    def execute():
        temp_dir = None
        junit_dir = None
        try:
            features_path = get_features_path()
            temp_dir = tempfile.mkdtemp(prefix='bdd_run_')
            junit_dir = os.path.join(temp_dir, '_junit')
            os.makedirs(junit_dir, exist_ok=True)

            # Copiar steps/ y environment.py directamente en temp_dir
            steps_src = os.path.join(features_path, 'steps')
            steps_dst = os.path.join(temp_dir, 'steps')
            if os.path.isdir(steps_src):
                shutil.copytree(steps_src, steps_dst)

            env_src = os.path.join(features_path, 'environment.py')
            env_dst = os.path.join(temp_dir, 'environment.py')
            if os.path.isfile(env_src):
                shutil.copy2(env_src, env_dst)

            # Parchear environment.py para que PROJECT_ROOT apunte al proyecto real
            _patch_environment_py(env_dst, PROJECT_ROOT)

            # Copiar archivos .txt auxiliares
            for txt_file in Path(features_path).glob('*.txt'):
                shutil.copy2(str(txt_file), os.path.join(temp_dir, txt_file.name))

            # Escribir features (editados o no) manteniendo estructura de carpetas
            for feat in features:
                feat_path = feat['path']
                feat_content = feat['content']
                dest = os.path.join(temp_dir, feat_path)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, 'w', encoding='utf-8') as f:
                    f.write(feat_content)

                # Copiar archivos auxiliares (excel, csv, etc) de la carpeta original
                original_dir = os.path.join(features_path, os.path.dirname(feat_path))
                dest_dir = os.path.dirname(dest)
                if os.path.isdir(original_dir):
                    for item in os.listdir(original_dir):
                        if not item.endswith('.feature'):
                            src_item = os.path.join(original_dir, item)
                            dst_item = os.path.join(dest_dir, item)
                            if os.path.isfile(src_item) and not os.path.exists(dst_item):
                                shutil.copy2(src_item, dst_item)
                            elif os.path.isdir(src_item) and not os.path.exists(dst_item):
                                shutil.copytree(src_item, dst_item)

                # Sobreescribir con Excel cargado si existe para este feature
                if feat_path in uploaded_excels:
                    excel_data = uploaded_excels[feat_path]['data']
                    excel_filename = uploaded_excels[feat_path]['filename']
                    for excel_rel in extract_excel_paths(feat_content):
                        dest_excel = os.path.normpath(os.path.join(dest_dir, excel_rel))
                        os.makedirs(os.path.dirname(dest_excel), exist_ok=True)
                        with open(dest_excel, 'wb') as ef:
                            ef.write(excel_data)
                    queue.put(f"[INFO] Excel cargado '{excel_filename}' aplicado a {len(extract_excel_paths(feat_content))} ruta(s)\n")

            env = os.environ.copy()
            env['PYTHONWARNINGS'] = 'ignore::UserWarning'

            def _base_cmd():
                c = [sys.executable, '-W', 'ignore::UserWarning',
                     '-m', 'behave', temp_dir, '--no-capture',
                     '--format', 'pretty',
                     '--junit', '--junit-directory', junit_dir]
                if tags:
                    c.extend(['--tags', tags])
                return c

            def _run_cmd(cmd):
                queue.put(f"[CMD] {' '.join(cmd)}\n")
                p = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    cwd=temp_dir,
                    text=True, bufsize=1,
                    encoding='utf-8', errors='replace',
                    env=env,
                )
                active_runs[run_id]['process'] = p
                for line in p.stdout:
                    queue.put(line)
                p.wait()
                return p.returncode

            def _parse_junit():
                xml_files = list(Path(junit_dir).glob('*.xml'))
                return _parse_junit_reports(junit_dir) if xml_files else None

            def _reset_junit():
                shutil.rmtree(junit_dir, ignore_errors=True)
                os.makedirs(junit_dir, exist_ok=True)

            # Detectar si hay escenarios @exitoso en el run actual
            has_exitoso = any(
                re.search(r'@exitoso\b', f['content'], re.I) for f in features
            )
            exitoso_count = sum(
                len(re.findall(r'@exitoso\b', f['content'], re.I)) for f in features
            )

            queue.put(f"[DIR] {temp_dir}\n")
            queue.put("=" * 60 + "\n")

            _empty_report = {
                'total': 0, 'passed': 0, 'failed': 0, 'skipped': 0,
                'duration': 0.0, 'failures': [], 'passed_scenarios': [], 'omitted_scenarios': [],
            }

            def _overwrite_features(filter_exitoso):
                """Sobreescribe los .feature en temp_dir conservando solo ciertos escenarios."""
                for feat in features:
                    dest = os.path.join(temp_dir, feat['path'])
                    filtered = _filter_exitoso_content(feat['content'], keep_exitoso=filter_exitoso)
                    with open(dest, 'w', encoding='utf-8') as fh:
                        fh.write(filtered)

            if has_exitoso:
                # ── Pasada 1: escribe features SIN @exitoso para que behave los ignore del todo ──
                _overwrite_features(filter_exitoso=False)
                queue.put("[INFO] Pasada 1/2: ejecutando validaciones (sin @exitoso)...\n")
                rc = _run_cmd(_base_cmd())
                report_v = _parse_junit() or dict(_empty_report)

                if report_v.get('failed', 1) == 0:
                    # ── Pasada 2: escribe features con SOLO @exitoso ──
                    _reset_junit()
                    _overwrite_features(filter_exitoso=True)
                    queue.put("\n[INFO] Todas las validaciones pasaron. Pasada 2/2: ejecutando @exitoso...\n")
                    rc = _run_cmd(_base_cmd())
                    report_e = _parse_junit() or dict(_empty_report)
                    final_report = {
                        'total':            report_v['total']    + report_e['total'],
                        'passed':           report_v['passed']   + report_e['passed'],
                        'failed':           report_v['failed']   + report_e['failed'],
                        'skipped':          report_v['skipped']  + report_e['skipped'],
                        'duration':         report_v['duration'] + report_e['duration'],
                        'failures':         report_v['failures'] + report_e['failures'],
                        'passed_scenarios': report_v.get('passed_scenarios', []) + report_e.get('passed_scenarios', []),
                        'omitted_scenarios': [],
                    }
                else:
                    # Hubo fallos: @exitoso se omite completamente
                    queue.put(f"\n[INFO] Hubo fallos en las validaciones. "
                              f"{exitoso_count} escenario(s) @exitoso omitido(s).\n")
                    final_report = {
                        'total':            report_v['total']   + exitoso_count,
                        'passed':           report_v['passed'],
                        'failed':           report_v['failed'],
                        'skipped':          report_v['skipped'] + exitoso_count,
                        'duration':         report_v['duration'],
                        'failures':         report_v['failures'],
                        'passed_scenarios': report_v.get('passed_scenarios', []),
                        'omitted_scenarios': _extract_exitoso_scenarios(features),
                    }
            else:
                # Sin @exitoso: ejecucion normal en una sola pasada
                rc = _run_cmd(_base_cmd())
                final_report = _parse_junit()

            try:
                run_reports[run_id] = final_report or {'error': 'No se generaron archivos JUnit XML'}
            except Exception as exc_rep:
                run_reports[run_id] = {'error': f'Error al parsear reporte: {exc_rep}'}

            queue.put("\n" + "=" * 60 + "\n")
            queue.put(f"[FIN] Proceso terminado con codigo: {rc}\n")

        except Exception as exc:
            run_reports[run_id] = {'error': str(exc)}
            queue.put(f"\n[ERROR] {exc}\n")
        finally:
            # Limpiar directorio temporal
            if temp_dir and os.path.exists(temp_dir):
                try:
                    shutil.rmtree(temp_dir)
                except Exception:
                    pass
            active_runs[run_id]['finished'] = True

    active_runs[run_id] = {
        'process': None,
        'queue': queue,
        'finished': False,
    }
    thread = threading.Thread(target=execute, daemon=True)
    thread.start()

    return jsonify({'run_id': run_id})


@app.route('/api/run/status/<run_id>')
def api_run_status(run_id):
    """SSE endpoint: transmite output de una ejecucion en tiempo real."""
    run = active_runs.get(run_id)
    if not run:
        return jsonify({'error': 'Ejecucion no encontrada'}), 404

    def generate():
        q = run['queue']
        while True:
            try:
                line = q.get(timeout=0.5)
                # Escapar para SSE (reemplazar newlines)
                escaped = line.replace('\n', '')
                yield f"data: {escaped}\n\n"
            except Empty:
                if run['finished'] and q.empty():
                    yield "event: done\ndata: finished\n\n"
                    # Limpiar referencia
                    active_runs.pop(run_id, None)
                    break
                # Keepalive
                yield ": keepalive\n\n"

    return Response(generate(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


@app.route('/api/run/stop/<run_id>', methods=['POST'])
def api_run_stop(run_id):
    """Detiene una ejecucion en curso."""
    run = active_runs.get(run_id)
    if not run:
        return jsonify({'error': 'Ejecucion no encontrada'}), 404

    proc = run.get('process')
    if proc and proc.poll() is None:
        proc.terminate()
        return jsonify({'status': 'terminated'})

    return jsonify({'status': 'already_finished'})


@app.route('/api/run/report/<run_id>')
def api_run_report(run_id):
    """Retorna el reporte estructurado de una ejecucion finalizada."""
    report = run_reports.get(run_id)
    if report is None:
        return jsonify({'error': 'Reporte no disponible'}), 404
    # Limpiar el reporte del cache despues de entregarlo
    run_reports.pop(run_id, None)
    return jsonify(report)


@app.route('/api/upload-excel/<path:filepath>', methods=['GET'])
def api_upload_excel_get(filepath):
    """Retorna el nombre del Excel cargado para un feature, o null si no hay."""
    info = uploaded_excels.get(filepath)
    return jsonify({'filename': info['filename'] if info else None})


@app.route('/api/upload-excel/<path:filepath>', methods=['POST'])
def api_upload_excel_post(filepath):
    """Almacena un Excel cargado asociado a un feature."""
    if 'file' not in request.files:
        return jsonify({'error': 'No se envio archivo'}), 400
    f = request.files['file']
    if not f.filename:
        return jsonify({'error': 'Archivo sin nombre'}), 400
    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in ('.xlsx', '.xls'):
        return jsonify({'error': 'Solo se aceptan archivos .xlsx o .xls'}), 400
    uploaded_excels[filepath] = {'filename': f.filename, 'data': f.read()}
    return jsonify({'filename': f.filename})


@app.route('/api/upload-excel/<path:filepath>', methods=['DELETE'])
def api_upload_excel_delete(filepath):
    """Elimina el Excel cargado para un feature."""
    uploaded_excels.pop(filepath, None)
    return jsonify({'status': 'cleared'})


if __name__ == '__main__':
    print(f"Proyecto raiz: {PROJECT_ROOT}")
    print(f"Features path: {get_features_path()}")
    app.run(debug=True, port=5000, threaded=True)
