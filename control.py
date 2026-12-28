"""Herramientas locales de cálculo, copia de archivos y apertura de aplicaciones."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

from app.timecalc import day_total_minutes, minutes_to_decimal


def ruta_local(valor: str, *, existe: bool = True) -> Path:
    ruta = Path(valor).expanduser()
    if not ruta.is_absolute() or str(ruta).startswith(('\\\\', '//')):
        raise ValueError('Se requiere una ruta local absoluta')
    ruta = ruta.resolve(strict=existe)
    if os.name == 'nt':
        import ctypes
        if ctypes.windll.kernel32.GetDriveTypeW(str(ruta.anchor)) != 3:
            raise ValueError('Se requiere una unidad local fija')
    return ruta


def abrir_programa(nombre: str, config: str) -> None:
    configuracion = json.loads(ruta_local(config).read_text(encoding='utf8'))
    if not isinstance(configuracion, dict) or not isinstance(configuracion.get(nombre), str):
        raise ValueError('Programa no configurado')
    ejecutable = ruta_local(configuracion[nombre])
    if not ejecutable.is_file() or ejecutable.suffix.lower() != '.exe':
        raise ValueError('La ruta debe señalar un ejecutable instalado')
    subprocess.Popen([str(ejecutable)], shell=False, cwd=str(ejecutable.parent))


def compartir_archivo(origen: str, destino: str) -> None:
    fuente = ruta_local(origen)
    salida = ruta_local(destino, existe=False)
    if not fuente.is_file() or not salida.parent.is_dir():
        raise ValueError('Origen o carpeta de destino inválidos')
    with fuente.open('rb') as entrada, salida.open('xb') as copia:
        shutil.copyfileobj(entrada, copia)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest='comando', required=True)
    calcular = comandos.add_parser('calcular')
    calcular.add_argument('entrada')
    calcular.add_argument('salida')
    abrir = comandos.add_parser('abrir')
    abrir.add_argument('nombre')
    abrir.add_argument('--config', required=True)
    compartir = comandos.add_parser('compartir')
    compartir.add_argument('origen')
    compartir.add_argument('destino')
    args = parser.parse_args()
    try:
        if args.comando == 'calcular':
            from app.timecalc import parse_hhmm
            if parse_hhmm(args.entrada) is None or parse_hhmm(args.salida) is None:
                raise ValueError('Use horarios válidos HH:MM')
            minutos = day_total_minutes([{'entro': args.entrada, 'salio': args.salida}])
            print(f'{minutos} minutos, {minutes_to_decimal(minutos)} horas')
        elif args.comando == 'abrir':
            abrir_programa(args.nombre, args.config)
        else:
            compartir_archivo(args.origen, args.destino)
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
