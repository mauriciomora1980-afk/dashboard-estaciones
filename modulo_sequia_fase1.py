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
    estacion: str = "MAJADAS",
) -> Tuple[float, float, float]:
    sid = _resolver_captacion(estacion)
    base = PARAMETROS_RECESION_CAPTACIONES[sid]
    at = _num(alpha_tipico)
    as_ = _num(alpha_severo)
    qb = _num(q_base_min_ls)
    at = at if at is not None and at > 0 else float(base["alpha_tipico"])
    as_ = as_ if as_ is not None and as_ > 0 else float(base["alpha_severo"])
    qb = qb if qb is not None and qb >= 0 else float(base["q_base_min_ls"])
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
    estacion: str = "MAJADAS",
) -> Dict[str, Any]:
    """
    Proyecta Q(t) = Q0 * exp(-alpha * t) con dos escenarios (típico y severo).

    - La proyección se acota al piso físico observado si Q0 > q_base_min.
    - Si Q0 <= q_base_min, se conserva Q0 (nunca se sube artificialmente).
    - Los días de cruce se calculan con el umbral de apoyo (por defecto 1200 L/s).
      Se devuelve None si el caudal ya está por debajo del umbral o no cruza en
      el horizonte solicitado.
    """
    sid = _resolver_captacion(estacion)
    base = PARAMETROS_RECESION_CAPTACIONES[sid]
    at, as_, qb = _parametros_recesion(alpha_tipico, alpha_severo, q_base_min_ls, estacion=sid)
    horizonte = 30 if dias_horizonte is None else max(0, int(dias_horizonte))
    umbral = _num(umbral_apoyo_ls)
    umbral = UMBRAL_APOYO_LS if umbral is None else umbral
    q0 = _num(q_actual_ls)
    claves_base = {
        "estacion": sid,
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
                f"No se recibió un caudal actual válido para {sid}; no se "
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
        f"Maillet Q(t)=Q0·exp(-alpha·t) calibrado con {base['n_tramos']} "
        f"tramos de estiaje de {sid} ({base['periodo_calibracion']}). "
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
    estacion: str = "MAJADAS",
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
    if percentiles_mensuales is not None:
        stats_map = percentiles_mensuales
    else:
        stats_map = PERCENTILES_MENSUALES_CAPTACIONES[_resolver_captacion(estacion)]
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
            "hr_min_pct": None,
            "temp_max_c": None,
            "viento_max_kmh": None,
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

# ---------------------------------------------------------------------------
# FASE 1.5 — Extensión a las captaciones RQ-30 y al Sistema Tona
# Calibración local con CAUDALES/caudales_todas_estaciones.csv (sin tocar la fuente).
# MAJADAS conserva exactamente su calibración de Fase 1; las cuatro captaciones
# nuevas usan el mismo criterio de segmentación y percentiles empíricos.
# ---------------------------------------------------------------------------

PERCENTILES_MENSUALES_CAPTACIONES: Dict[str, Dict[int, Dict[str, Any]]] = {
    'MAJADAS': {
        1: {'n_dias': 527, 'min_ls': 1842.65, 'p10_ls': 2440.29, 'p25_ls': 3894.79, 'p50_ls': 4761.29, 'p75_ls': 8146.46, 'p90_ls': 13304.34, 'max_ls': 25865.78, 'promedio_ls': 6608.02},
        2: {'n_dias': 480, 'min_ls': 1804.65, 'p10_ls': 2437.46, 'p25_ls': 3654.03, 'p50_ls': 4619.27, 'p75_ls': 6282.1, 'p90_ls': 9687.57, 'max_ls': 24988.38, 'promedio_ls': 5471.79},
        3: {'n_dias': 527, 'min_ls': 1437.26, 'p10_ls': 2257.49, 'p25_ls': 3654.03, 'p50_ls': 5362.79, 'p75_ls': 8364.68, 'p90_ls': 13916.86, 'max_ls': 46500.79, 'promedio_ls': 7114.26},
        4: {'n_dias': 510, 'min_ls': 1869.41, 'p10_ls': 3254.73, 'p25_ls': 4636.92, 'p50_ls': 8420.06, 'p75_ls': 14899.66, 'p90_ls': 33229.27, 'max_ls': 168279.7, 'promedio_ls': 15164.27},
        5: {'n_dias': 527, 'min_ls': 1194.42, 'p10_ls': 4580.38, 'p25_ls': 6831.45, 'p50_ls': 11345.31, 'p75_ls': 21433.59, 'p90_ls': 35967.43, 'max_ls': 314118.0, 'promedio_ls': 18408.47},
        6: {'n_dias': 510, 'min_ls': 2352.24, 'p10_ls': 4549.49, 'p25_ls': 6461.34, 'p50_ls': 8906.31, 'p75_ls': 12953.6, 'p90_ls': 19785.94, 'max_ls': 81476.43, 'promedio_ls': 11888.54},
        7: {'n_dias': 527, 'min_ls': 2802.0, 'p10_ls': 3772.95, 'p25_ls': 4654.57, 'p50_ls': 6461.34, 'p75_ls': 9029.71, 'p90_ls': 15385.87, 'max_ls': 34420.1, 'promedio_ls': 8030.94},
        8: {'n_dias': 527, 'min_ls': 2110.13, 'p10_ls': 3654.03, 'p25_ls': 4412.32, 'p50_ls': 5684.35, 'p75_ls': 8929.69, 'p90_ls': 11247.18, 'max_ls': 42036.56, 'promedio_ls': 6956.19},
        9: {'n_dias': 510, 'min_ls': 2110.13, 'p10_ls': 2899.28, 'p25_ls': 4070.47, 'p50_ls': 6106.66, 'p75_ls': 8974.03, 'p90_ls': 13482.23, 'max_ls': 60031.11, 'promedio_ls': 7622.79},
        10: {'n_dias': 527, 'min_ls': 2437.46, 'p10_ls': 4453.23, 'p25_ls': 5928.28, 'p50_ls': 8700.31, 'p75_ls': 17237.35, 'p90_ls': 30860.38, 'max_ls': 69797.01, 'promedio_ls': 13521.1},
        11: {'n_dias': 510, 'min_ls': 2516.86, 'p10_ls': 5065.44, 'p25_ls': 7217.45, 'p50_ls': 13195.98, 'p75_ls': 22088.06, 'p90_ls': 34465.79, 'max_ls': 96763.29, 'promedio_ls': 17319.57},
        12: {'n_dias': 496, 'min_ls': 2420.14, 'p10_ls': 3781.3, 'p25_ls': 4906.59, 'p50_ls': 6831.45, 'p75_ls': 10178.34, 'p90_ls': 21180.63, 'max_ls': 97581.65, 'promedio_ls': 10906.17},
    },
    'ARNANIA': {
        1: {'n_dias': 434, 'min_ls': 308.23, 'p10_ls': 447.04, 'p25_ls': 506.07, 'p50_ls': 558.23, 'p75_ls': 689.65, 'p90_ls': 1015.52, 'max_ls': 3543.02, 'promedio_ls': 758.2},
        2: {'n_dias': 395, 'min_ls': 308.23, 'p10_ls': 399.23, 'p25_ls': 460.87, 'p50_ls': 521.58, 'p75_ls': 621.13, 'p90_ls': 848.03, 'max_ls': 3543.02, 'promedio_ls': 712.4},
        3: {'n_dias': 434, 'min_ls': 265.78, 'p10_ls': 447.04, 'p25_ls': 475.97, 'p50_ls': 553.51, 'p75_ls': 766.2, 'p90_ls': 1406.0, 'max_ls': 5179.73, 'promedio_ls': 863.2},
        4: {'n_dias': 420, 'min_ls': 297.23, 'p10_ls': 447.04, 'p25_ls': 556.58, 'p50_ls': 674.27, 'p75_ls': 1060.56, 'p90_ls': 1406.0, 'max_ls': 5844.36, 'promedio_ls': 957.1},
        5: {'n_dias': 434, 'min_ls': 367.19, 'p10_ls': 475.97, 'p25_ls': 586.69, 'p50_ls': 693.89, 'p75_ls': 1193.76, 'p90_ls': 1918.27, 'max_ls': 6770.54, 'promedio_ls': 1098.79},
        6: {'n_dias': 420, 'min_ls': 354.86, 'p10_ls': 396.54, 'p25_ls': 499.01, 'p50_ls': 569.94, 'p75_ls': 792.34, 'p90_ls': 1193.76, 'max_ls': 4298.64, 'promedio_ls': 835.43},
        7: {'n_dias': 434, 'min_ls': 317.92, 'p10_ls': 355.39, 'p25_ls': 425.15, 'p50_ls': 507.04, 'p75_ls': 732.25, 'p90_ls': 1039.85, 'max_ls': 2706.41, 'promedio_ls': 704.02},
        8: {'n_dias': 434, 'min_ls': 251.49, 'p10_ls': 342.8, 'p25_ls': 419.29, 'p50_ls': 521.58, 'p75_ls': 732.25, 'p90_ls': 967.99, 'max_ls': 1893.18, 'promedio_ls': 583.97},
        9: {'n_dias': 420, 'min_ls': 291.11, 'p10_ls': 331.01, 'p25_ls': 344.48, 'p50_ls': 553.51, 'p75_ls': 834.13, 'p90_ls': 944.78, 'max_ls': 3101.94, 'promedio_ls': 661.78},
        10: {'n_dias': 434, 'min_ls': 251.49, 'p10_ls': 354.86, 'p25_ls': 490.87, 'p50_ls': 577.15, 'p75_ls': 834.13, 'p90_ls': 1024.0, 'max_ls': 2954.49, 'promedio_ls': 699.94},
        11: {'n_dias': 420, 'min_ls': 300.0, 'p10_ls': 367.19, 'p25_ls': 558.23, 'p50_ls': 674.27, 'p75_ls': 944.78, 'p90_ls': 1064.54, 'max_ls': 2352.74, 'promedio_ls': 727.47},
        12: {'n_dias': 403, 'min_ls': 319.49, 'p10_ls': 405.84, 'p25_ls': 487.13, 'p50_ls': 684.77, 'p75_ls': 877.31, 'p90_ls': 1064.54, 'max_ls': 1332.74, 'promedio_ls': 713.33},
    },
    'GOLONDRINAS': {
        1: {'n_dias': 434, 'min_ls': 277.02, 'p10_ls': 297.78, 'p25_ls': 348.21, 'p50_ls': 440.81, 'p75_ls': 506.63, 'p90_ls': 678.74, 'max_ls': 1933.07, 'promedio_ls': 495.73},
        2: {'n_dias': 395, 'min_ls': 263.47, 'p10_ls': 290.8, 'p25_ls': 363.12, 'p50_ls': 424.86, 'p75_ls': 523.57, 'p90_ls': 742.18, 'max_ls': 2892.8, 'promedio_ls': 477.7},
        3: {'n_dias': 434, 'min_ls': 187.28, 'p10_ls': 304.82, 'p25_ls': 363.12, 'p50_ls': 473.32, 'p75_ls': 606.58, 'p90_ls': 714.08, 'max_ls': 1342.9, 'promedio_ls': 495.62},
        4: {'n_dias': 420, 'min_ls': 277.02, 'p10_ls': 340.84, 'p25_ls': 385.88, 'p50_ls': 524.82, 'p75_ls': 731.78, 'p90_ls': 994.6, 'max_ls': 6583.62, 'promedio_ls': 653.17},
        5: {'n_dias': 434, 'min_ls': 218.37, 'p10_ls': 348.21, 'p25_ls': 450.3, 'p50_ls': 698.37, 'p75_ls': 994.6, 'p90_ls': 1438.48, 'max_ls': 14854.96, 'promedio_ls': 952.64},
        6: {'n_dias': 420, 'min_ls': 152.68, 'p10_ls': 304.82, 'p25_ls': 384.7, 'p50_ls': 523.57, 'p75_ls': 773.31, 'p90_ls': 1319.36, 'max_ls': 6845.83, 'promedio_ls': 709.65},
        7: {'n_dias': 434, 'min_ls': 199.34, 'p10_ls': 290.8, 'p25_ls': 333.53, 'p50_ls': 424.86, 'p75_ls': 506.63, 'p90_ls': 566.18, 'max_ls': 942.0, 'promedio_ls': 419.56},
        8: {'n_dias': 434, 'min_ls': 224.25, 'p10_ls': 263.47, 'p25_ls': 283.88, 'p50_ls': 413.03, 'p75_ls': 540.71, 'p90_ls': 611.13, 'max_ls': 1128.55, 'promedio_ls': 427.66},
        9: {'n_dias': 420, 'min_ls': 190.33, 'p10_ls': 213.4, 'p25_ls': 277.02, 'p50_ls': 440.81, 'p75_ls': 540.71, 'p90_ls': 703.28, 'max_ls': 1615.62, 'promedio_ls': 450.1},
        10: {'n_dias': 434, 'min_ls': 213.4, 'p10_ls': 294.18, 'p25_ls': 393.57, 'p50_ls': 506.63, 'p75_ls': 712.74, 'p90_ls': 951.34, 'max_ls': 1816.64, 'promedio_ls': 580.57},
        11: {'n_dias': 420, 'min_ls': 241.22, 'p10_ls': 265.25, 'p25_ls': 501.96, 'p50_ls': 951.34, 'p75_ls': 1515.38, 'p90_ls': 1891.51, 'max_ls': 11910.85, 'promedio_ls': 1206.56},
        12: {'n_dias': 403, 'min_ls': 45.06, 'p10_ls': 241.22, 'p25_ls': 381.14, 'p50_ls': 527.8, 'p75_ls': 932.25, 'p90_ls': 1128.55, 'max_ls': 5019.51, 'promedio_ls': 632.84},
    },
    'CARRIZAL': {
        1: {'n_dias': 434, 'min_ls': 329.94, 'p10_ls': 567.48, 'p25_ls': 664.85, 'p50_ls': 821.7, 'p75_ls': 934.88, 'p90_ls': 1471.21, 'max_ls': 4263.76, 'promedio_ls': 916.26},
        2: {'n_dias': 395, 'min_ls': 416.74, 'p10_ls': 477.74, 'p25_ls': 625.81, 'p50_ls': 857.09, 'p75_ls': 1001.67, 'p90_ls': 1652.8, 'max_ls': 5665.55, 'promedio_ls': 965.23},
        3: {'n_dias': 434, 'min_ls': 329.94, 'p10_ls': 416.74, 'p25_ls': 664.85, 'p50_ls': 857.09, 'p75_ls': 1049.4, 'p90_ls': 1652.8, 'max_ls': 3537.37, 'promedio_ls': 956.31},
        4: {'n_dias': 407, 'min_ls': 303.0, 'p10_ls': 647.78, 'p25_ls': 745.74, 'p50_ls': 1007.88, 'p75_ls': 1090.56, 'p90_ls': 1965.63, 'max_ls': 11219.24, 'promedio_ls': 1319.52},
        5: {'n_dias': 403, 'min_ls': 387.28, 'p10_ls': 691.77, 'p25_ls': 717.39, 'p50_ls': 1001.67, 'p75_ls': 1162.47, 'p90_ls': 2785.1, 'max_ls': 25863.56, 'promedio_ls': 1744.05},
        6: {'n_dias': 390, 'min_ls': 477.74, 'p10_ls': 576.87, 'p25_ls': 698.02, 'p50_ls': 873.76, 'p75_ls': 1046.52, 'p90_ls': 1308.69, 'max_ls': 5291.12, 'promedio_ls': 1046.28},
        7: {'n_dias': 403, 'min_ls': 416.74, 'p10_ls': 422.69, 'p25_ls': 603.43, 'p50_ls': 889.82, 'p75_ls': 1007.88, 'p90_ls': 1171.71, 'max_ls': 2748.48, 'promedio_ls': 927.49},
        8: {'n_dias': 403, 'min_ls': 416.74, 'p10_ls': 422.69, 'p25_ls': 526.37, 'p50_ls': 889.82, 'p75_ls': 1014.02, 'p90_ls': 1133.8, 'max_ls': 4387.73, 'promedio_ls': 889.47},
        9: {'n_dias': 420, 'min_ls': 329.94, 'p10_ls': 422.69, 'p25_ls': 561.57, 'p50_ls': 948.99, 'p75_ls': 1071.74, 'p90_ls': 1273.04, 'max_ls': 13126.7, 'promedio_ls': 996.94},
        10: {'n_dias': 434, 'min_ls': 416.74, 'p10_ls': 603.43, 'p25_ls': 676.27, 'p50_ls': 1102.29, 'p75_ls': 2159.27, 'p90_ls': 2892.6, 'max_ls': 5390.57, 'promedio_ls': 1518.13},
        11: {'n_dias': 420, 'min_ls': 449.57, 'p10_ls': 716.77, 'p25_ls': 828.54, 'p50_ls': 1077.19, 'p75_ls': 1775.37, 'p90_ls': 3358.55, 'max_ls': 10129.16, 'promedio_ls': 1674.08},
        12: {'n_dias': 403, 'min_ls': 416.74, 'p10_ls': 664.85, 'p25_ls': 716.77, 'p50_ls': 905.33, 'p75_ls': 1071.74, 'p90_ls': 1346.42, 'max_ls': 5236.15, 'promedio_ls': 1009.04},
    },
    'FLORIDA': {
        1: {'n_dias': 398, 'min_ls': 382.0, 'p10_ls': 460.64, 'p25_ls': 590.48, 'p50_ls': 723.6, 'p75_ls': 891.39, 'p90_ls': 1121.42, 'max_ls': 1721.28, 'promedio_ls': 755.73},
        2: {'n_dias': 338, 'min_ls': 345.11, 'p10_ls': 382.0, 'p25_ls': 545.64, 'p50_ls': 734.19, 'p75_ls': 926.67, 'p90_ls': 1061.75, 'max_ls': 2182.16, 'promedio_ls': 756.1},
        3: {'n_dias': 372, 'min_ls': 382.0, 'p10_ls': 502.35, 'p25_ls': 636.86, 'p50_ls': 785.1, 'p75_ls': 946.73, 'p90_ls': 1061.75, 'max_ls': 3270.11, 'promedio_ls': 802.51},
        4: {'n_dias': 360, 'min_ls': 382.0, 'p10_ls': 545.64, 'p25_ls': 636.86, 'p50_ls': 749.95, 'p75_ls': 1003.52, 'p90_ls': 1212.4, 'max_ls': 9989.24, 'promedio_ls': 870.2},
        5: {'n_dias': 372, 'min_ls': 382.0, 'p10_ls': 590.48, 'p25_ls': 734.19, 'p50_ls': 905.13, 'p75_ls': 1308.9, 'p90_ls': 1543.47, 'max_ls': 7707.86, 'promedio_ls': 1087.54},
        6: {'n_dias': 360, 'min_ls': 684.77, 'p10_ls': 713.2, 'p25_ls': 759.46, 'p50_ls': 1020.11, 'p75_ls': 1416.22, 'p90_ls': 1973.05, 'max_ls': 2306.38, 'promedio_ls': 1170.18},
        7: {'n_dias': 372, 'min_ls': 604.17, 'p10_ls': 639.6, 'p25_ls': 734.19, 'p50_ls': 973.91, 'p75_ls': 1312.9, 'p90_ls': 1876.77, 'max_ls': 2625.14, 'promedio_ls': 1104.33},
        8: {'n_dias': 358, 'min_ls': 487.31, 'p10_ls': 632.88, 'p25_ls': 796.88, 'p50_ls': 1020.11, 'p75_ls': 1522.29, 'p90_ls': 1686.44, 'max_ls': 2337.59, 'promedio_ls': 1133.65},
        9: {'n_dias': 360, 'min_ls': 447.57, 'p10_ls': 590.48, 'p25_ls': 785.1, 'p50_ls': 1056.28, 'p75_ls': 1312.9, 'p90_ls': 1742.48, 'max_ls': 2851.31, 'promedio_ls': 1130.71},
        10: {'n_dias': 372, 'min_ls': 518.95, 'p10_ls': 590.48, 'p25_ls': 891.39, 'p50_ls': 1067.07, 'p75_ls': 1576.34, 'p90_ls': 2275.31, 'max_ls': 3270.11, 'promedio_ls': 1253.83},
        11: {'n_dias': 353, 'min_ls': 518.95, 'p10_ls': 734.19, 'p25_ls': 928.48, 'p50_ls': 1111.69, 'p75_ls': 1631.06, 'p90_ls': 2631.85, 'max_ls': 4270.09, 'promedio_ls': 1339.26},
        12: {'n_dias': 372, 'min_ls': 447.57, 'p10_ls': 672.61, 'p25_ls': 854.84, 'p50_ls': 946.73, 'p75_ls': 1312.9, 'p90_ls': 1742.48, 'max_ls': 2924.37, 'promedio_ls': 1162.99},
    },
}

PARAMETROS_RECESION_CAPTACIONES: Dict[str, Dict[str, Any]] = {
    'MAJADAS': {
        "alpha_tipico": 0.067142783115708,
        "alpha_severo": 0.117123140070759,
        "q_base_min_ls": 1194.42,
        "q_base_min_fecha": '2024-05-12',
        "n_dias": 6178,
        "n_tramos": 63,
        "n_tramos_detectados": 137,
        "n_tramos_severos_el_nino": 18,
        "r2_mediano": 0.939937280839556,
        "duracion_mediana_dias": 8.0,
        "duracion_promedio_dias": 8.222222222222221,
        "q0_mediano_ls": 7316.49,
        "periodo_calibracion": "2010-01-01 a 2026-11-30",
        "criterio_segmentacion": "recesión diaria con tolerancia <= 1%, longitud >= 7 días y Q0 <= percentil 75 de la serie diaria",
        "alpha_severo_fuente": "P85 de los 63 tramos válidos de estiaje normal",
        "exclusiones_calibracion": [],
    },
    'ARNANIA': {
        "alpha_tipico": 0.014641785167174,
        "alpha_severo": 0.033357166719547,
        "q_base_min_ls": 251.49,
        "q_base_min_fecha": '2026-08-03',
        "n_dias": 5082,
        "n_tramos": 155,
        "n_tramos_detectados": 235,
        "n_tramos_severos_el_nino": 49,
        "r2_mediano": 0.516653152895423,
        "duracion_mediana_dias": 11.0,
        "duracion_promedio_dias": 14.67741935483871,
        "q0_mediano_ls": 595.18,
        "periodo_calibracion": "2013-01-01 a 2026-11-30",
        "criterio_segmentacion": "recesión diaria con tolerancia <= 1%, longitud >= 7 días y Q0 <= percentil 75 de la serie diaria",
        "alpha_severo_fuente": "P85 de los 155 tramos válidos de estiaje normal",
        "exclusiones_calibracion": [],
    },
    'GOLONDRINAS': {
        "alpha_tipico": 0.018537301325015,
        "alpha_severo": 0.041663571157622,
        "q_base_min_ls": 45.06,
        "q_base_min_fecha": '2025-12-01',
        "n_dias": 5082,
        "n_tramos": 144,
        "n_tramos_detectados": 230,
        "n_tramos_severos_el_nino": 50,
        "r2_mediano": 0.609672468726452,
        "duracion_mediana_dias": 10.0,
        "duracion_promedio_dias": 12.840277777777779,
        "q0_mediano_ls": 444.84,
        "periodo_calibracion": "2013-01-01 a 2026-11-30",
        "criterio_segmentacion": "recesión diaria con tolerancia <= 1%, longitud >= 7 días y Q0 <= percentil 75 de la serie diaria",
        "alpha_severo_fuente": "P85 de los 144 tramos válidos de estiaje normal",
        "exclusiones_calibracion": [],
    },
    'CARRIZAL': {
        "alpha_tipico": 0.008168635572622,
        "alpha_severo": 0.028947030956540,
        "q_base_min_ls": 303.0,
        "q_base_min_fecha": '2014-04-01',
        "n_dias": 4946,
        "n_tramos": 137,
        "n_tramos_detectados": 203,
        "n_tramos_severos_el_nino": 37,
        "r2_mediano": 0.400572643226057,
        "duracion_mediana_dias": 14.0,
        "duracion_promedio_dias": 17.773722627737225,
        "q0_mediano_ls": 821.7,
        "periodo_calibracion": "2013-01-01 a 2026-11-30",
        "criterio_segmentacion": "recesión diaria con tolerancia <= 1%, longitud >= 7 días y Q0 <= percentil 75 de la serie diaria",
        "alpha_severo_fuente": "P85 de los 137 tramos válidos de estiaje normal",
        "exclusiones_calibracion": [],
    },
    'FLORIDA': {
        "alpha_tipico": 0.023645861357698,
        "alpha_severo": 0.055120627201675,
        "q_base_min_ls": 345.11,
        "q_base_min_fecha": '2024-02-16',
        "n_dias": 4387,
        "n_tramos": 107,
        "n_tramos_detectados": 190,
        "n_tramos_severos_el_nino": 46,
        "r2_mediano": 0.411458637083756,
        "duracion_mediana_dias": 12.0,
        "duracion_promedio_dias": 14.018691588785046,
        "q0_mediano_ls": 864.26,
        "periodo_calibracion": "2013-01-01 a 2025-03-31",
        "criterio_segmentacion": "recesión diaria con tolerancia <= 1%, longitud >= 7 días y Q0 <= percentil 75 de la serie diaria",
        "alpha_severo_fuente": "P85 de los 107 tramos válidos de estiaje normal",
        "exclusiones_calibracion": [{'fecha': '2020-01-27', 'caudal_ls': 106443.31}],
    },
}

EPISODIOS_EL_NINO_CAPTACIONES: Dict[str, Dict[str, Dict[str, Any]]] = {
    'MAJADAS': {'2015-2016': {'fecha_min': '2016-03-27', 'min_ls': 1437.26, 'n_dias': 731}, '2023-2024': {'fecha_min': '2024-05-12', 'min_ls': 1194.42, 'n_dias': 731}},
    'ARNANIA': {'2015-2016': {'fecha_min': '2016-03-15', 'min_ls': 265.78, 'n_dias': 731}, '2023-2024': {'fecha_min': '2024-06-30', 'min_ls': 377.15, 'n_dias': 731}},
    'GOLONDRINAS': {'2015-2016': {'fecha_min': '2016-03-30', 'min_ls': 187.28, 'n_dias': 731}, '2023-2024': {'fecha_min': '2024-12-23', 'min_ls': 229.6, 'n_dias': 731}},
    'CARRIZAL': {'2015-2016': {'fecha_min': '2016-01-26', 'min_ls': 329.94, 'n_dias': 731}, '2023-2024': {'fecha_min': '2024-12-08', 'min_ls': 664.85, 'n_dias': 731}},
    'FLORIDA': {'2015-2016': {'fecha_min': '2016-01-01', 'min_ls': 382.0, 'n_dias': 731}, '2023-2024': {'fecha_min': '2024-02-16', 'min_ls': 345.11, 'n_dias': 731}},
}

PERCENTILES_MENSUALES_SISTEMA_TONA: Dict[int, Dict[str, Any]] = {
    1: {'n_dias': 434, 'min_ls': 915.19, 'p10_ls': 1386.84, 'p25_ls': 1561.44, 'p50_ls': 1874.31, 'p75_ls': 2142.58, 'p90_ls': 3920.35, 'max_ls': 7910.29, 'promedio_ls': 2170.19},
    2: {'n_dias': 395, 'min_ls': 1008.85, 'p10_ls': 1201.81, 'p25_ls': 1504.32, 'p50_ls': 1820.49, 'p75_ls': 2097.03, 'p90_ls': 3580.08, 'max_ls': 9610.72, 'promedio_ls': 2155.33},
    3: {'n_dias': 434, 'min_ls': 799.22, 'p10_ls': 1211.26, 'p25_ls': 1502.71, 'p50_ls': 1929.01, 'p75_ls': 2702.06, 'p90_ls': 3430.53, 'max_ls': 8806.75, 'promedio_ls': 2315.13},
    4: {'n_dias': 407, 'min_ls': 1064.17, 'p10_ls': 1503.41, 'p25_ls': 1886.73, 'p50_ls': 2188.19, 'p75_ls': 2847.36, 'p90_ls': 4843.63, 'max_ls': 15278.69, 'promedio_ls': 2917.8},
    5: {'n_dias': 403, 'min_ls': 1425.61, 'p10_ls': 1633.0, 'p25_ls': 1866.9, 'p50_ls': 2559.57, 'p75_ls': 3288.95, 'p90_ls': 6709.23, 'max_ls': 39515.99, 'promedio_ls': 3772.42},
    6: {'n_dias': 390, 'min_ls': 1205.14, 'p10_ls': 1352.77, 'p25_ls': 1693.45, 'p50_ls': 1990.79, 'p75_ls': 2711.94, 'p90_ls': 4733.75, 'max_ls': 10126.8, 'promedio_ls': 2574.74},
    7: {'n_dias': 403, 'min_ls': 1176.58, 'p10_ls': 1231.56, 'p25_ls': 1391.54, 'p50_ls': 1793.49, 'p75_ls': 2044.86, 'p90_ls': 2517.92, 'max_ls': 6197.8, 'promedio_ls': 2025.38},
    8: {'n_dias': 403, 'min_ls': 948.87, 'p10_ls': 1060.95, 'p25_ls': 1188.24, 'p50_ls': 1767.11, 'p75_ls': 2084.69, 'p90_ls': 2626.82, 'max_ls': 6149.48, 'promedio_ls': 1867.39},
    9: {'n_dias': 420, 'min_ls': 905.0, 'p10_ls': 1038.13, 'p25_ls': 1229.66, 'p50_ls': 1966.14, 'p75_ls': 2301.84, 'p90_ls': 2739.61, 'max_ls': 16782.84, 'promedio_ls': 2108.81},
    10: {'n_dias': 434, 'min_ls': 1024.77, 'p10_ls': 1405.21, 'p25_ls': 1787.12, 'p50_ls': 2325.77, 'p75_ls': 3602.84, 'p90_ls': 5042.26, 'max_ls': 7451.04, 'promedio_ls': 2798.65},
    11: {'n_dias': 420, 'min_ls': 1032.74, 'p10_ls': 1649.81, 'p25_ls': 2142.86, 'p50_ls': 2978.48, 'p75_ls': 4356.33, 'p90_ls': 6317.66, 'max_ls': 16163.09, 'promedio_ls': 3608.12},
    12: {'n_dias': 403, 'min_ls': 1038.55, 'p10_ls': 1344.66, 'p25_ls': 1740.41, 'p50_ls': 2150.09, 'p75_ls': 2809.21, 'p90_ls': 3338.7, 'max_ls': 8321.36, 'promedio_ls': 2355.21},
}

CATALOGO_CAPTACIONES_SEQUIA: Dict[str, Dict[str, Any]] = {
    'MAJADAS': {
        "id_hist": 'MAJADAS',
        "nodo_mimat": 'Captacion_Bosconia / Surata',
        "nombre": 'Majadas — Captación Bosconia',
        "centinela": 'Surata',
        "ptap_destino": 'PTAP_Bosconia & PTAP_RAD_Angelinos',
        "rol_embalse": 'RECEPTORA_APOYO_CRC',
        "tiene_caudal_vivo": True,
        "ultimo_caudal_ls": 2948.87,
        "ultima_fecha_caudal": '2026-11-30',
        "umbral_alerta_default_ls": 1200.0,
    },
    'ARNANIA': {
        "id_hist": 'ARNANIA',
        "nodo_mimat": 'Arnania',
        "nombre": 'Arnania',
        "centinela": 'Vegas_del_Quemado',
        "ptap_destino": 'PTAP_La_Flora & PTAP_Morrorico',
        "rol_embalse": 'APORTANTE_EMBALSE_TONA',
        "tiene_caudal_vivo": False,
        "ultimo_caudal_ls": 399.45,
        "ultima_fecha_caudal": '2026-11-30',
        "umbral_alerta_default_ls": 367.19,
    },
    'GOLONDRINAS': {
        "id_hist": 'GOLONDRINAS',
        "nodo_mimat": 'Golondrinas',
        "nombre": 'Golondrinas',
        "centinela": 'El_Pajal',
        "ptap_destino": 'PTAP_La_Flora & PTAP_Morrorico',
        "rol_embalse": 'APORTANTE_EMBALSE_TONA',
        "tiene_caudal_vivo": False,
        "ultimo_caudal_ls": 294.18,
        "ultima_fecha_caudal": '2026-11-30',
        "umbral_alerta_default_ls": 283.88,
    },
    'CARRIZAL': {
        "id_hist": 'CARRIZAL',
        "nodo_mimat": 'Carrizal',
        "nombre": 'Carrizal',
        "centinela": 'Yerbabuena',
        "ptap_destino": 'PTAP_La_Flora & PTAP_Morrorico',
        "rol_embalse": 'APORTANTE_EMBALSE_TONA',
        "tiene_caudal_vivo": False,
        "ultimo_caudal_ls": 1014.71,
        "ultima_fecha_caudal": '2026-11-30',
        "umbral_alerta_default_ls": 514.32,
    },
    'FLORIDA': {
        "id_hist": 'FLORIDA',
        "nodo_mimat": 'Florida_Rio_Frio',
        "nombre": 'Florida — Río Frío',
        "centinela": 'La_Mariana',
        "ptap_destino": 'PTAP_Floridablanca',
        "rol_embalse": 'CUENCA_INDEPENDIENTE',
        "tiene_caudal_vivo": False,
        "ultimo_caudal_ls": 891.39,
        "ultima_fecha_caudal": '2025-03-31',
        "umbral_alerta_default_ls": 545.64,
    },
}


# ---------------------------------------------------------------------------
# FASE 1.5 — Resolución de captaciones, alerta por centinela y salud Sistema Tona
# ---------------------------------------------------------------------------

_ALIAS_CAPTACIONES: Dict[str, str] = {
    "MAJADAS": "MAJADAS",
    "SURATA": "MAJADAS",
    "CAPTACION_BOSCONIA": "MAJADAS",
    "BOSCONIA": "MAJADAS",
    "ARNANIA": "ARNANIA",
    "GOLONDRINAS": "GOLONDRINAS",
    "CARRIZAL": "CARRIZAL",
    "FLORIDA": "FLORIDA",
    "FLORIDA_RIO_FRIO": "FLORIDA",
    "RIO_FRIO": "FLORIDA",
}

SISTEMA_TONA_IDS: Tuple[str, ...] = ("ARNANIA", "GOLONDRINAS", "CARRIZAL")

CENTINELAS_SISTEMA_TONA: Dict[str, str] = {
    "ARNANIA": "Vegas_del_Quemado",
    "GOLONDRINAS": "El_Pajal",
    "CARRIZAL": "Yerbabuena",
}

UMBRAL_RECARGA_CRITICA_LS: float = -300.0

_RANGO_RIESGO_CENTINELA: Dict[str, int] = {
    "BAJO": 0,
    "MODERADO": 1,
    "ALTO": 2,
    "EXTREMO": 3,
}

_RANGO_TERMOMETRO: Dict[str, int] = {
    "NORMAL": 0,
    "BAJO": 1,
    "ESTIAJE_SEVERO": 2,
    "SEQUIA_EXTREMA": 3,
}

_NIVEL_POR_RANGO: Dict[int, str] = {
    0: "NORMAL",
    1: "VIGILANCIA",
    2: "ALERTA",
    3: "CRITICO",
}

_COLOR_POR_NIVEL: Dict[str, str] = {
    "NORMAL": "green",
    "VIGILANCIA": "yellow",
    "ALERTA": "orange",
    "CRITICO": "red",
    "SIN_DATOS": "gray",
}


def _normalizar_identificador(valor: Any) -> str:
    if valor is None:
        return ""
    s = str(valor).strip().upper().replace(" ", "_").replace("-", "_")
    for original, reemplazo in (
        ("Á", "A"), ("É", "E"), ("Í", "I"), ("Ó", "O"),
        ("Ú", "U"), ("Ñ", "N"),
    ):
        s = s.replace(original, reemplazo)
    return s


def _resolver_captacion(estacion: Any) -> str:
    """Devuelve el id histórico canónico de una captación calibrada."""
    if estacion is None:
        return "MAJADAS"
    clave = _normalizar_identificador(estacion)
    if clave in _ALIAS_CAPTACIONES:
        return _ALIAS_CAPTACIONES[clave]
    raise ValueError(
        f"Captación no calibrada en Fase 1.5: {estacion!r}. "
        f"Use una de: {', '.join(CATALOGO_CAPTACIONES_SEQUIA.keys())}."
    )


def _mes_valido(valor: Any) -> Optional[int]:
    try:
        mes = int(valor)
    except (TypeError, ValueError):
        return None
    return mes if 1 <= mes <= 12 else None


def _mes_ultimo_registro(registros: Any) -> Optional[int]:
    """Obtiene el mes del último registro con fecha válida (lista o mapeo)."""
    if isinstance(registros, dict):
        grupos = list(registros.values())
    elif isinstance(registros, (list, tuple)):
        grupos = [registros]
    else:
        return None
    ultima: Optional[date] = None
    for grupo in grupos:
        if not grupo:
            continue
        for reg in grupo:
            if not isinstance(reg, dict):
                continue
            f = _fecha(reg.get("fecha"))
            if f is not None and (ultima is None or f > ultima):
                ultima = f
    return ultima.month if ultima is not None else None


def _nivel_alerta_desde_ranks(ranks: List[int]) -> Tuple[str, str]:
    if not ranks:
        return "SIN_DATOS", "gray"
    nivel = _NIVEL_POR_RANGO[max(ranks)]
    return nivel, _COLOR_POR_NIVEL.get(nivel, "gray")


def _mapa_centinelas(
    registros_centinelas: Optional[Any],
) -> Dict[str, List[Dict[str, Any]]]:
    """Acepta un mapeo por nombre de centinela o por id de captación."""
    resultado: Dict[str, List[Dict[str, Any]]] = {
        "ARNANIA": [], "GOLONDRINAS": [], "CARRIZAL": [],
    }
    if not isinstance(registros_centinelas, dict):
        return resultado
    alias_centinela: Dict[str, str] = {}
    for sid, centinela in CENTINELAS_SISTEMA_TONA.items():
        alias_centinela[_normalizar_identificador(centinela)] = sid
        alias_centinela[_normalizar_identificador(sid)] = sid
    for clave, valor in registros_centinelas.items():
        if not isinstance(valor, (list, tuple)):
            continue
        sid = alias_centinela.get(_normalizar_identificador(clave))
        if sid is not None:
            resultado[sid] = list(valor)
    return resultado


def evaluar_alerta_captacion_con_centinela(
    id_captacion: str,
    registros_centinela: Sequence[Dict[str, Any]],
    q_actual_ls: Optional[float] = None,
    mes: Optional[int] = None,
    umbral_alerta_ls: Optional[float] = None,
    dias_racha_para_severo: int = 10,
) -> Dict[str, Any]:
    """
    Combina la condición de la estación centinela con el estado de una captación.

    - ``q_actual_ls`` es opcional: si es None se informa claramente que la
      captación está pendiente de conexión física RQ-30 y se muestra el último
      caudal histórico de referencia del catálogo.
    - El régimen de proyección recomendado es alpha_severo cuando la racha seca
      de la centinela es prolongada o el riesgo de la centinela es ALTO/EXTREMO;
      en caso contrario usa alpha_tipico.
    - No se rellena ningún dato faltante con cero.
    """
    sid = _resolver_captacion(id_captacion)
    catalogo = CATALOGO_CAPTACIONES_SEQUIA[sid]
    riesgo = calcular_riesgo_incendio_y_racha_seca(registros_centinela or [])
    q0 = _num(q_actual_ls)
    umbral = _num(umbral_alerta_ls)
    if umbral is None:
        umbral = _num(catalogo.get("umbral_alerta_default_ls")) or 0.0
    mes_eval = _mes_valido(mes) or _mes_ultimo_registro(registros_centinela)
    dias_secos = riesgo.get("dias_secos_consecutivos")
    nivel_riesgo = riesgo.get("nivel_riesgo")
    try:
        dias_severo = max(1, int(dias_racha_para_severo))
    except (TypeError, ValueError):
        dias_severo = 10
    regimen_severo = (
        (dias_secos is not None and dias_secos >= dias_severo)
        or nivel_riesgo in ("ALTO", "EXTREMO")
    )
    recomendacion_regimen = "ALPHA_SEVERO" if regimen_severo else "ALPHA_TIPICO"
    parametros = PARAMETROS_RECESION_CAPTACIONES[sid]
    alpha_recomendado = (
        parametros["alpha_severo"] if regimen_severo else parametros["alpha_tipico"]
    )
    q_valido = q0 is not None and q0 > 0
    termometro: Optional[Dict[str, Any]] = None
    recesion: Optional[Dict[str, Any]] = None
    estado_captacion = "PENDIENTE_CONEXION_RQ30" if not q_valido else "OPERATIVO"
    q_30d_recomendado = None
    dia_cruce_recomendado = None
    if q_valido:
        termometro = evaluar_termometro_sequia(
            q0, mes_eval, lluvia_30d_mm=riesgo.get("lluvia_acum_30d_mm"),
            estacion=sid,
        )
        recesion = proyectar_recesion_maillet(
            q0, estacion=sid, umbral_apoyo_ls=umbral,
        )
        if termometro.get("nivel") != "SIN_DATOS":
            estado_captacion = termometro["nivel"]
        else:
            estado_captacion = "OPERATIVO_SIN_MES"
        if regimen_severo:
            q_30d_recomendado = recesion.get("q_30d_severo_ls")
            dia_cruce_recomendado = recesion.get("dia_cruce_umbral_severo")
        else:
            q_30d_recomendado = recesion.get("q_30d_tipico_ls")
            dia_cruce_recomendado = recesion.get("dia_cruce_umbral_tipico")

    ranks: List[int] = []
    if nivel_riesgo in _RANGO_RIESGO_CENTINELA:
        ranks.append(_RANGO_RIESGO_CENTINELA[nivel_riesgo])
    if q_valido and termometro is not None:
        nivel_term = termometro.get("nivel")
        if nivel_term in _RANGO_TERMOMETRO:
            ranks.append(_RANGO_TERMOMETRO[nivel_term])
    nivel_alerta, color_alerta = _nivel_alerta_desde_ranks(ranks)
    referencia = {
        "q_ls": catalogo.get("ultimo_caudal_ls"),
        "fecha": catalogo.get("ultima_fecha_caudal"),
        "advertencia": (
            "Caudal histórico de referencia; no es una lectura en vivo. "
            "La captación está pendiente de conexión física RQ-30."
        ) if not q_valido else "Caudal actual suministrado por el operador o fuente viva.",
    }
    if q_valido:
        resumen = (
            f"Captación {catalogo['nombre']} ({sid}): caudal actual {q0:.2f} L/s; "
            f"termómetro {termometro.get('nivel') if termometro else 'SIN_DATOS'}; "
            f"centinela {catalogo['centinela']}: racha seca "
            f"{dias_secos if dias_secos is not None else 'sin dato'} días, "
            f"riesgo {nivel_riesgo}; régimen recomendado {recomendacion_regimen} "
            f"(alpha={alpha_recomendado:.6f} d^-1). Destino: {catalogo['ptap_destino']}."
        )
    else:
        resumen = (
            f"Captación {catalogo['nombre']} ({sid}): pendiente de conexión física RQ-30; "
            f"último caudal histórico de referencia "
            f"{catalogo.get('ultimo_caudal_ls')} L/s ({catalogo.get('ultima_fecha_caudal')}). "
            f"Centinela {catalogo['centinela']}: racha seca "
            f"{dias_secos if dias_secos is not None else 'sin dato'} días, "
            f"riesgo {nivel_riesgo}; régimen recomendado para cuando se conecte: "
            f"{recomendacion_regimen} (alpha={alpha_recomendado:.6f} d^-1)."
        )
    return {
        "id_captacion": sid,
        "nodo_mimat": catalogo.get("nodo_mimat"),
        "nombre": catalogo.get("nombre"),
        "centinela": catalogo.get("centinela"),
        "ptap_destino": catalogo.get("ptap_destino"),
        "rol_embalse": catalogo.get("rol_embalse"),
        "tiene_caudal_vivo": catalogo.get("tiene_caudal_vivo"),
        "caudal_actual_provisto": q_valido,
        "estado_captacion": estado_captacion,
        "nivel_alerta": nivel_alerta,
        "color_semaforo": color_alerta,
        "q_actual_ls": q0,
        "umbral_alerta_ls": umbral,
        "mes_evaluado": mes_eval,
        "riesgo_centinela": riesgo,
        "termometro": termometro,
        "recesion": recesion,
        "recomendacion_regimen": recomendacion_regimen,
        "alpha_recomendado": alpha_recomendado,
        "q_30d_recomendado_ls": q_30d_recomendado,
        "dia_cruce_recomendado": dia_cruce_recomendado,
        "ultimo_caudal_historico_ls": catalogo.get("ultimo_caudal_ls"),
        "ultima_fecha_caudal_historica": catalogo.get("ultima_fecha_caudal"),
        "referencia_ultimo_caudal": referencia,
        "resumen_operativo": resumen,
    }


def evaluar_salud_afluentes_embalse_tona(
    registros_centinelas: Optional[Dict[str, Sequence[Dict[str, Any]]]] = None,
    q_entrada_embalse_ls: Optional[float] = None,
    caudales_captaciones_ls: Optional[Dict[str, Optional[float]]] = None,
    mes: Optional[int] = None,
    umbral_recarga_critica_ls: float = UMBRAL_RECARGA_CRITICA_LS,
) -> Dict[str, Any]:
    """
    Evalúa la salud conjunta de las tres microcuencas aportantes al Embalse Tona:
    ARNANIA (Vegas_del_Quemado), GOLONDRINAS (El_Pajal) y CARRIZAL (Yerbabuena).

    Integra:
    - riesgo/racha seca de las tres estaciones centinela;
    - recarga real del embalse medida por dV/dt (opcional/None);
    - caudales actuales de las tres captaciones (opcionales/None, pendientes RQ-30).

    La suma diaria de las tres captaciones solo se calcula cuando las tres tienen
    valor válido; nunca se rellenan faltantes con cero.
    Estado consolidado:
        SALUDABLE, VIGILANCIA_RECARGA, ESTRES_AFLUENTES,
        ESTIAJE_CRITICO_AFLUENTES; SIN_DATOS si no hay ninguna señal.
    """
    registros = _mapa_centinelas(registros_centinelas)
    riesgos: Dict[str, Dict[str, Any]] = {}
    for sid in SISTEMA_TONA_IDS:
        riesgos[sid] = calcular_riesgo_incendio_y_racha_seca(registros.get(sid, []))
    validos = [
        sid for sid in SISTEMA_TONA_IDS
        if riesgos[sid].get("nivel_riesgo") != "SIN_DATOS"
    ]
    niveles = [
        riesgos[sid].get("nivel_riesgo") for sid in validos
        if riesgos[sid].get("nivel_riesgo") in _RANGO_RIESGO_CENTINELA
    ]
    max_nivel = max(niveles, key=lambda n: _RANGO_RIESGO_CENTINELA[n]) if niveles else None
    dias_secos_vals = [
        riesgos[sid].get("dias_secos_consecutivos") for sid in validos
        if isinstance(riesgos[sid].get("dias_secos_consecutivos"), int)
    ]
    max_dias_secos = max(dias_secos_vals) if dias_secos_vals else None

    caudales: Dict[str, Optional[float]] = {sid: None for sid in SISTEMA_TONA_IDS}
    if isinstance(caudales_captaciones_ls, dict):
        for clave, valor in caudales_captaciones_ls.items():
            try:
                sid = _resolver_captacion(clave)
            except ValueError:
                continue
            if sid in SISTEMA_TONA_IDS:
                q = _num(valor)
                caudales[sid] = q if q is not None and q > 0 else None
    q_ent = _num(q_entrada_embalse_ls)
    if q_ent is None:
        recarga_estado = "SIN_DATOS"
    elif q_ent >= 0:
        recarga_estado = "RECARGA_POSITIVA"
    elif q_ent > umbral_recarga_critica_ls:
        recarga_estado = "RECARGA_NEGATIVA"
    else:
        recarga_estado = "RECARGA_CRITICA"

    mes_eval = _mes_valido(mes) or _mes_ultimo_registro(registros_centinelas)
    sistema_termometro: Optional[Dict[str, Any]] = None
    suma: Optional[float] = None
    evaluaciones_captaciones: Dict[str, Any] = {}
    for sid in SISTEMA_TONA_IDS:
        q = caudales.get(sid)
        if q is None:
            evaluaciones_captaciones[sid] = {"q_ls": None, "termometro": None}
        elif mes_eval is None:
            evaluaciones_captaciones[sid] = {
                "q_ls": q,
                "termometro": evaluar_termometro_sequia(q, None, estacion=sid),
            }
        else:
            evaluaciones_captaciones[sid] = {
                "q_ls": q,
                "termometro": evaluar_termometro_sequia(q, mes_eval, estacion=sid),
            }
    if all(caudales.get(sid) is not None for sid in SISTEMA_TONA_IDS):
        suma = sum(float(caudales[sid]) for sid in SISTEMA_TONA_IDS)
        sistema_termometro = evaluar_termometro_sequia(
            suma, mes_eval, percentiles_mensuales=PERCENTILES_MENSUALES_SISTEMA_TONA,
        )
    sistema_nivel = (
        sistema_termometro.get("nivel") if sistema_termometro is not None else None
    )
    if sistema_nivel == "SIN_DATOS":
        sistema_nivel = None

    critico = (
        max_nivel == "EXTREMO"
        or (max_dias_secos is not None and max_dias_secos >= 20)
        or sistema_nivel == "SEQUIA_EXTREMA"
        or recarga_estado == "RECARGA_CRITICA"
    )
    estres = (
        max_nivel == "ALTO"
        or (max_dias_secos is not None and max_dias_secos >= 10)
        or sistema_nivel == "ESTIAJE_SEVERO"
        or recarga_estado == "RECARGA_NEGATIVA"
    )
    vigilancias: List[str] = []
    if max_nivel == "MODERADO":
        vigilancias.append("riesgo moderado de centinelas")
    if max_dias_secos is not None and 5 <= max_dias_secos < 10:
        vigilancias.append("racha seca incipiente")
    if sistema_nivel == "BAJO":
        vigilancias.append("caudal del Sistema Tona bajo")
    if q_ent is None:
        vigilancias.append("recarga dV/dt no disponible")
    if len(validos) < 3:
        vigilancias.append("información incompleta de las tres centinelas")

    hay_senales = bool(validos) or sistema_termometro is not None or q_ent is not None
    if not hay_senales:
        estado = "SIN_DATOS"
    elif critico:
        estado = "ESTIAJE_CRITICO_AFLUENTES"
    elif estres:
        estado = "ESTRES_AFLUENTES"
    elif vigilancias:
        estado = "VIGILANCIA_RECARGA"
    else:
        estado = "SALUDABLE"
    colores = {
        "SALUDABLE": "green",
        "VIGILANCIA_RECARGA": "yellow",
        "ESTRES_AFLUENTES": "orange",
        "ESTIAJE_CRITICO_AFLUENTES": "red",
        "SIN_DATOS": "gray",
    }
    recomendaciones = {
        "SALUDABLE": "Mantener el monitoreo rutinario de las microcuencas aportantes y de la recarga del Embalse Tona.",
        "VIGILANCIA_RECARGA": "Reforzar la vigilancia de lluvias, caudales y recarga dV/dt; revisar la disponibilidad de los sensores RQ-30.",
        "ESTRES_AFLUENTES": "Activar seguimiento reforzado de las microcuencas aportantes y coordinar medidas preventivas con la operación del Embalse Tona.",
        "ESTIAJE_CRITICO_AFLUENTES": "Activar el plan de contingencia del Sistema Tona y la gestión operativa del Embalse; priorizar el monitoreo en tiempo real.",
        "SIN_DATOS": "Completar las series de centinelas, captaciones y recarga antes de declarar el estado del Sistema Tona.",
    }
    motivos: List[str] = []
    if max_nivel == "EXTREMO" or max_dias_secos is not None and max_dias_secos >= 20:
        motivos.append("Señal crítica en centinelas del Sistema Tona")
    elif max_nivel == "ALTO" or max_dias_secos is not None and max_dias_secos >= 10:
        motivos.append("Señal de estrés en centinelas del Sistema Tona")
    if max_dias_secos is not None and max_dias_secos >= 5:
        motivos.append(f"Racha seca máxima de {max_dias_secos} días en las centinelas")
    if sistema_nivel is not None:
        motivos.append(f"Termómetro del Sistema Tona: {sistema_nivel}")
    if q_ent is None:
        motivos.append("Recarga dV/dt no disponible")
    else:
        motivos.append(f"Recarga dV/dt: {q_ent:.2f} L/s ({recarga_estado})")
    if len(validos) < 3:
        motivos.append(f"Centinelas con datos: {len(validos)}/3")
    if not motivos:
        motivos.append("Sin señales de estrés en los indicadores disponibles")

    limitaciones: List[str] = []
    if len(validos) < 3:
        faltan = [sid for sid in SISTEMA_TONA_IDS if sid not in validos]
        limitaciones.append("Centinelas sin datos o sin lluvia válida: " + ", ".join(faltan))
    if q_ent is None:
        limitaciones.append("Recarga dV/dt no disponible")
    faltan_q = [sid for sid in SISTEMA_TONA_IDS if caudales.get(sid) is None]
    if faltan_q:
        limitaciones.append(
            "Caudales de captaciones pendientes de RQ-30 o sin dato: " + ", ".join(faltan_q)
        )
    if suma is not None and sistema_nivel is None:
        limitaciones.append("No se pudo clasificar el Sistema Tona por falta de mes de referencia")
    elif suma is None:
        limitaciones.append("Suma del Sistema Tona no calculada: faltan una o más captaciones")
    if sistema_termometro is not None and sistema_termometro.get("nivel") == "SIN_DATOS":
        limitaciones.append("Termómetro del Sistema Tona sin clasificación")

    resumen = (
        f"Sistema Tona (aporte al Embalse): centinelas con datos {len(validos)}/3"
        + (f", racha seca máxima {max_dias_secos} días" if max_dias_secos is not None else "")
        + (f", riesgo máximo {max_nivel}" if max_nivel is not None else "")
        + ". "
    )
    if suma is not None:
        resumen += f"Suma ARNANIA+GOLONDRINAS+CARRIZAL: {suma:.2f} L/s"
        resumen += f" ({sistema_nivel or 'SIN CLASIFICACIÓN'}). "
    else:
        resumen += "Caudales de las tres captaciones no disponibles aún (RQ-30 pendiente; no se rellenan con cero). "
    if q_ent is None:
        resumen += "Recarga dV/dt no disponible. "
    else:
        resumen += f"Recarga dV/dt: {q_ent:.2f} L/s ({recarga_estado}). "
    resumen += (
        f"Estado consolidado: {estado}. La condición de estas microcuencas "
        "se refleja en la recarga del Embalse Tona; FLORIDA es una cuenca independiente "
        "y MAJADAS la cuenca receptora de apoyo vía CRC Bosconia."
    )
    return {
        "estado": estado,
        "color_semaforo": colores.get(estado, "gray"),
        "recomendacion_operativa": recomendaciones.get(estado, recomendaciones["SIN_DATOS"]),
        "resumen_operativo": resumen,
        "centinelas": riesgos,
        "centinelas_disponibles": validos,
        "centinela_max_nivel_riesgo": max_nivel,
        "dias_secos_max_centinelas": max_dias_secos,
        "q_entrada_embalse_ls": q_ent,
        "recarga_estado": recarga_estado,
        "caudales_captaciones_ls": caudales,
        "suma_captaciones_sistema_tona_ls": _redondear(suma, 2) if suma is not None else None,
        "sistema_tona_termometro": sistema_termometro,
        "nivel_sistema_tona": sistema_nivel,
        "evaluaciones_captaciones": evaluaciones_captaciones,
        "mes_evaluado": mes_eval,
        "motivos_estado": motivos,
        "limitaciones": limitaciones,
        "rol_embalse": {
            sid: CATALOGO_CAPTACIONES_SEQUIA[sid].get("rol_embalse")
            for sid in SISTEMA_TONA_IDS
        },
        "nota_metodologica": (
            "La suma del Sistema Tona usa intersección de fechas y solo se calcula "
            "si las tres captaciones tienen dato válido; los faltantes no se rellenan con cero. "
            "La recarga dV/dt es la variable de acoplamiento con el Embalse Tona. "
            "Los umbrales de estado son iniciales y deben validarse operativamente."
        ),
    }


# FASE 1.5 — asegurar retrocompatibilidad exacta de MAJADAS
# Los objetos originales de Fase 1 se conservan como fuente de verdad para MAJADAS.
PARAMETROS_RECESION_CAPTACIONES["MAJADAS"].update(PARAMETROS_RECESION_MAJADAS)
PERCENTILES_MENSUALES_CAPTACIONES["MAJADAS"] = PERCENTILES_MENSUALES_MAJADAS
EPISODIOS_EL_NINO_CAPTACIONES["MAJADAS"] = EPISODIOS_EL_NINO_MAJADAS
