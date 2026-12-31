# -*- coding: utf-8 -*-
"""
Módulo independiente para la Fase 1 de preparación frente a la temporada seca
de MIMAT-C26 (cuenca del Río Suratá / Embalse de Tona).

Reglas de diseño:
- Solo biblioteca estándar (sin pandas, numpy, scipy ni db-dtypes).
- Los valores faltantes (None) se conservan como None; nunca se reemplazan por 0.
- Las proyecciones de Maillet son indicativas y respetan el piso físico observado.
- Este archivo no modifica la aplicación ni consulta BigQuery por sí mismo.

Fuente de calibración:
    CAUDALES/caudales_todas_estaciones.csv, id_estacion == "MAJADAS",
    serie diaria 2010-01-01 a 2026-11-30.
"""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Constantes calibradas con la serie histórica real de MAJADAS (2010-2026)
# ---------------------------------------------------------------------------

PERCENTILES_MENSUALES_MAJADAS: Dict[int, Dict[str, Any]] = {
    1: {
        "n_dias": 527, "min_ls": 1842.65, "p10_ls": 2440.29, "p25_ls": 3894.79,
        "p50_ls": 4761.29, "p75_ls": 8146.46, "p90_ls": 13304.34,
        "max_ls": 25865.78, "promedio_ls": 6608.02,
    },
    2: {
        "n_dias": 480, "min_ls": 1804.65, "p10_ls": 2437.46, "p25_ls": 3654.03,
        "p50_ls": 4619.27, "p75_ls": 6282.10, "p90_ls": 9687.57,
        "max_ls": 24988.38, "promedio_ls": 5471.79,
    },
    3: {
        "n_dias": 527, "min_ls": 1437.26, "p10_ls": 2257.49, "p25_ls": 3654.03,
        "p50_ls": 5362.79, "p75_ls": 8364.68, "p90_ls": 13916.86,
        "max_ls": 46500.79, "promedio_ls": 7114.26,
    },
    4: {
        "n_dias": 510, "min_ls": 1869.41, "p10_ls": 3254.73, "p25_ls": 4636.92,
        "p50_ls": 8420.06, "p75_ls": 14899.66, "p90_ls": 33229.27,
        "max_ls": 168279.70, "promedio_ls": 15164.27,
    },
    5: {
        "n_dias": 527, "min_ls": 1194.42, "p10_ls": 4580.38, "p25_ls": 6831.45,
        "p50_ls": 11345.31, "p75_ls": 21433.59, "p90_ls": 35967.43,
        "max_ls": 314118.00, "promedio_ls": 18408.47,
    },
    6: {
        "n_dias": 510, "min_ls": 2352.24, "p10_ls": 4549.49, "p25_ls": 6461.34,
        "p50_ls": 8906.31, "p75_ls": 12953.60, "p90_ls": 19785.94,
        "max_ls": 81476.43, "promedio_ls": 11888.54,
    },
    7: {
        "n_dias": 527, "min_ls": 2802.00, "p10_ls": 3772.95, "p25_ls": 4654.57,
        "p50_ls": 6461.34, "p75_ls": 9029.71, "p90_ls": 15385.87,
        "max_ls": 34420.10, "promedio_ls": 8030.94,
    },
    8: {
        "n_dias": 527, "min_ls": 2110.13, "p10_ls": 3654.03, "p25_ls": 4412.32,
        "p50_ls": 5684.35, "p75_ls": 8929.69, "p90_ls": 11247.18,
        "max_ls": 42036.56, "promedio_ls": 6956.19,
    },
    9: {
        "n_dias": 510, "min_ls": 2110.13, "p10_ls": 2899.28, "p25_ls": 4070.47,
        "p50_ls": 6106.66, "p75_ls": 8974.03, "p90_ls": 13482.23,
        "max_ls": 60031.11, "promedio_ls": 7622.79,
    },
    10: {
        "n_dias": 527, "min_ls": 2437.46, "p10_ls": 4453.23, "p25_ls": 5928.28,
        "p50_ls": 8700.31, "p75_ls": 17237.35, "p90_ls": 30860.38,
        "max_ls": 69797.01, "promedio_ls": 13521.10,
    },
    11: {
        "n_dias": 510, "min_ls": 2516.86, "p10_ls": 5065.44, "p25_ls": 7217.45,
        "p50_ls": 13195.98, "p75_ls": 22088.06, "p90_ls": 34465.79,
        "max_ls": 96763.29, "promedio_ls": 17319.57,
    },
    12: {
        "n_dias": 496, "min_ls": 2420.14, "p10_ls": 3781.30, "p25_ls": 4906.59,
        "p50_ls": 6831.45, "p75_ls": 10178.34, "p90_ls": 21180.63,
        "max_ls": 97581.65, "promedio_ls": 10906.17,
    },
}

