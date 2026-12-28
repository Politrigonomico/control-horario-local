"""Cálculo de horas trabajadas a partir de marcas de entrada/salida.

Todas las funciones trabajan con horarios en formato ``"HH:MM"`` y con
minutos como unidad interna. El total de un día es la suma de la duración
de cada par (entrada, salida).
"""

from __future__ import annotations

import re
from typing import Optional

_TIME_RE = re.compile(r"^\s*(\d{1,2})\s*[:.]\s*(\d{2})\s*$")

def parse_hhmm(value: Optional[str]) -> Optional[int]:
    """Convierte ``"HH:MM"`` a minutos desde medianoche.

    Devuelve ``None`` si el valor está vacío o no es un horario válido.
    """
    if value is None:
        return None
    match = _TIME_RE.match(str(value))
    if not match:
        return None
    hours = int(match.group(1))
    minutes = int(match.group(2))
    if hours > 23 or minutes > 59:
        return None
    return hours * 60 + minutes


def minutes_to_hhmm(minutes: Optional[int]) -> Optional[str]:
    """Convierte una cantidad de minutos a ``"HH:MM"``."""
    if minutes is None:
        return None
    minutes = max(0, int(round(minutes)))
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _snap_entry(entry_minutes: int) -> int:
    """Redondea la entrada tomando la media hora como punto de corte.

    Por ejemplo, 07:18 se computa como 07:00 y 07:43 como 08:00. La marca
    exacta en :30 se conserva, incluso de madrugada.
    """
    hour, minute = divmod(entry_minutes, 60)
    if minute < 30:
        return hour * 60
    if minute == 30:
        return hour * 60 + 30
    return (hour + 1) * 60


def _snap_exit(exit_minutes: int) -> int:
    """Redondea la salida usando la media hora como punto de corte.

    Ejemplos (para salidas de la tarde):
      12:10 → 12:00,  12:25 → 12:30,  12:30 → 12:30,
      12:43 → 13:00,  12:50 → 13:00,  13:00 → 13:00.

    Hasta el minuto 30 se conserva el bloque de media hora correspondiente;
    después del minuto 30 se pasa a la hora completa siguiente.
    """
    hour, minute = divmod(exit_minutes, 60)
    if minute < 15:
        return hour * 60
    if minute <= 30:
        return hour * 60 + 30
    return (hour + 1) * 60


def minutes_between(entro: Optional[str], salio: Optional[str]) -> Optional[int]:
    """Minutos trabajados entre una entrada y una salida.

    Si la salida es anterior a la entrada se asume que cruzó la medianoche
    y se suman 24 h. Devuelve ``None`` si falta alguna de las dos marcas.
    """
    start = parse_hhmm(entro)
    end = parse_hhmm(salio)
    if start is None or end is None:
        return None
    delta = end - start
    if delta < 0:
        delta += 24 * 60
    return delta


def adjusted_pair_minutes(entro: Optional[str], salio: Optional[str]) -> Optional[tuple[int, int]]:
    """Entrada y salida de un par ya con las reglas de redondeo aplicadas.

    - La entrada usa el minuto 30 como corte entre la hora anterior y la siguiente.
    - La salida conserva la media hora hasta :30 y luego pasa a la hora siguiente.

    Devuelve ``None`` si falta alguna de las dos marcas.
    """
    start = parse_hhmm(entro)
    end = parse_hhmm(salio)
    if start is None or end is None:
        return None
    adjusted_entry = _snap_entry(start)
    adjusted_exit = _snap_exit(end)
    if adjusted_exit < adjusted_entry:
        adjusted_exit += 24 * 60
    return adjusted_entry, adjusted_exit


def day_total_minutes(pares: list[dict]) -> int:
    """Suma en minutos de todos los pares entrada/salida completos de un día."""
    total = 0
    for par in pares:
        adjusted = adjusted_pair_minutes(par.get("entro"), par.get("salio"))
        if adjusted is not None:
            total += max(0, adjusted[1] - adjusted[0])
    return total


def minutes_to_decimal(minutes: Optional[int]) -> Optional[float]:
    """Minutos a horas decimales redondeadas a 2 dígitos (p. ej. 90 -> 1.5)."""
    if minutes is None:
        return None
    return round(minutes / 60.0, 2)


def round_hours(minutes: Optional[int]) -> Optional[float]:
    """Redondea una cantidad de minutos al bloque de media hora más cercano.

    El cuarto de hora se redondea hacia arriba, para conservar la precisión
    de las salidas ajustadas a bloques de 30 minutos.
    """
    if minutes is None:
        return None
    # Las salidas se ajustan a bloques de 30 minutos; conservar esa precision
    # evita que, por ejemplo, 11 h 30 min se conviertan en 12 h.
    return int(minutes / 30 + 0.5) / 2
