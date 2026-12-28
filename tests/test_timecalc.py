from app import timecalc


def test_parse_hhmm_valido():
    assert timecalc.parse_hhmm("06:50") == 6 * 60 + 50
    assert timecalc.parse_hhmm("10:56") == 10 * 60 + 56


def test_parse_hhmm_invalido():
    assert timecalc.parse_hhmm("") is None
    assert timecalc.parse_hhmm(None) is None
    assert timecalc.parse_hhmm("25:00") is None
    assert timecalc.parse_hhmm("abc") is None


def test_minutes_between_normal():
    # 06:50 -> 10:57 = 4 h 07 min
    assert timecalc.minutes_between("06:50", "10:57") == 4 * 60 + 7


def test_minutes_between_cruza_medianoche():
    # 22:00 -> 02:00 = 4 h
    assert timecalc.minutes_between("22:00", "02:00") == 4 * 60


def test_minutes_between_incompleto():
    assert timecalc.minutes_between("06:50", None) is None
    assert timecalc.minutes_between(None, "10:00") is None


def test_day_total_varios_pares():
    pares = [
        {"entro": "08:00", "salio": "12:00"},
        {"entro": "13:00", "salio": "17:00"},
    ]
    assert timecalc.day_total_minutes(pares) == 8 * 60


def test_day_total_ignora_par_incompleto():
    pares = [
        {"entro": "08:00", "salio": "12:00"},
        {"entro": "13:00", "salio": None},
    ]
    assert timecalc.day_total_minutes(pares) == 4 * 60


def test_day_total_conserva_entrada_de_madrugada():
    pares = [{"entro": "05:30", "salio": "07:00"}]

    assert timecalc.adjusted_pair_minutes("05:30", "07:00") == (5 * 60 + 30, 7 * 60)
    assert timecalc.day_total_minutes(pares) == 90


def test_entrada_baja_al_bloque_de_media_hora_anterior():
    assert timecalc.adjusted_pair_minutes("07:18", "12:00") == (7 * 60, 12 * 60)
    assert timecalc.adjusted_pair_minutes("07:30", "12:00") == (7 * 60 + 30, 12 * 60)
    assert timecalc.adjusted_pair_minutes("07:43", "12:00") == (8 * 60, 12 * 60)


def test_salida_12_43_sube_a_la_hora_completa():
    assert timecalc.adjusted_pair_minutes("07:18", "12:43") == (7 * 60, 13 * 60)


def test_round_hours():
    # 5 h 46 min se redondea a 6 (criterio de la tarjeta).
    assert timecalc.round_hours(5 * 60 + 46) == 6
    assert timecalc.round_hours(4 * 60 + 7) == 4
    assert timecalc.round_hours(11 * 60 + 30) == 11.5


def test_minutes_to_decimal():
    assert timecalc.minutes_to_decimal(90) == 1.5
    assert timecalc.minutes_to_decimal(None) is None