PARAMETROS_RECESION_MAJADAS: Dict[str, Any] = {
    "alpha_tipico": 0.06714278311570766,
    "alpha_severo": 0.11712314007075945,
    "q_base_min_ls": 1194.42,
    "n_tramos": 63,
    "r2_mediano": 0.9399372808395561,
    "periodo_calibracion": "2010-01-01 a 2026-11-30",
    "n_tramos_detectados": 137,
    "n_tramos_severos_el_nino": 18,
    "duracion_mediana_dias": 8.0,
    "duracion_promedio_dias": 8.22,
    "q0_mediano_ls": 7316.49,
    "alpha_severo_fuente": "P85 de los 63 tramos válidos de estiaje normal",
    "criterio_segmentacion": (
        "recesión con tolerancia <= 1% diaria, longitud >= 7 días y "
        "Q0 <= percentil 75 de la serie diaria"
    ),
    "q_base_min_fecha": "2024-05-12",
}

EPISODIOS_EL_NINO_MAJADAS: Dict[str, Dict[str, Any]] = {
    "2015-2016": {
        "fecha_min": "2016-03-27",
        "min_ls": 1437.26,
        "n_dias": 731,
    },
    "2023-2024": {
        "fecha_min": "2024-05-12",
        "min_ls": 1194.42,
        "n_dias": 731,
    },
}

UMBRAL_APOYO_LS = 1200.0
UMBRAL_LLUVIA_SECA_MM = 1.0


# ---------------------------------------------------------------------------
# Auxiliares internos
# ---------------------------------------------------------------------------

def _num(valor: Any) -> Optional[float]:
    """Convierte a float finito; devuelve None para vacíos o valores no válidos."""
    if valor is None or isinstance(valor, bool):
        return None
    try:
        x = float(valor)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(x):
        return None
    return x


def _fecha(valor: Any) -> Optional[date]:
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str):
        s = valor.strip()
        if not s:
            return None
        try:
            return date.fromisoformat(s[:10])
        except ValueError:
            try:
                return datetime.fromisoformat(s).date()
            except ValueError:
                return None
    return None


