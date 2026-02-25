"""
Script de Ejecución de Pruebas BDD
==================================
Ejecuta las pruebas BDD con Behave para Contable Contador SQL 2026.

Uso:
    python run_bdd.py                          # Ejecutar todas las pruebas
    python run_bdd.py --tags @empresas         # Ejecutar solo pruebas de empresas
    python run_bdd.py --tags @crear            # Ejecutar solo pruebas de creación
    python run_bdd.py --tags "@crear and @empresas"  # Combinación de tags
    python run_bdd.py --feature empresas       # Ejecutar feature específico
    python run_bdd.py --dry-run                # Modo seco (no ejecuta)
    python run_bdd.py --ejemplos               # Incluir escenarios de ejemplo
"""

import os
import sys
import subprocess
import argparse
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(
        description='Ejecutar pruebas BDD para Contable Contador SQL 2026'
    )

    parser.add_argument(
        '--tags', '-t',
        type=str,
        help='Tags de Behave a ejecutar (ej: @empresas, @crear, "@smoke and @archivos")'
    )

    parser.add_argument(
        '--feature', '-f',
        type=str,
        help='Nombre del feature a ejecutar (sin extensión)'
    )

    parser.add_argument(
        '--modulo', '-m',
        type=str,
        choices=['archivos', 'proceso', 'gestion_financiera', 'gestion_contable',
                 'reportes_sunat', 'utilitarios'],
        help='Módulo/carpeta de features a ejecutar'
    )

    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='Ejecutar en modo seco (no ejecuta los pasos)'
    )

    parser.add_argument(
        '--ejemplos', '-e',
        action='store_true',
        help='Incluir escenarios de ejemplo (@ejemplo)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Mostrar salida detallada'
    )

    parser.add_argument(
        '--junit', '-j',
        action='store_true',
        help='Generar reporte JUnit XML'
    )

    parser.add_argument(
        '--html', '-H',
        action='store_true',
        help='Generar reporte HTML (requiere behave-html-formatter)'
    )

    parser.add_argument(
        '--listar', '-l',
        action='store_true',
        help='Listar todos los features y scenarios disponibles'
    )

    args = parser.parse_args()

    # Directorio base
    base_dir = os.path.dirname(os.path.abspath(__file__))
    features_dir = os.path.join(base_dir, 'bdd_features')

    # Verificar que existe el directorio de features
    if not os.path.exists(features_dir):
        print(f"Error: No se encontró el directorio de features: {features_dir}")
        sys.exit(1)

    # Construir comando de Behave usando python -m behave para poder pasar -W
    cmd = [sys.executable, '-W', 'ignore::UserWarning', '-m', 'behave']

    # Agregar path del feature si se especifica
    if args.feature:
        # Buscar el feature en todas las subcarpetas
        feature_path = None
        for root, dirs, files in os.walk(features_dir):
            for file in files:
                if file == f"{args.feature}.feature":
                    feature_path = os.path.join(root, file)
                    break
            if feature_path:
                break

        if feature_path:
            cmd.append(feature_path)
        else:
            print(f"Error: No se encontró el feature: {args.feature}")
            sys.exit(1)
    elif args.modulo:
        modulo_path = os.path.join(features_dir, args.modulo)
        if os.path.exists(modulo_path):
            cmd.append(modulo_path)
        else:
            print(f"Error: No se encontró el módulo: {args.modulo}")
            sys.exit(1)
    else:
        cmd.append(features_dir)

    # Agregar tags
    if args.tags:
        cmd.extend(['--tags', args.tags])
        cmd.append('--no-skipped')
    elif not args.ejemplos:
        # Por defecto excluir ejemplos
        cmd.extend(['--tags', '~@ejemplo'])

    # Mostrar prints de los steps en tiempo real
    cmd.append('--no-capture')

    # Modo seco
    if args.dry_run:
        cmd.append('--dry-run')

    # Verbose
    if args.verbose:
        cmd.append('--verbose')

    # Listar
    if args.listar:
        cmd.append('--dry-run')
        cmd.append('--no-capture')

    # JUnit
    if args.junit:
        reports_dir = os.path.join(base_dir, 'reports', 'junit')
        os.makedirs(reports_dir, exist_ok=True)
        cmd.extend(['--junit', '--junit-directory', reports_dir])

    # HTML (requiere behave-html-formatter instalado)
    if args.html:
        try:
            import behave_html_formatter
            reports_dir = os.path.join(base_dir, 'reports', 'html')
            os.makedirs(reports_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            html_file = os.path.join(reports_dir, f"reporte_{timestamp}.html")
            cmd.extend(['--format', 'html', '--outfile', html_file])
        except ImportError:
            print("Advertencia: behave-html-formatter no instalado.")
            print("Instalar con: pip install behave-html-formatter")

    # Mostrar comando
    print("\n" + "=" * 60)
    print("  EJECUCIÓN DE PRUEBAS BDD")
    print("  Contable Contador SQL 2026")
    print("=" * 60)
    print(f"\nComando: {' '.join(cmd)}\n")

    # Ejecutar
    try:
        result = subprocess.run(cmd, cwd=base_dir)
        sys.exit(result.returncode)
    except FileNotFoundError:
        print("\nError: Behave no está instalado.")
        print("Instalar con: pip install behave")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nEjecución cancelada por el usuario")
        sys.exit(130)


if __name__ == '__main__':
    main()
