"""Cálculos puros de franjas y tarifas para las liquidaciones."""

from __future__ import annotations

from typing import Optional

from . import timecalc


def _restar_rango(segmentos: list[tuple[int, int]], desde: int, hasta: int) -> list[tuple[int, int]]:
    """Le quita a una lista de segmentos (inicio, fin) en minutos la parte que
    cae dentro de [desde, hasta), partiendo el segmento si hace falta."""
    resultado: list[tuple[int, int]] = []
    for inicio, fin in segmentos:
        if hasta <= inicio or desde >= fin:
            resultado.append((inicio, fin))
            continue
        if desde > inicio:
            resultado.append((inicio, desde))
        if hasta < fin:
            resultado.append((hasta, fin))
    return resultado


def _segmentos_pagables(
    pares: list[dict], weekday: int, rangos_excluidos: list[dict]
) -> list[tuple[int, int]]:
    """Pares del dia (ya redondeados) recortados por las franjas excluidas del
    empleado (por ejemplo, horas que se facturan aparte y no se pagan por
    este sistema). Sin franjas activas, devuelve los pares tal cual."""
    segmentos: list[tuple[int, int]] = []
    for par in pares:
        adjusted = timecalc.adjusted_pair_minutes(par.get("entro"), par.get("salio"))
        if adjusted is None:
            continue
        restantes = [adjusted]
        for rango in rangos_excluidos:
            if weekday in rango["dias"]:
                restantes = _restar_rango(restantes, rango["desde"], rango["hasta"])
        segmentos.extend(restantes)
    return segmentos


def _importe_pares(
    pares: list[dict],
    weekday: int,
    rules: list[dict],
    tarifa_base: float,
    rangos_excluidos: Optional[list[dict]] = None,
) -> float:
    """Pesos a pagar por los pares de un dia, partiendo cada tramo entre las
    reglas de tarifa que lo cubren (por dia de semana + franja horaria) y
    usando la tarifa base para lo que ninguna regla cubra. Las franjas
    excluidas (horas facturadas aparte) se descuentan antes de repartir."""
    return _importe_segmentos(
        _segmentos_pagables(pares, weekday, rangos_excluidos or []),
        weekday,
        rules,
        tarifa_base,
    )


def _importe_segmentos(
    segmentos: list[tuple[int, int]],
    weekday: int,
    rules: list[dict],
    tarifa_base: float,
) -> float:
    total = 0.0
    for inicio, fin in segmentos:
        cubierto = 0
        for regla in rules:
            if weekday not in regla["dias"]:
                continue
            solapa = max(0, min(fin, regla["hasta"]) - max(inicio, regla["desde"]))
            if solapa:
                total += (solapa / 60.0) * regla["valor_hora"]
                cubierto += solapa
        resto = max(0, (fin - inicio) - cubierto)
        if resto:
            total += (resto / 60.0) * tarifa_base
    return total