def _limitar(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def _redondear(valor: Optional[float], decimales: int = 2) -> Optional[float]:
    if valor is None:
        return None
    return round(float(valor), decimales)


def _parametros_recesion(
    alpha_tipico: Optional[float],
    alpha_severo: Optional[float],
    q_base_min_ls: Optional[float],
) -> Tuple[float, float, float]:
    at = _num(alpha_tipico)
    as_ = _num(alpha_severo)
    qb = _num(q_base_min_ls)
    at = at if at is not None and at > 0 else float(PARAMETROS_RECESION_MAJADAS["alpha_tipico"])
    as_ = as_ if as_ is not None and as_ > 0 else float(PARAMETROS_RECESION_MAJADAS["alpha_severo"])
    qb = qb if qb is not None and qb >= 0 else float(PARAMETROS_RECESION_MAJADAS["q_base_min_ls"])
    return at, as_, qb


def _percentil_aproximado(q_actual: float, stats: Dict[str, Any]) -> Optional[float]:
    """Interpolación lineal sobre anclas P0/P10/P25/P50/P75/P90/P100."""
    anclas: List[Tuple[float, float]] = []
    for pct, clave in (
        (0, "min_ls"), (10, "p10_ls"), (25, "p25_ls"), (50, "p50_ls"),
        (75, "p75_ls"), (90, "p90_ls"), (100, "max_ls"),
    ):
        v = _num(stats.get(clave))
        if v is not None:
            anclas.append((float(pct), v))
    if len(anclas) < 2:
        return None
    if q_actual <= anclas[0][1]:
        return _limitar(anclas[0][0], 0.0, 100.0)
    for i in range(len(anclas) - 1):
        p0, q0 = anclas[i]
        p1, q1 = anclas[i + 1]
        if q_actual <= q1:
            if q1 == q0:
                return _limitar(p1, 0.0, 100.0)
            return _limitar(p0 + (p1 - p0) * (q_actual - q0) / (q1 - q0), 0.0, 100.0)
    return 100.0


def _q_con_piso(q_actual: float, alpha: float, t: int, piso: float) -> float:
    return max(piso, q_actual * math.exp(-alpha * t))


# ---------------------------------------------------------------------------
# 1. Curva de recesión de estiaje de Maillet
# ---------------------------------------------------------------------------

def proyectar_recesion_maillet(
    q_actual_ls: float,
    dias_horizonte: int = 30,
    umbral_apoyo_ls: float = UMBRAL_APOYO_LS,
    alpha_tipico: Optional[float] = None,
    alpha_severo: Optional[float] = None,
    q_base_min_ls: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Proyecta Q(t) = Q0 * exp(-alpha * t) con dos escenarios (típico y severo).

    - La proyección se acota al piso físico observado si Q0 > q_base_min.
    - Si Q0 <= q_base_min, se conserva Q0 (nunca se sube artificialmente).
    - Los días de cruce se calculan con el umbral de apoyo (por defecto 1200 L/s).
      Se devuelve None si el caudal ya está por debajo del umbral o no cruza en
      el horizonte solicitado.
    """
    at, as_, qb = _parametros_recesion(alpha_tipico, alpha_severo, q_base_min_ls)
    horizonte = 30 if dias_horizonte is None else max(0, int(dias_horizonte))
    umbral = _num(umbral_apoyo_ls)
    umbral = UMBRAL_APOYO_LS if umbral is None else umbral
    q0 = _num(q_actual_ls)
    claves_base = {
        "q_actual_ls": q0,
        "dias_horizonte": horizonte,
        "umbral_apoyo_ls": umbral,
        "alpha_tipico": at,
        "alpha_severo": as_,
        "q_base_min_ls": qb,
    }
    if q0 is None or q0 <= 0:
        return {
            **claves_base,
            "serie_diaria": [],
            "q_7d_tipico_ls": None, "q_7d_severo_ls": None,
            "q_15d_tipico_ls": None, "q_15d_severo_ls": None,
            "q_30d_tipico_ls": None, "q_30d_severo_ls": None,
            "dia_cruce_umbral_tipico": None,
            "dia_cruce_umbral_severo": None,
            "estado_datos": "SIN_DATOS",
            "nota_tecnica": (
                "No se recibió un caudal actual válido para Majadas; no se "
                "proyecta ni se rellena con cero."
            ),
        }

    piso = min(q0, qb)
    serie = [
        {
            "dia": t,
            "q_tipico_ls": _redondear(_q_con_piso(q0, at, t, piso), 2),
            "q_severo_ls": _redondear(_q_con_piso(q0, as_, t, piso), 2),
        }
        for t in range(horizonte + 1)
    ]

    def valor(alpha: float, t: int) -> float:
        return _q_con_piso(q0, alpha, t, piso)

    def cruce(alpha: float) -> Optional[int]:
        if q0 <= umbral:
            return None
        for t in range(1, horizonte + 1):
            if valor(alpha, t) <= umbral:
                return t
        return None

    dia_t = cruce(at)
    dia_s = cruce(as_)
    nota = (
        f"Maillet Q(t)=Q0·exp(-alpha·t) calibrado con {PARAMETROS_RECESION_MAJADAS['n_tramos']} "
        f"tramos de estiaje de MAJADAS ({PARAMETROS_RECESION_MAJADAS['periodo_calibracion']}). "
        f"alpha típico={at:.6f} día^-1; alpha severo (P85)={as_:.6f} día^-1. "
        f"Piso físico aplicado={piso:.2f} L/s. Proyección indicativa; no reemplaza el "
        "monitoreo en vivo ni llena datos faltantes."
    )
    return {
        **claves_base,
        "serie_diaria": serie,
        "q_7d_tipico_ls": _redondear(valor(at, 7), 2),
        "q_7d_severo_ls": _redondear(valor(as_, 7), 2),
        "q_15d_tipico_ls": _redondear(valor(at, 15), 2),
        "q_15d_severo_ls": _redondear(valor(as_, 15), 2),
        "q_30d_tipico_ls": _redondear(valor(at, 30), 2),
        "q_30d_severo_ls": _redondear(valor(as_, 30), 2),
        "dia_cruce_umbral_tipico": dia_t,
        "dia_cruce_umbral_severo": dia_s,
        "estado_datos": "OK",
        "nota_tecnica": nota,
    }


# ---------------------------------------------------------------------------
# 2. Termómetro de severidad de sequía
# ---------------------------------------------------------------------------

def evaluar_termometro_sequia(
    q_actual_ls: float,
    mes: int,
    lluvia_30d_mm: Optional[float] = None,
    percentiles_mensuales: Optional[Dict[int, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Clasifica el caudal actual de MAJADAS contra los percentiles del mes calendario.

    Niveles:
        NORMAL          (> P50)
        BAJO            (P25 - P50)
        ESTIAJE_SEVERO  (P10 - P25)
        SEQUIA_EXTREMA  (< P10)

    El déficit se informa como porcentaje positivo cuando Q < P50 y negativo
    cuando Q > P50. La lluvia de 30 días es opcional y no se rellena con 0.
    """
    stats_map = percentiles_mensuales if percentiles_mensuales is not None else PERCENTILES_MENSUALES_MAJADAS
    try:
        mes_i = int(mes)
    except (TypeError, ValueError):
        mes_i = -1
    stats = stats_map.get(mes_i) if isinstance(stats_map, dict) else None
    q0 = _num(q_actual_ls)
    lluvia = _num(lluvia_30d_mm)
    if stats is None or q0 is None or q0 <= 0 or not isinstance(stats, dict):
        return {
            "nivel": "SIN_DATOS",
            "color_semaforo": "gray",
            "percentil_aprox": None,
            "deficit_vs_p50_pct": None,
            "texto_diagnostico": (
                "Sin datos suficientes para evaluar el termómetro de sequía "
                "(caudal actual, mes o percentiles mensuales no disponibles)."
            ),
            "mes": mes_i if mes_i >= 1 else None,
            "q_actual_ls": q0,
            "lluvia_30d_mm": lluvia,
            "p10_ls": None, "p25_ls": None, "p50_ls": None,
        }
    p10 = _num(stats.get("p10_ls"))
    p25 = _num(stats.get("p25_ls"))
    p50 = _num(stats.get("p50_ls"))
    if p10 is None or p25 is None or p50 is None:
        return {
            "nivel": "SIN_DATOS",
            "color_semaforo": "gray",
            "percentil_aprox": None,
            "deficit_vs_p50_pct": None,
            "texto_diagnostico": "Percentiles mensuales incompletos para el mes consultado.",
            "mes": mes_i,
            "q_actual_ls": q0,
            "lluvia_30d_mm": lluvia,
            "p10_ls": p10, "p25_ls": p25, "p50_ls": p50,
        }

    if q0 > p50:
        nivel = "NORMAL"
        color = "green"
    elif q0 >= p25:
        nivel = "BAJO"
        color = "yellow"
    elif q0 >= p10:
        nivel = "ESTIAJE_SEVERO"
        color = "orange"
    else:
        nivel = "SEQUIA_EXTREMA"
        color = "red"

    deficit = None if p50 == 0 else _redondear((p50 - q0) / p50 * 100.0, 2)
    percentil = _percentil_aproximado(q0, stats)
    if percentil is not None:
        percentil = _redondear(percentil, 1)
    if lluvia is None:
        txt_lluvia = "Lluvia acumulada 30d: no disponible (no se asume 0 mm)."
    else:
        txt_lluvia = f"Lluvia acumulada 30d: {lluvia:.2f} mm."
    if deficit is not None:
        diagnostico = (
            f"Mes {mes_i}: caudal actual {q0:.2f} L/s; clasificación {nivel}. "
            f"P10={p10:.2f}, P25={p25:.2f}, P50={p50:.2f} L/s; "
            f"déficit frente a P50={deficit:.2f}%."
        )
    else:
        diagnostico = (
            f"Mes {mes_i}: caudal actual {q0:.2f} L/s; clasificación {nivel}."
        )
    diagnostico = diagnostico + " " + txt_lluvia
    return {
        "nivel": nivel,
        "color_semaforo": color,
        "percentil_aprox": percentil,
        "deficit_vs_p50_pct": deficit,
        "texto_diagnostico": diagnostico,
        "mes": mes_i,
        "q_actual_ls": q0,
        "lluvia_30d_mm": lluvia,
        "p10_ls": p10,
        "p25_ls": p25,
        "p50_ls": p50,
    }


# ---------------------------------------------------------------------------
# 3. Contador de días secos y riesgo de incendio de cobertura vegetal
# ---------------------------------------------------------------------------

def calcular_riesgo_incendio_y_racha_seca(
    registros_diarios: Sequence[Dict[str, Any]],
    umbral_lluvia_seca_mm: float = UMBRAL_LLUVIA_SECA_MM,
) -> Dict[str, Any]:
    """
    Calcula racha seca, lluvia acumulada y un índice orientativo de riesgo
    de incendio de cobertura vegetal a partir de registros diarios.

    Cada registro puede traer:
        {"fecha": "YYYY-MM-DD", "lluvia_mm": float|None,
         "hr_min_pct": float|None, "temp_max_c": float|None,
         "viento_max_kmh": float|None}

    - La racha seca se cuenta desde el último día con dato válido de lluvia,
      hacia atrás, sin atravesar huecos None.
    - Las lluvias acumuladas 7d/30d suman solo días válidos; no se rellena None
      con 0. Si no hay ningún dato válido, el acumulado queda None.
    - HR mínima, T máxima y viento máximo se toman sobre la ventana reciente de
      7 días calendario con dato válido.
    - Si falta una variable, el índice se normaliza con las variables
      disponibles y se informa cuáles faltan.
    """
    umbral = _num(umbral_lluvia_seca_mm)
    umbral = UMBRAL_LLUVIA_SECA_MM if umbral is None else umbral
    items: List[Tuple[date, int, Dict[str, Any]]] = []
    for idx, reg in enumerate(registros_diarios or []):
        if not isinstance(reg, dict):
            continue
        f = _fecha(reg.get("fecha"))
        if f is not None:
            items.append((f, idx, reg))
    if not items:
        return {
            "dias_secos_consecutivos": None,
            "lluvia_acum_7d_mm": None,
            "lluvia_acum_30d_mm": None,
            "indice_incendio_0_100": None,
            "nivel_riesgo": "SIN_DATOS",
            "color_semaforo": "gray",
            "factores_activos": [],
            "recomendacion_operativa": (
                "Sin registros diarios válidos; completar la serie meteorológica "
                "antes de evaluar el riesgo."
            ),
            "variables_faltantes": ["lluvia", "hr_min", "temp_max", "viento_max"],
            "nota_metodologica": "No se rellenan valores faltantes con cero.",
        }

    items.sort(key=lambda t: (t[0], t[1]))
    ultima_fecha = items[-1][0]
    ventana_7_ini = ultima_fecha - timedelta(days=6)
    ventana_30_ini = ultima_fecha - timedelta(days=29)
    regs_7 = [reg for f, _, reg in items if f >= ventana_7_ini]
    regs_30 = [reg for f, _, reg in items if f >= ventana_30_ini]

    def valores_validos(regs: Sequence[Dict[str, Any]], clave: str) -> List[float]:
        vals: List[float] = []
        for reg in regs:
            v = _num(reg.get(clave))
            if v is not None:
                vals.append(v)
        return vals

    # Racha seca: último dato válido de lluvia hacia atrás sin atravesar None.
    ultimo_idx_lluvia: Optional[int] = None
    for i in range(len(items) - 1, -1, -1):
        if _num(items[i][2].get("lluvia_mm")) is not None:
            ultimo_idx_lluvia = i
            break
    dias_secos: Optional[int] = None
    fecha_ultimo_dato_lluvia: Optional[str] = None
    dias_sin_dato_lluvia_al_final: Optional[int] = None
    if ultimo_idx_lluvia is None:
        dias_sin_dato_lluvia_al_final = len(items)
    else:
        fecha_ultimo_dato_lluvia = items[ultimo_idx_lluvia][0].isoformat()
        dias_sin_dato_lluvia_al_final = len(items) - 1 - ultimo_idx_lluvia
        dias_secos = 0
        for i in range(ultimo_idx_lluvia, -1, -1):
            v = _num(items[i][2].get("lluvia_mm"))
            if v is None:
                break
            if v < umbral:
                dias_secos += 1
            else:
                break

    v7 = valores_validos(regs_7, "lluvia_mm")
    v30 = valores_validos(regs_30, "lluvia_mm")
    lluvia_7 = _redondear(sum(v7), 2) if v7 else None
    lluvia_30 = _redondear(sum(v30), 2) if v30 else None
    hr_vals = valores_validos(regs_7, "hr_min_pct")
    t_vals = valores_validos(regs_7, "temp_max_c")
    v_vals = valores_validos(regs_7, "viento_max_kmh")
    hr_min = _redondear(min(hr_vals), 2) if hr_vals else None
    temp_max = _redondear(max(t_vals), 2) if t_vals else None
    viento_max = _redondear(max(v_vals), 2) if v_vals else None

    componentes: Dict[str, Optional[float]] = {}
    componentes["racha_seca"] = (
        _limitar(dias_secos / 20.0 * 100.0, 0.0, 100.0)
        if dias_secos is not None else None
    )
    componentes["hr_minima"] = (
        _limitar((60.0 - hr_min) / 40.0 * 100.0, 0.0, 100.0)
        if hr_min is not None else None
    )
    componentes["temp_maxima"] = (
        _limitar((temp_max - 15.0) / 20.0 * 100.0, 0.0, 100.0)
        if temp_max is not None else None
    )
    componentes["viento_maximo"] = (
        _limitar((viento_max - 10.0) / 40.0 * 100.0, 0.0, 100.0)
        if viento_max is not None else None
    )
    pesos = {
        "racha_seca": 0.30,
        "hr_minima": 0.25,
        "temp_maxima": 0.25,
        "viento_maximo": 0.20,
    }
    disponibles = [k for k, v in componentes.items() if v is not None]
    indices: List[float] = []
    if disponibles:
        peso_total = sum(pesos[k] for k in disponibles)
        indices = [componentes[k] * pesos[k] / peso_total for k in disponibles]
    indice = _redondear(sum(indices), 1) if indices else None
    if indice is None:
        nivel = "SIN_DATOS"
        color = "gray"
    elif indice < 25:
        nivel = "BAJO"
        color = "green"
    elif indice < 50:
        nivel = "MODERADO"
        color = "yellow"
    elif indice < 75:
        nivel = "ALTO"
        color = "orange"
    else:
        nivel = "EXTREMO"
        color = "red"

    factores: List[str] = []
    if dias_secos is not None and dias_secos >= 3:
        factores.append(f"Racha seca de {dias_secos} días con lluvia < {umbral:g} mm")
    if hr_min is not None and hr_min <= 40:
        factores.append(f"Humedad relativa mínima baja ({hr_min:g}%)")
    if temp_max is not None and temp_max >= 25:
        factores.append(f"Temperatura máxima alta ({temp_max:g} °C)")
    if viento_max is not None and viento_max >= 25:
        factores.append(f"Viento máximo fuerte ({viento_max:g} km/h)")
    faltantes = [
        nombre for nombre, clave in (
            ("lluvia", "lluvia_mm"), ("hr_min", "hr_min_pct"),
            ("temp_max", "temp_max_c"), ("viento_max", "viento_max_kmh"),
        )
        if not valores_validos(regs_7, clave)
    ]
    recomendaciones = {
        "BAJO": "Mantener el monitoreo rutinario de la red meteorológica y de las cabeceras.",
        "MODERADO": "Reforzar la vigilancia de las cabeceras y corredores con mayor material vegetal seco.",
        "ALTO": "Activar seguimiento preventivo en cabeceras y corredor Angelinos–Suratá–Tona; revisar condiciones de campo.",
        "EXTREMO": "Activar protocolo preventivo de incendio de cobertura vegetal y alerta operativa inmediata.",
        "SIN_DATOS": "Completar los datos meteorológicos faltantes; no asumir lluvia ni humedad.",
    }
    return {
        "dias_secos_consecutivos": dias_secos,
        "fecha_ultimo_dato_lluvia": fecha_ultimo_dato_lluvia,
        "dias_sin_dato_lluvia_al_final": dias_sin_dato_lluvia_al_final,
        "lluvia_acum_7d_mm": lluvia_7,
        "lluvia_acum_30d_mm": lluvia_30,
        "dias_validos_lluvia_7d": len(v7),
        "dias_validos_lluvia_30d": len(v30),
        "hr_min_pct": hr_min,
        "temp_max_c": temp_max,
        "viento_max_kmh": viento_max,
        "indice_incendio_0_100": indice,
        "nivel_riesgo": nivel,
        "color_semaforo": color,
        "factores_activos": factores,
        "recomendacion_operativa": recomendaciones.get(nivel, recomendaciones["SIN_DATOS"]),
        "variables_faltantes": faltantes,
        "componentes": {k: _redondear(v, 1) for k, v in componentes.items()},
        "ventana_analisis_dias": 7,
        "fecha_ultimo_registro": ultima_fecha.isoformat(),
        "nota_metodologica": (
            "Racha seca y lluvias se calculan sin rellenar None con cero. "
            "HR/T/viento usan la ventana reciente de 7 días calendario. "
            "El índice es orientativo y debe interpretarse junto con el criterio técnico local."
        ),
    }


# ---------------------------------------------------------------------------
# 4. Calculadora de apoyo operativo CRC Bosconia
# ---------------------------------------------------------------------------

def calcular_apoyo_crc_bosconia(
    q_majadas_ls: float,
    demanda_bosconia_ls: float = 1050.0,
    q_remanente_min_ls: float = 200.0,
    vol_util_m3: float = 13377000.0,
    m3_por_cm: float = 4620.0,
    q_entrada_embalse_ls: float = 0.0,
    q_filtraciones_ls: float = 51.0,
) -> Dict[str, Any]:
    """
    Calcula el apoyo requerido desde la válvula CRC Bosconia para sostener
    la demanda de PTAP Bosconia más un caudal remanente mínimo.

    - descenso_cm_dia: positivo si hay recarga neta y negativo si desciende.
    - dias_autonomia_estimados: None cuando el vaso es sostenible o está en recarga.
    - estado: según el déficit frente a la demanda de referencia.
    """
    q_m = _num(q_majadas_ls)
    demanda = _num(demanda_bosconia_ls)
    q_rem = _num(q_remanente_min_ls)
    vol = _num(vol_util_m3)
    m3cm = _num(m3_por_cm)
    q_ent = _num(q_entrada_embalse_ls)
    q_fil = _num(q_filtraciones_ls)
    demanda = 1050.0 if demanda is None else demanda
    q_rem = 200.0 if q_rem is None else q_rem
    vol = 13377000.0 if vol is None else vol
    m3cm = 4620.0 if m3cm is None else m3cm
    q_fil = 51.0 if q_fil is None else q_fil
    if q_m is None or q_m < 0:
        return {
            "q_majadas_ls": q_m,
            "q_requerido_rio_ls": round(demanda + q_rem, 2),
            "deficit_hidrico_ls": None,
            "apoyo_crc_recomendado_ls": None,
            "balance_vaso_con_apoyo_ls": None,
            "descenso_cm_dia": None,
            "dias_autonomia_estimados": None,
            "estado": "SIN_DATOS",
            "resumen_operativo": (
                "Caudal de Majadas no disponible; no se calcula apoyo ni autonomía."
            ),
        }
    q_req = demanda + q_rem
    deficit = max(0.0, q_req - q_m)
    apoyo = deficit
    if q_ent is None:
        balance = None
        descenso = None
        dias = None
    else:
        balance = q_ent - (apoyo + q_fil)
        descenso = (
            _redondear(balance * 86.4 / m3cm, 3)
            if m3cm and m3cm > 0 else None
        )
        dias = (
            _redondear(vol / (abs(balance) * 86.4), 1)
            if balance < 0 and vol is not None and vol > 0 else None
        )
    if deficit == 0:
        estado = "AUTOSUFICIENTE_SURATA"
    elif deficit <= 0.5 * demanda:
        estado = "APOYO_CRC_MODERADO"
    else:
        estado = "APOYO_CRC_CRITICO"
    if q_ent is None:
        resumen = (
            f"Requerido en río: {q_req:,.2f} L/s; Majadas: {q_m:,.2f} L/s; "
            f"déficit/apoyo CRC: {apoyo:,.2f} L/s. Sin dato de entrada al embalse; "
            "no se estima balance ni autonomía."
        )
    else:
        resumen = (
            f"Requerido en río: {q_req:,.2f} L/s; Majadas: {q_m:,.2f} L/s; "
            f"déficit/apoyo CRC: {apoyo:,.2f} L/s; balance del vaso: {balance:,.2f} L/s; "
            f"descenso: {descenso:,.3f} cm/día."
        )
        if dias is not None:
            resumen += f" Autonomía estimada: {dias:,.1f} días."
        else:
            resumen += " Sin déficit neto de reserva (sostenible o en recarga)."
    return {
        "q_majadas_ls": q_m,
        "demanda_bosconia_ls": demanda,
        "q_remanente_min_ls": q_rem,
        "q_requerido_rio_ls": _redondear(q_req, 2),
        "deficit_hidrico_ls": _redondear(deficit, 2),
        "apoyo_crc_recomendado_ls": _redondear(apoyo, 2),
        "balance_vaso_con_apoyo_ls": _redondear(balance, 2) if balance is not None else None,
        "descenso_cm_dia": descenso,
        "dias_autonomia_estimados": dias,
        "estado": estado,
        "resumen_operativo": resumen,
    }
