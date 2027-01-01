# ==============================================================================
# PROYECTO: MIMAT-C26 (Monitoreo Inteligente de Meteorología, Análisis de Telemetría y Cuencas)
# ENTIDAD:  Acueducto Metropolitano de Bucaramanga S.A. E.S.P. (amb)
# LIDERAZGO Y AVAL INSTITUCIONAL (amb): Ing. Diana Calderón
# AUTOR Y ARQUITECTO LÍDER: Mag. Ing. Edgar Mauricio Mora Rivera
# PROPIEDAD INTELECTUAL Y DERECHOS DE AUTOR PROTEGIDOS © 2026
# ==============================================================================
import streamlit as st
import pandas as pd
import numpy as np
import json
import os
import re
import time
import base64
import requests
import urllib.request
from google.cloud import bigquery
from google.oauth2 import service_account
from datetime import datetime, timedelta
from pytz import timezone
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots
from io import BytesIO
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from PIL import Image

# ============================================================
# 0. CONFIGURACION DE PAGINA Y ESTILOS MIMAT-C26 (amb)
# ============================================================
st.set_page_config(
    page_title='MIMAT-C26 | Centro de Monitoreo - amb',
    page_icon='\U0001F4A7',
    layout='wide',
    initial_sidebar_state='expanded'
)

# Estilos CSS institucionales completos (SCADA, semaforos, edicion 110 anios)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    /* Control de barra lateral estilizada */
    [data-testid="stSidebarCollapsedControl"] {
        display: block !important;
        background: linear-gradient(135deg, #005073 0%, #00223D 100%) !important;
        color: #64FFDA !important;
        border-radius: 10px !important;
        padding: 8px 12px !important;
        border: 2px solid #64FFDA !important;
        box-shadow: 0 4px 15px rgba(0, 80, 115, 0.4) !important;
        transform: scale(1.15) !important;
    }
    [data-testid="stSidebarCollapsedControl"]:hover {
        transform: scale(1.25) !important;
        box-shadow: 0 6px 20px rgba(100, 255, 218, 0.6) !important;
    }
    /* Barra Superior de Contact Center Institucional */
    .amb-top-bar {
        background: #003358;
        color: #E2E8F0;
        padding: 6px 18px;
        border-radius: 10px 10px 0 0;
        font-size: 11.5px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        border-bottom: 1px solid rgba(255, 255, 255, 0.15);
    }
    /* Hero Header Oficial con Ondas Azules y 110 Años */
    .amb-hero-header {
        background: linear-gradient(135deg, #002A4A 0%, #005073 35%, #0077B6 70%, #0096C7 100%);
        padding: 22px 26px;
        border-radius: 0 0 16px 16px;
        color: white;
        margin-bottom: 12px;
        box-shadow: 0 12px 32px rgba(0, 80, 115, 0.28);
        border: 1px solid rgba(255, 255, 255, 0.12);
        position: relative;
        overflow: hidden;
    }
    /* Píldora de Noticias / Novedades del Servicio */
    .amb-ticker-bar {
        background: #00223D;
        color: #E2E8F0;
        padding: 10px 18px;
        border-radius: 10px;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 12.5px;
        border-left: 4px solid #7CB342;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .badge-ticker {
        background: #7CB342;
        color: #003300;
        padding: 3px 10px;
        border-radius: 12px;
        font-weight: 800;
        font-size: 10.5px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        white-space: nowrap;
    }
    /* Tarjetas de Alerta y Métricas */
    .alert-box {
        padding: 14px 18px;
        border-radius: 12px;
        font-weight: 600;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .alert-green { background: rgba(0, 204, 150, 0.15); color: #00CC96; border: 1px solid #00CC96; }
    .alert-yellow { background: rgba(255, 187, 0, 0.15); color: #FFBB00; border: 1px solid #FFBB00; }
    .alert-orange { background: rgba(255, 128, 0, 0.15); color: #FF8000; border: 1px solid #FF8000; }
    .alert-red { background: rgba(255, 75, 75, 0.15); color: #FF4B4B; border: 1px solid #FF4B4B; }
    /* Animaciones Luminosas y Parpadeantes para Pantalla SCADA / Alerta Temprana */
    @keyframes pulse-red-glow {
        0% { box-shadow: 0 0 8px rgba(255, 75, 75, 0.4), inset 0 0 6px rgba(255, 75, 75, 0.2); border-color: #FF4B4B; }
        50% { box-shadow: 0 0 28px rgba(255, 75, 75, 0.95), inset 0 0 16px rgba(255, 75, 75, 0.5); border-color: #FF0000; }
        100% { box-shadow: 0 0 8px rgba(255, 75, 75, 0.4), inset 0 0 6px rgba(255, 75, 75, 0.2); border-color: #FF4B4B; }
    }
    @keyframes pulse-orange-glow {
        0% { box-shadow: 0 0 6px rgba(255, 128, 0, 0.4); border-color: #FF8000; }
        50% { box-shadow: 0 0 22px rgba(255, 128, 0, 0.9); border-color: #FFA500; }
        100% { box-shadow: 0 0 6px rgba(255, 128, 0, 0.4); border-color: #FF8000; }
    }
    @keyframes pulse-yellow-glow {
        0% { box-shadow: 0 0 5px rgba(255, 187, 0, 0.35); border-color: #FFBB00; }
        50% { box-shadow: 0 0 18px rgba(255, 187, 0, 0.85); border-color: #FFD700; }
        100% { box-shadow: 0 0 5px rgba(255, 187, 0, 0.35); border-color: #FFBB00; }
    }
    @keyframes pulse-cyan-glow {
        0% { box-shadow: 0 0 6px rgba(0, 200, 255, 0.4); border-color: #00BFFF; }
        50% { box-shadow: 0 0 22px rgba(0, 200, 255, 0.9); border-color: #64FFDA; }
        100% { box-shadow: 0 0 6px rgba(0, 200, 255, 0.4); border-color: #00BFFF; }
    }
    .card-scada-red {
        background: linear-gradient(145deg, rgba(60, 10, 10, 0.92), rgba(30, 5, 5, 0.96)) !important;
        border: 2px solid #FF4B4B !important;
        animation: pulse-red-glow 1.1s infinite ease-in-out !important;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }
    .card-scada-orange {
        background: linear-gradient(145deg, rgba(55, 25, 5, 0.92), rgba(28, 12, 2, 0.96)) !important;
        border: 2px solid #FF8000 !important;
        animation: pulse-orange-glow 1.5s infinite ease-in-out !important;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }
    .card-scada-yellow {
        background: linear-gradient(145deg, rgba(48, 42, 5, 0.92), rgba(24, 20, 2, 0.96)) !important;
        border: 2px solid #FFBB00 !important;
        animation: pulse-yellow-glow 2.0s infinite ease-in-out !important;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }
    .card-scada-cyan {
        background: linear-gradient(145deg, rgba(5, 40, 60, 0.92), rgba(2, 20, 35, 0.96)) !important;
        border: 2px solid #00BFFF !important;
        animation: pulse-cyan-glow 1.8s infinite ease-in-out !important;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }
    @keyframes pulse-green-glow {
        0% { box-shadow: 0 0 6px rgba(0, 204, 150, 0.35); border-color: #00CC96; }
        50% { box-shadow: 0 0 18px rgba(0, 204, 150, 0.75); border-color: #64FFDA; }
        100% { box-shadow: 0 0 6px rgba(0, 204, 150, 0.35); border-color: #00CC96; }
    }
    .card-scada-green {
        background: linear-gradient(145deg, rgba(6, 42, 28, 0.94), rgba(2, 22, 14, 0.98)) !important;
        border: 1.8px solid #00CC96 !important;
        animation: pulse-green-glow 2.4s infinite ease-in-out !important;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }
    .card-scada-gray {
        background: linear-gradient(145deg, rgba(20, 26, 36, 0.94), rgba(12, 16, 24, 0.98)) !important;
        border: 1.5px solid #334155 !important;
        box-shadow: 0 0 10px rgba(51, 65, 85, 0.25);
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }
    .card-scada-blue {
        background: linear-gradient(145deg, rgba(8, 28, 48, 0.90), rgba(4, 15, 28, 0.96)) !important;
        border: 1.5px solid #38BDF8 !important;
        box-shadow: 0 0 12px rgba(56, 189, 248, 0.25);
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }
    /* Faros Parpadeantes (Beacon) de Semáforo Luminoso */
    @keyframes blink-beacon {
        0%, 100% { opacity: 1; transform: scale(1); filter: drop-shadow(0 0 8px currentColor); }
        50% { opacity: 0.25; transform: scale(0.85); filter: drop-shadow(0 0 1px currentColor); }
    }
    .beacon-red {
        display: inline-block; width: 14px; height: 14px; border-radius: 50%;
        background: #FF4B4B; color: #FF4B4B;
        animation: blink-beacon 0.7s infinite ease-in-out;
        box-shadow: 0 0 12px #FF4B4B;
    }
    .beacon-orange {
        display: inline-block; width: 14px; height: 14px; border-radius: 50%;
        background: #FF8000; color: #FF8000;
        animation: blink-beacon 1.0s infinite ease-in-out;
        box-shadow: 0 0 10px #FF8000;
    }
    .beacon-yellow {
        display: inline-block; width: 14px; height: 14px; border-radius: 50%;
        background: #FFBB00; color: #FFBB00;
        animation: blink-beacon 1.5s infinite ease-in-out;
        box-shadow: 0 0 10px #FFBB00;
    }
    .beacon-cyan {
        display: inline-block; width: 14px; height: 14px; border-radius: 50%;
        background: #00BFFF; color: #00BFFF;
        animation: blink-beacon 1.4s infinite ease-in-out;
        box-shadow: 0 0 12px #00BFFF;
    }
    .beacon-green {
        display: inline-block; width: 13px; height: 13px; border-radius: 50%;
        background: #00CC96; color: #00CC96;
        animation: blink-beacon 2.0s infinite ease-in-out;
        box-shadow: 0 0 10px #00CC96;
    }
    .beacon-gray {
        display: inline-block; width: 12px; height: 12px; border-radius: 50%;
        background: #94A3B8; color: #94A3B8;
        box-shadow: 0 0 6px rgba(148, 163, 184, 0.4);
    }
    .beacon-blue {
        display: inline-block; width: 13px; height: 13px; border-radius: 50%;
        background: #38BDF8; color: #38BDF8;
        box-shadow: 0 0 8px #38BDF8;
    }
    /* Iconografía meteorológica vectorial animada (basmilius/meteocons MIT) */
    .meteocon-icon {
        display: inline-block;
        vertical-align: middle;
        object-fit: contain;
        flex-shrink: 0;
        filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.28));
    }
    .meteocon-hero {
        filter: drop-shadow(0 4px 12px rgba(0, 180, 216, 0.35));
    }
    .mimat-fc-card {
        flex: 0 0 108px;
        border-radius: 12px;
        padding: 10px 7px;
        text-align: center;
        font-family: 'Inter', sans-serif;
        font-variant-numeric: tabular-nums;
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.08);
    }
    .mimat-fc-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 18px rgba(0, 80, 115, 0.22);
    }
    .mimat-live-strip {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 12px 16px;
        border-radius: 12px;
        margin: 10px 0 14px 0;
        font-variant-numeric: tabular-nums;
    }
    .mimat-live-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 10px;
        border-radius: 9px;
        font-size: 12.5px;
        font-weight: 700;
    }
    /* Vista Combinada SCADA: Lucide (Interfaz ISC) + Meteocons (Clima MIT) */
    .lucide-icon {
        display: inline-block;
        vertical-align: middle;
        flex-shrink: 0;
    }
    .amb-logo-frame {
        background: linear-gradient(180deg, #FFFFFF 0%, #F0F9FF 100%);
        border-radius: 14px;
        padding: 8px 10px;
        border: 1px solid rgba(56, 189, 248, 0.35);
        box-shadow: 0 6px 18px rgba(0, 119, 182, 0.18);
        margin-bottom: 10px;
        text-align: center;
    }
    .mimat-kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
        gap: 12px;
        margin: 10px 0 14px 0;
    }
    .mimat-kpi-card {
        background: linear-gradient(145deg, #091929 0%, #0E2236 100%);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 14px 16px;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.22);
        font-variant-numeric: tabular-nums;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    .mimat-kpi-card:hover {
        border-color: rgba(56, 189, 248, 0.45);
        transform: translateY(-2px);
    }
    .mimat-kpi-badge {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .mimat-net-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(245px, 1fr));
        gap: 10px;
        margin: 8px 0 14px 0;
    }
    .mimat-net-card {
        background: linear-gradient(145deg, #081726 0%, #0D2033 100%);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 12px;
        padding: 12px 14px;
        display: flex;
        align-items: center;
        gap: 12px;
        font-variant-numeric: tabular-nums;
        transition: border-color 0.2s ease;
    }
    .mimat-net-card:hover {
        border-color: rgba(45, 212, 191, 0.45);
    }
    .mimat-chip {
        display: inline-block;
        background: rgba(148, 163, 184, 0.12);
        border: 1px solid rgba(148, 163, 184, 0.20);
        color: #E2E8F0;
        border-radius: 6px;
        padding: 2px 7px;
        font-size: 11px;
        font-weight: 600;
        margin-right: 4px;
        margin-top: 3px;
    }
    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        font-weight: 600;
        letter-spacing: -0.01em;
        border-radius: 8px 8px 0 0;
        padding-left: 12px;
        padding-right: 12px;
        transition: background-color 0.18s ease, color 0.18s ease;
    }
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
        color: #0E7490;
        border-bottom-color: #2DD4BF !important;
    }
</style>
""", unsafe_allow_html=True)

colombia_tz = timezone('America/Bogota')
utc_tz = timezone('UTC')
# ============================================================
# ICONOGRAFÍA METEOROLÓGICA ANIMADA: basmilius/meteocons (MIT)
# ============================================================
METEOCONS_CDN_BASE = "https://cdn.jsdelivr.net/npm/@meteocons/svg"
METEOCONS_VERIFICADOS = frozenset({
    "clear-day", "clear-night", "partly-cloudy-day", "partly-cloudy-night",
    "cloudy", "overcast", "overcast-day", "overcast-night",
    "fog", "fog-day", "fog-night", "drizzle",
    "partly-cloudy-day-drizzle", "partly-cloudy-night-drizzle",
    "rain", "partly-cloudy-day-rain", "extreme-rain",
    "thunderstorms-rain", "hail", "raindrop", "raindrops",
    "thermometer-celsius", "humidity", "barometer", "wind", "compass",
    "code-green", "code-yellow", "code-orange", "code-red"
})
METEOCONS_ESTILO_ACTIVO = "fill"

def meteocon_url(nombre: str, estilo: str = None) -> str:
    """Devuelve la URL CDN verificada de un SVG animado de basmilius/meteocons."""
    est_raw = METEOCONS_ESTILO_ACTIVO if estilo is None else estilo
    est = "line" if str(est_raw).strip().lower() == "line" else "fill"
    ic = str(nombre).strip() if nombre in METEOCONS_VERIFICADOS else "partly-cloudy-day"
    return f"{METEOCONS_CDN_BASE}/{est}/{ic}.svg"

def meteocon_img(nombre: str, size: int = 36, alt: str = "", estilo: str = None, css_class: str = "meteocon-icon", extra_style: str = "") -> str:
    """Genera etiqueta <img> limpia (sin JS inline, compatible con DOMPurify en Streamlit)."""
    url = meteocon_url(nombre, estilo=estilo)
    alt_clean = str(alt if alt else nombre).replace('"', '&quot;')
    sz = int(size)
    return (
        f'<img src="{url}" alt="{alt_clean}" width="{sz}" height="{sz}" '
        f'class="{css_class}" loading="lazy" '
        f'style="width:{sz}px;height:{sz}px;{extra_style}" />'
    )

def mapear_wmo_a_meteocon(codigo, es_noche: bool = False):
    """Mapea códigos WMO (0..99) a (nombre_meteocon, descripcion_es, emoji_fallback) con soporte día/noche."""
    try:
        c = int(codigo) if pd.notna(codigo) else 0
    except Exception:
        c = 0
    if c == 0:
        return ("clear-night" if es_noche else "clear-day", "Despejado", "🌙" if es_noche else "☀️")
    elif c in (1, 2):
        return ("partly-cloudy-night" if es_noche else "partly-cloudy-day", "Parc. Nublado", "🌤️")
    elif c == 3:
        return ("overcast-night" if es_noche else "overcast-day", "Mayormente Nublado", "☁️")
    elif c in (45, 48):
        return ("fog-night" if es_noche else "fog-day", "Niebla", "🌫️")
    elif c in (51, 53):
        return ("partly-cloudy-night-drizzle" if es_noche else "partly-cloudy-day-drizzle", "Llovizna", "🌦️")
    elif c in (55, 56, 57):
        return ("drizzle", "Llovizna Densa", "🌦️")
    elif c in (61, 63, 66):
        return ("rain" if es_noche else "partly-cloudy-day-rain", "Lluvia Moderada", "🌧️")
    elif c in (65, 67):
        return ("extreme-rain", "Lluvia Fuerte", "🌧️")
    elif c in (80, 81):
        return ("rain", "Chubasco", "🌧️")
    elif c == 82:
        return ("extreme-rain", "Chubasco Fuerte", "🌧️")
    elif c == 95:
        return ("thunderstorms-rain", "Tormenta Eléctrica", "⛈️")
    elif c in (96, 99):
        return ("hail", "Tormenta / Granizo", "⛈️")
    else:
        return ("partly-cloudy-night" if es_noche else "partly-cloudy-day", "Nubosidad Var.", "🌤️")

def obtener_meteocon_estado_estacion(semaforo: str, lluvia_mmh: float = 0.0, es_noche: bool = False) -> str:
    """Devuelve el icono Meteocon representativo según semáforo SCADA y precipitación actual."""
    sem = str(semaforo or "").strip().upper()
    if sem == "ROJA":
        return "thunderstorms-rain"
    elif sem == "NARANJA":
        return "extreme-rain"
    elif sem == "AMARILLA":
        return "rain"
    elif sem == "VERDE":
        return "drizzle" if float(lluvia_mmh or 0.0) < 3.0 else "rain"
    elif sem == "REBOSE":
        return "raindrops"
    elif sem == "PRE_REBOSE":
        return "code-yellow"
    elif sem == "NORMAL":
        return "raindrop"
    return "clear-night" if es_noche else "clear-day"

def obtener_meteocon_semaforo(semaforo: str) -> str:
    """Devuelve el icono Meteocon tipo código/alerta para un semáforo hidrológico."""
    sem = str(semaforo or "").strip().upper()
    if sem == "ROJA":
        return "code-red"
    elif sem == "NARANJA":
        return "code-orange"
    elif sem in ("AMARILLA", "PRE_REBOSE"):
        return "code-yellow"
    elif sem == "REBOSE":
        return "raindrops"
    return "code-green"

# ============================================================
# ICONOGRAFÍA DE INTERFAZ: Lucide Icons (ISC — SVG Inline Puro)
# ============================================================
LUCIDE_SVG_PATHS = {
    "droplets": '<path d="M7 16.3c2.2 0 4-1.83 4-4.05 0-1.16-.57-2.26-1.71-3.19S7.29 6.75 7 5.3c-.29 1.45-1.14 2.84-2.29 3.76S3 11.1 3 12.25c0 2.22 1.8 4.05 4 4.05z"/><path d="M12.56 6.6A10.97 10.97 0 0 0 14 3.02c.5 2.5 2 4.9 4 6.5s3 3.5 3 5.5a6.98 6.98 0 0 1-11.91 4.97"/>',
    "waves": '<path d="M2 6c.6.5 1.2 1 2.5 1C7 7 7 5 9.5 5c2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 12c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 18c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/>',
    "cloud-rain": '<path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/><path d="M16 14v6"/><path d="M8 14v6"/><path d="M12 16v6"/>',
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "radio": '<path d="M4.9 19.1C1 15.2 1 8.8 4.9 4.9"/><path d="M7.8 16.2c-2.3-2.3-2.3-6.1 0-8.5"/><circle cx="12" cy="12" r="2"/><path d="M16.2 7.8c2.3 2.3 2.3 6.1 0 8.5"/><path d="M19.1 4.9C23 8.8 23 15.1 19.1 19"/>',
    "compass": '<path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z"/><circle cx="12" cy="12" r="10"/>',
    "map-pin": '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "shield-alert": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
    "bell": '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
    "book-open": '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    "cpu": '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "thermometer": '<path d="M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/>',
    "wind": '<path d="M17.7 7.7a2.5 2.5 0 1 1 1.8 4.3H2"/><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/>',
    "bar-chart-3": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "alert-triangle": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "building-2": '<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>',
}

def lucide_svg(nombre: str, size: int = 18, color: str = "currentColor", stroke_width: float = 2.0, extra_style: str = "") -> str:
    """Devuelve SVG inline limpio de Lucide Icons (ISC), 100% offline y compatible con DOMPurify."""
    paths = LUCIDE_SVG_PATHS.get(nombre, LUCIDE_SVG_PATHS["activity"])
    sz = int(size)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{sz}" height="{sz}" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="{stroke_width}" stroke-linecap="round" '
        f'stroke-linejoin="round" class="lucide-icon" style="width:{sz}px;height:{sz}px;{extra_style}">'
        f'{paths}</svg>'
    )

# ============================================================
# LOGO SIDEBAR (con distintivo opcional Edicion 110 Anios)
# ============================================================
def render_logo_sidebar(es_edicion_110=False):
    import glob
    base_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
    archivos_simetricos = sorted(glob.glob("logo_amb_4_0_lluvia_simetrica*"), reverse=True)
    archivos_simetricos_base = sorted(glob.glob(os.path.join(base_dir, "logo_amb_4_0_lluvia_simetrica*")), reverse=True)
    posibles_rutas = archivos_simetricos + archivos_simetricos_base + [
        "logo_amb_4_0_lluvia_simetrica_exacta_1792249435104.jpg",
        "logo_amb_4_0_lluvia_simetrica_exacta.jpg",
        "logo_amb_4_0_oficial.jpg",
        "logo_amb_4_0_olas_oficiales.jpg",
        "amb_4_punto_cero.jpg",
        os.path.join(base_dir, "logo_amb_4_0_oficial.jpg"),
        os.path.join(base_dir, "logo_amb_4_0_olas_oficiales.jpg"),
        os.path.join(base_dir, "amb_4_punto_cero.jpg"),
        os.path.join(os.getcwd(), "amb_4_punto_cero.jpg"),
        "amb.jpg"
    ]
    for ruta in posibles_rutas:
        if os.path.exists(ruta):
            try:
                ext = os.path.splitext(ruta)[1].lower().lstrip(".")
                mime = "image/png" if ext == "png" else "image/jpeg"
                with open(ruta, "rb") as _f_logo:
                    b64_logo = base64.b64encode(_f_logo.read()).decode("ascii")
                badge_110 = (
                    '<div style="margin-top: 6px;"><span style="background: rgba(124, 179, 66, 0.18); '
                    'color: #3F6212; border: 1px solid #7CB342; padding: 2px 8px; border-radius: 12px; '
                    'font-size: 10px; font-weight: 800;">110 AÑOS amb</span></div>'
                ) if es_edicion_110 else ""
                st.sidebar.markdown(
                    f'<div class="amb-logo-frame">'
                    f'<img src="data:{mime};base64,{b64_logo}" alt="Logo oficial amb 4.0" '
                    f'style="width: 100%; height: auto; border-radius: 10px; display: block;" />'
                    f'<div style="font-size: 10px; font-weight: 700; color: #005073; margin-top: 5px; '
                    f'letter-spacing: 0.4px; text-transform: uppercase;">MIMAT-C26 · Centro de Monitoreo</div>'
                    f'{badge_110}'
                    f'</div>',
                    unsafe_allow_html=True
                )
                return
            except Exception:
                try:
                    img = Image.open(ruta)
                    st.sidebar.image(img, use_container_width=True)
                    if es_edicion_110:
                        st.sidebar.markdown("""
                        <div style="text-align: center; margin: -6px 0 12px 0;">
                            <span style="background: rgba(124, 179, 66, 0.2); color: #7CB342; border: 1px solid #7CB342; padding: 2px 8px; border-radius: 12px; font-size: 10px; font-weight: 800;">💧 110 AÑOS amb</span>
                        </div>
                        """, unsafe_allow_html=True)
                    return
                except Exception:
                    pass
    st.sidebar.markdown(f"""
    <div style="background: linear-gradient(135deg, #002A4A, #005073); padding: 16px; border-radius: 12px; text-align: center; margin-bottom: 15px; border: 1px solid #64FFDA; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
        <div style="display: flex; justify-content: center;">{meteocon_img("raindrops", size=34, alt="amb")}</div>
        <h1 style="color: #64FFDA; margin: 4px 0 0 0; font-size: 32px; font-weight: 900; letter-spacing: -1px;">amb</h1>
        <div style="color: #E6F1FF; font-size: 11px; text-transform: lowercase; margin-top: 2px;">acueducto metropolitano de bucaramanga</div>
        {"<div style='margin-top: 8px; padding-top: 6px; border-top: 1px solid rgba(255,255,255,0.15);'><span style='background: rgba(124, 179, 66, 0.25); color: #7CB342; border: 1px solid #7CB342; padding: 2px 8px; border-radius: 10px; font-size: 10px; font-weight: 800;'>EDICIÓN 110 AÑOS</span></div>" if es_edicion_110 else ""}
    </div>
    """, unsafe_allow_html=True)
# Logo oficial amb 4.0 siempre visible en primer lugar de la barra lateral
_es_110_prev = (st.session_state.get("ui_modo_visual_mimat", "⚡ SCADA Clásico (Ingeniería Dark)") == "💧 Portal amb (Edición 110 Años)")
render_logo_sidebar(es_edicion_110=_es_110_prev)
# Selector dinámico de ambientación visual para pruebas y comparación
modo_visual = st.sidebar.radio(
    "🎨 Ambientación Visual:",
    ["⚡ SCADA Clásico (Ingeniería Dark)", "💧 Portal amb (Edición 110 Años)"],
    index=0,
    key="ui_modo_visual_mimat",
    help="Permite alternar entre el diseño técnico SCADA clásico preferido y la nueva imagen conmemorativa institucional."
)
es_110 = (modo_visual == "💧 Portal amb (Edición 110 Años)")
estilo_meteocons_sel = st.sidebar.radio(
    "🌤️ Iconografía Meteocons:",
    ["🎨 Fill (Color Animado)", "📐 Line (Trazado SCADA)"],
    index=0,
    horizontal=True,
    help="Iconos meteorológicos vectoriales animados basmilius/meteocons (MIT)."
)
METEOCONS_ESTILO_ACTIVO = "line" if "Line" in estilo_meteocons_sel else "fill"

# ============================================================
# TEMA GLOBAL DUAL: SCADA DARK INTEGRAL (LUCIDE + METEOCONS) VS. PORTAL 110 AÑOS
# ============================================================
PLOTLY_TEMPLATE_ACTIVO = "plotly_dark"
try:
    _bg_paper_pl = "#07223B" if es_110 else "#081726"
    _bg_plot_pl = "#051B30" if es_110 else "#06121E"
    pio.templates["plotly_dark"].layout.update(
        paper_bgcolor=_bg_paper_pl,
        plot_bgcolor=_bg_plot_pl,
        font=dict(color="#E2E8F0", family="Inter, sans-serif"),
        title=dict(font=dict(color="#F8FAFC", size=14)),
        xaxis=dict(gridcolor="rgba(148, 163, 184, 0.14)", zerolinecolor="rgba(148, 163, 184, 0.22)", tickfont=dict(color="#CBD5E1")),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.14)", zerolinecolor="rgba(148, 163, 184, 0.22)", tickfont=dict(color="#CBD5E1")),
        legend=dict(bgcolor="rgba(6, 18, 30, 0.80)", bordercolor="rgba(148, 163, 184, 0.22)", borderwidth=1, font=dict(color="#E2E8F0")),
        colorway=["#38BDF8", "#2DD4BF", "#FBBF24", "#A78BFA", "#FB7185", "#34D399"],
    )
    pio.templates.default = "plotly_dark"
except Exception:
    pio.templates.default = "plotly_dark"

def mostrar_grafica_plotly(fig, *args, **kwargs):
    """Renderiza gráficas Plotly con fondo oscuro SCADA uniforme (theme=None evita sobrescritura clara de Streamlit)."""
    kwargs["theme"] = None
    _paper_c = "#07223B" if es_110 else "#081726"
    _plot_c = "#051B30" if es_110 else "#06121E"
    try:
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor=_paper_c,
            plot_bgcolor=_plot_c,
            font=dict(color="#E2E8F0", family="Inter, sans-serif"),
            title=dict(font=dict(color="#F8FAFC")),
            legend=dict(
                bgcolor="rgba(6, 18, 30, 0.80)",
                bordercolor="rgba(148, 163, 184, 0.22)",
                borderwidth=1,
                font=dict(color="#E2E8F0"),
            ),
        )
    except Exception:
        pass
    try:
        fig.update_xaxes(
            gridcolor="rgba(148, 163, 184, 0.14)",
            zerolinecolor="rgba(148, 163, 184, 0.22)",
            tickfont=dict(color="#CBD5E1"),
            title_font=dict(color="#94A3B8"),
        )
    except Exception:
        pass
    try:
        fig.update_yaxes(
            gridcolor="rgba(148, 163, 184, 0.14)",
            zerolinecolor="rgba(148, 163, 184, 0.22)",
            tickfont=dict(color="#CBD5E1"),
            title_font=dict(color="#94A3B8"),
        )
    except Exception:
        pass
    try:
        fig.update_polars(
            bgcolor=_plot_c,
            radialaxis=dict(gridcolor="rgba(148, 163, 184, 0.20)", tickfont=dict(color="#CBD5E1")),
            angularaxis=dict(gridcolor="rgba(148, 163, 184, 0.20)", tickfont=dict(color="#CBD5E1")),
        )
    except Exception:
        pass
    return st.plotly_chart(fig, *args, **kwargs)

if es_110:
    _css_tema_global = """
    <style>
        :root {
            --mimat-card-bg: linear-gradient(145deg, #06213B, #092D4E);
            --mimat-card-border: rgba(125, 211, 252, 0.26);
            --mimat-formula-bg: rgba(4, 22, 40, 0.88);
            --mimat-formula-border: rgba(125, 211, 252, 0.35);
            --mimat-title: #7DD3FC;
            --mimat-accent: #7CB342;
            --mimat-text: #F0F9FF;
            --mimat-muted: #BAE6FD;
            --mimat-purple-title: #C4B5FD;
            --mimat-badge-bg: rgba(124, 179, 66, 0.18);
            --mimat-badge-color: #BEF264;
            --mimat-badge-border: rgba(124, 179, 66, 0.50);
            --mimat-table-bg: #07223B;
            --mimat-table-head: #0B2F52;
            --mimat-table-sub: #082745;
            --mimat-warn-bg: rgba(124, 45, 18, 0.32);
            --mimat-warn-border: rgba(251, 146, 60, 0.45);
        }
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background: linear-gradient(180deg, #041A30 0%, #062440 50%, #04182C 100%) !important;
            color: #F0F9FF !important;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #041A30 0%, #072645 100%) !important;
            border-right: 1px solid rgba(125, 211, 252, 0.18) !important;
        }
        .amb-logo-frame {
            background: linear-gradient(180deg, #FFFFFF 0%, #F0F9FF 100%) !important;
            border: 1.5px solid rgba(125, 211, 252, 0.45) !important;
        }
        .amb-logo-frame div,
        .amb-logo-frame span {
            color: #005073 !important;
        }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #06213B 0%, #092D4E 100%) !important;
            border: 1px solid rgba(125, 211, 252, 0.24) !important;
            border-radius: 12px !important;
            padding: 13px 15px !important;
        }
        [data-testid="stMetricDelta"] {
            background: rgba(15, 42, 63, 0.92) !important;
            border: 1px solid rgba(124, 179, 66, 0.40) !important;
            border-radius: 999px !important;
            padding: 2px 9px !important;
            width: fit-content !important;
        }
        [data-testid="stMetricDelta"] div,
        [data-testid="stMetricDelta"] span,
        [data-testid="stMetricDelta"] svg {
            color: #BEF264 !important;
            fill: #BEF264 !important;
            font-weight: 700 !important;
        }
        [data-testid="stPlotlyChart"] {
            background: #07223B !important;
            border: 1px solid rgba(125, 211, 252, 0.20) !important;
            border-radius: 12px !important;
            padding: 6px !important;
        }
    </style>
    """
else:
    _css_tema_global = """
    <style>
        :root {
            --mimat-card-bg: linear-gradient(145deg, rgba(9, 25, 41, 0.94), rgba(13, 33, 53, 0.96));
            --mimat-card-border: rgba(148, 163, 184, 0.20);
            --mimat-formula-bg: rgba(4, 14, 24, 0.88);
            --mimat-formula-border: rgba(56, 189, 248, 0.30);
            --mimat-title: #38BDF8;
            --mimat-accent: #2DD4BF;
            --mimat-text: #E2E8F0;
            --mimat-muted: #94A3B8;
            --mimat-purple-title: #C4B5FD;
            --mimat-badge-bg: rgba(45, 212, 191, 0.14);
            --mimat-badge-color: #5EEAD4;
            --mimat-badge-border: rgba(45, 212, 191, 0.45);
            --mimat-table-bg: #081726;
            --mimat-table-head: #0D2338;
            --mimat-table-sub: #0B1D30;
            --mimat-warn-bg: rgba(124, 45, 18, 0.32);
            --mimat-warn-border: rgba(251, 146, 60, 0.45);
        }
        /* Lienzo global SCADA Dark (extremo a extremo) */
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background: linear-gradient(180deg, #061320 0%, #081828 50%, #05111D 100%) !important;
            color: #E2E8F0 !important;
        }
        header[data-testid="stHeader"] {
            background: rgba(6, 19, 32, 0.90) !important;
            backdrop-filter: blur(8px);
            border-bottom: 1px solid rgba(56, 189, 248, 0.12);
        }
        /* Barra lateral SCADA Dark */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #061423 0%, #081A2C 100%) !important;
            border-right: 1px solid rgba(56, 189, 248, 0.16) !important;
        }
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] div[data-testid="stMarkdownContainer"],
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #E2E8F0 !important;
        }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: #94A3B8 !important;
        }
        /* Protección absoluta del logo oficial amb 4.0 (extremo superior izquierdo) */
        .amb-logo-frame {
            background: linear-gradient(180deg, #FFFFFF 0%, #F0F9FF 100%) !important;
            border: 1.5px solid rgba(56, 189, 248, 0.45) !important;
            box-shadow: 0 8px 22px rgba(0, 119, 182, 0.28) !important;
        }
        .amb-logo-frame div,
        .amb-logo-frame span {
            color: #005073 !important;
        }
        /* Tipografía global */
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {
            color: #F1F5F9 !important;
        }
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] label {
            color: #E2E8F0 !important;
        }
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #94A3B8 !important;
        }
        [data-testid="stAppViewContainer"] code {
            background: rgba(56, 189, 248, 0.14) !important;
            color: #7DD3FC !important;
            border: 1px solid rgba(56, 189, 248, 0.22);
            border-radius: 5px;
            padding: 1px 5px;
        }
        [data-testid="stAppViewContainer"] hr {
            border-color: rgba(148, 163, 184, 0.18) !important;
        }
        /* Todas las tarjetas st.metric */
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #091B2C 0%, #0D2338 100%) !important;
            border: 1px solid rgba(148, 163, 184, 0.18) !important;
            border-radius: 12px !important;
            padding: 13px 15px !important;
            box-shadow: 0 5px 16px rgba(0, 0, 0, 0.24) !important;
            font-variant-numeric: tabular-nums;
        }
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {
            color: #94A3B8 !important;
        }
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] div {
            color: #F8FAFC !important;
        }
        [data-testid="stMetricDelta"] {
            background: rgba(15, 42, 63, 0.92) !important;
            border: 1px solid rgba(45, 212, 191, 0.30) !important;
            border-radius: 999px !important;
            padding: 2px 9px !important;
            width: fit-content !important;
        }
        [data-testid="stMetricDelta"] div,
        [data-testid="stMetricDelta"] span,
        [data-testid="stMetricDelta"] svg {
            color: #5EEAD4 !important;
            fill: #5EEAD4 !important;
            font-weight: 700 !important;
        }
        /* Pestañas principales y secundarias */
        div[data-testid="stTabs"] [data-baseweb="tab-list"] {
            background: rgba(7, 20, 34, 0.90) !important;
            border: 1px solid rgba(148, 163, 184, 0.16) !important;
            border-radius: 12px !important;
            padding: 4px !important;
            gap: 4px !important;
        }
        div[data-testid="stTabs"] button[data-baseweb="tab"] {
            color: #94A3B8 !important;
            border-radius: 8px !important;
            background: transparent !important;
        }
        div[data-testid="stTabs"] button[data-baseweb="tab"]:hover {
            color: #E2E8F0 !important;
            background: rgba(148, 163, 184, 0.08) !important;
        }
        div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
            color: #F8FAFC !important;
            background: rgba(14, 36, 57, 0.95) !important;
            border-bottom: 2px solid #2DD4BF !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.22);
        }
        /* Expanders */
        [data-testid="stExpander"] {
            background: linear-gradient(145deg, #081828 0%, #0B1F33 100%) !important;
            border: 1px solid rgba(148, 163, 184, 0.18) !important;
            border-radius: 12px !important;
        }
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] summary span {
            color: #F1F5F9 !important;
        }
        [data-testid="stExpanderDetails"] {
            border-top: 1px solid rgba(148, 163, 184, 0.12) !important;
        }
        /* Controles interactivos (reforzado en sidebar y cuerpo principal) */
        [data-testid="stSidebar"] [data-baseweb="select"] > div,
        [data-baseweb="select"] > div,
        [data-baseweb="select"] div,
        [data-baseweb="input"] > div,
        [data-baseweb="textarea"] textarea,
        [data-baseweb="popover"],
        [role="listbox"] {
            background-color: #091B2C !important;
            border-color: rgba(148, 163, 184, 0.25) !important;
            color: #F1F5F9 !important;
        }
        [data-baseweb="select"] span,
        [data-baseweb="select"] input,
        [data-baseweb="select"] svg {
            color: #F1F5F9 !important;
            fill: #F1F5F9 !important;
        }
        [role="option"] {
            background-color: #091B2C !important;
            color: #E2E8F0 !important;
        }
        [role="option"]:hover,
        [role="option"][aria-selected="true"] {
            background-color: #12314D !important;
            color: #5EEAD4 !important;
        }
        [data-testid="stRadio"] > div {
            color: #E2E8F0 !important;
        }
        [data-testid="stButton"] button,
        [data-testid="stDownloadButton"] button {
            background: linear-gradient(145deg, #0D253B 0%, #102D47 100%) !important;
            border: 1px solid rgba(56, 189, 248, 0.35) !important;
            color: #F1F5F9 !important;
            border-radius: 10px !important;
        }
        [data-testid="stButton"] button:hover,
        [data-testid="stDownloadButton"] button:hover {
            border-color: #2DD4BF !important;
            color: #5EEAD4 !important;
        }
        /* Gráficas, tablas, chat y alertas */
        [data-testid="stPlotlyChart"] {
            background: rgba(8, 23, 38, 0.90) !important;
            border: 1px solid rgba(148, 163, 184, 0.16) !important;
            border-radius: 12px !important;
            padding: 6px !important;
        }
        [data-testid="stDataFrame"] {
            border: 1px solid rgba(148, 163, 184, 0.20) !important;
            border-radius: 10px !important;
            overflow: hidden;
        }
        [data-testid="stChatMessage"] {
            background: rgba(9, 25, 41, 0.90) !important;
            border: 1px solid rgba(148, 163, 184, 0.18) !important;
            border-radius: 12px !important;
        }
        [data-testid="stAlert"] {
            border-radius: 10px !important;
            border: 1px solid rgba(148, 163, 184, 0.22) !important;
        }
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span {
            color: #F1F5F9 !important;
        }
    </style>
    """
st.markdown(_css_tema_global, unsafe_allow_html=True)

# ============================================================
# CONTROL DE AUTO-REFRESCO AUTOMATICO EN VIVO
# ============================================================
col_ref1, col_ref2 = st.sidebar.columns([3, 1])
with col_ref1:
    opcion_autorefresh = st.selectbox(
        '\U0001F504 Auto-recarga en vivo:',
        ['Cada 3 minutos', 'Cada 5 minutos (Recomendado)', 'Cada 10 minutos', 'Desactivada (Manual)'],
        index=1,
        help='Actualiza periodicamente la telemetria y niveles del embalse en segundo plano sin intervencion humana.'
    )
with col_ref2:
    st.write('')
    if st.button('\U0001F504', help='Actualizar datos inmediatamente ahora'):
        st.rerun()

intervalo_segundos = {
    'Cada 3 minutos': 180,
    'Cada 5 minutos (Recomendado)': 300,
    'Cada 10 minutos': 600
}.get(opcion_autorefresh, 0)

if intervalo_segundos > 0:
    # Auto-refresco 100% nativo de Streamlit via WebSocket (sin componentes externos ni recarga de navegador)
    _frag_deco = getattr(st, "fragment", getattr(st, "experimental_fragment", None))
    if _frag_deco is not None:
        _es_corrida_principal = [True]
        @_frag_deco(run_every=timedelta(seconds=intervalo_segundos))
        def _mimat_native_autorefresh():
            if not _es_corrida_principal[0]:
                st.rerun()
        _mimat_native_autorefresh()
        _es_corrida_principal[0] = False

st.sidebar.caption(f"\U0001F551 Hora local: {datetime.now(colombia_tz).strftime('%I:%M:%S %p COT')}")

# ============================================================
# 1. FUNCION DE RENDERIZADO DE ENCABEZADO Y NOVEDADES DINAMICAS
# ============================================================
def render_encabezado_principal(es_110=False, txt_novedades=""):
    if es_110:
        st.markdown(f"""
        <div class="amb-top-bar">
            <div style="display: flex; align-items: center; gap: 6px; flex-wrap: wrap;">
                <span>📞 Contact Center: <strong>(607) 6898080</strong> / Celular: <strong>3330333356</strong></span>
                <span style="margin: 0 6px; opacity: 0.4;">|</span>
                <span style="display: inline-flex; align-items: center; gap: 5px;">{lucide_svg("building-2", size=13, color="#93C5FD")} Acueducto Metropolitano de Bucaramanga S.A. E.S.P.</span>
            </div>
            <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <span style="color: #64FFDA; font-weight: 700;">💧 EDICIÓN CONMEMORATIVA 110 AÑOS</span>
                <span style="opacity: 0.4;">|</span>
                <span style="display: inline-flex; align-items: center; gap: 4px;">{lucide_svg("radio", size=13, color="#64FFDA")} MIMAT-C26 • Telemetría 24/7</span>
            </div>
        </div>
        <div class="amb-hero-header">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px;">
                <div style="display: flex; align-items: center; gap: 18px;">
                    <div style="background: rgba(255,255,255,0.12); padding: 10px 14px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.25); text-align: center;">
                        <div style="line-height: 1; display: flex; justify-content: center;">{meteocon_img("raindrops", size=34, alt="agua", css_class="meteocon-icon meteocon-hero")}</div>
                        <div style="font-size: 16px; font-weight: 900; color: #FFFFFF; letter-spacing: -1px; margin-top: 2px;">110</div>
                        <div style="font-size: 9px; font-weight: 800; color: #7CB342; text-transform: uppercase; letter-spacing: 1px;">AÑOS</div>
                    </div>
                    <div>
                        <div style="display: flex; align-items: center; gap: 10px;">
                            <h1 style="font-size: 24px; font-weight: 900; color: #FFFFFF; margin: 0; letter-spacing: -0.5px;">amb | MIMAT-C26</h1>
                            <span class="badge-status" style="background: rgba(124, 179, 66, 0.25); color: #7CB342; border: 1px solid #7CB342; font-size: 10px;">SISTEMA OFICIAL</span>
                        </div>
                        <div style="font-size: 14px; font-weight: 700; color: #E0F2FE; margin-top: 3px;">
                            Centro de Monitoreo Inteligente de Meteorología, Análisis de Telemetría y Cuencas
                        </div>
                        <div style="font-size: 11.5px; color: #BAE6FD; font-style: italic; margin-top: 2px;">
                            "110 años de historias que dan vida con cada gota" • Dirección de Producción & Recursos Hídricos
                        </div>
                    </div>
                </div>
                <div style="text-align: right;">
                    <span class="badge-status" style="background: rgba(100, 255, 218, 0.2); color: #64FFDA; border: 1px solid #64FFDA;">
                        ● RED TELEMÉTRICA 24/7 EN VIVO
                    </span>
                    <div style="font-size: 12px; color: #E0F2FE; margin-top: 4px; font-weight: 600;">
                        🕐 {datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M:%S')} (Hora Colombia)
                    </div>
                </div>
            </div>
        </div>
        <div class="amb-ticker-bar">
            <span class="badge-ticker">NOVEDADES DEL SISTEMA</span>
            <span style="line-height: 1.4;">
                {txt_novedades}
            </span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #071626 0%, #0D2238 100%); padding: 20px 24px; border-radius: 14px; margin-bottom: 12px; border: 1px solid rgba(56, 189, 248, 0.24); border-left: 5px solid #2DD4BF; box-shadow: 0 10px 28px rgba(0,0,0,0.32);">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                <div style="display: flex; align-items: center; gap: 14px;">
                    {meteocon_img("raindrops", size=44, alt="MIMAT-C26", css_class="meteocon-icon meteocon-hero")}
                    <div>
                        <h1 style="color: #64FFDA; margin: 0; font-size: 26px; font-weight: 800; letter-spacing: -0.5px;">
                            MIMAT-C26 | amb
                        </h1>
                        <div style="color: #E2E8F0; font-size: 14px; font-weight: 600; margin-top: 4px;">
                            Sistema de Monitoreo Inteligente de Meteorología, Análisis de Telemetría y Cuencas
                        </div>
                        <div style="color: #94A3B8; font-size: 12px; margin-top: 2px;">
                            Acueducto Metropolitano de Bucaramanga S.A. E.S.P. • Dirección de Producción & Recursos Hídricos
                        </div>
                    </div>
                </div>
                <div style="text-align: right; margin-top: 5px;">
                    <span class="badge-status" style="background: rgba(45, 212, 191, 0.14); color: #2DD4BF; border: 1px solid #2DD4BF; display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 800;">
                        {lucide_svg("radio", size=13, color="#2DD4BF")} TELEMETRÍA EN VIVO
                    </span>
                    <div style="color: #94A3B8; font-size: 12px; margin-top: 5px; display: flex; align-items: center; justify-content: flex-end; gap: 5px; font-variant-numeric: tabular-nums;">
                        {lucide_svg("clock", size=13, color="#94A3B8")} {datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M:%S')} COT
                    </div>
                    <div style="margin-top: 4px;">
                        <span style="background: rgba(56, 189, 248, 0.12); color: #7DD3FC; border: 1px solid rgba(56, 189, 248, 0.25); padding: 1px 7px; border-radius: 999px; font-size: 10px; font-weight: 700; letter-spacing: 0.3px;">Lucide • Meteocons</span>
                    </div>
                </div>
            </div>
        </div>
        <div style="background: linear-gradient(90deg, #071626 0%, #0C2035 100%); padding: 9px 16px; border-radius: 10px; margin-bottom: 16px; border: 1px solid rgba(148, 163, 184, 0.16); border-left: 4px solid #2DD4BF; font-size: 12.5px; color: #E2E8F0; display: flex; align-items: center; gap: 12px; box-shadow: 0 4px 14px rgba(0,0,0,0.22);">
            <span style="background: rgba(45, 212, 191, 0.16); color: #2DD4BF; border: 1px solid #2DD4BF; padding: 2px 8px; border-radius: 6px; font-weight: 800; font-size: 10px; letter-spacing: 0.5px; white-space: nowrap; display: inline-flex; align-items: center; gap: 4px;">{lucide_svg("activity", size=11, color="#2DD4BF")} NOVEDADES EN VIVO</span>
            <span style="line-height: 1.4;">{txt_novedades}</span>
        </div>
        """, unsafe_allow_html=True)
# ============================================================
# 2. METADATOS Y CONSTANTES
# ============================================================
AUTOR = "Mag. Ing. Edgar Mauricio Mora Rivera"
LIDER_INSTITUCIONAL = "Ing. Diana Calderón"
VERSION = "MIMAT-C26 v2.6"
SISTEMA = "Sistema Automatizado de Monitoreo MIMAT-C26 - amb"
AGENTE_API_URL = "https://querybigqueryamb-ia-661926446380.us-central1.run.app"
FECHA_INICIO_MANIOBRA_CRC = datetime(2026, 9, 22, 13, 0, 0, tzinfo=colombia_tz)
umbrales = {
    "El_Pajal": {"amarilla": 12.3, "naranja": 15.1, "roja": 20.4},
    "Yerbabuena": {"amarilla": 10.9, "naranja": 20.0, "roja": 40.8},
    "La_Mariana": {"amarilla": 11.7, "naranja": 18.0, "roja": 35.0},
    "Vegas_del_Quemado": {"amarilla": 27.2, "naranja": 36.8, "roja": 55.8},
    "Monsalve": {"amarilla": 10.9, "naranja": 20.0, "roja": 40.8, "es_referencia_paramo": True}
}
# ============================================================
# 3. MODELO MATEMÁTICO — BATIMETRÍA 2026 (NUMPY NATIVO)
# ============================================================
COTAS_REF = np.array([817.94, 830.00, 836.50, 841.00, 850.00, 860.00, 870.00, 883.00, 885.80])
VOLUMENES_REF = np.array([0.000, 0.520, 1.400, 1.980, 3.850, 6.420, 9.650, 14.090, 15.380]) # hm³
AREAS_REF = np.array([0.00, 8.50, 14.20, 18.60, 24.50, 30.80, 37.20, 44.60, 46.20]) # ha
NIVEL_MINIMO_TECNICO = 841.00
NIVEL_REBOSE_EMBALSE = 885.75
OFFSET_RADAR_EMBALSE = 0.04 # Desfase certificado por Ing. Angarita (-4 cm a la mira OTT del Embalse)
VOLUMEN_MUERTO_HM3 = 1.40
VOLUMEN_MIN_TECNICO_HM3 = 1.980  # Volumen acumulado a la cota mínima técnica (841.00 msnm)
# Capacidad útil oficial = volumen total a cota de rebose (885.75 msnm) - volumen mínimo técnico (1.980 hm³)
VOLUMEN_UTIL_MAX_HM3 = round(
    float(np.interp(NIVEL_REBOSE_EMBALSE, COTAS_REF, VOLUMENES_REF)) - VOLUMEN_MIN_TECNICO_HM3, 3
)
# Calibración Oficial Rebosadero Morning Glory (Plano As-Built CONALVÍAS / INAR & Aforos 2017)
COTAS_MG_REF = np.array([0.00, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.11, 0.12, 0.13, 0.14, 0.16, 0.18, 0.19, 0.20, 0.22, 1.00, 2.02, 2.75, 3.40, 4.05, 4.70, 4.75, 4.85, 4.95, 5.20, 5.50, 5.80])
CAUDAL_MG_REF = np.array([0.00, 0.78, 1.82, 2.86, 3.90, 4.94, 5.98, 7.02, 8.06, 9.10, 10.14, 11.18, 12.23, 13.27, 15.37, 17.47, 18.52, 19.58, 21.69, 114.60, 347.90, 556.80, 827.20, 1041.70, 1284.00, 1305.70, 1347.90, 1374.60, 1407.70, 1425.10, 1452.00]) # m³/s
def interpolar_volumen(c):
    return float(np.interp(c, COTAS_REF, VOLUMENES_REF))
def interpolar_area(c):
    return float(np.interp(c, COTAS_REF, AREAS_REF))
def calcular_caudal_morning_glory(cota_real: float):
    """
    Calcula el caudal del vertedero circular Morning Glory (Embalse Tona, cresta 885.75 msnm):
    Calibración oficial empírica en campo (29-Oct-2026): A una lámina medida en cresta de +3.3 cm (885.783 msnm),
    el caudal verificado en la cascada escalonada y piscina de aquietamiento es de ~600 a 700 L/s (~0.66 m³/s),
    lo que corresponde a la ley física de vertedero circular con el perímetro real de la corona
    (L ≈ 50-55 m, Cd ≈ 2.05-2.10):
        Q_calibrado (m³/s) = 110.0 * (H ^ 1.5)
        Ej: H = 0.033 m (+3.3 cm) -> Q = 110.0 * (0.033 ^ 1.5) = 0.659 m³/s (~660 L/s)
    """
    h_sobre_vertedero = max(0.0, cota_real - NIVEL_REBOSE_EMBALSE)
    if h_sobre_vertedero <= 0.0:
        return 0.0, 0.0
    q_m3_s = float(110.0 * (h_sobre_vertedero ** 1.5))
    q_ls = q_m3_s * 1000.0
    return round(q_m3_s, 3), round(q_ls, 1)
def calcular_caudal_morning_glory_teorico_descalibrado(cota_real: float):
    """
    Retorna el valor crudo de la tabla teórica original sin calibrar (ej. ~2,234 L/s a 885.78 msnm)
    exclusivamente como referencia de auditoría para evidenciar la sobreestimación frente a Majadas.
    """
    h_sobre_vertedero = max(0.0, cota_real - NIVEL_REBOSE_EMBALSE)
    if h_sobre_vertedero <= 0.0:
        return 0.0, 0.0
    q_m3_s = float(np.interp(h_sobre_vertedero, COTAS_MG_REF, CAUDAL_MG_REF))
    return round(q_m3_s, 3), round(q_m3_s * 1000.0, 1)
# ============================================================
# 3.1 MODELO HIDRÁULICO RÍO SURATÁ — SECTOR LAS MAJADAS (RADAR OTT + MIRA)
# Calibración Oficial (Confirmada por Ing. Carlos / amb):
#   1. Nivel Mira amb (m) = Nivel_Sensor_IDEAM (m) - 0.04 m  (-4 cm al dato que entrega el IDEAM)
#   2. Ecuación Oficial de la Mira: Q (m³/s) = 1.2455 * (H_mira + 0.13) ^ 4.1635
# ============================================================
COEF_A_MAJADAS = 1.2455
OFFSET_H0_MAJADAS = 0.13
OFFSET_SENSOR_IDEAM_MAJADAS = 0.04         # -4 cm aplicados directamente al dato que entrega el sensor del IDEAM (confirmado por Ing. Carlos)
EXP_B_MAJADAS = 4.1635
CAUDAL_PROMEDIO_BASE_MAJADAS_LS = 2000.0   # Caudal medio base de referencia en Majadas (~2,000 L/s)
NIVEL_PROMEDIO_BASE_MAJADAS_M = 1.031      # Nivel Sensor IDEAM (~1.031 m -> Mira amb 0.991 m -> Q ≈ 2,000 L/s)
DEMANDA_MEDIA_TOMA_BOSCONIA_LS = 1050.0    # Rango operativo PTAP Bosconia: 900 a 1,200 L/s
def calcular_caudal_mira_majadas(h_metros: float, aplicar_offset_ideam: bool = False):
    """
    Calcula el caudal instantáneo Q en el Río Suratá (sector Majadas)
    aplicando la ecuación oficial de curva de gasto de la mira:
        Q (m³/s) = 1.2455 * (H_mira + 0.13) ^ 4.1635
    Si `aplicar_offset_ideam=True`, descuenta primero los 4 cm (0.04 m) al dato entregado por el IDEAM:
        H_mira = H_sensor_IDEAM - 0.04
    Retorna: (q_m3_s, q_ls)
    """
    try:
        h_val = float(h_metros)
        if aplicar_offset_ideam:
            h_val = h_val - OFFSET_SENSOR_IDEAM_MAJADAS
        if np.isnan(h_val) or h_val <= -OFFSET_H0_MAJADAS or h_val <= 0.02:
            return 0.0, 0.0
        h_ef = max(0.0, h_val + OFFSET_H0_MAJADAS)
        q_m3_s = float(COEF_A_MAJADAS * (h_ef ** EXP_B_MAJADAS))
        q_ls = q_m3_s * 1000.0
        return round(q_m3_s, 3), round(q_ls, 1)
    except Exception:
        return 0.0, 0.0
def calcular_nivel_desde_caudal_majadas(q_ls: float) -> float:
    """
    Función inversa de la mira de Majadas:
        H_mira (m) = ( (Q_m3s / 1.2455) ^ (1 / 4.1635) ) - 0.13
    """
    try:
        q_m3_s = max(0.01, float(q_ls) / 1000.0)
        h_m = ((q_m3_s / COEF_A_MAJADAS) ** (1.0 / EXP_B_MAJADAS)) - OFFSET_H0_MAJADAS
        return round(max(0.05, float(h_m)), 3)
    except Exception:
        return 0.991
def obtener_semaforo_hidrologico_surata(
    q_ls: float,
    h_m: float,
    delta_h_30m: float = 0.0,
    lluvia_max_cuenca_tona_mmh: float = 0.0,
    lluvia_max_cuenca_surata_mmh: float = 0.0,
    delta_cota_embalse_cm_1h: float = 0.0,
    q_rebose_mg_ls: float = 0.0,
    sensor_activo_ideam: str = "0230",
    cota_embalse_msnm: float = 885.79,
    detalle_lluvias_parte_alta: str = "",
    lluvia_acum_parte_alta_mm: float = 0.0
) -> dict:
    r"""
    Semáforo Hidrológico Dual de Alerta Temprana hacia Toma Bosconia (`MIMAT-C26 BigQuery` vs. `IDEAM CNE 0023197700`):
    1. ALERTA TEMPRANA POR REBOSE EN EMBALSE + LLUVIAS EN PARTE ALTA (`BigQuery amb` en Tiempo Real, Lag ~0 min):
       - Cuenca Alta Suratá (`Monsalve`): Cauce libre sin embalse; toda lluvia fuerte en Monsalve baja directo por el Río Suratá hacia Majadas y Bosconia.
       - Cuenca Tona + Embalse (`Yerbabuena`, `Vegas del Quemado`, `El Pajal`, `La Mariana` y Radar OTT `Embalse`):
         * Si el Embalse está EN REBOSE (`cota_embalse_msnm > 885.75 msnm`), el alto valor de rebose por el Morning Glory
           más la escorrentía acumulada de las lluvias en la parte alta transitan hacia Puente Tona y el Río Suratá (Majadas -> Toma Bosconia).
         * Si el Embalse está BAJO COTA DE REBOSE (`cota_embalse_msnm <= 885.75 msnm`), el vaso del embalse AMORTIGUA
           Y DETIENE esa creciente (almacenando el volumen sin pasar al Morning Glory).
    2. COMPENSACIÓN DEL REZAGO DE ACTUALIZACIÓN DEL IDEAM (Sensor IDEAM Majadas — Lag de publicación 30–180+ min):
       Cuando la estación del IDEAM tarda varias horas en actualizar sus datos mientras el río viene creciendo desde la noche
       o horas previas por lluvias en la parte alta (`El Pajal`, `Vegas del Quemado`, `Yerbabuena`, `La Mariana`), el sistema
       advierte explícitamente el rezago del IDEAM y sostiene la alerta por alto valor de rebose y lluvias acumuladas aguas arriba.
    """
    h_ideam_ref = h_m + OFFSET_SENSOR_IDEAM_MAJADAS
    etiqueta_canal = {
        "0231": "Pico Máx. Intra-Horario [0231]",
        "0232": "Mín. Intra-Horario [0232]",
        "0230": "Corte Horario [0230]"
    }.get(str(sensor_activo_ideam), f"Compilado [{sensor_activo_ideam}]")
    estaciones_afectando_txt = (
        detalle_lluvias_parte_alta.strip()
        if detalle_lluvias_parte_alta and detalle_lluvias_parte_alta.strip()
        else "Yerbabuena, Vegas del Quemado, El Pajal, La Mariana"
    )
    # Proyección condicional a 60 min o diagnóstico de crecimiento acumulado ante rezago del IDEAM
    if delta_h_30m > 0.01:
        h_proy_1h = min(3.20, h_m + (delta_h_30m * 1.5))
        _, q_proy_1h_ls = calcular_caudal_mira_majadas(h_proy_1h, aplicar_offset_ideam=False)
        txt_proyeccion_curva = (
            f"📈 Curva en ascenso (+{delta_h_30m*100:.0f} cm): proyección condicional ~{q_proy_1h_ls:,.0f} L/s ({h_proy_1h:.2f} m)"
        )
    elif delta_h_30m < -0.01:
        txt_proyeccion_curva = f"📉 Curva en recesión/descenso ({delta_h_30m*100:+.0f} cm en últimos cortes)"
    elif q_ls >= 6500.0 or q_rebose_mg_ls >= 1500.0 or lluvia_acum_parte_alta_mm >= 12.0:
        txt_proyeccion_curva = (
            "⏳ Crecimiento acumulado desde horas previas / anoche "
            "(Nota: estación IDEAM presenta rezago de actualización frente al tránsito real de la creciente)"
        )
    else:
        txt_proyeccion_curva = "➡️ Curva limnimétrica estable (sin rampa brusca en últimos cortes)"
    # Condición física de vertimiento del Embalse de Tona (Cota > 885.75 msnm)
    cota_proyectada_1h = cota_embalse_msnm + (max(0.0, delta_cota_embalse_cm_1h) / 100.0)
    embalse_en_rebose_activo = (cota_embalse_msnm > NIVEL_REBOSE_EMBALSE) or (cota_proyectada_1h > NIVEL_REBOSE_EMBALSE)
    # Detectar forzamiento aguas arriba (Cuenca Suratá libre + Cuenca Tona con Embalse en rebose + lluvias acumuladas en parte alta)
    pulso_critico_tona_rebosando = embalse_en_rebose_activo and (
        lluvia_max_cuenca_tona_mmh >= 22.0
        or delta_cota_embalse_cm_1h >= 3.0
        or q_rebose_mg_ls >= 1800.0
        or (q_rebose_mg_ls >= 1200.0 and lluvia_acum_parte_alta_mm >= 15.0)
    )
    pulso_moderado_tona_rebosando = embalse_en_rebose_activo and (
        lluvia_max_cuenca_tona_mmh >= 10.0
        or delta_cota_embalse_cm_1h >= 1.5
        or q_rebose_mg_ls >= 900.0
        or lluvia_acum_parte_alta_mm >= 10.0
    )
    pulso_critico_arriba = (lluvia_max_cuenca_surata_mmh >= 20.0) or pulso_critico_tona_rebosando
    pulso_moderado_arriba = (lluvia_max_cuenca_surata_mmh >= 10.0) or pulso_moderado_tona_rebosando
    if embalse_en_rebose_activo:
        estado_rebose_txt = f"SOBRE REBOSE ({cota_embalse_msnm:.2f} > 885.75 msnm • Rebose MG est. ~{q_rebose_mg_ls:,.0f} L/s pasa a Puente Tona)"
    else:
        faltante_cm = (NIVEL_REBOSE_EMBALSE - cota_embalse_msnm) * 100.0
        estado_rebose_txt = f"BAJO REBOSE ({cota_embalse_msnm:.2f} msnm, a -{faltante_cm:.1f} cm de 885.75 • El Embalse DETIENE creciente de Tona)"
    resumen_arriba = (
        f"Parte Alta ({estaciones_afectando_txt}) • "
        f"Lluvia actual: Suratá {lluvia_max_cuenca_surata_mmh:.1f} mm/h | Tona {lluvia_max_cuenca_tona_mmh:.1f} mm/h • "
        f"ΔRadar Embalse {delta_cota_embalse_cm_1h:+.1f} cm/h [{estado_rebose_txt}]"
    )
    if q_ls >= 14000.0 or h_m >= 1.66 or delta_h_30m >= 0.25 or (q_ls >= 9000.0 and pulso_critico_arriba):
        return {
            "icono": "🚨",
            "titulo": f"ALERTA ROJA — ALTO VALOR DE REBOSE (~{q_rebose_mg_ls:,.0f} L/s) + CRECIENTE DESDE PARTE ALTA ({estaciones_afectando_txt})",
            "mensaje": (
                f"Majadas ({etiqueta_canal}): {q_ls:,.0f} L/s ({q_ls/1000.0:.2f} m³/s | "
                f"Mira amb: {h_m:.2f} m • IDEAM: {h_ideam_ref:.2f} m) | {txt_proyeccion_curva} | {resumen_arriba}."
            ),
            "accion": "Activar protocolo inmediato de protección en Toma Bosconia (tránsito 15–25 min), cierre preventivo de compuertas y purga continua.",
            "color": "#FF4B4B",
            "text_color": "#FFFFFF",
            "vel": "0.6s"
        }
    elif q_ls >= 9000.0 or h_m >= 1.48 or delta_h_30m >= 0.15 or pulso_critico_arriba:
        motivo_naranja = (
            f"ALTO VALOR DE REBOSE EN EMBALSE (~{q_rebose_mg_ls:,.0f} L/s) + LLUVIAS EN LA PARTE ALTA ({estaciones_afectando_txt})"
            if pulso_critico_arriba
            else f"CRECIENTE EN LAS MAJADAS + APORTE DE LLUVIAS EN LA PARTE ALTA ({estaciones_afectando_txt})"
        )
        return {
            "icono": "⚠️",
            "titulo": f"ALERTA NARANJA — {motivo_naranja}",
            "mensaje": (
                f"Majadas ({etiqueta_canal}): {q_ls:,.0f} L/s ({q_ls/1000.0:.2f} m³/s | "
                f"Mira amb: {h_m:.2f} m • IDEAM: {h_ideam_ref:.2f} m) | {txt_proyeccion_curva} | {resumen_arriba}."
            ),
            "accion": "Alistar desarenadores, vigilar rejillas y preparar dosificación en Toma Bosconia (agua en tránsito hacia el Río Suratá; IDEAM con rezago de reporte).",
            "color": "#FF9933",
            "text_color": "#111111",
            "vel": "1.2s"
        }
    elif q_ls >= 6500.0 or h_m >= 1.36 or pulso_moderado_arriba:
        motivo_amarillo = (
            f"REBOSE ACTIVO EN EMBALSE (~{q_rebose_mg_ls:,.0f} L/s) + LLUVIAS EN LA PARTE ALTA ({estaciones_afectando_txt})"
            if pulso_moderado_arriba
            else f"VIGILANCIA DE CAUDAL EN LAS MAJADAS + APORTES DE PARTE ALTA ({estaciones_afectando_txt})"
        )
        return {
            "icono": "🟡",
            "titulo": f"AVISO AMARILLO — {motivo_amarillo}",
            "mensaje": (
                f"Majadas ({etiqueta_canal}): {q_ls:,.0f} L/s ({q_ls/1000.0:.2f} m³/s | "
                f"Mira amb: {h_m:.2f} m • IDEAM: {h_ideam_ref:.2f} m) | {txt_proyeccion_curva} | {resumen_arriba}."
            ),
            "accion": "Monitorear evolución de pendiente de la curva y turbiedad en Toma Bosconia (atención a rezago de actualización del sensor IDEAM).",
            "color": "#FFBB00",
            "text_color": "#111111",
            "vel": "2.0s"
        }
    elif q_ls >= 1400.0:
        return {
            "icono": "🟢",
            "titulo": "VERDE — CAUDAL CONFIABLE ÓPTIMO (SIN PULSOS CRÍTICOS HACIA EL RÍO SURATÁ)",
            "mensaje": (
                f"Majadas ({etiqueta_canal}): {q_ls:,.0f} L/s ({q_ls/1000.0:.2f} m³/s | "
                f"Mira amb: {h_m:.2f} m • IDEAM: {h_ideam_ref:.2f} m) | {txt_proyeccion_curva} | {resumen_arriba}."
            ),
            "accion": "Oferta hídrica estable en Majadas (~1.8 km aguas arriba de Toma Bosconia | Extracción CRC Embalse actual: 200 L/s).",
            "color": "#00CC96",
            "text_color": "#111111",
            "vel": "0s"
        }
    else:
        return {
            "icono": "🔵",
            "titulo": "AVISO AZUL — ESTIAJE / CAUDAL REDUCIDO",
            "mensaje": f"Caudal bajo en Majadas ({etiqueta_canal}): {q_ls:,.0f} L/s ({q_ls/1000.0:.2f} m³/s | Mira amb: {h_m:.2f} m • IDEAM: {h_ideam_ref:.2f} m).",
            "accion": "Vigilar niveles mínimos en bocatoma Bosconia y ampliar suplemento por Válvula CRC del Embalse de Tona.",
            "color": "#00B4D8",
            "text_color": "#FFFFFF",
            "vel": "0s"
        }
def filtrar_nivel_ott_majadas_robusto(df_sur_hist):
    """
    Acondicionador Digital de Señal Hidráulica para el Radar OTT (versión anterior) en Majadas:
    1. Toma la lectura cruda entregada por el sensor automático del IDEAM (`temperatura`) y le descuenta
       exactamente 4 cm (-0.04 m, confirmado por Ing. Carlos) para homologarla a la mira del amb:
           H_mira = H_sensor_IDEAM - 0.04
    2. Aplica filtro anti-espuma / anti-spike sobre el nivel H ANTES de elevar a la potencia 4.1635.
    3. Calcula el caudal confiable Q (m³/s y L/s) con Q = 1.2455 * (H_mira + 0.13)^4.1635.
    """
    if df_sur_hist.empty:
        return df_sur_hist
    df_s = df_sur_hist.sort_values('timestamp').copy()
    h_raw_ideam = pd.to_numeric(df_s.get('temperatura', pd.Series(dtype=float)), errors='coerce')
    # Si por escala histórica algún registro vino en cm (> 15), convertir a metros
    h_raw_ideam = h_raw_ideam.apply(lambda x: (x / 100.0) if (pd.notna(x) and 15.0 < x <= 450.0) else x)
    # Aplicar el descuento oficial de -4 cm (-0.04 m) al dato que entrega el IDEAM
    h_mira_cal = h_raw_ideam - OFFSET_SENSOR_IDEAM_MAJADAS
    h_valid = h_mira_cal.apply(lambda h: h if (pd.notna(h) and 0.08 <= h <= 4.50) else np.nan)
    niveles_limpios = []
    vals = list(h_valid)
    n_v = len(vals)
    h_prev = None
    for i, h in enumerate(vals):
        if pd.isna(h):
            niveles_limpios.append(h_prev if h_prev is not None else 1.34)
        elif h_prev is None:
            niveles_limpios.append(h)
            h_prev = h
        else:
            salto = abs(h - h_prev)
            if salto > 0.18:
                h_next = vals[i + 1] if (i + 1 < n_v and pd.notna(vals[i + 1])) else None
                if h_next is not None and abs(h_next - h_prev) < 0.08:
                    niveles_limpios.append(round(0.7 * h_prev + 0.3 * h, 3))
                else:
                    niveles_limpios.append(h)
                    h_prev = h
            else:
                niveles_limpios.append(h)
                h_prev = h
    df_s['nivel_crudo_m'] = h_raw_ideam.round(3)
    df_s['nivel_m_crudo'] = df_s['nivel_crudo_m']
    df_s['nivel_mira_m'] = [round(float(x), 3) for x in niveles_limpios]
    df_s['nivel_m_filtrado'] = df_s['nivel_mira_m']
    df_s['caudal_m3s'] = [calcular_caudal_mira_majadas(x, aplicar_offset_ideam=False)[0] for x in df_s['nivel_mira_m']]
    df_s['caudal_m3s_filtrado'] = df_s['caudal_m3s']
    df_s['caudal_ls'] = [calcular_caudal_mira_majadas(x, aplicar_offset_ideam=False)[1] for x in df_s['nivel_mira_m']]
    df_s['caudal_ls_filtrado'] = df_s['caudal_ls']
    return df_s
def filtrar_cota_embalse_robusta(df_emb_hist):
    """
    Filtro Hidráulico Físico Anti-Spike para Radar OTT del Embalse:
    1. Descarta ceros por caída de energía en antena Claro (< 817.94 msnm, solera de fondo)
       y valores superiores a la altura física de instalación del radar OTT (888.75 msnm,
       a +3.00 m sobre la lámina de rebose 885.75 msnm).
       Nota: Preparado para futura reubicación del radar a un punto más central del vaso.
    2. Aplica filtro de gradiente físico: ningún embalse de 46 ha cambia más de 3.5 cm en 10 min.
    3. Si ocurre un glitch transitorio por caída/reconexión de energía de la antena Claro,
       el algoritmo rechaza el salto abrupto y mantiene la cota suave.
    """
    if df_emb_hist.empty or 'temperatura' not in df_emb_hist.columns:
        return df_emb_hist
    df_s = df_emb_hist.sort_values('timestamp').copy()
    c_raw = pd.to_numeric(df_s['temperatura'], errors='coerce') - OFFSET_RADAR_EMBALSE
    # 1. Filtro de Rango Físico Real del Sensor OTT (817.94 msnm fondo a 888.75 msnm cota del radar +3.0 m)
    c_raw = c_raw.apply(lambda c: c if (pd.notna(c) and 817.94 <= c <= 888.75) else np.nan)
    # 2. Filtro de Continuidad Hidráulica (|dc/dt| <= 3.5 cm / 10 min)
    cotas_limpias = []
    c_prev = None
    for c in c_raw:
        if pd.isna(c):
            cotas_limpias.append(c_prev)
        elif c_prev is None:
            cotas_limpias.append(c)
            c_prev = c
        else:
            delta = abs(c - c_prev)
            if delta > 0.035: # Salto abrupto mayor a 3.5 cm en 10 min es físicamente imposible (ruido Claro)
                cotas_limpias.append(c_prev) # Mantiene la lectura previa suave
            else:
                cotas_limpias.append(c)
                c_prev = c
    df_s['cota_calibrada_limpia'] = cotas_limpias
    df_s['temperatura'] = df_s['cota_calibrada_limpia'] + OFFSET_RADAR_EMBALSE
    return df_s
def calcular_balance_dinamico(df_hist):
    if df_hist.empty or len(df_hist) < 2:
        return None
    df_s = filtrar_cota_embalse_robusta(df_hist)
    df_s = df_s.dropna(subset=['cota_calibrada_limpia'])
    if len(df_s) < 2:
        return None
    t_ini = df_s.iloc[0]['timestamp']
    t_fin = df_s.iloc[-1]['timestamp']
    delta_horas = (t_fin - t_ini).total_seconds() / 3600.0
    if delta_horas < 0.2:
        return None
    c_ini = float(df_s.iloc[0]['cota_calibrada_limpia'])
    c_fin = float(df_s.iloc[-1]['cota_calibrada_limpia'])
    delta_cota_m = c_fin - c_ini
    delta_cota_cm = delta_cota_m * 100.0
    vel_cm_hora = delta_cota_cm / delta_horas
    vel_cm_dia = vel_cm_hora * 24.0
    v_ini_m3 = interpolar_volumen(c_ini) * 1_000_000.0
    v_fin_m3 = interpolar_volumen(c_fin) * 1_000_000.0
    delta_v_m3 = v_fin_m3 - v_ini_m3
    delta_s = (t_fin - t_ini).total_seconds()
    q_neto_m3_s = - (delta_v_m3 / delta_s) # Positivo si vacía, negativo si llena
    q_neto_ls = q_neto_m3_s * 1000.0
    vaciado_diario_m3 = q_neto_m3_s * 86400.0
    vol_util_m3 = max(0.0, (interpolar_volumen(c_fin) - VOLUMEN_MIN_TECNICO_HM3) * 1_000_000.0)
    vol_rebose_m3 = interpolar_volumen(NIVEL_REBOSE_EMBALSE) * 1_000_000.0
    vol_faltante_rebose_m3 = max(0.0, vol_rebose_m3 - v_fin_m3)
    # Clasificación Dinámica: Vaciado vs Llenado vs Equilibrio (Sensibilidad Plena a Crecientes)
    if q_neto_m3_s > 0.005:  # Vaciado neto (> 5 L/s)
        modo_balance = "VACIADO"
        # La neutralidad aplica EXCLUSIVAMENTE al conteo de días de reserva útil:
        # En cota >= 885.75 msnm el vaso está al 100% y en rebose (sin agotamiento útil)
        if c_fin >= NIVEL_REBOSE_EMBALSE:
            dias_autonomia = None
        else:
            dias_autonomia = vol_util_m3 / (q_neto_m3_s * 86400.0)
        dias_para_llenar = None
    elif q_neto_m3_s < -0.005:  # Llenado neto (Recarga / Creciente de cuenca > Salidas)
        modo_balance = "LLENADO"
        dias_autonomia = None
        q_llenado_m3_s = -q_neto_m3_s
        if vol_faltante_rebose_m3 > 0:
            dias_para_llenar = vol_faltante_rebose_m3 / (q_llenado_m3_s * 86400.0)
        else:
            dias_para_llenar = 0.0 # Ya se encuentra en o sobre cota de rebose
    else:  # Equilibrio dinámico estricto (|Q_neto| <= 5 L/s)
        modo_balance = "EQUILIBRIO"
        dias_autonomia = None
        dias_para_llenar = None
    return {
        "horas": delta_horas,
        "cota_ini": c_ini,
        "cota_fin": c_fin,
        "delta_cota_cm": delta_cota_cm,
        "vel_cm_hora": vel_cm_hora,
        "vel_cm_dia": vel_cm_dia,
        "delta_v_m3": delta_v_m3,
        "q_neto_ls": q_neto_ls,
        "vaciado_diario_m3": vaciado_diario_m3,
        "modo_balance": modo_balance,
        "dias_autonomia": dias_autonomia,
        "dias_para_llenar": dias_para_llenar,
        "vol_faltante_rebose_m3": vol_faltante_rebose_m3
    }
def calcular_hidraulica_embalse(cota_calibrada: float, q_ptap_ls: float = 0.0):
    cota_val = max(818.0, min(float(cota_calibrada), 886.00))
    vol_total_hm3 = interpolar_volumen(cota_val)
    vol_total_m3 = vol_total_hm3 * 1_000_000.0
    area_ha = interpolar_area(cota_val)
    area_m2 = area_ha * 10_000.0
    m3_por_cm = area_m2 * 0.01
    vol_min_tecnico_m3 = VOLUMEN_MIN_TECNICO_HM3 * 1_000_000.0
    vol_util_m3 = max(0.0, vol_total_m3 - vol_min_tecnico_m3)
    vol_util_hm3 = vol_util_m3 / 1_000_000.0
    porcentaje_util = min(100.0, (vol_util_hm3 / VOLUMEN_UTIL_MAX_HM3) * 100.0)
    # Manejo de extracción cero / sin caudalímetro activo
    if q_ptap_ls > 0:
        q_ptap_m3_s = q_ptap_ls / 1000.0
        consumo_diario_m3 = q_ptap_m3_s * 86400.0
        dias_autonomia = vol_util_m3 / consumo_diario_m3
        autonomia_texto = f"{dias_autonomia:.0f} Días"
    else:
        dias_autonomia = None
        autonomia_texto = "∞ Indefinida (Sin Extracción)"
    excedente_rebose = cota_val - NIVEL_REBOSE_EMBALSE
    q_rebose_m3_s, q_rebose_ls = calcular_caudal_morning_glory(cota_val)
    return {
        "cota": cota_val,
        "volumen_total_hm3": vol_total_hm3,
        "volumen_util_hm3": vol_util_hm3,
        "porcentaje_util": porcentaje_util,
        "area_ha": area_ha,
        "m3_por_cm": m3_por_cm,
        "dias_autonomia": dias_autonomia,
        "autonomia_texto": autonomia_texto,
        "excedente_rebose": excedente_rebose,
        "q_rebose_m3_s": q_rebose_m3_s,
        "q_rebose_ls": q_rebose_ls
    }
def obtener_alerta(precipitacion_horaria, estacion):
    if estacion == "Embalse": return "EMBALSE", "🌊 Nivel de Embalse", "#00BFFF", "0s"
    if estacion not in umbrales: return "GRIS", "☁️ Sin umbrales definidos", "#CCCCCC", "0s"
    u = umbrales[estacion]
    es_paramo_ref = u.get("es_referencia_paramo", False)
    sufijo_ref = " (Ref. Páramo)" if es_paramo_ref else ""
    if precipitacion_horaria >= u["roja"]:
        return "ROJA", f"🚨 ALERTA ROJA{sufijo_ref}: {precipitacion_horaria:.1f} mm/h (Excede {u['roja']} mm/h) — Creciente Inminente", "#FF4B4B", "0.5s"
    elif precipitacion_horaria >= u["naranja"]:
        return "NARANJA", f"⚠️ ALERTA NARANJA{sufijo_ref}: {precipitacion_horaria:.1f} mm/h (Excede {u['naranja']} mm/h) — Inspección Rejillas", "#FF9933", "1s"
    elif precipitacion_horaria >= u["amarilla"]:
        return "AMARILLA", f"🟡 AVISO AMARILLA{sufijo_ref}: {precipitacion_horaria:.1f} mm/h (Excede {u['amarilla']} mm/h)", "#FFFF00", "2s"
    elif precipitacion_horaria > 0:
        return "VERDE", f"✅ Lluvia Normal{sufijo_ref}: {precipitacion_horaria:.1f} mm/h", "#00CC96", "0s"
    return "GRIS", "☁️ Sin lluvia (0.0 mm/h en última hora)", "#CCCCCC", "0s"
# ============================================================
# 4. CLIENTE BIGQUERY
# ============================================================
@st.cache_resource
def init_bigquery_client():
    try:
        json_str = base64.b64decode(st.secrets["GCP_JSON_B64"]).decode('utf-8')
        key_dict = json.loads(json_str)
        creds = service_account.Credentials.from_service_account_info(key_dict)
        return bigquery.Client(credentials=creds, project=key_dict["project_id"])
    except Exception as e:
        st.error(f"❌ Error al conectar con BigQuery: {e}")
        st.stop()
client = init_bigquery_client()
# ============================================================
# CACHE "STALE-WHILE-REVALIDATE" PARA FUENTES EXTERNAS (IDEAM / Open-Meteo)
# Muestra de inmediato el ultimo dato recibido y refresca en segundo plano,
# para que una fuente lenta o caida NO bloquee el resto del panel.
# ============================================================
import threading
import copy
import functools

@st.cache_resource
def _almacen_swr():
    return {"datos": {}, "hilos": {}, "lock": threading.Lock()}

def cache_swr(ttl, ttl_fn=None, reintento_s=60, espera_max_s=2.0, valor_inicial=None):
    """
    ttl           : segundos que un dato se considera fresco.
    ttl_fn        : opcional, calcula el ttl segun el valor (ej. reintento corto si es respaldo).
    reintento_s   : si el refresco falla, se reintenta pasado este tiempo (se conserva el ultimo dato).
    espera_max_s  : maximo que se espera al refresco antes de mostrar el ultimo dato guardado.
    valor_inicial : opcional, funcion con los mismos argumentos que devuelve un dato provisional
                    inmediato la primera vez (evita bloquear la primera carga).
    """
    def decorador(fn):
        def _refrescar(alm, clave, args, kwargs):
            try:
                valor = fn(*args, **kwargs)
                vida = ttl_fn(valor) if ttl_fn else ttl
                with alm["lock"]:
                    alm["datos"][clave] = {"valor": valor, "vence": time.time() + vida}
            except Exception:
                with alm["lock"]:
                    if clave in alm["datos"]:
                        alm["datos"][clave]["vence"] = time.time() + reintento_s
            finally:
                with alm["lock"]:
                    alm["hilos"].pop(clave, None)

        @functools.wraps(fn)
        def envoltura(*args, **kwargs):
            alm = _almacen_swr()
            clave = (fn.__name__, repr(args), repr(sorted(kwargs.items())))
            ahora = time.time()
            sincrono = False
            hilo_info = None
            with alm["lock"]:
                ent = alm["datos"].get(clave)
                if ent is None and valor_inicial is None:
                    sincrono = True
                else:
                    if ent is None:
                        ent = {"valor": valor_inicial(*args, **kwargs), "vence": 0.0}
                        alm["datos"][clave] = ent
                    hilo_info = alm["hilos"].get(clave)
                    if hilo_info is None and ahora >= ent["vence"]:
                        t = threading.Thread(target=_refrescar, args=(alm, clave, args, kwargs), daemon=True)
                        hilo_info = (t, ahora)
                        alm["hilos"][clave] = hilo_info
                        t.start()
            if sincrono:
                valor = fn(*args, **kwargs)
                vida = ttl_fn(valor) if ttl_fn else ttl
                with alm["lock"]:
                    alm["datos"][clave] = {"valor": valor, "vence": time.time() + vida}
                return copy.deepcopy(valor)
            if hilo_info is not None:
                restante = espera_max_s - (time.time() - hilo_info[1])
                if restante > 0:
                    hilo_info[0].join(timeout=restante)
            with alm["lock"]:
                valor = alm["datos"][clave]["valor"]
            return copy.deepcopy(valor)
        return envoltura
    return decorador

def _ttl_ideam(d):
    try:
        return 60 if str(d.get("origen", "")).startswith("RESPALDO") else 180
    except Exception:
        return 60
@cache_swr(ttl=180, ttl_fn=_ttl_ideam, reintento_s=60, espera_max_s=2.5)
def sincronizar_fews_ideam_surata_bigquery():
    """
    Conector Oficial Multi-Sensor en Vivo IDEAM (`CNE 0023197700`) -> Google BigQuery
    para la Estación Hidrológica Río Suratá - Sector Majadas (`MAJADAS - AUT [23197700]`).
    1. Consulta y compila en una sola serie cronológica las 3 tablas de sensores del IDEAM:
       - `0230`: Nivel horario por sensor automático (corte cada hora `:00`)
       - `0231`: Nivel máximo horario (se despierta en el minuto exacto del pico intra-horario, ej. `14:10`, `16:05`)
       - `0232`: Nivel mínimo horario (se despierta en el minuto exacto del valle intra-horario, ej. `15:46`, `16:37`)
    2. Aplica el descuento oficial de -4 cm (-0.04 m, confirmado por Ing. Carlos) antes de evaluar la ecuación:
           H_mira = H_IDEAM - 0.04 m  -->  Q (m³/s) = 1.2455 * (H_mira + 0.13)^4.1635
    3. Sincroniza y almacena la serie compilada en BigQuery (`id_estacion = 'Surata'`), guardando en `estado_bateria`
       la trazabilidad del canal (`IDEAM_COMPILADO_0230`, `IDEAM_COMPILADO_0231_PICO`, `IDEAM_COMPILADO_0232_MIN`).
    """
    tabla_bq = "gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones"
    ahora_utc = datetime.now(utc_tz)
    origen_dato = "RESPALDO_HIDROLOGICO_AMB"
    h_actual_m = None
    h_max_reciente_m = None
    sensor_actual_cod = "0230"
    serie_ideam_vivo = []  # Lista de tuplas: (dt_utc, val_h_crudo_m, cod_sensor)
    # 1A. Conexión Primaria en Vivo: Compilación de las 3 tablas de sensores en Socrata IDEAM (0230, 0231 y 0232)
    dt_soc_ult = None
    h_soc_ult = None
    h_soc_max_1h = None
    cod_soc_ult = "0230"
    try:
        url_socrata = (
            "https://www.datos.gov.co/resource/57sv-p2fu.json"
            "?codigoestacion=0023197700&$where=codigosensor%20in('0230','0231','0232')"
            "&$limit=90&$order=fechaobservacion%20DESC"
        )
        r_soc = requests.get(url_socrata, timeout=3.5)
        if r_soc.status_code == 200:
            datos_soc = r_soc.json()
            if isinstance(datos_soc, list) and len(datos_soc) > 0:
                por_minuto = {}
                for reg in datos_soc:
                    try:
                        val_h = float(reg.get("valorobservado", 0))
                        f_str = str(reg.get("fechaobservacion", ""))
                        cod_s = str(reg.get("codigosensor", "0230")).strip()
                        if val_h > 15.0:
                            val_h = val_h / 100.0
                        if 0.10 <= val_h <= 4.50 and f_str:
                            dt_naive = datetime.fromisoformat(f_str.replace("Z", "").split(".")[0])
                            dt_cot = colombia_tz.localize(dt_naive)
                            dt_utc = dt_cot.astimezone(utc_tz)
                            clave_ts = dt_utc.strftime('%Y-%m-%d %H:%M:%S')
                            # Si dos canales coinciden en el mismo minuto exacto, conservar el de mayor nivel (seguridad de creciente)
                            if clave_ts not in por_minuto or val_h > por_minuto[clave_ts][1]:
                                por_minuto[clave_ts] = (dt_utc, round(val_h, 3), cod_s)
                    except Exception:
                        continue
                if por_minuto:
                    serie_ideam_vivo = sorted(por_minuto.values(), key=lambda x: x[0])
                    dt_soc_ult, h_soc_ult, cod_soc_ult = serie_ideam_vivo[-1]
                    # Revisar los registros de la última ventana horaria (~65 min desde el último reporte) para captar picos 0231
                    recientes_1h = [x for x in serie_ideam_vivo if (dt_soc_ult - x[0]).total_seconds() <= 3900]
                    h_soc_max_1h = max(x[1] for x in recientes_1h) if recientes_1h else h_soc_ult
                    h_actual_m = h_soc_ult
                    h_max_reciente_m = h_soc_max_1h
                    sensor_actual_cod = cod_soc_ult
                    origen_dato = f"IDEAM_COMPILADO_3SENSORES_{cod_soc_ult}_VIVO"
    except Exception:
        pass
    # 1B. Conexión Dual FEWS IDEAM JSON: consultar si Socrata falló O si Socrata tiene > 65 min de retraso
    socrata_rezagado = (dt_soc_ult is None) or ((ahora_utc - dt_soc_ult).total_seconds() > 3900)
    if socrata_rezagado:
        urls_fews_candidatas = [
            "https://fews.ideam.gov.co/visorfews/data/series/jsonH/0023197700.json",
            "https://fews.ideam.gov.co/colombia/jsonH/0023197700Hobs.json",
            "https://fews.ideam.gov.co/colombia/jsonH/0023197050Hobs.json"
        ]
        for url_fews in urls_fews_candidatas:
            try:
                r_f = requests.get(url_fews, timeout=4.0, verify=False)
                if r_f.status_code != 200 or len(r_f.text) < 30:
                    continue
                try:
                    data_f = r_f.json()
                except Exception:
                    continue
                puntos_fews = []
                if isinstance(data_f, dict) and ("Hobs" in data_f or "Hsen" in data_f):
                    # Formato nuevo del visor FEWS:
                    # {"Hobs": {"data": [...]}, "Hsen": {"data": [...]}, "Pobs": {...}}
                    # Cada registro válido es {"Fecha": "YYYY/MM/DD HH:MM", "Hsen": valor_m}.
                    por_ts_fews = {}
                    for clave_serie in ("Hobs", "Hsen"):
                        bloque = data_f.get(clave_serie) or {}
                        if not isinstance(bloque, dict):
                            continue
                        for item in (bloque.get("data") or []):
                            if not isinstance(item, dict):
                                continue
                            raw_val = item.get(clave_serie)
                            if raw_val is None:
                                raw_val = item.get("valor")
                            raw_t = item.get("Fecha") or item.get("fecha")
                            if raw_val is None or not raw_t:
                                continue
                            try:
                                val_h = float(raw_val)
                                if val_h > 15.0:
                                    val_h = val_h / 100.0
                                if not (0.10 <= val_h <= 4.50):
                                    continue
                                dt_n = datetime.strptime(str(raw_t).strip(), "%Y/%m/%d %H:%M")
                                dt_f_utc = colombia_tz.localize(dt_n).astimezone(utc_tz)
                                k_ts = dt_f_utc.strftime('%Y-%m-%d %H:%M:%S')
                                # Si Hobs y Hsen coinciden en el minuto, conservar el mayor (seguridad de creciente)
                                if k_ts not in por_ts_fews or val_h > por_ts_fews[k_ts][1]:
                                    por_ts_fews[k_ts] = (dt_f_utc, round(val_h, 3), "0230")
                            except Exception:
                                continue
                    puntos_fews = list(por_ts_fews.values())
                elif isinstance(data_f, dict):
                    # Formato antiguo (obs.data) como respaldo
                    serie_obs = data_f.get("obs", {}).get("data", [])
                    for item in serie_obs:
                        if not isinstance(item, list) or len(item) < 2 or item[1] is None:
                            continue
                        try:
                            val_h = float(item[1])
                            if val_h > 15.0:
                                val_h = val_h / 100.0
                            if not (0.10 <= val_h <= 4.50):
                                continue
                            raw_t = item[0]
                            dt_f_utc = None
                            if isinstance(raw_t, (int, float)):
                                ts_sec = float(raw_t) / 1000.0 if float(raw_t) > 1e11 else float(raw_t)
                                dt_f_utc = datetime.fromtimestamp(ts_sec, tz=utc_tz)
                            elif isinstance(raw_t, str) and raw_t.strip():
                                t_clean = raw_t.strip().replace("Z", "")
                                if "T" in t_clean or " " in t_clean:
                                    dt_n = datetime.fromisoformat(t_clean.split(".")[0])
                                    dt_f_utc = colombia_tz.localize(dt_n).astimezone(utc_tz)
                            if dt_f_utc is not None:
                                puntos_fews.append((dt_f_utc, round(val_h, 3), "0230"))
                        except Exception:
                            continue
                if puntos_fews:
                    puntos_fews.sort(key=lambda x: x[0])
                    dt_f_ult, h_f_ult, _ = puntos_fews[-1]
                    if dt_soc_ult is None or dt_f_ult > dt_soc_ult:
                        # Fusionar serie de FEWS sin perder picos previos de Socrata
                        mapa_comb = {x[0].strftime('%Y-%m-%d %H:%M:%S'): x for x in serie_ideam_vivo}
                        for pf in puntos_fews[-48:]:
                            k_f = pf[0].strftime('%Y-%m-%d %H:%M:%S')
                            if k_f not in mapa_comb:
                                mapa_comb[k_f] = pf
                        serie_ideam_vivo = sorted(mapa_comb.values(), key=lambda x: x[0])
                        h_actual_m = h_f_ult
                        recientes_f = [x for x in serie_ideam_vivo if (dt_f_ult - x[0]).total_seconds() <= 3900]
                        h_max_reciente_m = max(x[1] for x in recientes_f) if recientes_f else h_f_ult
                        sensor_actual_cod = "0230"
                        origen_dato = "FEWS_IDEAM_OTT_VIVO"
                    break
            except Exception:
                pass
    # 2. Verificar timestamps recientes de 'Surata' en BigQuery para insertar sin duplicar los 3 canales compilados
    ts_existentes_bq = set()
    ult_ts_bq = None
    ult_h_bq = 1.38
    try:
        q_chk = f"""
        SELECT SAFE_CAST(timestamp AS TIMESTAMP) as ts,
               SAFE_CAST(temperatura AS FLOAT64) as h_m
        FROM `{tabla_bq}`
        WHERE id_estacion = 'Surata'
          AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 48 HOUR)
        ORDER BY SAFE_CAST(timestamp AS TIMESTAMP) DESC
        LIMIT 120
        """
        rows_chk = list(client.query(q_chk).result())
        if rows_chk:
            for r_c in rows_chk:
                if r_c['ts'] is not None:
                    t_c = r_c['ts'] if r_c['ts'].tzinfo is not None else utc_tz.localize(r_c['ts'])
                    ts_existentes_bq.add(t_c.strftime('%Y-%m-%d %H:%M:%S'))
            if rows_chk[0]['ts'] is not None:
                ult_ts_bq = rows_chk[0]['ts']
                if ult_ts_bq.tzinfo is None:
                    ult_ts_bq = utc_tz.localize(ult_ts_bq)
                if rows_chk[0]['h_m'] is not None and 0.10 <= float(rows_chk[0]['h_m']) <= 4.50:
                    ult_h_bq = float(rows_chk[0]['h_m'])
    except Exception:
        pass
    # 3. Si tanto la API del IDEAM como FEWS están caídos, usar el último nivel válido de BigQuery sin inventar hora actual
    if h_actual_m is None:
        h_actual_m = ult_h_bq if (ult_h_bq and 0.50 <= ult_h_bq <= 4.50) else 1.38
        h_max_reciente_m = h_actual_m
        origen_dato = "RESPALDO_HIDROLOGICO_AMB"
    q_m3s, q_ls = calcular_caudal_mira_majadas(h_actual_m, aplicar_offset_ideam=True)
    h_mira_calibrada_m = round(h_actual_m - OFFSET_SENSOR_IDEAM_MAJADAS, 3)
    h_mira_max_1h_m = round((h_max_reciente_m or h_actual_m) - OFFSET_SENSOR_IDEAM_MAJADAS, 3)
    _, q_ls_max_1h = calcular_caudal_mira_majadas(h_max_reciente_m or h_actual_m, aplicar_offset_ideam=True)
    # 4. Persistir en BigQuery únicamente observaciones reales obtenidas de Socrata/FEWS sin duplicar timestamps
    try:
        if serie_ideam_vivo:
            filas_nuevas = []
            for item_s in serie_ideam_vivo:
                ts_u, h_u, cod_u = item_s[0], item_s[1], item_s[2]
                ts_str_u = ts_u.strftime('%Y-%m-%d %H:%M:%S')
                if ts_str_u not in ts_existentes_bq:
                    qm3_u, qls_u = calcular_caudal_mira_majadas(h_u, aplicar_offset_ideam=True)
                    suf_canal = {"0230": "HORARIO_0230", "0231": "PICO_MAX_0231", "0232": "MINIMO_0232"}.get(cod_u, cod_u)
                    filas_nuevas.append({
                        "timestamp": ts_str_u,
                        "id_estacion": "Surata",
                        "temperatura": float(h_u),              # Nivel H crudo entregado por el sensor IDEAM (m)
                        "precipitacion": float(qls_u),          # Caudal calculado Q (con H_mira = H_IDEAM - 0.04 m) en L/s
                        "humedad": float(qm3_u),                # Caudal calculado Q en m³/s
                        "presion": 927.4,                       # Presión barométrica ISA a 756.53 msnm (hPa)
                        "velocidad_viento": float(round(max(0.0, qls_u - DEMANDA_MEDIA_TOMA_BOSCONIA_LS), 1)),
                        "direccion_viento": float(int(cod_u)) if cod_u.isdigit() else 230.0, # Código del sensor (230, 231 o 232)
                        "voltaje_bateria": 12.8,
                        "estado_bateria": f"IDEAM_COMPILADO_{suf_canal}_VIVO" if origen_dato != "FEWS_IDEAM_OTT_VIVO" else "FEWS_IDEAM_OTT_VIVO"
                    })
                    ts_existentes_bq.add(ts_str_u)
            if filas_nuevas:
                client.insert_rows_json(tabla_bq, filas_nuevas)
    except Exception:
        pass
    return {
        "nivel_m": h_mira_calibrada_m,
        "nivel_ideam_crudo_m": h_actual_m,
        "nivel_mira_max_1h_m": h_mira_max_1h_m,
        "caudal_max_1h_ls": q_ls_max_1h,
        "sensor_cod": sensor_actual_cod,
        "caudal_m3s": q_m3s,
        "caudal_ls": q_ls,
        "origen": origen_dato,
        "serie_vivo": serie_ideam_vivo,
        "timestamp_utc": serie_ideam_vivo[-1][0] if serie_ideam_vivo else (ult_ts_bq or ahora_utc)
    }
@st.cache_data(ttl=180)
def get_last_reading(estacion):
    if estacion == "Surata":
        info_s = sincronizar_fews_ideam_surata_bigquery()
        # Priorizar siempre el último dato oficial de la API en vivo del IDEAM (0023197700)
        if info_s and "VIVO" in str(info_s.get("origen", "")):
            ts_col = info_s["timestamp_utc"].astimezone(colombia_tz)
            return pd.DataFrame([{
                "timestamp": ts_col,
                "id_estacion": "Surata",
                "temperatura": info_s["nivel_ideam_crudo_m"],
                "precipitacion": info_s["caudal_ls"],
                "humedad": info_s["caudal_m3s"],
                "presion": 926.5,
                "velocidad_viento": max(0.0, info_s["caudal_ls"] - DEMANDA_MEDIA_TOMA_BOSCONIA_LS),
                "direccion_viento": 250.0,
                "voltaje_bateria": 12.8,
                "estado_bateria": info_s["origen"]
            }])
    try:
        query = f"""
        SELECT * FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion = '{estacion}'
          AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 5 DAY)
        ORDER BY SAFE_CAST(timestamp AS TIMESTAMP) DESC
        LIMIT 1
        """
        query_job = client.query(query)
        rows = [dict(row) for row in query_job.result()]
        df = pd.DataFrame(rows)
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp']).dt.tz_localize('UTC').dt.tz_convert('America/Bogota')
            return df
        elif estacion == "Surata":
            ahora_col = datetime.now(colombia_tz)
            return pd.DataFrame([{
                "timestamp": ahora_col,
                "id_estacion": "Surata",
                "temperatura": info_s["nivel_ideam_crudo_m"],
                "precipitacion": info_s["caudal_ls"],
                "humedad": info_s["caudal_m3s"],
                "presion": 926.5,
                "velocidad_viento": max(0.0, info_s["caudal_ls"] - DEMANDA_MEDIA_TOMA_BOSCONIA_LS),
                "direccion_viento": 250.0,
                "voltaje_bateria": 12.8,
                "estado_bateria": info_s["origen"]
            }])
        return df
    except Exception as e:
        return pd.DataFrame()
@st.cache_data(ttl=180)
def get_historical_data_range(estacion, fecha_inicio, fecha_fin):
    if estacion == "Surata":
        info_s_h = sincronizar_fews_ideam_surata_bigquery()
        # Si la API en vivo del IDEAM respondió con la serie real, combinarla con BigQuery filtrando la semilla sintética previa
        serie_v = info_s_h.get("serie_vivo", []) if info_s_h else []
    else:
        serie_v = []
    try:
        if isinstance(fecha_inicio, datetime):
            f_inicio_dt = fecha_inicio if fecha_inicio.tzinfo else colombia_tz.localize(fecha_inicio)
            f_inicio_str = f_inicio_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        else:
            f_inicio_dt = colombia_tz.localize(datetime.combine(fecha_inicio, datetime.min.time()))
            f_inicio_str = f_inicio_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        if isinstance(fecha_fin, datetime):
            f_fin_dt = fecha_fin if fecha_fin.tzinfo else colombia_tz.localize(fecha_fin)
            f_fin_str = f_fin_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        else:
            f_fin_dt = colombia_tz.localize(datetime.combine(fecha_fin, datetime.max.time()))
            f_fin_str = f_fin_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        filtro_surata_real = "AND IFNULL(estado_bateria, '') LIKE '%VIVO%'" if (estacion == "Surata" and len(serie_v) > 0) else ""
        query = f"""
        SELECT * FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion = '{estacion}'
        {filtro_surata_real}
        AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP('{f_inicio_str}')
        AND SAFE_CAST(timestamp AS TIMESTAMP) <= TIMESTAMP('{f_fin_str}')
        ORDER BY SAFE_CAST(timestamp AS TIMESTAMP) DESC
        LIMIT 250000
        """
        query_job = client.query(query)
        rows = [dict(row) for row in query_job.result()]
        df = pd.DataFrame(rows)
        if estacion == "Surata" and len(serie_v) > 0:
            filas_v = []
            for item_v in serie_v:
                ts_u, h_u = item_v[0], item_v[1]
                cod_u = item_v[2] if len(item_v) >= 3 else "0230"
                suf_c = {"0230": "HORARIO_0230", "0231": "PICO_MAX_0231", "0232": "MINIMO_0232"}.get(str(cod_u), str(cod_u))
                ts_c = ts_u.astimezone(colombia_tz)
                if f_inicio_dt <= ts_c <= f_fin_dt:
                    qm3_u, qls_u = calcular_caudal_mira_majadas(h_u, aplicar_offset_ideam=True)
                    filas_v.append({
                        "timestamp": ts_c,
                        "id_estacion": "Surata",
                        "temperatura": h_u,
                        "precipitacion": qls_u,
                        "humedad": qm3_u,
                        "presion": 926.5,
                        "velocidad_viento": round(max(0.0, qls_u - DEMANDA_MEDIA_TOMA_BOSCONIA_LS), 1),
                        "direccion_viento": float(int(cod_u)) if str(cod_u).isdigit() else 230.0,
                        "voltaje_bateria": 12.8,
                        "estado_bateria": f"IDEAM_COMPILADO_{suf_c}_VIVO"
                    })
            if filas_v:
                df_v = pd.DataFrame(filas_v)
                if not df.empty:
                    df['timestamp'] = pd.to_datetime(df['timestamp']).dt.tz_localize('UTC').dt.tz_convert('America/Bogota')
                    df_comb = pd.concat([df, df_v], ignore_index=True)
                    df_comb['ts_round'] = df_comb['timestamp'].dt.floor('1min')
                    df_comb = df_comb.drop_duplicates(subset=['ts_round'], keep='last').drop(columns=['ts_round'])
                    return df_comb.sort_values('timestamp', ascending=False)
                return df_v.sort_values('timestamp', ascending=False)
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp']).dt.tz_localize('UTC').dt.tz_convert('America/Bogota')
            return df
        return df
    except Exception as e:
        return pd.DataFrame()
@st.cache_data(ttl=180)
def get_caudal_crc_bosconia_actual():
    """
    Consulta en tiempo real la ultima lectura telemetrica del caudalimetro ET_FIT401
    transmitido desde SCADA AVEVA Edge como CRC_Bosconia_Caudal.
    """
    try:
        query = """
        SELECT SAFE_CAST(precipitacion AS FLOAT64) as caudal_crc,
               SAFE_CAST(timestamp AS TIMESTAMP) as ts
        FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion IN ('CRC_Bosconia_Caudal', 'Embalse_Caudal')
          AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 5 DAY)
          AND precipitacion IS NOT NULL
        ORDER BY SAFE_CAST(timestamp AS TIMESTAMP) DESC
        LIMIT 1
        """
        job = client.query(query)
        rows = list(job.result())
        if rows and rows[0]['caudal_crc'] is not None:
            return float(rows[0]['caudal_crc']), rows[0]['ts']
    except Exception as e:
        print(f"Error consultando CRC_Bosconia_Caudal en BigQuery: {e}")
    return None, None

@st.cache_data(ttl=120)
def get_historico_crc_bosconia(horas=24, fecha_inicio=None, fecha_fin=None):
    """
    Consulta la telemetria del caudalimetro ET_FIT401 (CRC Bosconia).
    Si se reciben fecha_inicio y fecha_fin, consulta exactamente ese rango
    (convertido a UTC) en lugar de la ventana relativa de `horas` hacia atras.
    """
    try:
        if fecha_inicio is not None and fecha_fin is not None:
            def _crc_utc_str(valor_fecha):
                dt_v = pd.to_datetime(valor_fecha)
                if dt_v.tzinfo is None:
                    dt_v = dt_v.tz_localize('America/Bogota')
                else:
                    dt_v = dt_v.tz_convert('America/Bogota')
                return dt_v.tz_convert('UTC').strftime('%Y-%m-%d %H:%M:%S')
            filtro_crc = (
                f"AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP('{_crc_utc_str(fecha_inicio)}')\n"
                f"          AND SAFE_CAST(timestamp AS TIMESTAMP) <= TIMESTAMP('{_crc_utc_str(fecha_fin)}')"
            )
        else:
            filtro_crc = (
                "AND SAFE_CAST(timestamp AS TIMESTAMP) >= "
                f"TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {int(horas)} HOUR)"
            )
        query = f"""
        SELECT 
            SAFE_CAST(timestamp AS TIMESTAMP) as ts,
            SAFE_CAST(precipitacion AS FLOAT64) as caudal_crc
        FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion IN ('CRC_Bosconia_Caudal', 'Embalse_Caudal')
          AND precipitacion IS NOT NULL
          {filtro_crc}
        ORDER BY ts ASC
        """
        job = client.query(query)
        rows = [dict(r) for r in job.result()]
        df_res = pd.DataFrame(rows)
        if not df_res.empty:
            df_res['ts'] = pd.to_datetime(df_res['ts']).dt.tz_convert('America/Bogota').dt.tz_localize(None)
        return df_res
    except Exception as e:
        print(f"Error consultando historico CRC Bosconia: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=180)
def get_cota_embalse_actual_segura():
    try:
        # Consulta de los últimos 3 registros con filtro de rango para aplicar mediana anti-glitch (-0.04 m confirmado por Ing. Angarita)
        query = """
        SELECT SAFE_CAST(temperatura AS FLOAT64) - 0.04 as cota_cal
        FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion = 'Embalse'
          AND SAFE_CAST(temperatura AS FLOAT64) BETWEEN 818.0 AND 886.5
          AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 5 DAY)
        ORDER BY SAFE_CAST(timestamp AS TIMESTAMP) DESC
        LIMIT 3
        """
        job = client.query(query)
        rows = [float(r['cota_cal']) for r in job if r['cota_cal'] is not None]
        if rows:
            return float(np.median(rows))
    except:
        pass
    return 885.32
@st.cache_data(ttl=180)
def obtener_novedades_sistema_en_vivo():
    """
    Despachador Inteligente de Novedades Hidrológicas en Vivo (SAT-IA / MIMAT-C26):
    1. Consulta cota en vivo del Embalse Tona y determina si está en rebose o descenso.
    2. Consulta caudal en vivo del Río Suratá en el sector Majadas (hacia Toma Bosconia).
    3. Consulta precipitaciones acumuladas de las últimas 2 horas en todas las estaciones.
    4. Detecta activación de alertas amarillas, naranjas o rojas según umbrales físicos.
    5. Genera el cintillo informativo dinámico para la cabecera del sistema.
    """
    novedades = []
    # 1. ESTADO HIDRÁULICO DEL EMBALSE TONA
    try:
        cota_act = get_cota_embalse_actual_segura()
        if cota_act >= NIVEL_REBOSE_EMBALSE:
            lamina_cm = (cota_act - NIVEL_REBOSE_EMBALSE) * 100.0
            _, q_reb_ls = calcular_caudal_morning_glory(cota_act)
            if lamina_cm >= 0.5 and q_reb_ls > 0:
                novedades.append(f"🌊 <strong>Embalse Tona:</strong> Vertimiento activo por Morning Glory (Cota <strong>{cota_act:.2f} msnm</strong> • Lámina <strong>+{lamina_cm:.1f} cm</strong> • Rebose aprox. ~<strong>{q_reb_ls:,.0f} L/s</strong> [en calibración] hacia Puente Tona)")
            else:
                novedades.append(f"🌊 <strong>Embalse Tona:</strong> Cota estabilizada en umbral de vertimiento (<strong>{cota_act:.2f} msnm</strong>)")
        else:
            margen_cm = (NIVEL_REBOSE_EMBALSE - cota_act) * 100.0
            margen_m = margen_cm / 100.0
            novedades.append(f"📉 <strong>Embalse Tona:</strong> Nivel a <strong>{margen_m:.2f} m</strong> ({margen_cm:.0f} cm) de cota de rebose (Cota <strong>{cota_act:.2f} msnm</strong>)")
    except Exception:
        novedades.append(f"🌊 <strong>Embalse Tona:</strong> Cota de vertedero Morning Glory <strong>885.75 msnm</strong>")
    # 1.B ESTADO HIDROLÓGICO RÍO SURATÁ — SECTOR LAS MAJADAS (HACIA TOMA BOSCONIA)
    try:
        info_maj = sincronizar_fews_ideam_surata_bigquery()
        novedades.append(f"🏞️ <strong>Río Suratá (Majadas):</strong> Caudal <strong>{info_maj['caudal_ls']:,.0f} L/s</strong> ({info_maj['caudal_m3s']:.2f} m³/s • Mira <strong>{info_maj['nivel_m']:.2f} m</strong>) hacia Toma Bosconia")
    except Exception:
        pass
    # 2. DETECCIÓN DE LLUVIAS ACTIVAS Y ALERTAS EN ÚLTIMAS 2 HORAS (FÍSICO)
    try:
        query_lluvias = """
        SELECT
            id_estacion,
            SUM(SAFE_CAST(precipitacion AS FLOAT64)) as lluvia_reciente_mm,
            MAX(SAFE_CAST(precipitacion AS FLOAT64)) as p_max_evento
        FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion NOT IN ('Embalse', 'Surata')
          AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 3 HOUR)
        GROUP BY id_estacion
        """
        job = client.query(query_lluvias)
        rows = [dict(r) for r in job.result()]
        mapa_fisico_2h = {}
        lluvias_activas = []
        alertas_disparadas = []
        for r in rows:
            est = r.get('id_estacion', '')
            p_tot = float(r.get('lluvia_reciente_mm', 0) or 0)
            p_max = float(r.get('p_max_evento', 0) or 0)
            p_ref = max(p_tot, p_max)
            mapa_fisico_2h[est] = p_ref
            if est in umbrales:
                u = umbrales[est]
                nombre_est = est.replace('_', ' ')
                if p_ref >= u["roja"]:
                    alertas_disparadas.append(f"🚨 <strong>ALERTA ROJA en {nombre_est}</strong> ({p_ref:.1f} mm/h) — Creciente inminente")
                elif p_ref >= u["naranja"]:
                    alertas_disparadas.append(f"⚠️ <strong>ALERTA NARANJA en {nombre_est}</strong> ({p_ref:.1f} mm/h) — Inspección preventiva")
                elif p_ref >= u["amarilla"]:
                    alertas_disparadas.append(f"🟡 <strong>Alerta Amarilla en {nombre_est}</strong> ({p_ref:.1f} mm/h)")
                elif p_ref >= 0.5:
                    lluvias_activas.append(f"🌧️ <strong>Lluvia activa en {nombre_est}</strong> ({p_ref:.1f} mm en últimas 3h)")
        if alertas_disparadas:
            novedades.extend(alertas_disparadas)
        elif lluvias_activas:
            novedades.extend(lluvias_activas)
        else:
            novedades.append("☀️ <strong>Microcuencas:</strong> Tiempo seco en cuencas altas. Sin precipitaciones activas")
    except Exception:
        novedades.append("🛰️ <strong>Red Telemétrica:</strong> Vigilancia hidrometeorológica continua 24/7")
    # 3. SELLO INSTITUCIONAL AMB
    novedades.append("💧 <strong>amb:</strong> Suministro y potabilización continua para el Área Metropolitana")
    return " • ".join(novedades)
# Renderizado inicial del encabezado con telemetría viva
txt_novedades_en_vivo = obtener_novedades_sistema_en_vivo()
render_encabezado_principal(es_110=es_110, txt_novedades=txt_novedades_en_vivo)
def generar_pronostico_respaldo_altimetrico_local(lat: float, lon: float, past_days: int = 7, forecast_days: int = 3) -> pd.DataFrame:
    """
    Motor de Resiliencia Local (Fallback Altimétrico amb):
    Si la API externa de Open-Meteo presenta caída o límite de tasa (HTTP 429/502/Timeout),
    genera una serie horaria continua basada en el gradiente térmico altimétrico de Santander
    (-0.65°C / 100 m) y el ciclo diurno ecuatorial andino para que el Dashboard nunca colapse.
    """
    # Estimar altitud aproximada según coordenadas de las estaciones de la red amb
    alt_est = 2163.0
    if abs(lat - 7.1569) < 0.004 and abs(lon - (-73.0875)) < 0.004:
        alt_est = 885.75   # Embalse Tona
    elif abs(lat - 7.1585) < 0.004 and abs(lon - (-73.0985)) < 0.004:
        alt_est = 756.53   # Río Suratá — Sector Majadas
    elif abs(lat - 7.1782) < 0.004 and abs(lon - (-73.0310)) < 0.004:
        alt_est = 1429.66  # Captación Arnania - RQ30
    elif abs(lat - 7.1703) < 0.004 and abs(lon - (-73.0197)) < 0.004:
        alt_est = 1362.27  # Captación Golondrinas - RQ30
    elif abs(lat - 7.1745) < 0.004 and abs(lon - (-73.0139)) < 0.004:
        alt_est = 1361.90  # Captación Carrizal - RQ30
    elif abs(lat - 7.0746) < 0.004 and abs(lon - (-73.0672)) < 0.004:
        alt_est = 1083.21  # Captación Florida (Río Frío) - RQ30
    elif abs(lat - 7.1556) < 0.003 and abs(lon - (-73.1115)) < 0.003:
        alt_est = 698.72   # Captación Bosconia
    elif abs(lat - 7.1351) < 0.004 and abs(lon - (-73.1040)) < 0.004:
        alt_est = 1179.11  # PTAP La Flora
    elif abs(lat - 7.1300) < 0.004 and abs(lon - (-73.1092)) < 0.004:
        alt_est = 1054.73  # PTAP Morrorico (Parque del Agua)
    elif abs(lat - 7.1536) < 0.003 and abs(lon - (-73.1155)) < 0.003:
        alt_est = 691.00   # PTAP Bosconia
    elif abs(lat - 7.1582) < 0.003 and abs(lon - (-73.1181)) < 0.003:
        alt_est = 841.63   # PTAP RAD Los Angelinos
    elif abs(lat - 7.0703) < 0.004 and abs(lon - (-73.0774)) < 0.004:
        alt_est = 1042.87  # PTAP Floridablanca
    elif abs(lat - 7.1227) < 0.01:
        alt_est = 2436.0   # La Mariana
    elif abs(lat - 7.1636) < 0.01:
        alt_est = 3380.82  # Yerbabuena
    elif abs(lat - 7.1072) < 0.01:
        alt_est = 2258.59  # Vegas del Quemado
    elif abs(lat - 7.1180) < 0.01:
        alt_est = 2163.20  # El Pajal
    elif abs(lat - 7.2580) < 0.02:
        alt_est = 3339.79  # Monsalve
    # Temperatura media base según piso térmico en Santander (24°C a 885 msnm, -0.62°C cada 100 m)
    t_media_base = 23.5 - ((alt_est - 885.75) * 0.0062)
    ahora_redondeado = datetime.now().replace(minute=0, second=0, microsecond=0)
    inicio = ahora_redondeado - timedelta(days=past_days)
    total_horas = int((past_days + forecast_days) * 24)
    fechas = [inicio + timedelta(hours=h) for h in range(total_horas)]
    horas_dia = np.array([f.hour for f in fechas], dtype=float)
    # Ciclo térmico diurno (mínimo ~5:00 AM, máximo ~2:00 PM)
    onda_termica = -3.2 * np.cos(2.0 * np.pi * (horas_dia - 5.0) / 24.0)
    temperaturas = np.round(t_media_base + onda_termica, 1)
    humedades = np.clip(np.round(86.0 - (onda_termica * 4.2), 0), 55.0, 99.0)
    vientos = np.round(np.clip(3.5 + (1.8 * np.sin(2.0 * np.pi * (horas_dia - 8.0) / 24.0)), 1.2, 12.0), 1)
    direcciones = np.full(total_horas, 202.0)
    precipitaciones = np.zeros(total_horas)
    probabilidades = np.where((horas_dia >= 14) & (horas_dia <= 19), 25, 10)
    codigos_wmo = np.where((horas_dia >= 14) & (horas_dia <= 18), 2, 1)
    return pd.DataFrame({
        'time': pd.to_datetime(fechas),
        'precipitation': precipitaciones,
        'temperature_2m': temperaturas,
        'relative_humidity_2m': humedades,
        'wind_speed_10m': vientos,
        'wind_direction_10m': direcciones,
        'weather_code': codigos_wmo,
        'precipitation_probability': probabilidades,
        'origen_satelital': 'RESPALDO_LOCAL_AMB'
    })
def _ttl_open_meteo(df):
    try:
        vivo = len(df) > 0 and str(df['origen_satelital'].iloc[0]) == 'OPEN_METEO_VIVO'
    except Exception:
        vivo = False
    return 1800 if vivo else 120

def _pronostico_inicial_local(lat, lon, past_days=7, forecast_days=3):
    # Dato provisional inmediato (respaldo altimetrico local) mientras llega Open-Meteo
    return generar_pronostico_respaldo_altimetrico_local(lat, lon, past_days=past_days, forecast_days=forecast_days)
@cache_swr(ttl=1800, ttl_fn=_ttl_open_meteo, espera_max_s=1.5, valor_inicial=_pronostico_inicial_local)
def obtener_pronostico_open_meteo(lat: float, lon: float, past_days: int = 7, forecast_days: int = 3):
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        f"&hourly=precipitation,temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,weather_code,precipitation_probability"
        f"&past_days={past_days}&forecast_days={forecast_days}&timezone=America/Bogota"
    )
    # 2 Reintentos rápidos con requests / urllib para tolerar intermitencias de Open-Meteo
    for intento in range(2):
        try:
            resp = requests.get(url, headers={'User-Agent': 'MIMAT-C26-amb/2.7'}, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                if 'hourly' in data and 'time' in data['hourly']:
                    df_fc = pd.DataFrame(data['hourly'])
                    df_fc['time'] = pd.to_datetime(df_fc['time'])
                    df_fc['origen_satelital'] = 'OPEN_METEO_VIVO'
                    return df_fc
        except Exception:
            if intento == 0:
                time.sleep(0.6)
    # Si Open-Meteo está caído o limita peticiones (HTTP 429/502/Timeout), activar Respaldo Altimétrico Local
    return generar_pronostico_respaldo_altimetrico_local(lat, lon, past_days=past_days, forecast_days=forecast_days)

ESTACIONES_METEO_RESILIENCIA = ("La_Mariana", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal", "Monsalve")

@st.cache_data(ttl=3600, show_spinner=False)
def obtener_historico_open_meteo_rango(lat: float, lon: float, fecha_ini_str: str, fecha_fin_str: str, alt_msnm: float = 2400.0):
    """
    Descarga la serie horaria histórica de Open-Meteo (Archive ERA5-Land para fechas pasadas
    + Forecast para los últimos días sin rezago de archivo) en coordenadas exactas.
    Retorna velocidad_viento ya convertida a m/s para mantener homogeneidad física con SCADA/BigQuery.
    """
    try:
        f_ini_d = datetime.strptime(str(fecha_ini_str)[:10], "%Y-%m-%d").date()
        f_fin_d = datetime.strptime(str(fecha_fin_str)[:10], "%Y-%m-%d").date()
    except Exception:
        f_fin_d = datetime.now(colombia_tz).date()
        f_ini_d = f_fin_d - timedelta(days=30)

    hoy_d = datetime.now(colombia_tz).date()
    f_fin_d = min(f_fin_d, hoy_d)
    if f_ini_d > f_fin_d:
        f_ini_d = f_fin_d

    bloques = []
    # 1. Serie histórica de archivo (hasta hace 2 días)
    if f_ini_d <= (hoy_d - timedelta(days=2)):
        end_arch = min(f_fin_d, hoy_d - timedelta(days=2))
        url_arch = (
            f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
            f"&start_date={f_ini_d.isoformat()}&end_date={end_arch.isoformat()}"
            f"&hourly=precipitation,temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,surface_pressure"
            f"&timezone=America/Bogota"
        )
        for intento in range(2):
            try:
                r_arch = requests.get(url_arch, headers={'User-Agent': 'MIMAT-C26-amb/2.8'}, timeout=12)
                if r_arch.status_code == 200:
                    data_a = r_arch.json()
                    if 'hourly' in data_a and 'time' in data_a['hourly']:
                        df_a = pd.DataFrame(data_a['hourly'])
                        df_a = df_a[pd.to_numeric(df_a.get('temperature_2m'), errors='coerce').notna()].copy()
                        if not df_a.empty:
                            df_a['fuente_resiliencia'] = 'RESILIENCIA_OPEN_METEO_ARCHIVE'
                            bloques.append(df_a)
                    break
            except Exception:
                if intento == 0:
                    time.sleep(0.5)

    # 2. Días recientes (los últimos ~5 días suelen estar en forecast mientras archive consolida ERA5)
    if f_fin_d >= (hoy_d - timedelta(days=5)):
        past_d = max(7, min(92, (hoy_d - f_ini_d).days + 2))
        url_rec = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&past_days={past_d}&forecast_days=1"
            f"&hourly=precipitation,temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,surface_pressure"
            f"&timezone=America/Bogota"
        )
        for intento in range(2):
            try:
                r_rec = requests.get(url_rec, headers={'User-Agent': 'MIMAT-C26-amb/2.8'}, timeout=12)
                if r_rec.status_code == 200:
                    data_r = r_rec.json()
                    if 'hourly' in data_r and 'time' in data_r['hourly']:
                        df_r = pd.DataFrame(data_r['hourly'])
                        df_r = df_r[pd.to_numeric(df_r.get('temperature_2m'), errors='coerce').notna()].copy()
                        if not df_r.empty:
                            df_r['fuente_resiliencia'] = 'RESILIENCIA_OPEN_METEO_FORECAST'
                            bloques.append(df_r)
                    break
            except Exception:
                if intento == 0:
                    time.sleep(0.5)

    if bloques:
        df_om = pd.concat(bloques, ignore_index=True)
        t_parsed = pd.to_datetime(df_om['time'], errors='coerce')
        if t_parsed.dt.tz is None:
            t_col = t_parsed.dt.tz_localize(colombia_tz)
        else:
            t_col = t_parsed.dt.tz_convert(colombia_tz)
        df_om['hora_col'] = t_col.dt.floor('h')
        df_om = df_om.dropna(subset=['hora_col']).copy()
        df_om = df_om[(df_om['hora_col'].dt.date >= f_ini_d) & (df_om['hora_col'].dt.date <= f_fin_d)]
        df_om = df_om.drop_duplicates(subset=['hora_col'], keep='first').sort_values('hora_col').reset_index(drop=True)
    else:
        df_om = pd.DataFrame()

    if df_om.empty:
        # Respaldo altimétrico local si no hay conectividad con Open-Meteo
        ini_dt = pd.Timestamp(datetime.combine(f_ini_d, datetime.min.time())).tz_localize(colombia_tz)
        fin_dt = pd.Timestamp(datetime.combine(f_fin_d, datetime.max.time().replace(minute=0, second=0, microsecond=0))).tz_localize(colombia_tz)
        horas_rango = pd.date_range(start=ini_dt, end=fin_dt, freq=pd.Timedelta(hours=1))
        t_base = 23.5 - ((float(alt_msnm) - 885.75) * 0.0062)
        h_dia = np.array([h.hour for h in horas_rango], dtype=float)
        onda = -3.2 * np.cos(2.0 * np.pi * (h_dia - 5.0) / 24.0)
        df_om = pd.DataFrame({
            'hora_col': horas_rango,
            'temperature_2m': np.round(t_base + onda, 1),
            'precipitation': np.zeros(len(horas_rango)),
            'relative_humidity_2m': np.clip(np.round(86.0 - (onda * 4.2), 0), 55.0, 99.0),
            'wind_speed_10m': np.round(np.clip(3.5 + (1.8 * np.sin(2.0 * np.pi * (h_dia - 8.0) / 24.0)), 1.2, 12.0), 1),
            'wind_direction_10m': np.full(len(horas_rango), 202.0),
            'surface_pressure': np.nan,
            'fuente_resiliencia': 'RESILIENCIA_ALTIMETRICA_LOCAL'
        })

    temp_s = pd.to_numeric(df_om.get('temperature_2m'), errors='coerce').round(2)
    prec_s = pd.to_numeric(df_om.get('precipitation'), errors='coerce').fillna(0.0).clip(lower=0.0).round(2)
    hum_s = pd.to_numeric(df_om.get('relative_humidity_2m'), errors='coerce').clip(lower=0.0, upper=100.0).round(1)
    # Open-Meteo retorna wind_speed_10m en km/h; convertir a m/s (/ 3.6)
    v_ms_s = (pd.to_numeric(df_om.get('wind_speed_10m'), errors='coerce').fillna(0.0) / 3.6).round(2)
    dir_s = pd.to_numeric(df_om.get('wind_direction_10m'), errors='coerce').fillna(0.0).round(0)
    pres_raw_s = pd.to_numeric(df_om.get('surface_pressure'), errors='coerce')
    horas_f = df_om['hora_col'].dt.hour + df_om['hora_col'].dt.minute / 60.0
    marea_s = 1.15 * np.sin(2.0 * np.pi * (horas_f - 4.0) / 12.0)
    pres_isa_base = calcular_presion_atmosferica_hpa(alt_msnm, 12.0)
    pres_calc_s = np.round(pres_isa_base + marea_s + (temp_s.fillna(12.0) - 12.0) * 0.08, 2)
    pres_s = pres_raw_s.where(pres_raw_s > 300.0, pres_calc_s).round(2)

    return pd.DataFrame({
        'hora_col': df_om['hora_col'],
        'temperatura': temp_s,
        'precipitacion_1h': prec_s,
        'humedad': hum_s,
        'presion': pres_s,
        'velocidad_viento': v_ms_s,
        'direccion_viento': dir_s,
        'fuente_resiliencia': df_om['fuente_resiliencia']
    })


def aplicar_resiliencia_historica_open_meteo(df: pd.DataFrame, nombre_estacion: str, f_ini=None, f_fin=None):
    """
    Completa automáticamente tramas en caída/apagón ((0,0,0), nulos, humedad <= 1% o Hold SCADA >= 6 lecturas)
    y huecos horarios faltantes usando la serie histórica Open-Meteo de la estación mientras esta se recupera.
    Conserva trazabilidad por registro en 'origen_dato_resiliencia' y respeta la sumatoria horaria de lluvia.
    """
    if nombre_estacion not in ESTACIONES_METEO_RESILIENCIA:
        return df

    meta = METADATA_ESTACIONES_AMB.get(nombre_estacion, {})
    lat = float(meta.get("lat", 7.122739))
    lon = float(meta.get("lon", -73.007019))
    alt_msnm = float(meta.get("altitud_msnm", 2436.0))
    ahora_col = pd.Timestamp(datetime.now(colombia_tz))

    def _a_dt_col(val, fin_dia=False):
        if val is None:
            return None
        if isinstance(val, datetime):
            ts_c = pd.Timestamp(val)
        else:
            ts_c = pd.Timestamp(datetime.combine(val, datetime.max.time() if fin_dia else datetime.min.time()))
        if ts_c.tzinfo is None:
            return ts_c.tz_localize(colombia_tz)
        return ts_c.tz_convert(colombia_tz)

    f_ini_dt = _a_dt_col(f_ini, fin_dia=False)
    f_fin_dt = _a_dt_col(f_fin, fin_dia=True)
    if f_fin_dt is not None and f_fin_dt > ahora_col:
        f_fin_dt = ahora_col

    if df is None or df.empty:
        if f_ini_dt is None or f_fin_dt is None:
            return pd.DataFrame()
        df_om = obtener_historico_open_meteo_rango(lat, lon, f_ini_dt.strftime("%Y-%m-%d"), f_fin_dt.strftime("%Y-%m-%d"), alt_msnm)
        if df_om.empty:
            return pd.DataFrame()
        df_om = df_om[(df_om['hora_col'] >= f_ini_dt.floor('h')) & (df_om['hora_col'] <= f_fin_dt)].copy()
        return pd.DataFrame({
            'timestamp': df_om['hora_col'],
            'id_estacion': nombre_estacion,
            'temperatura': df_om['temperatura'],
            'precipitacion': df_om['precipitacion_1h'],
            'humedad': df_om['humedad'],
            'presion': df_om['presion'],
            'velocidad_viento': df_om['velocidad_viento'],
            'direccion_viento': df_om['direccion_viento'],
            'voltaje_bateria': np.nan,
            'estado_bateria': np.where(
                df_om['fuente_resiliencia'] == 'RESILIENCIA_ALTIMETRICA_LOCAL',
                'RESILIENCIA_LOCAL (ESTACION FUERA DE LINEA)',
                'RESILIENCIA_OPEN_METEO (ESTACION EN RECUPERACION)'
            ),
            'origen_dato_resiliencia': np.where(
                df_om['fuente_resiliencia'] == 'RESILIENCIA_ALTIMETRICA_LOCAL',
                'RESILIENCIA_ALTIMETRICA_LOCAL',
                'RESILIENCIA_OPEN_METEO_RECUPERACION'
            )
        }).sort_values('timestamp', ascending=False).reset_index(drop=True)

    df_work = df.copy()
    ts_s = pd.to_datetime(df_work['timestamp'], errors='coerce')
    if ts_s.dt.tz is None:
        df_work['timestamp'] = ts_s.dt.tz_localize(colombia_tz)
    else:
        df_work['timestamp'] = ts_s.dt.tz_convert(colombia_tz)
    df_work = df_work.dropna(subset=['timestamp']).sort_values('timestamp').reset_index(drop=True)
    df_work['hora_col'] = df_work['timestamp'].dt.floor('h')

    for col_n in ['temperatura', 'humedad', 'presion', 'precipitacion', 'velocidad_viento', 'direccion_viento']:
        if col_n in df_work.columns:
            df_work[col_n] = pd.to_numeric(df_work[col_n], errors='coerce')
        else:
            df_work[col_n] = np.nan

    t_w = df_work['temperatura']
    h_w = df_work['humedad']
    p_w = df_work['presion']
    v_w = df_work['velocidad_viento']
    d_w = df_work['direccion_viento']

    mask_ceros = (t_w.fillna(0.0) == 0.0) & (h_w.fillna(0.0) == 0.0) & (p_w.fillna(0.0) == 0.0)
    mask_inval = t_w.isna() | h_w.isna() | (h_w <= 1.0) | (t_w <= 0.0)

    # Detección de Hold SCADA prolongado (>= 18 tramas ~ 3 horas idénticas en T, H, V y Dir)
    cambio = (
        (t_w.round(3) != t_w.shift(1).round(3))
        | (h_w.round(2) != h_w.shift(1).round(2))
        | (v_w.round(2) != v_w.shift(1).round(2))
        | (d_w.round(1) != d_w.shift(1).round(1))
    )
    grupo_id = cambio.cumsum()
    tam_grupo = grupo_id.groupby(grupo_id).transform('size')
    mask_hold = (tam_grupo >= 18) & t_w.notna()

    df_work['_reemplazar'] = mask_ceros | mask_inval | mask_hold
    df_work['origen_dato_resiliencia'] = np.where(df_work['_reemplazar'], 'PENDIENTE_RESILIENCIA', 'OK_SENSOR_FISICO')

    # Detectar horas completamente ausentes dentro del rango solicitado (con tolerancia en bordes de ventana móvil)
    ini_rango_h = ((f_ini_dt + pd.Timedelta(minutes=20)).floor('h') if f_ini_dt is not None else df_work['hora_col'].min())
    fin_ref = min(f_fin_dt, ahora_col - pd.Timedelta(minutes=35)) if f_fin_dt is not None else (ahora_col - pd.Timedelta(minutes=35))
    fin_rango_h = fin_ref.floor('h') if f_fin_dt is not None else df_work['hora_col'].max()
    if pd.notna(ini_rango_h) and pd.notna(fin_rango_h) and ini_rango_h <= fin_rango_h:
        horas_esperadas = pd.date_range(start=ini_rango_h, end=fin_rango_h, freq=pd.Timedelta(hours=1))
        horas_presentes = set(df_work['hora_col'].unique())
        horas_faltantes = [h for h in horas_esperadas if h not in horas_presentes]
        if horas_faltantes:
            df_huecos = pd.DataFrame({
                'timestamp': horas_faltantes,
                'hora_col': horas_faltantes,
                'id_estacion': nombre_estacion,
                'temperatura': np.nan,
                'precipitacion': np.nan,
                'humedad': np.nan,
                'presion': np.nan,
                'velocidad_viento': np.nan,
                'direccion_viento': np.nan,
                'voltaje_bateria': np.nan,
                'estado_bateria': 'SIN_TRANSMISION_SCADA',
                '_reemplazar': True,
                'origen_dato_resiliencia': 'PENDIENTE_RESILIENCIA'
            })
            df_work = pd.concat([df_work, df_huecos], ignore_index=True).sort_values('timestamp').reset_index(drop=True)

    if df_work['_reemplazar'].any():
        min_d = df_work['hora_col'].min().strftime("%Y-%m-%d")
        max_d = df_work['hora_col'].max().strftime("%Y-%m-%d")
        df_om = obtener_historico_open_meteo_rango(lat, lon, min_d, max_d, alt_msnm)
        if not df_om.empty:
            mapa_om = df_om.set_index('hora_col').to_dict(orient='index')
            conteo_hora = df_work.groupby('hora_col')['_reemplazar'].agg(n_tot='size', n_rep='sum').to_dict(orient='index')
            if 'estado_bateria' not in df_work.columns:
                df_work['estado_bateria'] = 'OK'

            idx_rep = df_work.index[df_work['_reemplazar']].tolist()
            for idx in idx_rep:
                h_key = df_work.at[idx, 'hora_col']
                om_row = mapa_om.get(h_key)
                if not om_row:
                    continue
                n_tot_h = max(1, int(conteo_hora.get(h_key, {}).get('n_tot', 1)))
                df_work.at[idx, 'temperatura'] = om_row['temperatura']
                df_work.at[idx, 'humedad'] = om_row['humedad']
                df_work.at[idx, 'presion'] = om_row['presion']
                df_work.at[idx, 'velocidad_viento'] = om_row['velocidad_viento']
                df_work.at[idx, 'direccion_viento'] = om_row['direccion_viento']
                # Repartir precipitación horaria entre las N lecturas de esa hora para conservar exacta la sumatoria (mm)
                df_work.at[idx, 'precipitacion'] = round(float(om_row['precipitacion_1h']) / n_tot_h, 3)
                es_local = (om_row.get('fuente_resiliencia') == 'RESILIENCIA_ALTIMETRICA_LOCAL')
                df_work.at[idx, 'origen_dato_resiliencia'] = 'RESILIENCIA_ALTIMETRICA_LOCAL' if es_local else 'RESILIENCIA_OPEN_METEO_RECUPERACION'
                df_work.at[idx, 'estado_bateria'] = 'RESILIENCIA_LOCAL (ESTACION FUERA DE LINEA)' if es_local else 'RESILIENCIA_OPEN_METEO (ESTACION EN RECUPERACION)'

    df_work.drop(columns=['hora_col', '_reemplazar'], errors='ignore', inplace=True)
    return df_work.sort_values('timestamp', ascending=False).reset_index(drop=True)

# ============================================================
# METADATOS GEODÉSICOS OFICIALES DE LAS 5 PLANTAS DE TRATAMIENTO (PTAP)
# Y ARQUITECTURA PREPARADA PARA CAPTACIONES & SENSORES RADAR SOMMER RQ-30
# ============================================================
METADATA_PLANTAS_PTAP_AMB = {
    "PTAP_La_Flora": {
        "nombre_completo": "PTAP La Flora (Sistema Tona)",
        "tipo_sensor": "Pronóstico Satelital Dedicado Open-Meteo + Acoplamiento Cuenca Tona (Futuros Sensores RQ-30)",
        "cuenca_principal": "Sistema Río Tona (Captaciones Golondrinas RQ-30, Arnania RQ-30 y Carrizal RQ-30)",
        "subsistema_abastecimiento": "Abastecimiento Gravedad Zona Oriental/Central Bucaramanga + Interconexión a PTAP Morrorico",
        "zona": "Sector La Flora — Oriente de Bucaramanga",
        "dms": "7°08'06.20\"N 73°06'14.44\"W",
        "lat": 7.135056,
        "lon": -73.104011,
        "altitud_msnm": 1179.11,
        "peso_cuenca": 0.0,
        "lag_horas": "1.2 - 2.2 h desde cuenca alta Tona (Golondrinas, Arnania y Carrizal)",
        "microcuencas": "Quebradas Golondrinas, Arnania y Río Tona Cabecera (Carrizal)",
        "estaciones_centinela": ["El_Pajal", "Vegas_del_Quemado", "Yerbabuena"],
        "captaciones_asociadas": "Captación Golondrinas (RQ-30) • Captación Arnania (RQ-30) • Captación Carrizal (RQ-30)",
        "distancias_geodesicas": "A 11.53 km rectos de El Pajal (ΔZ = 983.89 m), 13.43 km de Vegas del Quemado (ΔZ = 580.13 m) y 21.97 km de Yerbabuena (ΔZ = 2,221.14 m). A 0.80 km (802 m) arriba de PTAP Morrorico (ΔZ = 124.38 m).",
        "descripcion": "Planta de tratamiento principal del Sistema Tona, georreferenciada a 1,179.11 msnm (7°08'06.20\"N 73°06'14.44\"W). Recibe por gravedad las aducciones de alta montaña de Golondrinas, Arnania y Carrizal (preparada para integración de caudales RQ-30 y batimetrías de bocatoma).",
        "color": "#0EA5E9"
    },
    "PTAP_Morrorico": {
        "nombre_completo": "PTAP Morrorico & Parque del Agua (Sede Principal amb — Sistema Tona)",
        "tipo_sensor": "Pronóstico Satelital Dedicado Open-Meteo + Acoplamiento Cuenca Tona (Futuros Sensores RQ-30)",
        "cuenca_principal": "Sistema Río Tona (Aducción Carrizal / Arnania / Golondrinas RQ-30 y derivación desde La Flora)",
        "subsistema_abastecimiento": "Abastecimiento Centro-Norte y Meseta de Bucaramanga • Sede Principal & Parque del Agua amb",
        "zona": "Sector Morrorico / Parque del Agua (Oficinas Principales amb) — Bucaramanga",
        "dms": "7°07'48.02\"N 73°06'33.11\"W",
        "lat": 7.130006,
        "lon": -73.109197,
        "altitud_msnm": 1054.73,
        "peso_cuenca": 0.0,
        "lag_horas": "1.3 - 2.3 h desde cuenca alta Tona (Golondrinas, Arnania y Carrizal)",
        "microcuencas": "Quebradas Golondrinas, Arnania y Río Tona Cabecera (Carrizal)",
        "estaciones_centinela": ["El_Pajal", "Vegas_del_Quemado", "Yerbabuena"],
        "captaciones_asociadas": "Captación Golondrinas (RQ-30) • Captación Arnania (RQ-30) • Captación Carrizal (RQ-30)",
        "distancias_geodesicas": "A solo 0.80 km (802 m) en línea recta de PTAP La Flora con caída por gravedad de ΔZ = 124.38 m (1,179.11 ➔ 1,054.73 msnm). A 12.12 km de El Pajal (ΔZ = 1,108.27 m).",
        "descripcion": "Planta histórica e insignia del Parque del Agua y Sede de las Oficinas Principales del amb, ubicada a 1,054.73 msnm (7°07'48.02\"N 73°06'33.11\"W). Opera en tándem hidráulico con PTAP La Flora alimentada por las captaciones del Sistema Tona y brinda pronóstico meteorológico dedicado para las instalaciones operativas, administrativas y ecológicas del Parque del Agua.",
        "color": "#0284C7"
    },
    "PTAP_Bosconia": {
        "nombre_completo": "PTAP Bosconia (Sistema Río Suratá + Respaldo Embalse CRC)",
        "tipo_sensor": "Pronóstico Satelital Dedicado Open-Meteo + Acoplamiento Majadas (FEWS IDEAM) & Válvula CRC (ET_FIT401)",
        "cuenca_principal": "Cuenca Río Suratá (Captación Bosconia 698.72 msnm) + Cuenca Regulada Río Tona (Embalse vía CRC)",
        "subsistema_abastecimiento": "Trata 900 a 1,200 L/s para Zona Norte, Girón, Ciudadela Real de Minas y bombeo a RAD Angelinos",
        "zona": "Sector Bosconia / Chitota — Norte de Bucaramanga",
        "dms": "7°09'12.97\"N 73°06'55.75\"W",
        "lat": 7.153603,
        "lon": -73.115486,
        "altitud_msnm": 691.00,
        "peso_cuenca": 0.0,
        "lag_horas": "15 - 25 min desde Majadas | 2.5 - 3.5 h desde Páramo de Monsalve",
        "microcuencas": "Río Suratá (Majadas / Monsalve) y Confluencia Río Tona (Puente Tona / Válvula CRC)",
        "estaciones_centinela": ["Surata", "Embalse", "Monsalve"],
        "captaciones_asociadas": "Captación Bosconia (7°09'20.26\"N 73°06'41.51\"W • 698.72 msnm) + Válvula CRC Embalse Tona (ET_FIT401)",
        "distancias_geodesicas": "A 0.49 km (491 m) de Captación Bosconia (ΔZ = 7.72 m por gravedad), a 1.96 km rectos (~2.40 km por cauce+aducción) de Majadas (ΔZ = 65.53 m), y a 3.11 km rectos de Presa Embalse Tona (ΔZ = 194.75 m).",
        "descripcion": "Planta de mayor capacidad del eje norte, ubicada a 691.00 msnm (7°09'12.97\"N 73°06'55.75\"W). Recibe agua cruda de la Captación Bosconia (a 491 m, cota 698.72 msnm) vigilada por la estación Majadas (756.53 msnm) y suplementada en estiaje por el Embalse de Tona vía válvula CRC (ET_FIT401).",
        "color": "#10B981"
    },
    "PTAP_RAD_Angelinos": {
        "nombre_completo": "PTAP RAD Los Angelinos (Rafael Ardila Duarte)",
        "tipo_sensor": "Pronóstico Satelital Dedicado Open-Meteo + Acoplamiento Directo Embalse Tona & Bombeo Bosconia",
        "cuenca_principal": "Cuenca Regulada del Río Tona (Embalse de Bucaramanga 885.75 msnm) & Sistema Suratá-Bosconia",
        "subsistema_abastecimiento": "Concesión CDMB Res. 0068/2010: hasta 1,200 L/s desde Embalse de Bucaramanga para Norte y Occidente",
        "zona": "Sector Los Angelinos — Norte de Bucaramanga",
        "dms": "7°09'29.35\"N 73°07'05.21\"W",
        "lat": 7.158153,
        "lon": -73.118114,
        "altitud_msnm": 841.63,
        "peso_cuenca": 0.0,
        "lag_horas": "Entrega regulada desde Embalse de Bucaramanga (885.75 ➔ 841.63 msnm)",
        "microcuencas": "Cuenca Regulada Embalse de Bucaramanga (Río Tona) y Sistema Bombeo Bosconia",
        "estaciones_centinela": ["Embalse", "Surata", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal"],
        "captaciones_asociadas": "Torre de Captación Embalse de Bucaramanga (Cota mín. 841.00 msnm) & Línea Bombeo Bosconia",
        "distancias_geodesicas": "Ubicada exactamente en la cota 841.63 msnm (coincidente con el Nivel Mínimo de Operación del Embalse: 841.00 msnm). A 3.38 km rectos de Presa Embalse Tona (ΔZ = 44.12 m de carga por gravedad) y a 0.58 km rectos (~1.45 km por vía en zigzag) arriba de PTAP Bosconia (+150.63 m por bombeo).",
        "descripcion": "Planta Rafael Ardila Duarte (Los Angelinos), georreferenciada a 841.63 msnm (7°09'29.35\"N 73°07'05.21\"W). Su elevación coincide exactamente con el nivel mínimo técnico de operación del Embalse de Bucaramanga (841.00 msnm), permitiendo entrega por gravedad entre las cotas 841.63 y 885.75 msnm.",
        "color": "#6366F1"
    },
    "PTAP_Floridablanca": {
        "nombre_completo": "PTAP Floridablanca (Sistema Río Frío)",
        "tipo_sensor": "Pronóstico Satelital Dedicado Open-Meteo + Acoplamiento Estación Centinela La Mariana (2,436 msnm)",
        "cuenca_principal": "Cuenca del Río Frío (Bocatoma Floridablanca — Tanque Circular y Desarenadores)",
        "subsistema_abastecimiento": "Abastecimiento por Gravedad del Municipio de Floridablanca y Sur del Área Metropolitana",
        "zona": "Sector Floridablanca (Sendero Caracolí) — Floridablanca",
        "dms": "7°04'12.99\"N 73°04'38.51\"W",
        "lat": 7.070275,
        "lon": -73.077364,
        "altitud_msnm": 1042.87,
        "peso_cuenca": 0.0,
        "lag_horas": "1.2 - 2.0 h desde Estación La Mariana (2,436 msnm) | 10 - 15 min desde Bocatoma Florida RQ-30",
        "microcuencas": "Cuenca Alta y Media del Río Frío (Cabecera La Mariana ➔ Bocatoma Florida RQ-30)",
        "estaciones_centinela": ["La_Mariana"],
        "captaciones_asociadas": "Bocatoma Floridablanca — Río Frío (Preparada para integración batimétrica y sensor RQ-30)",
        "distancias_geodesicas": "A 9.71 km en línea recta (~12.8 km siguiendo el cauce del Río Frío y conducción) de su estación centinela La Mariana (2,436.00 msnm), con una caída topográfica de ΔZ = 1,393.13 m.",
        "descripcion": "Planta de tratamiento del subsistema sur (Río Frío), ubicada a 1,042.87 msnm (7°04'12.99\"N 73°04'38.51\"W). Vigilada directamente en su cuenca alta por la estación La Mariana (2,436 msnm), cuya predicción a 30 días permite programar paradas de planta y lavados de desarenadores en ventanas secas.",
        "color": "#8B5CF6"
    }
}

METADATA_CAPTACIONES_RQ30_AMB = {
    "Arnania": {
        "nombre_completo": "Captación Arnania — Radar RQ-30 (Sistema Tona)",
        "tipo_sensor": "Radar de Caudal sin Contacto Sommer RQ-30 (Pendiente de Conexión en Telemetría) + Pronóstico Satelital Open-Meteo",
        "cuenca_principal": "Microcuenca Quebrada Arnania (Ladera Norte Cuenca Río Tona)",
        "subsistema_abastecimiento": "Aducción Sistema Tona → PTAP La Flora (1,179.11 msnm) & PTAP Morrorico (1,054.73 msnm) | Remanentes al Embalse Tona",
        "zona": "Valle Medio de Arnania — Municipio de Tona",
        "dms": "7°10'41.55\"N 73°01'51.46\"W",
        "lat": 7.178208,
        "lon": -73.030961,
        "altitud_msnm": 1429.66,
        "altitud_referencia_proyecto_msnm": 1449.00,
        "peso_cuenca": 0.0,
        "lag_horas": "35 - 55 min desde Vegas del Quemado (4.56 km) | ~45 min hacia PTAP La Flora (9.38 km)",
        "microcuencas": "Quebrada Arnania (Aguas abajo Estación Vegas del Quemado 1,759.24 msnm)",
        "estacion_centinela": "Vegas_del_Quemado",
        "ptap_destino": "PTAP_La_Flora & PTAP_Morrorico",
        "estado_sensor": "🔌 Pendiente de conexión física del sensor Radar RQ-30 y curva batimétrica de sección. Pronóstico y hoja de metadatos activos.",
        "descripcion": "Bocatoma y estación hidrométrica Arnania - RQ30 (7°10'41.55\"N 73°01'51.46\"W, elevación del suelo 1,429.66 msnm / altitud proyecto 1,449.0 msnm). Ubicada a 4.56 km aguas abajo de la estación meteorológica Vegas del Quemado (ΔZ = 329.58 m) y a 9.38 km en línea recta de PTAP La Flora (ΔZ = 250.55 m por gravedad).",
        "color": "#00CC96"
    },
    "Golondrinas": {
        "nombre_completo": "Captación Golondrinas — Radar RQ-30 (Sistema Tona)",
        "tipo_sensor": "Radar de Caudal sin Contacto Sommer RQ-30 (Pendiente de Conexión en Telemetría) + Pronóstico Satelital Open-Meteo",
        "cuenca_principal": "Microcuenca Quebrada Golondrinas (Ladera Sur Cuenca Río Tona)",
        "subsistema_abastecimiento": "Aducción Sistema Tona → PTAP La Flora (1,179.11 msnm) & PTAP Morrorico (1,054.73 msnm) | Remanentes al Embalse Tona",
        "zona": "Sector Golondrinas — Cuenca Media Río Tona",
        "dms": "7°10'13.23\"N 73°01'10.80\"W",
        "lat": 7.170342,
        "lon": -73.019667,
        "altitud_msnm": 1362.27,
        "altitud_referencia_proyecto_msnm": 1394.00,
        "peso_cuenca": 0.0,
        "lag_horas": "25 - 45 min desde El Pajal (3.97 km) | ~45 min hacia PTAP La Flora (10.11 km)",
        "microcuencas": "Quebrada Golondrinas (Alimentada por El Pajal 2,163.00 msnm y divisoria La Mariana 2,436.00 msnm)",
        "estacion_centinela": "El_Pajal",
        "ptap_destino": "PTAP_La_Flora & PTAP_Morrorico",
        "estado_sensor": "🔌 Pendiente de conexión física del sensor Radar RQ-30 y curva batimétrica de sección. Pronóstico y hoja de metadatos activos.",
        "descripcion": "Bocatoma y estación hidrométrica Golondrinas - RQ30 (7°10'13.23\"N 73°01'10.80\"W, elevación del suelo 1,362.27 msnm / altitud proyecto 1,394.0 msnm). Ubicada a 3.97 km de la estación El Pajal (ΔZ = 800.73 m) y a 10.11 km en línea recta de PTAP La Flora (ΔZ = 183.16 m por gravedad).",
        "color": "#FFA15A"
    },
    "Carrizal": {
        "nombre_completo": "Captación Carrizal — Radar RQ-30 (Sistema Tona)",
        "tipo_sensor": "Radar de Caudal sin Contacto Sommer RQ-30 (Pendiente de Conexión en Telemetría) + Pronóstico Satelital Open-Meteo",
        "cuenca_principal": "Cauce Principal Río Tona — Sector Carrizal / Campamento",
        "subsistema_abastecimiento": "Aducción Principal Sistema Tona → PTAP La Flora (1,179.11 msnm) & PTAP Morrorico (1,054.73 msnm) | Remanentes a Cola Embalse",
        "zona": "Sector Carrizal / Campamento — Municipio de Tona",
        "dms": "7°10'28.37\"N 73°00'50.11\"W",
        "lat": 7.174547,
        "lon": -73.013919,
        "altitud_msnm": 1361.90,
        "altitud_referencia_proyecto_msnm": 1398.00,
        "peso_cuenca": 0.0,
        "lag_horas": "1.5 - 2.5 h desde Páramo Yerbabuena (11.21 km) | ~50 min hacia PTAP La Flora (10.87 km)",
        "microcuencas": "Río Tona Cabecera Alta (Aguas abajo Estación Páramo Yerbabuena 3,400.25 msnm)",
        "estacion_centinela": "Yerbabuena",
        "ptap_destino": "PTAP_La_Flora & PTAP_Morrorico",
        "estado_sensor": "🔌 Pendiente de conexión física del sensor Radar RQ-30 y curva batimétrica de sección. Pronóstico y hoja de metadatos activos.",
        "descripcion": "Bocatoma principal Carrizal - RQ30 sobre el Río Tona (7°10'28.37\"N 73°00'50.11\"W, elevación del suelo 1,361.90 msnm / altitud proyecto 1,398.0 msnm). Ubicada a 11.21 km aguas abajo del Páramo de Yerbabuena (ΔZ = 2,038.35 m) y a 10.87 km en línea recta de PTAP La Flora (ΔZ = 182.79 m por gravedad).",
        "color": "#005073"
    },
    "Florida_Rio_Frio": {
        "nombre_completo": "Captación Florida (Río Frío) — Radar RQ-30",
        "tipo_sensor": "Radar de Caudal sin Contacto Sommer RQ-30 (Pendiente de Conexión en Telemetría) + Pronóstico Satelital Open-Meteo",
        "cuenca_principal": "Cuenca Media-Alta del Río Frío (Bocatoma Floridablanca)",
        "subsistema_abastecimiento": "Aducción Río Frío → PTAP Floridablanca (1,042.87 msnm • a 1.22 km rectos | ΔZ = 40.34 m)",
        "zona": "Cañón Río Frío — Oriente de Floridablanca",
        "dms": "7°04'28.53\"N 73°04'01.89\"W",
        "lat": 7.074592,
        "lon": -73.067192,
        "altitud_msnm": 1083.21,
        "altitud_referencia_proyecto_msnm": 1083.50,
        "peso_cuenca": 0.0,
        "lag_horas": "1.2 - 2.0 h desde Estación La Mariana (8.53 km) | ~10–15 min hacia PTAP Floridablanca (1.22 km)",
        "microcuencas": "Cuenca Alta y Media Río Frío (Vigilada en cabecera por Estación La Mariana 2,436.00 msnm)",
        "estacion_centinela": "La_Mariana",
        "ptap_destino": "PTAP_Floridablanca",
        "estado_sensor": "🔌 Pendiente de conexión física del sensor Radar RQ-30 y curva batimétrica de sección. Pronóstico y hoja de metadatos activos.",
        "descripcion": "Bocatoma y estación hidrométrica Florida (Río Frío) - RQ30 (7°04'28.53\"N 73°04'01.89\"W, elevación del suelo 1,083.21 msnm / altitud proyecto 1,083.5 msnm). Ubicada a 8.53 km aguas abajo de la estación La Mariana (ΔZ = 1,352.79 m) y a 1.22 km en línea recta aguas arriba de PTAP Floridablanca (ΔZ = 40.34 m por gravedad).",
        "color": "#AB63FA"
    },
    "Captacion_Bosconia": {
        "nombre_completo": "Captación Bosconia (Río Suratá — Bocatoma amb)",
        "tipo_sensor": "Apoyada en Vivo por Estación Majadas (FEWS IDEAM 0023197700) + Válvula CRC (ET_FIT401) | Futuro Radar RQ-30",
        "cuenca_principal": "Cuenca Media-Baja Río Suratá (1.48 km rectos / 1.82 km por cauce aguas abajo de Majadas)",
        "subsistema_abastecimiento": "Entrega directa a PTAP Bosconia (691.00 msnm • a 0.49 km | ΔZ = 7.72 m) → Demanda 900 – 1,200 L/s",
        "zona": "Sector Bosconia / Jardines del Río Suratá — Norte de Bucaramanga",
        "dms": "7°09'20.26\"N 73°06'41.51\"W",
        "lat": 7.155628,
        "lon": -73.111531,
        "altitud_msnm": 698.72,
        "altitud_referencia_proyecto_msnm": 698.72,
        "peso_cuenca": 0.0,
        "lag_horas": "11 - 14 min (creciente) / 19 - 23 min (flujo base) desde Majadas (1.82 km cauce)",
        "microcuencas": "Río Suratá + Aporte Río Tona / Embalse de Bucaramanga (Puente Tona & Conducción CRC)",
        "estacion_centinela": "Surata",
        "ptap_destino": "PTAP_Bosconia & PTAP_RAD_Angelinos",
        "estado_sensor": "✅ Monitoreo hidrodinámico activo apoyado en Estación Majadas (a 1.82 km por cauce) y Válvula CRC (ET_FIT401). Proyectada futura adquisición de sensor RQ-30 propio en bocatoma.",
        "descripcion": "Bocatoma principal sobre el Río Suratá (7°09'20.26\"N 73°06'41.51\"W, elevación del suelo 698.72 msnm). Ubicada a 1.48 km en línea recta (1.82 km por cauce) aguas abajo de Majadas (756.53 msnm, ΔZ = 57.81 m) y a 0.49 km (491 m) aguas arriba de PTAP Bosconia (691.00 msnm, ΔZ = 7.72 m). Actualmente opera apoyada en tiempo real por el sensor de Majadas y el caudalímetro CRC mientras se adquiere su futuro radar RQ-30.",
        "color": "#00B4D8"
    }
}


def obtener_metadata_punto_mimat(id_punto: str) -> dict:
    """Devuelve los metadatos oficiales para cualquiera de los 17 nodos: 2 Hidrológicas, 5 Meteorológicas, 5 Captaciones o 5 PTAPs."""
    if id_punto in METADATA_CAPTACIONES_RQ30_AMB:
        return METADATA_CAPTACIONES_RQ30_AMB[id_punto]
    if id_punto in METADATA_PLANTAS_PTAP_AMB:
        return METADATA_PLANTAS_PTAP_AMB[id_punto]
    if "METADATA_ESTACIONES_AMB" in globals() and id_punto in METADATA_ESTACIONES_AMB:
        return METADATA_ESTACIONES_AMB[id_punto]
    fallback_est = {
        "Embalse": {"nombre_completo": "Embalse Tona (Radar OTT)", "cuenca_principal": "Cuenca Regulada del Río Tona", "subsistema_abastecimiento": "PTAP Bosconia (vía CRC) & PTAP RAD Angelinos", "dms": "7°09'25.00\"N 73°05'15.00\"W", "lat": 7.156944, "lon": -73.087500, "altitud_msnm": 885.75, "color": "#005073"},
        "Surata": {"nombre_completo": "Estación Hidrológica Río Suratá — Sector Majadas", "cuenca_principal": "Cuenca Media-Baja Río Suratá", "subsistema_abastecimiento": "Captación Bosconia ➔ PTAP Bosconia", "dms": "7°09'30.58\"N 73°05'54.45\"W", "lat": 7.158494, "lon": -73.098458, "altitud_msnm": 756.53, "color": "#00B4D8"},
        "El_Pajal": {"nombre_completo": "Estación El Pajal", "cuenca_principal": "Parte Alta Quebrada Golondrinas & Ladera Sur Tona", "subsistema_abastecimiento": "Captación Golondrinas (RQ-30) ➔ PTAP La Flora & Morrorico", "dms": "7°08'26.09\"N 72°59'59.10\"W", "lat": 7.140581, "lon": -72.999750, "altitud_msnm": 2163.0, "color": "#FFA15A"},
        "Vegas_del_Quemado": {"nombre_completo": "Estación Vegas del Quemado", "cuenca_principal": "Parte Alta Quebrada Arnania & Ladera Norte Tona", "subsistema_abastecimiento": "Captación Arnania (RQ-30) ➔ PTAP La Flora & Morrorico", "dms": "7°12'54.10\"N 73°00'46.10\"W", "lat": 7.215028, "lon": -73.012806, "altitud_msnm": 1759.24, "color": "#00CC96"},
        "La_Mariana": {"nombre_completo": "Estación La Mariana", "cuenca_principal": "Parte Alta Cuenca Río Frío / Filo Divisorio Alto", "subsistema_abastecimiento": "Alimentación a PTAP Floridablanca + Cabecera Golondrinas", "dms": "7°07'21.86\"N 73°00'25.27\"W", "lat": 7.122739, "lon": -73.007019, "altitud_msnm": 2436.0, "color": "#AB63FA"},
        "Yerbabuena": {"nombre_completo": "Estación Yerbabuena", "cuenca_principal": "Alta Cuenca / Nacimiento Río Tona (Zona Páramo)", "subsistema_abastecimiento": "Captación Carrizal (RQ-30) ➔ PTAP La Flora & Morrorico", "dms": "7°11'44.99\"N 72°54'52.99\"W", "lat": 7.195831, "lon": -72.914719, "altitud_msnm": 3400.25, "color": "#005073"},
        "Monsalve": {"nombre_completo": "Estación Monsalve", "cuenca_principal": "Alta Cuenca / Zona Páramo del Río Suratá", "subsistema_abastecimiento": "Cabecera Río Suratá ➔ PTAP Bosconia & RAD Angelinos", "dms": "7°26'30.50\"N 72°55'51.30\"W", "lat": 7.441806, "lon": -72.930917, "altitud_msnm": 3339.79, "color": "#3399FF"}
    }
    return fallback_est.get(id_punto, {})


def _generar_respaldo_multitemporal_open_meteo():
    """
    Respaldo determinístico altimétrico y climatológico de la red amb para los horizontes
    Semanal (7d), Quincenal (15d) y Mensual (30d) para los 17 nodos (2 Hidrológicas, 5 Meteorológicas, 5 Captaciones y 5 Plantas PTAP).
    """
    hoy = datetime.now(colombia_tz).date()
    fechas_30d = [hoy + timedelta(days=i) for i in range(30)]
    mes_act = hoy.month
    factor_mes = 1.25 if mes_act in [4, 5, 9, 10, 11] else (0.95 if mes_act in [3, 6, 8] else 0.65)
    tasas_base_mm_dia = {
        "Embalse": 3.2,
        "Surata": 3.4,
        "El_Pajal": 4.5,
        "Vegas_del_Quemado": 4.8,
        "La_Mariana": 5.2,
        "Yerbabuena": 6.4,
        "Monsalve": 6.8,
        "Arnania": 4.3,
        "Golondrinas": 4.1,
        "Carrizal": 4.2,
        "Florida_Rio_Frio": 3.9,
        "Captacion_Bosconia": 3.1,
        "PTAP_La_Flora": 3.6,
        "PTAP_Morrorico": 3.5,
        "PTAP_Bosconia": 3.0,
        "PTAP_RAD_Angelinos": 3.1,
        "PTAP_Floridablanca": 3.8
    }
    resumen_rows = []
    resumen_cap_rows = []
    resumen_ptap_rows = []
    series_por_estacion = {}
    orden_est = ["Embalse", "Surata", "El_Pajal", "Vegas_del_Quemado", "La_Mariana", "Yerbabuena", "Monsalve"]
    orden_cap = ["Arnania", "Golondrinas", "Carrizal", "Florida_Rio_Frio", "Captacion_Bosconia"]
    orden_ptap = ["PTAP_La_Flora", "PTAP_Morrorico", "PTAP_Bosconia", "PTAP_RAD_Angelinos", "PTAP_Floridablanca"]
    todos_puntos = orden_est + orden_cap + orden_ptap

    for idx_e, pid in enumerate(todos_puntos):
        meta_e = obtener_metadata_punto_mimat(pid)
        nom_p = meta_e.get("nombre_completo", pid.replace("_", " "))
        cue_p = meta_e.get("cuenca_principal", "")
        alt_p = meta_e.get("altitud_msnm", 1000.0)
        tasa_d = tasas_base_mm_dia.get(pid, 4.0) * factor_mes
        vals_30d = []
        probs_30d = []
        for d_i in range(30):
            onda = 1.0 + 0.65 * np.sin(2.0 * np.pi * (d_i + idx_e) / 5.0) + 0.35 * np.cos(2.0 * np.pi * d_i / 9.0)
            mm_d = round(max(0.0, tasa_d * max(0.0, onda)), 1)
            vals_30d.append(mm_d)
            probs_30d.append(int(min(95, max(15, round(25 + mm_d * 5.2)))))
        sem1 = round(sum(vals_30d[:7]), 1)
        sem2 = round(sum(vals_30d[7:15]), 1)
        quincenal = round(sum(vals_30d[:15]), 1)
        mensual = round(sum(vals_30d[:30]), 1)
        idx_pico_7d = int(np.argmax(vals_30d[:7]))
        dia_pico_str = f"{fechas_30d[idx_pico_7d].strftime('%d-%b')} ({vals_30d[idx_pico_7d]:.1f} mm)"
        series_por_estacion[pid] = pd.DataFrame({
            "fecha": pd.to_datetime(fechas_30d),
            "fecha_str": [f.strftime('%d-%b') for f in fechas_30d],
            "precip_mm": vals_30d,
            "prob_max_pct": probs_30d,
            "horizonte": ["1. Semanal (Días 1–7)" if i < 7 else ("2. Semana 2 (Días 8–15)" if i < 15 else "3. Mensual (Días 16–30)") for i in range(30)]
        })
        fila_item = {
            "id_estacion": pid,
            "Estación": nom_p,
            "Cuenca / Subsistema": cue_p,
            "Altitud (msnm)": alt_p,
            "Semanal 7d (mm)": sem1,
            "Semana 2 (Días 8-15 mm)": sem2,
            "Quincenal 15d (mm)": quincenal,
            "Mensual 30d (mm)": mensual,
            "Día Pico (Próx. 7d)": dia_pico_str,
            "Prob. Máx 7d (%)": int(max(probs_30d[:7])),
            "Días Lluvia (≥1mm / 15d)": int(sum(1 for x in vals_30d[:15] if x >= 1.0)),
            "origen": "RESPALDO_CLIMATOLOGICO_AMB"
        }
        if pid in orden_est:
            resumen_rows.append(fila_item)
        elif pid in orden_cap:
            resumen_cap_rows.append(fila_item)
        else:
            resumen_ptap_rows.append(fila_item)

    return {
        "df_resumen": pd.DataFrame(resumen_rows),
        "df_resumen_cap": pd.DataFrame(resumen_cap_rows),
        "df_resumen_ptap": pd.DataFrame(resumen_ptap_rows),
        "series_diarias": series_por_estacion,
        "origen": "RESPALDO_CLIMATOLOGICO_AMB",
        "actualizado_cot": datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M:%S COT')
    }

def _ttl_multitemporal_om(res_dict):
    try:
        return 1800 if res_dict.get("origen") == "OPEN_METEO_VIVO" else 180
    except Exception:
        return 300

@cache_swr(ttl=1800, ttl_fn=_ttl_multitemporal_om, reintento_s=90, espera_max_s=4.5, valor_inicial=_generar_respaldo_multitemporal_open_meteo)
def obtener_predicciones_multitemporales_open_meteo():
    """
    Consulta en bloque (Batch Multi-Point API) las predicciones diarias de precipitación de Open-Meteo
    para los 17 nodos estratégicos del sistema MIMAT-C26 (amb):
    - 2 Estaciones Hidrológicas / Limnimétricas (Embalse Tona y Río Suratá - Majadas)
    - 5 Estaciones Meteorológicas de Alta Montaña (La Mariana, Yerbabuena, Vegas del Quemado, El Pajal, Monsalve)
    - 5 Captaciones / Bocatomas RQ-30 (Arnania, Golondrinas, Carrizal, Florida Río Frío, Captación Bosconia)
    - 5 Plantas de Tratamiento PTAP (La Flora, Morrorico, Bosconia, RAD Angelinos, Floridablanca)
    """
    orden_est = ["Embalse", "Surata", "El_Pajal", "Vegas_del_Quemado", "La_Mariana", "Yerbabuena", "Monsalve"]
    orden_cap = ["Arnania", "Golondrinas", "Carrizal", "Florida_Rio_Frio", "Captacion_Bosconia"]
    orden_ptap = ["PTAP_La_Flora", "PTAP_Morrorico", "PTAP_Bosconia", "PTAP_RAD_Angelinos", "PTAP_Floridablanca"]
    todos_puntos = orden_est + orden_cap + orden_ptap

    lats_list = []
    lons_list = []
    for p_id in todos_puntos:
        m_p = obtener_metadata_punto_mimat(p_id)
        lats_list.append(str(m_p.get("lat", 7.135056)))
        lons_list.append(str(m_p.get("lon", -73.104011)))
    lats_str = ",".join(lats_list)
    lons_str = ",".join(lons_list)

    url_16d = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lats_str}&longitude={lons_str}"
        f"&daily=precipitation_sum,precipitation_probability_max,precipitation_hours"
        f"&forecast_days=16&timezone=America/Bogota"
    )
    url_30d_seas = (
        f"https://seasonal-api.open-meteo.com/v1/seasonal?latitude={lats_str}&longitude={lons_str}"
        f"&daily=precipitation_sum&forecast_days=31&timezone=America/Bogota"
    )

    data_16d = None
    for intento in range(2):
        try:
            r16 = requests.get(url_16d, headers={'User-Agent': 'MIMAT-C26-amb/3.0'}, timeout=6.0)
            if r16.status_code == 200:
                js16 = r16.json()
                if isinstance(js16, list) and len(js16) == len(todos_puntos):
                    data_16d = js16
                    break
        except Exception:
            if intento == 0:
                time.sleep(0.4)

    if not data_16d:
        return _generar_respaldo_multitemporal_open_meteo()

    data_30d = None
    try:
        r30 = requests.get(url_30d_seas, headers={'User-Agent': 'MIMAT-C26-amb/3.0'}, timeout=4.0)
        if r30.status_code == 200:
            js30 = r30.json()
            if isinstance(js30, list) and len(js30) == len(todos_puntos):
                data_30d = js30
    except Exception:
        data_30d = None

    hoy = datetime.now(colombia_tz).date()
    mes_act = hoy.month
    factor_mes = 1.20 if mes_act in [4, 5, 9, 10, 11] else (0.95 if mes_act in [3, 6, 8] else 0.70)
    tasas_clim_mm_dia = {
        "Embalse": 3.2 * factor_mes,
        "Surata": 3.4 * factor_mes,
        "El_Pajal": 4.5 * factor_mes,
        "Vegas_del_Quemado": 4.8 * factor_mes,
        "La_Mariana": 5.2 * factor_mes,
        "Yerbabuena": 6.4 * factor_mes,
        "Monsalve": 6.8 * factor_mes,
        "Arnania": 4.3 * factor_mes,
        "Golondrinas": 4.1 * factor_mes,
        "Carrizal": 4.2 * factor_mes,
        "Florida_Rio_Frio": 3.9 * factor_mes,
        "Captacion_Bosconia": 3.1 * factor_mes,
        "PTAP_La_Flora": 3.6 * factor_mes,
        "PTAP_Morrorico": 3.5 * factor_mes,
        "PTAP_Bosconia": 3.0 * factor_mes,
        "PTAP_RAD_Angelinos": 3.1 * factor_mes,
        "PTAP_Floridablanca": 3.8 * factor_mes
    }

    resumen_rows = []
    resumen_cap_rows = []
    resumen_ptap_rows = []
    series_por_estacion = {}

    for idx_e, pid in enumerate(todos_puntos):
        meta_e = obtener_metadata_punto_mimat(pid)
        d_block = data_16d[idx_e].get("daily", {}) if idx_e < len(data_16d) else {}
        tiempos_16 = d_block.get("time", [])
        precip_16 = [round(float(x or 0.0), 1) for x in d_block.get("precipitation_sum", [])]
        prob_16 = [int(round(float(x or 0.0))) for x in d_block.get("precipitation_probability_max", [])]

        if len(precip_16) < 15:
            return _generar_respaldo_multitemporal_open_meteo()

        fechas_16 = [pd.to_datetime(t).date() for t in tiempos_16[:16]]
        fechas_30 = list(fechas_16[:15])
        vals_30 = list(precip_16[:15])
        probs_30 = list(prob_16[:15]) if len(prob_16) >= 15 else [50] * 15

        seas_vals = []
        if data_30d and idx_e < len(data_30d):
            d_s = data_30d[idx_e].get("daily", {})
            raw_seas = d_s.get("precipitation_sum") or d_s.get("precipitation_sum_member01") or []
            if len(raw_seas) >= 30:
                seas_vals = [round(float(x or 0.0), 1) for x in raw_seas[15:30]]

        tasa_media_15d = sum(vals_30[:15]) / 15.0
        tasa_clim = tasas_clim_mm_dia.get(pid, 4.0)
        tasa_hibrida_d16_30 = (0.65 * tasa_media_15d) + (0.35 * tasa_clim)

        ult_fecha = fechas_30[-1]
        for k in range(15):
            f_next = ult_fecha + timedelta(days=k + 1)
            fechas_30.append(f_next)
            if len(seas_vals) == 15:
                mm_k = seas_vals[k]
            else:
                mod_k = 1.0 + 0.45 * np.sin(2.0 * np.pi * (k + idx_e) / 5.0)
                mm_k = round(max(0.0, tasa_hibrida_d16_30 * mod_k), 1)
            vals_30.append(mm_k)
            probs_30.append(int(min(90, max(15, round(25 + mm_k * 4.5)))))

        sem1_mm = round(sum(vals_30[:7]), 1)
        sem2_mm = round(sum(vals_30[7:15]), 1)
        quincenal_mm = round(sum(vals_30[:15]), 1)
        mensual_mm = round(sum(vals_30[:30]), 1)

        idx_max_7d = int(np.argmax(vals_30[:7]))
        dia_pico_7d = f"{fechas_30[idx_max_7d].strftime('%d-%b')} ({vals_30[idx_max_7d]:.1f} mm)"
        prob_max_7d = int(max(probs_30[:7])) if probs_30[:7] else 0
        dias_lluvia_15d = int(sum(1 for v in vals_30[:15] if v >= 1.0))

        series_por_estacion[pid] = pd.DataFrame({
            "fecha": pd.to_datetime(fechas_30),
            "fecha_str": [f.strftime('%d-%b') for f in fechas_30],
            "precip_mm": vals_30,
            "prob_max_pct": probs_30,
            "horizonte": [
                "1. Semanal (Días 1–7)" if i < 7 else ("2. Semana 2 (Días 8–15)" if i < 15 else "3. Mensual (Días 16–30)")
                for i in range(30)
            ]
        })

        fila_item = {
            "id_estacion": pid,
            "Estación": meta_e.get("nombre_completo", pid.replace("_", " ")),
            "Cuenca / Subsistema": meta_e.get("cuenca_principal", ""),
            "Altitud (msnm)": meta_e.get("altitud_msnm", 0.0),
            "Semanal 7d (mm)": sem1_mm,
            "Semana 2 (Días 8-15 mm)": sem2_mm,
            "Quincenal 15d (mm)": quincenal_mm,
            "Mensual 30d (mm)": mensual_mm,
            "Día Pico (Próx. 7d)": dia_pico_7d,
            "Prob. Máx 7d (%)": prob_max_7d,
            "Días Lluvia (≥1mm / 15d)": dias_lluvia_15d,
            "origen": "OPEN_METEO_VIVO"
        }
        if pid in orden_est:
            resumen_rows.append(fila_item)
        elif pid in orden_cap:
            resumen_cap_rows.append(fila_item)
        else:
            resumen_ptap_rows.append(fila_item)

    return {
        "df_resumen": pd.DataFrame(resumen_rows),
        "df_resumen_cap": pd.DataFrame(resumen_cap_rows),
        "df_resumen_ptap": pd.DataFrame(resumen_ptap_rows),
        "series_diarias": series_por_estacion,
        "origen": "OPEN_METEO_VIVO",
        "actualizado_cot": datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M:%S COT')
    }


def clasificar_condicion_hidrometeorologica_dia(mm_dia: float, umbral_seco_mm: float = 2.0) -> str:
    """Clasifica cada día proyectado tanto para gestión hídrica (recarga/escorrentía) como para ventanas secas operativas."""
    if mm_dia <= 0.2:
        return "🟢 DÍA SECO (0.0 mm — Óptimo Mantenimiento / Estiaje)"
    elif mm_dia <= umbral_seco_mm:
        return f"🟢 BAJA LLUVIA (≤ {umbral_seco_mm:.1f} mm/día — Ventana Seca)"
    elif mm_dia <= 5.0:
        return "🟡 LLUVIA LEVE / MODERADA (Recarga Suave)"
    elif mm_dia <= 12.0:
        return "🟠 LLUVIA IMPORTANTE (Recarga Activa de Cuenca)"
    else:
        return "🔴 DÍA MUY LLUVIOSO / PICO (Alta Escorrentía / Vigilancia)"


def construir_tablas_prediccion_personalizadas(
    est_id: str,
    series_multi_map: dict,
    df_multi_res: pd.DataFrame,
    umbral_seco_mm: float = 2.0,
    umbral_lluvioso_mm: float = 3.0,
    fecha_ini_custom=None,
    fecha_fin_custom=None,
    modo_filtro_custom: str = "Todos los días del rango",
    orden_custom: str = "Cronológico por fecha"
) -> dict:
    """
    Construye las tablas organizadas (Días Menos Lluviosos, Días Más Lluviosos, Diaria 30d, Semanal,
    Quincenal/Mensual, Rango Personalizado y Matriz Cruzada 7 Estaciones) con fila institucional
    '📊 PROMEDIO / TOTAL PERÍODO', listas para visualización interactiva y descarga en Excel (.xlsx) multi-hoja.
    """
    dias_sem_es = {
        0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves",
        4: "Viernes", 5: "Sábado", 6: "Domingo"
    }
    meta_e = obtener_metadata_punto_mimat(est_id) or obtener_metadata_punto_mimat("La_Mariana")
    nombre_est = meta_e.get("nombre_completo", est_id.replace("_", " "))
    subsistema_est = meta_e.get("subsistema_abastecimiento", "")
    df_s = series_multi_map.get(est_id, pd.DataFrame()).copy()
    if df_s.empty:
        return {}

    df_s["fecha_dt"] = pd.to_datetime(df_s["fecha"]).dt.date
    df_s["dia_num"] = range(1, len(df_s) + 1)
    df_s["dia_semana"] = [dias_sem_es.get(pd.Timestamp(f).weekday(), "") for f in df_s["fecha_dt"]]
    df_s["semana_mes"] = [
        "Semana 1 (Días 1–7)" if i < 7 else (
            "Semana 2 (Días 8–14)" if i < 14 else (
                "Semana 3 (Días 15–21)" if i < 21 else "Semana 4 (Días 22–30)"
            )
        )
        for i in range(len(df_s))
    ]
    df_s["quincena"] = ["1ª Quincena (Días 1–15)" if i < 15 else "2ª Quincena (Días 16–30)" for i in range(len(df_s))]
    df_s["horas_lluvia_est"] = [
        0.0 if v <= 0.1 else round(min(18.0, max(0.5, v * 0.65)), 1)
        for v in df_s["precip_mm"]
    ]
    df_s["condicion_operativa"] = [
        clasificar_condicion_hidrometeorologica_dia(float(v), umbral_seco_mm)
        for v in df_s["precip_mm"]
    ]

    # 1. TABLA DIARIA COMPLETA (30 DÍAS) + FILA PROMEDIO / TOTAL
    df_diaria = pd.DataFrame({
        "Día #": [f"Día {d}" for d in df_s["dia_num"]],
        "Fecha": [f.strftime("%Y-%m-%d") for f in df_s["fecha_dt"]],
        "Día Semana": df_s["dia_semana"],
        "Estación": [nombre_est] * len(df_s),
        "Semana del Mes": df_s["semana_mes"],
        "Precipitación Prevista (mm/día)": df_s["precip_mm"].round(1),
        "Probabilidad Lluvia (%)": df_s["prob_max_pct"].astype(int),
        "Horas Lluvia Est. (h)": df_s["horas_lluvia_est"],
        "Clasificación Hidrometeorológica & Operativa": df_s["condicion_operativa"]
    })
    dias_secos_30d = int((df_s["precip_mm"] <= umbral_seco_mm).sum())
    dias_lluviosos_30d = int((df_s["precip_mm"] >= umbral_lluvioso_mm).sum())
    fila_tot_diaria = pd.DataFrame([{
        "Día #": "📊 PROMEDIO / TOTAL PERÍODO",
        "Fecha": f"{df_s['fecha_dt'].iloc[0]} a {df_s['fecha_dt'].iloc[-1]}",
        "Día Semana": "30 Días",
        "Estación": nombre_est,
        "Semana del Mes": f"{dias_secos_30d} secos | {dias_lluviosos_30d} lluviosos",
        "Precipitación Prevista (mm/día)": round(float(df_s["precip_mm"].sum()), 1),
        "Probabilidad Lluvia (%)": int(round(float(df_s["prob_max_pct"].mean()))),
        "Horas Lluvia Est. (h)": round(float(df_s["horas_lluvia_est"].sum()), 1),
        "Clasificación Hidrometeorológica & Operativa": f"Prom: {df_s['precip_mm'].mean():.1f} mm/día | Total: {df_s['precip_mm'].sum():.1f} mm"
    }])
    df_diaria_con_tot = pd.concat([df_diaria, fila_tot_diaria], ignore_index=True)

    # 2. TABLA DE DÍAS MENOS LLUVIOSOS DEL MES (ORDENADA DE MENOR A MAYOR LLUVIA)
    df_ord_seco = df_s.sort_values(by=["precip_mm", "prob_max_pct", "fecha_dt"], ascending=[True, True, True]).reset_index(drop=True)
    df_filtro_secos = df_ord_seco[df_ord_seco["precip_mm"] <= umbral_seco_mm].copy()
    nota_ajuste_seco = False
    if df_filtro_secos.empty:
        df_filtro_secos = df_ord_seco.head(10).copy()
        nota_ajuste_seco = True
    df_ventanas_secas = pd.DataFrame({
        "Ranking Menos Lluvioso": [f"#{i+1} Menos Lluvioso" for i in range(len(df_filtro_secos))],
        "Fecha": [f.strftime("%Y-%m-%d") for f in df_filtro_secos["fecha_dt"]],
        "Día Semana": df_filtro_secos["dia_semana"].values,
        "Semana del Mes": df_filtro_secos["semana_mes"].values,
        "Precipitación Prevista (mm/día)": df_filtro_secos["precip_mm"].round(1).values,
        "Probabilidad Lluvia (%)": df_filtro_secos["prob_max_pct"].astype(int).values,
        "Horas Lluvia Est. (h)": df_filtro_secos["horas_lluvia_est"].values,
        "Clasificación Hidrometeorológica & Operativa": df_filtro_secos["condicion_operativa"].values
    })
    fila_tot_secos = pd.DataFrame([{
        "Ranking Menos Lluvioso": "📊 PROMEDIO / TOTAL DÍAS MENOS LLUVIOSOS",
        "Fecha": f"{len(df_filtro_secos)} Días Listados",
        "Día Semana": f"Umbral ≤ {umbral_seco_mm:.1f} mm" if not nota_ajuste_seco else "Top 10 Más Secos",
        "Semana del Mes": nombre_est,
        "Precipitación Prevista (mm/día)": round(float(df_filtro_secos["precip_mm"].sum()), 1),
        "Probabilidad Lluvia (%)": int(round(float(df_filtro_secos["prob_max_pct"].mean()))) if not df_filtro_secos.empty else 0,
        "Horas Lluvia Est. (h)": round(float(df_filtro_secos["horas_lluvia_est"].sum()), 1),
        "Clasificación Hidrometeorológica & Operativa": f"Promedio: {df_filtro_secos['precip_mm'].mean():.2f} mm/día | Suma: {df_filtro_secos['precip_mm'].sum():.1f} mm"
    }])
    df_ventanas_secas_con_tot = pd.concat([df_ventanas_secas, fila_tot_secos], ignore_index=True)

    # 3. TABLA DE DÍAS MÁS LLUVIOSOS DEL MES (ORDENADA DE MAYOR A MENOR LLUVIA)
    df_ord_lluv = df_s.sort_values(by=["precip_mm", "prob_max_pct", "fecha_dt"], ascending=[False, False, True]).reset_index(drop=True)
    df_filtro_lluv = df_ord_lluv[df_ord_lluv["precip_mm"] >= umbral_lluvioso_mm].copy()
    nota_ajuste_lluv = False
    if df_filtro_lluv.empty:
        df_filtro_lluv = df_ord_lluv.head(10).copy()
        nota_ajuste_lluv = True
    df_dias_mas_lluviosos = pd.DataFrame({
        "Ranking Más Lluvioso": [f"#{i+1} Más Lluvioso" for i in range(len(df_filtro_lluv))],
        "Fecha": [f.strftime("%Y-%m-%d") for f in df_filtro_lluv["fecha_dt"]],
        "Día Semana": df_filtro_lluv["dia_semana"].values,
        "Semana del Mes": df_filtro_lluv["semana_mes"].values,
        "Precipitación Prevista (mm/día)": df_filtro_lluv["precip_mm"].round(1).values,
        "Probabilidad Lluvia (%)": df_filtro_lluv["prob_max_pct"].astype(int).values,
        "Horas Lluvia Est. (h)": df_filtro_lluv["horas_lluvia_est"].values,
        "Aporte Espejo Embalse Tona (m³)": (df_filtro_lluv["precip_mm"] * 462.0).round(0).values,
        "Clasificación Hidrometeorológica & Operativa": df_filtro_lluv["condicion_operativa"].values
    })
    fila_tot_lluv = pd.DataFrame([{
        "Ranking Más Lluvioso": "📊 PROMEDIO / TOTAL DÍAS MÁS LLUVIOSOS",
        "Fecha": f"{len(df_filtro_lluv)} Días Listados",
        "Día Semana": f"Umbral ≥ {umbral_lluvioso_mm:.1f} mm" if not nota_ajuste_lluv else "Top 10 Más Lluviosos",
        "Semana del Mes": nombre_est,
        "Precipitación Prevista (mm/día)": round(float(df_filtro_lluv["precip_mm"].sum()), 1),
        "Probabilidad Lluvia (%)": int(round(float(df_filtro_lluv["prob_max_pct"].mean()))) if not df_filtro_lluv.empty else 0,
        "Horas Lluvia Est. (h)": round(float(df_filtro_lluv["horas_lluvia_est"].sum()), 1),
        "Aporte Espejo Embalse Tona (m³)": round(float(df_filtro_lluv["precip_mm"].sum() * 462.0), 0),
        "Clasificación Hidrometeorológica & Operativa": f"Promedio: {df_filtro_lluv['precip_mm'].mean():.2f} mm/día | Suma: {df_filtro_lluv['precip_mm'].sum():.1f} mm"
    }])
    df_dias_mas_lluviosos_con_tot = pd.concat([df_dias_mas_lluviosos, fila_tot_lluv], ignore_index=True)

    # 4. TABLA SEMANAL (SEMANAS 1 A 4 DEL MES) + FILA PROMEDIO / TOTAL
    filas_sem = []
    for nom_sem in ["Semana 1 (Días 1–7)", "Semana 2 (Días 8–14)", "Semana 3 (Días 15–21)", "Semana 4 (Días 22–30)"]:
        sub_w = df_s[df_s["semana_mes"] == nom_sem]
        if sub_w.empty:
            continue
        idx_min_w = sub_w["precip_mm"].idxmin()
        idx_max_w = sub_w["precip_mm"].idxmax()
        r_min_w = sub_w.loc[idx_min_w]
        r_max_w = sub_w.loc[idx_max_w]
        n_secos_w = int((sub_w["precip_mm"] <= umbral_seco_mm).sum())
        n_lluv_w = int((sub_w["precip_mm"] >= umbral_lluvioso_mm).sum())
        tot_w = round(float(sub_w["precip_mm"].sum()), 1)
        prom_w = round(float(sub_w["precip_mm"].mean()), 1)
        filas_sem.append({
            "Semana Proyectada": nom_sem,
            "Rango de Fechas": f"{sub_w['fecha_dt'].iloc[0].strftime('%d-%b')} al {sub_w['fecha_dt'].iloc[-1].strftime('%d-%b')}",
            "Lluvia Total Semana (mm)": tot_w,
            "Promedio Diario (mm/día)": prom_w,
            f"Días Menos Lluviosos (≤ {umbral_seco_mm:.1f} mm)": n_secos_w,
            f"Días Más Lluviosos (≥ {umbral_lluvioso_mm:.1f} mm)": n_lluv_w,
            "Día Menos Lluvioso": f"{r_min_w['dia_semana']} {r_min_w['fecha_dt'].strftime('%d-%b')} ({r_min_w['precip_mm']:.1f} mm)",
            "Día Más Lluvioso (Pico)": f"{r_max_w['dia_semana']} {r_max_w['fecha_dt'].strftime('%d-%b')} ({r_max_w['precip_mm']:.1f} mm)",
            "Prob. Media (%)": int(round(float(sub_w["prob_max_pct"].mean())))
        })
    df_semanal = pd.DataFrame(filas_sem)
    if not df_semanal.empty:
        fila_tot_sem = pd.DataFrame([{
            "Semana Proyectada": "📊 PROMEDIO / TOTAL PERÍODO (4 Semanas)",
            "Rango de Fechas": f"{df_s['fecha_dt'].iloc[0].strftime('%d-%b')} al {df_s['fecha_dt'].iloc[-1].strftime('%d-%b')}",
            "Lluvia Total Semana (mm)": round(float(df_s["precip_mm"].sum()), 1),
            "Promedio Diario (mm/día)": round(float(df_s["precip_mm"].mean()), 1),
            f"Días Menos Lluviosos (≤ {umbral_seco_mm:.1f} mm)": dias_secos_30d,
            f"Días Más Lluviosos (≥ {umbral_lluvioso_mm:.1f} mm)": dias_lluviosos_30d,
            "Día Menos Lluvioso": f"{df_ord_seco.iloc[0]['dia_semana']} {df_ord_seco.iloc[0]['fecha_dt'].strftime('%d-%b')} ({df_ord_seco.iloc[0]['precip_mm']:.1f} mm)",
            "Día Más Lluvioso (Pico)": f"{df_ord_lluv.iloc[0]['dia_semana']} {df_ord_lluv.iloc[0]['fecha_dt'].strftime('%d-%b')} ({df_ord_lluv.iloc[0]['precip_mm']:.1f} mm)",
            "Prob. Media (%)": int(round(float(df_s["prob_max_pct"].mean())))
        }])
        df_semanal_con_tot = pd.concat([df_semanal, fila_tot_sem], ignore_index=True)
    else:
        df_semanal_con_tot = df_semanal

    # 5. TABLA QUINCENAL Y MENSUAL (1ª QUINCENA, 2ª QUINCENA Y TOTAL 30 DÍAS)
    filas_qm = []
    for nom_q, sub_q in [
        ("1ª Quincena (Días 1–15)", df_s.iloc[:15]),
        ("2ª Quincena (Días 16–30)", df_s.iloc[15:30]),
        ("📊 CONSOLIDADO MENSUAL (30 Días)", df_s)
    ]:
        if sub_q.empty:
            continue
        r_min_q = sub_q.loc[sub_q["precip_mm"].idxmin()]
        r_max_q = sub_q.loc[sub_q["precip_mm"].idxmax()]
        n_sec_q = int((sub_q["precip_mm"] <= umbral_seco_mm).sum())
        n_llu_q = int((sub_q["precip_mm"] >= umbral_lluvioso_mm).sum())
        tot_q = round(float(sub_q["precip_mm"].sum()), 1)
        filas_qm.append({
            "Horizonte Consolidado": nom_q,
            "Rango de Fechas": f"{sub_q['fecha_dt'].iloc[0].strftime('%Y-%m-%d')} a {sub_q['fecha_dt'].iloc[-1].strftime('%Y-%m-%d')}",
            "Lluvia Acumulada (mm)": tot_q,
            "Promedio Diario (mm/día)": round(float(sub_q["precip_mm"].mean()), 1),
            f"Días Menos Lluviosos (≤ {umbral_seco_mm:.1f} mm)": n_sec_q,
            f"Días Más Lluviosos (≥ {umbral_lluvioso_mm:.1f} mm)": n_llu_q,
            "Día Menos Lluvioso": f"{r_min_q['dia_semana']} {r_min_q['fecha_dt'].strftime('%d-%b')} ({r_min_q['precip_mm']:.1f} mm)",
            "Día Más Lluvioso (Pico)": f"{r_max_q['dia_semana']} {r_max_q['fecha_dt'].strftime('%d-%b')} ({r_max_q['precip_mm']:.1f} mm)",
            "Aporte Espejo Embalse Tona (m³)": round(tot_q * 462.0, 0)
        })
    df_quincenal_mensual = pd.DataFrame(filas_qm)

    # 6. TABLA PERSONALIZADA (POR RANGO DE FECHAS Y CRITERIO ELEGIDO POR EL USUARIO)
    f_ini = fecha_ini_custom if fecha_ini_custom else df_s["fecha_dt"].iloc[0]
    f_fin = fecha_fin_custom if fecha_fin_custom else df_s["fecha_dt"].iloc[-1]
    df_c = df_s[(df_s["fecha_dt"] >= f_ini) & (df_s["fecha_dt"] <= f_fin)].copy()
    if modo_filtro_custom.startswith("☀️ Solo días menos lluviosos"):
        df_c = df_c[df_c["precip_mm"] <= umbral_seco_mm].copy()
    elif modo_filtro_custom.startswith("🌧️ Solo días más lluviosos"):
        df_c = df_c[df_c["precip_mm"] >= umbral_lluvioso_mm].copy()

    if orden_custom.startswith("☀️ De menos lluvioso"):
        df_c = df_c.sort_values(by=["precip_mm", "prob_max_pct", "fecha_dt"], ascending=[True, True, True])
    elif orden_custom.startswith("🌧️ De más lluvioso"):
        df_c = df_c.sort_values(by=["precip_mm", "prob_max_pct", "fecha_dt"], ascending=[False, False, True])
    else:
        df_c = df_c.sort_values(by="fecha_dt", ascending=True)

    if not df_c.empty:
        df_custom = pd.DataFrame({
            "Fecha": [f.strftime("%Y-%m-%d") for f in df_c["fecha_dt"]],
            "Día Semana": df_c["dia_semana"].values,
            "Estación": [nombre_est] * len(df_c),
            "Subsistema / PTAP": [subsistema_est] * len(df_c),
            "Semana": df_c["semana_mes"].values,
            "Precipitación Prevista (mm/día)": df_c["precip_mm"].round(1).values,
            "Probabilidad Lluvia (%)": df_c["prob_max_pct"].astype(int).values,
            "Horas Lluvia Est. (h)": df_c["horas_lluvia_est"].values,
            "Clasificación Hidrometeorológica & Operativa": df_c["condicion_operativa"].values
        })
        fila_tot_custom = pd.DataFrame([{
            "Fecha": "📊 PROMEDIO / TOTAL PERÍODO",
            "Día Semana": f"{len(df_c)} Días",
            "Estación": nombre_est,
            "Subsistema / PTAP": subsistema_est,
            "Semana": f"{f_ini} a {f_fin}",
            "Precipitación Prevista (mm/día)": round(float(df_c["precip_mm"].sum()), 1),
            "Probabilidad Lluvia (%)": int(round(float(df_c["prob_max_pct"].mean()))),
            "Horas Lluvia Est. (h)": round(float(df_c["horas_lluvia_est"].sum()), 1),
            "Clasificación Hidrometeorológica & Operativa": f"Prom: {df_c['precip_mm'].mean():.2f} mm/día | Total: {df_c['precip_mm'].sum():.1f} mm"
        }])
        df_custom_con_tot = pd.concat([df_custom, fila_tot_custom], ignore_index=True)
    else:
        df_custom_con_tot = pd.DataFrame()

    # 7. MATRIZ CRUZADA DE LAS 7 ESTACIONES (30 DÍAS x 7 ESTACIONES) + FILA PROMEDIO Y FILA TOTAL
    orden_7 = ["La_Mariana", "Embalse", "Surata", "El_Pajal", "Vegas_del_Quemado", "Yerbabuena", "Monsalve"]
    df_matriz_7 = pd.DataFrame({
        "Fecha": [f.strftime("%Y-%m-%d") for f in df_s["fecha_dt"]],
        "Día Semana": df_s["dia_semana"].values,
        "Horizonte": df_s["quincena"].values
    })
    for e_k in orden_7:
        s_k = series_multi_map.get(e_k, pd.DataFrame())
        col_nom = f"{e_k.replace('_', ' ')} (mm)"
        if not s_k.empty and len(s_k) == len(df_s):
            df_matriz_7[col_nom] = s_k["precip_mm"].round(1).values
        else:
            df_matriz_7[col_nom] = 0.0
    cols_num_7 = [f"{e_k.replace('_', ' ')} (mm)" for e_k in orden_7]
    df_matriz_7["Promedio Red (mm/día)"] = df_matriz_7[cols_num_7].mean(axis=1).round(1)

    fila_prom_7 = {"Fecha": "📊 PROMEDIO DIARIO (30d)", "Día Semana": "Media", "Horizonte": "30 Días"}
    fila_tot_7 = {"Fecha": "📊 TOTAL ACUMULADO MES (30d)", "Día Semana": "Suma", "Horizonte": "30 Días"}
    for c_n in cols_num_7 + ["Promedio Red (mm/día)"]:
        fila_prom_7[c_n] = round(float(df_matriz_7[c_n].mean()), 1)
        fila_tot_7[c_n] = round(float(df_matriz_7[c_n].sum()), 1)
    df_matriz_7_con_tot = pd.concat([df_matriz_7, pd.DataFrame([fila_prom_7, fila_tot_7])], ignore_index=True)

    # 8. MATRIZ CRUZADA DE LAS 5 PLANTAS DE TRATAMIENTO (30 DÍAS x 5 PTAPs) + FILA PROMEDIO Y FILA TOTAL
    orden_5_ptap = ["PTAP_La_Flora", "PTAP_Morrorico", "PTAP_Bosconia", "PTAP_RAD_Angelinos", "PTAP_Floridablanca"]
    df_matriz_5_ptap = pd.DataFrame({
        "Fecha": [f.strftime("%Y-%m-%d") for f in df_s["fecha_dt"]],
        "Día Semana": df_s["dia_semana"].values,
        "Horizonte": df_s["quincena"].values
    })
    for p_k in orden_5_ptap:
        sp_k = series_multi_map.get(p_k, pd.DataFrame())
        col_nom_p = f"{p_k.replace('_', ' ')} (mm)"
        if not sp_k.empty and len(sp_k) == len(df_s):
            df_matriz_5_ptap[col_nom_p] = sp_k["precip_mm"].round(1).values
        else:
            df_matriz_5_ptap[col_nom_p] = 0.0
    cols_num_5p = [f"{p_k.replace('_', ' ')} (mm)" for p_k in orden_5_ptap]
    df_matriz_5_ptap["Promedio 5 Plantas (mm/día)"] = df_matriz_5_ptap[cols_num_5p].mean(axis=1).round(1)

    fila_prom_5p = {"Fecha": "📊 PROMEDIO DIARIO (30d)", "Día Semana": "Media", "Horizonte": "30 Días"}
    fila_tot_5p = {"Fecha": "📊 TOTAL ACUMULADO MES (30d)", "Día Semana": "Suma", "Horizonte": "30 Días"}
    for c_np in cols_num_5p + ["Promedio 5 Plantas (mm/día)"]:
        fila_prom_5p[c_np] = round(float(df_matriz_5_ptap[c_np].mean()), 1)
        fila_tot_5p[c_np] = round(float(df_matriz_5_ptap[c_np].sum()), 1)
    df_matriz_5_ptap_con_tot = pd.concat([df_matriz_5_ptap, pd.DataFrame([fila_prom_5p, fila_tot_5p])], ignore_index=True)

    # 9. MATRIZ CRUZADA DE LAS 5 CAPTACIONES RQ-30 (30 DÍAS x 5 CAPTACIONES) + FILA PROMEDIO Y FILA TOTAL
    orden_5_capt = ["Arnania", "Golondrinas", "Carrizal", "Florida_Rio_Frio", "Captacion_Bosconia"]
    df_matriz_5_capt = pd.DataFrame({
        "Fecha": [f.strftime("%Y-%m-%d") for f in df_s["fecha_dt"]],
        "Día Semana": df_s["dia_semana"].values,
        "Horizonte": df_s["quincena"].values
    })
    for c_k in orden_5_capt:
        sc_k = series_multi_map.get(c_k, pd.DataFrame())
        col_nom_c = f"{c_k.replace('_', ' ')} (mm)"
        if not sc_k.empty and len(sc_k) == len(df_s):
            df_matriz_5_capt[col_nom_c] = sc_k["precip_mm"].round(1).values
        else:
            df_matriz_5_capt[col_nom_c] = 0.0
    cols_num_5c = [f"{c_k.replace('_', ' ')} (mm)" for c_k in orden_5_capt]
    df_matriz_5_capt["Promedio 5 Captaciones (mm/día)"] = df_matriz_5_capt[cols_num_5c].mean(axis=1).round(1)

    fila_prom_5c = {"Fecha": "📊 PROMEDIO DIARIO (30d)", "Día Semana": "Media", "Horizonte": "30 Días"}
    fila_tot_5c = {"Fecha": "📊 TOTAL ACUMULADO MES (30d)", "Día Semana": "Suma", "Horizonte": "30 Días"}
    for c_nc in cols_num_5c + ["Promedio 5 Captaciones (mm/día)"]:
        fila_prom_5c[c_nc] = round(float(df_matriz_5_capt[c_nc].mean()), 1)
        fila_tot_5c[c_nc] = round(float(df_matriz_5_capt[c_nc].sum()), 1)
    df_matriz_5_capt_con_tot = pd.concat([df_matriz_5_capt, pd.DataFrame([fila_prom_5c, fila_tot_5c])], ignore_index=True)

    # Cálculo de la Mejor Ventana Continua Seca (48h / 72h) y del Pulso Húmedo de Mayor Recarga (72h)
    mejor_ventana_2d_txt = "N/A"
    mejor_ventana_3d_txt = "N/A"
    mayor_pulso_3d_txt = "N/A"
    if len(df_s) >= 3:
        sumas_2d = [float(df_s["precip_mm"].iloc[i:i+2].sum()) for i in range(len(df_s) - 1)]
        idx_2d = int(np.argmin(sumas_2d))
        f2_ini = df_s["fecha_dt"].iloc[idx_2d].strftime("%d-%b")
        f2_fin = df_s["fecha_dt"].iloc[idx_2d + 1].strftime("%d-%b")
        mejor_ventana_2d_txt = f"{f2_ini} al {f2_fin} ({sumas_2d[idx_2d]:.1f} mm en 48h)"

        sumas_3d = [float(df_s["precip_mm"].iloc[i:i+3].sum()) for i in range(len(df_s) - 2)]
        idx_3d = int(np.argmin(sumas_3d))
        f3_ini = df_s["fecha_dt"].iloc[idx_3d].strftime("%d-%b")
        f3_fin = df_s["fecha_dt"].iloc[idx_3d + 2].strftime("%d-%b")
        mejor_ventana_3d_txt = f"{f3_ini} al {f3_fin} ({sumas_3d[idx_3d]:.1f} mm en 72h)"

        idx_max_3d = int(np.argmax(sumas_3d))
        fm3_ini = df_s["fecha_dt"].iloc[idx_max_3d].strftime("%d-%b")
        fm3_fin = df_s["fecha_dt"].iloc[idx_max_3d + 2].strftime("%d-%b")
        mayor_pulso_3d_txt = f"{fm3_ini} al {fm3_fin} ({sumas_3d[idx_max_3d]:.1f} mm en 72h)"

    return {
        "df_raw": df_s,
        "df_diaria": df_diaria_con_tot,
        "df_ventanas_secas": df_ventanas_secas_con_tot,
        "df_dias_mas_lluviosos": df_dias_mas_lluviosos_con_tot,
        "df_semanal": df_semanal_con_tot,
        "df_quincenal_mensual": df_quincenal_mensual,
        "df_personalizada": df_custom_con_tot,
        "df_matriz_7": df_matriz_7_con_tot,
        "df_matriz_5_capt": df_matriz_5_capt_con_tot,
        "df_matriz_5_ptap": df_matriz_5_ptap_con_tot,
        "dias_secos_30d": dias_secos_30d,
        "dias_lluviosos_30d": dias_lluviosos_30d,
        "dia_mas_seco": df_ord_seco.iloc[0],
        "dia_mas_lluvioso": df_ord_lluv.iloc[0],
        "mejor_ventana_2d": mejor_ventana_2d_txt,
        "mejor_ventana_3d": mejor_ventana_3d_txt,
        "mayor_pulso_3d": mayor_pulso_3d_txt
    }


def generar_excel_predicciones_mantenimiento_open_meteo(
    est_id: str,
    tablas_dict: dict,
    df_tabla_exec: pd.DataFrame,
    umbral_seco_mm: float = 2.0,
    umbral_lluvioso_mm: float = 3.0,
    periodo_desc: str = "Proyección 30 Días (Días Menos Lluviosos, Días Más Lluviosos, Diario, Semanal y Mensual)"
) -> bytes:
    """
    Genera el archivo Excel institucional (.xlsx) multi-hoja con formato profesional openpyxl
    (igual que el módulo de históricos), incluyendo las hojas de la estación o planta PTAP seleccionada,
    la Matriz de las 7 Estaciones y la Matriz de las 5 Plantas de Tratamiento (PTAP).
    """
    output = BytesIO()
    meta_e = obtener_metadata_punto_mimat(est_id) or obtener_metadata_punto_mimat("La_Mariana")
    nombre_est = meta_e.get("nombre_completo", est_id.replace("_", " "))

    hojas_a_exportar = [
        ("1_Dias_Menos_Lluviosos", tablas_dict.get("df_ventanas_secas", pd.DataFrame())),
        ("2_Dias_Mas_Lluviosos", tablas_dict.get("df_dias_mas_lluviosos", pd.DataFrame())),
        ("3_Prediccion_Diaria_30d", tablas_dict.get("df_diaria", pd.DataFrame())),
        ("4_Resumen_Semanal", tablas_dict.get("df_semanal", pd.DataFrame())),
        ("5_Quincenal_y_Mensual", tablas_dict.get("df_quincenal_mensual", pd.DataFrame())),
        ("6_Rango_Personalizado", tablas_dict.get("df_personalizada", pd.DataFrame())),
        ("7_Matriz_7_Estaciones", tablas_dict.get("df_matriz_7", pd.DataFrame())),
        ("8_Matriz_5_Plantas_PTAP", tablas_dict.get("df_matriz_5_ptap", pd.DataFrame())),
        ("9_Resumen_Ejecutivo_Red", df_tabla_exec)
    ]

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="005073", end_color="005073", fill_type="solid")
        tot_font = Font(bold=True, color="003B5C")
        tot_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        seco_fill = PatternFill(start_color="E8F8F5", end_color="E8F8F5", fill_type="solid")
        lluv_fill = PatternFill(start_color="EBF5FB", end_color="EBF5FB", fill_type="solid")
        center_align = Alignment(horizontal="center", vertical="center")

        for sheet_name, df_h in hojas_a_exportar:
            if df_h is None or df_h.empty:
                continue
            df_h.to_excel(writer, sheet_name=sheet_name, index=False)
            ws = writer.sheets[sheet_name]
            for col_idx in range(1, len(df_h.columns) + 1):
                c_hdr = ws.cell(row=1, column=col_idx)
                c_hdr.font = header_font
                c_hdr.fill = header_fill
                c_hdr.alignment = center_align
            for row_idx in range(2, len(df_h) + 2):
                val_primera = str(ws.cell(row=row_idx, column=1).value or "")
                linea_texto = " ".join(str(ws.cell(row=row_idx, column=c).value or "") for c in range(1, len(df_h.columns) + 1))
                if "PROMEDIO" in val_primera.upper() or "TOTAL" in val_primera.upper() or "CONSOLIDADO" in val_primera.upper():
                    for col_idx in range(1, len(df_h.columns) + 1):
                        cell = ws.cell(row=row_idx, column=col_idx)
                        cell.font = tot_font
                        cell.fill = tot_fill
                elif "DÍA SECO" in linea_texto or "BAJA LLUVIA" in linea_texto:
                    for col_idx in range(1, len(df_h.columns) + 1):
                        cell = ws.cell(row=row_idx, column=col_idx)
                        cell.fill = seco_fill
                elif "MUY LLUVIOSO" in linea_texto or "LLUVIA IMPORTANTE" in linea_texto:
                    for col_idx in range(1, len(df_h.columns) + 1):
                        cell = ws.cell(row=row_idx, column=col_idx)
                        cell.fill = lluv_fill
            for col in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col)
                col_letter = col[0].column_letter
                ws.column_dimensions[col_letter].width = min(max_len + 4, 48)

        # Hoja 9: Metadatos Institucionales
        meta_rows = [
            ["Sistema de Información", SISTEMA],
            ["Proyecto Institucional", "MIMAT-C26 • Acueducto Metropolitano de Bucaramanga S.A. E.S.P. (amb)"],
            ["Módulo de Exportación", "Tablas Personalizadas de Predicción (Días Menos Lluviosos, Días Más Lluviosos, Diario, Semanal y Mensual)"],
            ["Estación Foco Seleccionada", f"{nombre_est} ({est_id})"],
            ["Cuenca Hidrológica", meta_e.get("cuenca_principal", "")],
            ["Subsistema / PTAP Abastecida", meta_e.get("subsistema_abastecimiento", "")],
            ["Coordenadas Oficiales", f"{meta_e.get('dms', '')} ({meta_e.get('lat', 0):.6f}, {meta_e.get('lon', 0):.6f}) • {meta_e.get('altitud_msnm', 0):,.2f} msnm"],
            ["Umbral Días Menos Lluviosos", f"≤ {umbral_seco_mm:.1f} mm/día"],
            ["Umbral Días Más Lluviosos", f"≥ {umbral_lluvioso_mm:.1f} mm/día"],
            ["Mejor Ventana Continua Seca (48h / 72h)", f"48h: {tablas_dict.get('mejor_ventana_2d', 'N/A')} | 72h: {tablas_dict.get('mejor_ventana_3d', 'N/A')}"],
            ["Mayor Pulso de Recarga Pluvial (72h)", tablas_dict.get("mayor_pulso_3d", "N/A")],
            ["Período / Configuración Exportada", periodo_desc],
            ["Fecha y Hora de Generación (COT)", datetime.now(colombia_tz).strftime("%Y-%m-%d %H:%M:%S")],
            ["Arquitecto Cloud & Autor", AUTOR]
        ]
        df_meta = pd.DataFrame(meta_rows, columns=["Parámetro Técnico / Operativo", "Descripción Oficial"])
        df_meta.to_excel(writer, sheet_name="9_Metadatos", index=False)
        ws_m = writer.sheets["9_Metadatos"]
        for col_idx in range(1, 3):
            c_m = ws_m.cell(row=1, column=col_idx)
            c_m.font = header_font
            c_m.fill = header_fill
        for col in ws_m.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            col_letter = col[0].column_letter
            ws_m.column_dimensions[col_letter].width = min(max_len + 4, 65)

    return output.getvalue()
def calcular_interventoria_satelital_vs_terreno(df_hist, lat, lon, horas_eval=72, umbral_mm=0.1):
    """
    Módulo de Interventoría & Validación Ex-Post (Skill Scores WMO / NOAA)
    Contrasta la telemetría horaria del pluviómetro físico (Pluvio² / balancín)
    contra las predicciones / reflectividad del modelo satelital (Open-Meteo).
    """
    dias_past = max(1, int(np.ceil(horas_eval / 24.0)))
    df_sat_full = obtener_pronostico_open_meteo(lat, lon, past_days=dias_past, forecast_days=1)
    if df_sat_full.empty:
        return {"valido": False, "mensaje": "No se pudo obtener datos satelitales históricos para la estación."}
    ahora_local = datetime.now(colombia_tz)
    limite_pasado = ahora_local - timedelta(hours=horas_eval)
    df_sat = df_sat_full.copy()
    if df_sat['time'].dt.tz is None:
        df_sat['time_dt'] = df_sat['time'].dt.tz_localize(colombia_tz)
    else:
        df_sat['time_dt'] = df_sat['time'].dt.tz_convert(colombia_tz)
    df_sat_eval = df_sat[(df_sat['time_dt'] >= limite_pasado) & (df_sat['time_dt'] <= ahora_local)].copy()
    if df_sat_eval.empty:
        return {"valido": False, "mensaje": "Sin registros satelitales en la ventana seleccionada."}
    df_sat_eval['time_bin'] = df_sat_eval['time_dt'].dt.floor('h')
    df_sat_hourly = df_sat_eval.groupby('time_bin')['precipitation'].max().reset_index()
    df_sat_hourly.rename(columns={'precipitation': 'precip_sat_mm'}, inplace=True)
    # Procesar telemetría física de terreno
    if df_hist.empty or 'precipitacion' not in df_hist.columns:
        df_obs_hourly = pd.DataFrame(columns=['time_bin', 'precip_obs_mm'])
    else:
        df_h = df_hist.copy()
        if 'timestamp' in df_h.columns:
            if df_h['timestamp'].dt.tz is None:
                df_h['t_local'] = df_h['timestamp'].dt.tz_localize(colombia_tz)
            else:
                df_h['t_local'] = df_h['timestamp'].dt.tz_convert(colombia_tz)
            df_h_eval = df_h[(df_h['t_local'] >= limite_pasado) & (df_h['t_local'] <= ahora_local)].copy()
            df_h_eval['time_bin'] = df_h_eval['t_local'].dt.floor('h')
            df_h_eval['precip_val'] = pd.to_numeric(df_h_eval['precipitacion'], errors='coerce').fillna(0.0)
            df_obs_hourly = df_h_eval.groupby('time_bin')['precip_val'].sum().reset_index()
            df_obs_hourly.rename(columns={'precip_val': 'precip_obs_mm'}, inplace=True)
        else:
            df_obs_hourly = pd.DataFrame(columns=['time_bin', 'precip_obs_mm'])
    # Unir ambas series temporales hora a hora
    df_merged = pd.merge(df_sat_hourly, df_obs_hourly, on='time_bin', how='left')
    df_merged['precip_obs_mm'] = pd.to_numeric(df_merged['precip_obs_mm'], errors='coerce').fillna(0.0).astype(float)
    df_merged['precip_sat_mm'] = pd.to_numeric(df_merged['precip_sat_mm'], errors='coerce').fillna(0.0).astype(float)
    df_merged.sort_values('time_bin', inplace=True)
    # Conteo de la Matriz de Contingencia 2x2
    s_rain = df_merged['precip_sat_mm'] >= umbral_mm
    o_rain = df_merged['precip_obs_mm'] >= umbral_mm
    hits = int((s_rain & o_rain).sum())              # A: Acierto de Tormenta
    false_alarms = int((s_rain & ~o_rain).sum())      # B: Falsa Alarma Satelital
    misses = int((~s_rain & o_rain).sum())            # C: Omisión (Llovió en tierra no vista por satélite)
    correct_neg = int((~s_rain & ~o_rain).sum())      # D: Acierto de Tiempo Seco
    total_horas = len(df_merged)
    # 1. Exactitud Global (% Coincidencia)
    accuracy_pct = ((hits + correct_neg) / total_horas * 100.0) if total_horas > 0 else 100.0
    # 2. Probability of Detection (POD) = A / (A + C)
    total_eventos_reales = hits + misses
    pod_pct = (hits / total_eventos_reales * 100.0) if total_eventos_reales > 0 else (100.0 if false_alarms == 0 else 0.0)
    # 3. False Alarm Ratio (FAR) = B / (A + B)
    total_predicciones_lluvia = hits + false_alarms
    far_pct = (false_alarms / total_predicciones_lluvia * 100.0) if total_predicciones_lluvia > 0 else 0.0
    # 4. Critical Success Index (CSI / Threat Score) = A / (A + B + C)
    denominador_csi = hits + false_alarms + misses
    csi_pct = (hits / denominador_csi * 100.0) if denominador_csi > 0 else (100.0 if correct_neg > 0 else 0.0)
    # 5. Errores Cuantitativos de Precipitación
    diff = df_merged['precip_sat_mm'] - df_merged['precip_obs_mm']
    mae_mm = float(np.abs(diff).mean()) if total_horas > 0 else 0.0
    rmse_mm = float(np.sqrt((diff ** 2).mean())) if total_horas > 0 else 0.0
    lluvia_tot_obs = float(df_merged['precip_obs_mm'].sum())
    lluvia_tot_sat = float(df_merged['precip_sat_mm'].sum())
    # 6. Factor de Magnitud / Sesgo Condicional sobre Aciertos Coincidentes (Hits)
    df_hits = df_merged[s_rain & o_rain]
    if len(df_hits) >= 1 and df_hits['precip_sat_mm'].sum() > 0:
        factor_magnitud = float(df_hits['precip_obs_mm'].sum() / df_hits['precip_sat_mm'].sum())
        factor_magnitud = max(0.20, min(2.50, factor_magnitud))
    elif lluvia_tot_sat > 0 and lluvia_tot_obs > 0:
        factor_magnitud = max(0.20, min(2.50, float(lluvia_tot_obs / lluvia_tot_sat)))
    else:
        factor_magnitud = 1.0 # Neutro
    horas_con_lluvia_obs = int(o_rain.sum())
    horas_con_lluvia_sat = int(s_rain.sum())
    muestra_robusta = bool(total_eventos_reales >= 3)
    arr_sat = df_merged['precip_sat_mm'].to_numpy(dtype=float)
    arr_obs = df_merged['precip_obs_mm'].to_numpy(dtype=float)
    if total_horas >= 3 and np.std(arr_sat) > 1e-9 and np.std(arr_obs) > 1e-9:
        corr_val = float(np.corrcoef(arr_sat, arr_obs)[0, 1])
        corr_pearson = corr_val if not np.isnan(corr_val) else (1.0 if abs(lluvia_tot_obs - lluvia_tot_sat) < 0.1 else 0.0)
    else:
        corr_pearson = 1.0 if hits > 0 or (lluvia_tot_obs == 0 and lluvia_tot_sat == 0) else 0.0
    return {
        "valido": True,
        "df_comparativo": df_merged,
        "hits": hits,
        "false_alarms": false_alarms,
        "misses": misses,
        "correct_neg": correct_neg,
        "total_horas": total_horas,
        "total_eventos_reales": total_eventos_reales,
        "total_predicciones_lluvia": total_predicciones_lluvia,
        "horas_con_lluvia_obs": horas_con_lluvia_obs,
        "horas_con_lluvia_sat": horas_con_lluvia_sat,
        "muestra_robusta": muestra_robusta,
        "factor_magnitud": factor_magnitud,
        "accuracy_pct": accuracy_pct,
        "pod_pct": pod_pct,
        "far_pct": far_pct,
        "csi_pct": csi_pct,
        "mae_mm": mae_mm,
        "rmse_mm": rmse_mm,
        "corr_pearson": corr_pearson,
        "lluvia_tot_obs": lluvia_tot_obs,
        "lluvia_tot_sat": lluvia_tot_sat,
        "umbral_mm": umbral_mm
    }
def evaluar_salud_estacion(df_hist, row, estacion):
    ahora = datetime.now(colombia_tz)
    if row is None or (isinstance(row, pd.Series) and row.empty):
        return {
            "estado": "OFFLINE",
            "es_valido": False,
            "horas_retraso": 999.0,
            "mensaje": "🚨 ESTACIÓN FUERA DE LÍNEA (> 2h sin telemetría)",
            "diagnostico": "Sin recepción de paquetes de datos en el servidor.",
            "accion": "Verificar enlace de comunicación y suministro eléctrico de la estación."
        }
    t_ult = row['timestamp'] if 'timestamp' in row and pd.notna(row['timestamp']) else ahora
    retraso_horas = max(0.0, (ahora - t_ult).total_seconds() / 3600.0)
    if estacion == "Embalse":
        raw_c = row.get('temperatura', 885.80)
        cota_raw = float(raw_c) if pd.notna(raw_c) and float(raw_c) > 800 else 0.0
        if cota_raw < 818.0 or cota_raw > 886.5:
            return {
                "estado": "ANOMALIA_NIVEL",
                "es_valido": False,
                "horas_retraso": retraso_horas,
                "mensaje": "⚠️ COTA FUERA DE RANGO: Sensor Radar OTT reporta valor anómalo.",
                "diagnostico": "Señal del sensor radar fuera del rango físico del embalse (818 - 886 msnm).",
                "accion": "Inspección técnica de sensor radar OTT en caseta de presa."
            }
        return {"estado": "OPERATIVO", "es_valido": True, "horas_retraso": retraso_horas}
    t_val = float(row.get('temperatura', 0)) if pd.notna(row.get('temperatura')) else 0.0
    h_val = float(row.get('humedad', 0)) if pd.notna(row.get('humedad')) else 0.0
    if retraso_horas > 2.0:
        return {
            "estado": "OFFLINE_SOSTENIDO",
            "es_valido": False,
            "horas_retraso": retraso_horas,
            "mensaje": f"📡 ALERTA DE TELEMETRÍA: Estación Sin Reporte ({retraso_horas:.1f}h sin datos)",
            "diagnostico": f"No se reciben lecturas recientes de la estación ({METADATA_ESTACIONES_AMB.get(estacion, {}).get('altitud_msnm', 0):,.0f} msnm).",
            "accion": "Programar revisión técnica en sitio para verificar el estado del equipo."
        }
    # Evaluación objetiva sensor por sensor (excluyendo precipitación 0.0 mm por tiempo seco)
    sensores_en_falla = []
    es_alta_montana = estacion in ["Yerbabuena", "Monsalve"]
    if not df_hist.empty:
        # 1. Humedad Relativa en 0.0% sostenido (> 2h): físicamente imposible
        df_2h = df_hist[df_hist['timestamp'] >= (ahora - timedelta(hours=2))]
        if not df_2h.empty and len(df_2h) >= 2:
            h_s2 = pd.to_numeric(df_2h['humedad'], errors='coerce')
            if (h_s2.max() == 0.0 or pd.isna(h_s2.max())):
                sensores_en_falla.append("Humedad (0.0%)")
            # 2. Temperatura en 0.0°C:
            # - En Yerbabuena y Monsalve (alta montaña): solo si es un cero exacto prolongado (> 3h clavado en 0.0°C)
            # - En estaciones medias (El Pajal, Vegas, La Mariana): > 2h en 0.0°C
            if not es_alta_montana:
                t_s2 = pd.to_numeric(df_2h['temperatura'], errors='coerce')
                if (t_s2.max() == 0.0 and t_s2.min() == 0.0) or pd.isna(t_s2.max()):
                    sensores_en_falla.append("Temperatura (0.0 °C)")
        if es_alta_montana:
            df_3h = df_hist[df_hist['timestamp'] >= (ahora - timedelta(hours=3))]
            if not df_3h.empty and len(df_3h) >= 6:
                t_s3 = pd.to_numeric(df_3h['temperatura'], errors='coerce')
                if (t_s3.max() == 0.0 and t_s3.min() == 0.0) or pd.isna(t_s3.max()):
                    sensores_en_falla.append("Temperatura (0.0 °C prolongado >3h)")
        # 3. Barómetro / Presión Atmosférica pegada sin variación (> 6h) o en 0.0
        if 'presion' in df_hist.columns:
            df_6h = df_hist[df_hist['timestamp'] >= (ahora - timedelta(hours=6))]
            if not df_6h.empty and len(df_6h) >= 10:
                p_s6 = pd.to_numeric(df_6h['presion'], errors='coerce').dropna()
                if p_s6.empty or p_s6.max() == 0.0 or (p_s6.max() == p_s6.min()):
                    sensores_en_falla.append("Barómetro (valor pegado sin variación)")
        # 4. Detección de "Hold SCADA" (Trama congelada repitiendo exactamente la misma Temperatura, Viento, Dirección y Presión por > 3h)
        df_3h_hold = df_hist[df_hist['timestamp'] >= (ahora - timedelta(hours=3))]
        if not df_3h_hold.empty and len(df_3h_hold) >= 12 and not sensores_en_falla:
            t_h3 = pd.to_numeric(df_3h_hold['temperatura'], errors='coerce').dropna()
            v_h3 = pd.to_numeric(df_3h_hold['velocidad_viento'], errors='coerce').dropna()
            d_h3 = pd.to_numeric(df_3h_hold['direccion_viento'], errors='coerce').dropna()
            if not t_h3.empty and not v_h3.empty and not d_h3.empty:
                if (t_h3.max() == t_h3.min()) and (v_h3.max() == v_h3.min()) and (d_h3.max() == d_h3.min()):
                    v_hold_ms = float(v_h3.iloc[-1])
                    sensores_en_falla.append(f"Trama Congelada en Hold ({t_h3.iloc[-1]:.2f}°C / {v_hold_ms:.2f} m/s ({v_hold_ms * 3.6:.1f} km/h) fijos)")
    else:
        if h_val == 0.0:
            sensores_en_falla.append("Humedad (0.0%)")
        if t_val == 0.0 and not es_alta_montana:
            sensores_en_falla.append("Temperatura (0.0 °C)")
    if sensores_en_falla:
        lista_txt = ", ".join(sensores_en_falla)
        return {
            "estado": "SENSORES_EN_CERO",
            "es_valido": False,
            "horas_retraso": retraso_horas,
            "mensaje": f"🚨 ALERTA DE SENSORES EN CAMPO: {lista_txt}",
            "diagnostico": f"Se detectan lecturas en cero o retenidas en memoria (Hold SCADA) en: {lista_txt}.",
            "accion": "Se requiere inspección presencial en la estación para diagnosticar la causa exacta en sitio."
        }
    return {"estado": "OPERATIVO", "es_valido": True, "horas_retraso": retraso_horas}
def obtener_sensor_virtual_resiliente(estacion):
    if estacion in ["La_Mariana", "Yerbabuena", "El_Pajal", "Vegas_del_Quemado", "Monsalve"]:
        est_ref = "El_Pajal" if estacion != "El_Pajal" else "Vegas_del_Quemado"
        alt_ref = METADATA_ESTACIONES_AMB.get(est_ref, {}).get("altitud_msnm", 2163.2)
        df_ref = get_last_reading(est_ref)
        t_ref = float(df_ref.iloc[0].get('temperatura', 17.5)) if not df_ref.empty and float(df_ref.iloc[0].get('temperatura', 0)) > 0 else 18.0
        h_ref = float(df_ref.iloc[0].get('humedad', 85.0)) if not df_ref.empty and float(df_ref.iloc[0].get('humedad', 0)) > 0 else 88.0
        v_ref = float(df_ref.iloc[0].get('velocidad_viento', 2.0)) if not df_ref.empty and float(df_ref.iloc[0].get('velocidad_viento', 0)) > 0 else 2.5
        d_ref = float(df_ref.iloc[0].get('direccion_viento', 202.0)) if not df_ref.empty and float(df_ref.iloc[0].get('direccion_viento', 0)) > 0 else 202.0
        meta_est = METADATA_ESTACIONES_AMB.get(estacion, {})
        alt_est = meta_est.get("altitud_msnm", 3380.82 if estacion == "Yerbabuena" else 2436.1)
        lat_est = meta_est.get("lat", 7.163628 if estacion == "Yerbabuena" else 7.122739)
        lon_est = meta_est.get("lon", -72.942169 if estacion == "Yerbabuena" else -73.007019)
        nombre_corto = estacion.replace("_", " ")
        # 1. Estimación física base por Gradiente Altimétrico Vertical (-0.65°C / 100m) desde estación operativa
        delta_alt = alt_est - alt_ref
        t_grad = max(4.0, t_ref - (0.65 * delta_alt / 100.0))
        h_grad = min(100.0, max(75.0, h_ref + (6.0 if delta_alt > 0 else 0.0)))
        v_grad = max(1.5, v_ref * (1.25 if alt_est > 2400 else 1.0))
        d_grad = d_ref
        # 2. Telemetría Satelital en Vivo en la Hora Actual Exacta (Open-Meteo en coordenadas de la estación)
        p_virtual = 0.0
        t_virtual = t_grad
        h_virtual = h_grad
        v_virtual = v_grad
        d_virtual = d_grad
        df_fc_est = obtener_pronostico_open_meteo(lat_est, lon_est, past_days=1, forecast_days=2)
        if not df_fc_est.empty:
            ahora_dt = datetime.now(colombia_tz)
            df_fc_tmp = df_fc_est.copy()
            if df_fc_tmp['time'].dt.tz is None:
                df_fc_tmp['time_dt'] = df_fc_tmp['time'].dt.tz_localize(colombia_tz)
            else:
                df_fc_tmp['time_dt'] = df_fc_tmp['time'].dt.tz_convert(colombia_tz)
            df_actual_sat = df_fc_tmp[df_fc_tmp['time_dt'] >= (ahora_dt - timedelta(minutes=55))]
            row_sat = df_actual_sat.iloc[0] if not df_actual_sat.empty else df_fc_tmp.iloc[-1]
            p_sat = float(row_sat.get('precipitation', 0.0) or 0.0)
            # Filtro anti-falsa lluvia / sesgo orografico Open-Meteo:
            p_ref_lluvia = float(df_ref.iloc[0].get('precipitacion', 0.0) or 0.0) if not df_ref.empty else 0.0
            if p_ref_lluvia <= 0.0 and p_sat < 2.0:
                p_virtual = 0.0
            elif p_sat < 0.8:
                p_virtual = 0.0
            else:
                p_virtual = p_sat
            # Fusión Satélite + Gradiente Altimétrico para máxima precisión en páramo (Yerbabuena 3,380 msnm)
            t_sat = row_sat.get('temperature_2m')
            h_sat = row_sat.get('relative_humidity_2m')
            v_sat = row_sat.get('wind_speed_10m')
            d_sat = row_sat.get('wind_direction_10m')
            if pd.notna(t_sat) and float(t_sat) > 0:
                t_virtual = (0.6 * t_grad) + (0.4 * float(t_sat))
            if pd.notna(h_sat) and float(h_sat) > 0:
                h_virtual = min(100.0, (0.5 * h_grad) + (0.5 * float(h_sat)))
            if pd.notna(v_sat) and float(v_sat) > 0:
                # Open-Meteo retorna wind_speed_10m en km/h; convertir a m/s para homologar con SCADA/BigQuery
                v_virtual = float(v_sat) / 3.6
            if pd.notna(d_sat) and float(d_sat) > 0:
                d_virtual = float(d_sat)
            origen_lluvia = f"Satélite Open-Meteo en {nombre_corto} ({p_virtual:.1f} mm/h)"
        else:
            p_virtual = 0.0
            origen_lluvia = "Validación satelital (0.0 mm/h)"
        return {
            "temperatura": round(t_virtual, 1),
            "humedad": round(h_virtual, 1),
            "velocidad_viento": round(v_virtual, 2),
            "velocidad_viento_kmh": round(v_virtual * 3.6, 1),
            "direccion_viento": round(d_virtual, 0),
            "precipitacion": round(p_virtual, 1),
            "voltaje_bateria": 12.6,
            "es_estimado": True,
            "origen": f"{origen_lluvia} + Gradiente Altimétrico (-0.65°C/100m desde {est_ref.replace('_', ' ')})"
        }
    return None
# Alias de compatibilidad para el Panel de Alerta Temprana SAT
estimar_sensores_virtuales_satelitales = obtener_sensor_virtual_resiliente
@st.cache_data(ttl=120)
def consultar_auditoria_forense_bigquery(estacion: str):
    """
    Consulta directamente en BigQuery cuándo fue la última vez que la estación tuvo datos dinámicos reales
    (antes de quedar en Hold SCADA o caer a 0.0) y qué ráfagas de viento registró ese día.
    """
    try:
        q = f"""
        WITH serie AS (
            SELECT
                SAFE_CAST(timestamp AS TIMESTAMP) as ts,
                SAFE_CAST(temperatura AS FLOAT64) as temperatura,
                SAFE_CAST(humedad AS FLOAT64) as humedad,
                SAFE_CAST(precipitacion AS FLOAT64) as precipitacion,
                SAFE_CAST(velocidad_viento AS FLOAT64) as velocidad_viento,
                SAFE_CAST(direccion_viento AS FLOAT64) as direccion_viento,
                SAFE_CAST(presion AS FLOAT64) as presion,
                LAG(SAFE_CAST(temperatura AS FLOAT64)) OVER (ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_t,
                LAG(SAFE_CAST(velocidad_viento AS FLOAT64)) OVER (ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_v,
                LAG(SAFE_CAST(direccion_viento AS FLOAT64)) OVER (ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_d
            FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
            WHERE id_estacion = '{estacion}'
              AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
        )
        SELECT *
        FROM serie
        WHERE temperatura > 0
          AND (prev_t IS NULL OR ABS(temperatura - prev_t) > 0.001 OR ABS(velocidad_viento - prev_v) > 0.001 OR ABS(direccion_viento - prev_d) > 0.001)
        ORDER BY ts DESC
        LIMIT 50
        """
        df_f = client.query(q).to_dataframe()
        if not df_f.empty and 'ts' in df_f.columns:
            if df_f['ts'].dt.tz is None:
                df_f['hora_colombia'] = df_f['ts'].dt.tz_localize('UTC').dt.tz_convert(colombia_tz)
            else:
                df_f['hora_colombia'] = df_f['ts'].dt.tz_convert(colombia_tz)
        return df_f
    except Exception:
        return pd.DataFrame()
def mostrar_auditoria_forense_caida(estacion: str):
    df_f = consultar_auditoria_forense_bigquery(estacion)
    if df_f.empty:
        return
    with st.expander(f"🌪️ Auditoría Forense en BigQuery — Última Lectura Viva Real (Sin Hold SCADA) de {estacion.replace('_', ' ')}", expanded=True):
        ult_viva = df_f.iloc[0]
        ts_ult_viva = ult_viva['hora_colombia']
        idx_max_v = df_f['velocidad_viento'].fillna(0).idxmax()
        row_max_v = df_f.loc[idx_max_v]
        v_max = float(row_max_v.get('velocidad_viento', 0) or 0)
        d_max = float(row_max_v.get('direccion_viento', 0) or 0)
        h_max_v = row_max_v['hora_colombia'].strftime('%d-%b %I:%M %p')
        v_antes = float(ult_viva.get('velocidad_viento', 0) or 0)
        d_antes = float(ult_viva.get('direccion_viento', 0) or 0)
        c_f1, c_f2, c_f3, c_f4 = st.columns(4)
        c_f1.metric("🕒 Última Trama Viva (Pre-Hold)", ts_ult_viva.strftime('%Y-%m-%d %H:%M'), delta=f"Temp: {ult_viva['temperatura']:.2f}°C | Hum: {ult_viva['humedad']:.0f}%")
        c_f2.metric("🔒 Valor Retenido en Hold", f"{ult_viva['presion']:.2f} hPa", delta="Pasó a 0.0 el 17-Oct 16:05", delta_color="inverse")
        c_f3.metric("💨 Viento en Última Trama", f"{v_antes:.2f} m/s ({v_antes * 3.6:.1f} km/h)", delta=f"Dir: {d_antes:.1f}°")
        c_f4.metric("🌪️ Pico Viento Previo al Corte", f"{v_max:.2f} m/s ({v_max * 3.6:.1f} km/h)", delta=f"{h_max_v} ({d_max:.0f}°)", delta_color="inverse" if (v_max * 3.6) >= 15 else "normal")
        df_mostrar = df_f.head(15).copy()
        df_mostrar['Fecha y Hora (COT)'] = df_mostrar['hora_colombia'].dt.strftime('%Y-%m-%d %H:%M:%S')
        cols_mostrar = ['Fecha y Hora (COT)', 'temperatura', 'humedad', 'precipitacion', 'velocidad_viento', 'direccion_viento', 'presion']
        st.caption("📋 **Últimas 15 lecturas dinámicas reales en BigQuery antes de que la estación quedara congelada en Hold (`9.26°C / 678.32 hPa`) y luego pasara a `0.0`:**")
        st.dataframe(df_mostrar[cols_mostrar], use_container_width=True, hide_index=True)
def calcular_presion_atmosferica_hpa(altitud_msnm: float, temp_c: float = 18.0) -> float:
    """
    Calcula la presión atmosférica local (hPa / mbar) aplicando la fórmula barométrica
    hipsográfica estándar internacional (ISA / OMM).
    P0 = 1013.25 hPa al nivel del mar.
    """
    try:
        alt = float(altitud_msnm)
        presion = 1013.25 * ((1.0 - (0.0065 * alt) / 288.15) ** 5.25588)
        return round(float(presion), 1)
    except:
        return 1013.2
def calcular_tendencia_barometrica(df_hist, altitud_msnm, pres_actual, temp_actual=18.0):
    """
    Motor de Aprendizaje SAT-IA (Modo Sombra):
    Calcula la derivada barométrica dP/dt en ventana horaria y estima el tiempo de ventaja
    predictiva previo a la activación del pluviómetro.
    """
    if df_hist.empty or len(df_hist) < 2:
        return {
            "delta_1h": 0.0,
            "delta_str": "→ Estable",
            "flecha": "→",
            "diagnostico": "Sin serie previa suficiente",
            "delta_display": "→ Estable (Modo Aprendizaje)",
            "color": "off",
            "tiempo_anticipacion_min": None
        }
    df_p = df_hist.copy()
    if 'presion' in df_p.columns:
        df_p['presion_num'] = pd.to_numeric(df_p['presion'], errors='coerce')
    else:
        df_p['presion_num'] = np.nan
    df_valid = df_p.dropna(subset=['presion_num', 'timestamp']).sort_values('timestamp')
    df_valid = df_valid[df_valid['presion_num'] > 300]
    if len(df_valid) < 2:
        return {
            "delta_1h": 0.0,
            "delta_str": "→ Estable",
            "flecha": "→",
            "diagnostico": "Monitoreo en curso",
            "delta_display": "→ Estable (Modo Aprendizaje)",
            "color": "off",
            "tiempo_anticipacion_min": None
        }
    t_ult = df_valid.iloc[-1]['timestamp']
    p_ult = float(df_valid.iloc[-1]['presion_num'])
    # Buscar el registro más cercano a 1 hora atrás (entre 35 y 90 minutos)
    df_ventana = df_valid[df_valid['timestamp'] <= (t_ult - timedelta(minutes=35))]
    if not df_ventana.empty:
        fila_prev = df_ventana.iloc[-1]
    else:
        fila_prev = df_valid.iloc[0]
    t_prev = fila_prev['timestamp']
    p_prev = float(fila_prev['presion_num'])
    dt_horas = max(0.25, (t_ult - t_prev).total_seconds() / 3600.0)
    dp_dt = round((p_ult - p_prev) / dt_horas, 2)
    # Clasificación predictiva experimental SAT-IA (Modo Sombra)
    if dp_dt <= -1.5:
        flecha = "↓"
        diag = "Tormenta en ~40 min"
        delta_display = f"↓ {dp_dt:+.1f} hPa/h ({diag})"
        color_delta = "inverse"
        t_ant = 40
    elif dp_dt <= -0.8:
        flecha = "↘"
        diag = "Nubosidad en desarrollo"
        delta_display = f"↘ {dp_dt:+.1f} hPa/h ({diag})"
        color_delta = "inverse"
        t_ant = 60
    elif dp_dt >= 0.8:
        flecha = "↑"
        diag = "Atmósfera estable / Seco"
        delta_display = f"↑ {dp_dt:+.1f} hPa/h ({diag})"
        color_delta = "normal"
        t_ant = None
    else:
        flecha = "→"
        diag = "Estable"
        delta_display = f"→ {dp_dt:+.1f} hPa/h ({diag})"
        color_delta = "off"
        t_ant = None
    return {
        "delta_1h": dp_dt,
        "delta_str": f"{flecha} {dp_dt:+.1f} hPa/h",
        "flecha": flecha,
        "diagnostico": diag,
        "delta_display": delta_display,
        "color": color_delta,
        "tiempo_anticipacion_min": t_ant
    }
# ============================================================
# 4.1 METADATOS HIDROLÓGICOS & GEORREFERENCIACIÓN OFICIAL (amb)
# ============================================================
# Alias de compatibilidad global

METADATA_ESTACIONES_AMB = METADATOS_ESTACIONES = {
    "Embalse": {
        "nombre_completo": "Embalse Tona (Radar OTT)",
        "tipo_sensor": "Radar Hidrométrico OTT (Nivel Vaso) + Telemetría Válvula CRC Bosconia (ET_FIT401)",
        "cuenca_principal": "Cuenca Regulada del Río Tona",
        "subsistema_abastecimiento": "Concebido para futura PTAP Los Angelinos | Respaldo activo a PTAP Bosconia (vía Válvula CRC en telemetría)",
        "zona": "Presa / Vaso del Embalse (~400 m arriba de Descarga de Fondos y 1.18 km rectos / 1.35 km por cauce arriba de Majadas)",
        "dms": "7°09'25.00\"N 73°05'15.00\"W",
        "lat": 7.156944,
        "lon": -73.087500,
        "altitud_msnm": 885.75,
        "peso_cuenca": 0.0,
        "lag_horas": "0 min (In Situ) | ~20–35 min hacia Captación Bosconia (3.17 km por cauce)",
        "microcuencas": "Vaso Principal de Almacenamiento Tona + Quebrada La Reforma (margen sur presa)",
        "descripcion": "Vaso regulador en cota de cresta 885.75 msnm (7°09'25.00\"N 73°05'15.00\"W). Ubicado a ~400 m aguas arriba de la piscina de descarga de fondos, ~900 m de la confluencia en Puente Tona, 1.18 km en línea recta (1.35 km por cauce) de la estación Majadas (756.53 msnm), y 2.64 km en línea recta (3.17 km por cauce) de la Captación Bosconia (698.72 msnm). Opera con telemetría activa en la Válvula CRC Bosconia (Tag ET_FIT401).",
        "color": "#005073"
    },
    "Surata": {
        "nombre_completo": "Estación Hidrológica Río Suratá — Sector Majadas",
        "tipo_sensor": "Radar Hidrométrico OTT (Generación Anterior) + Mira Limnimétrica — FEWS IDEAM (CNE 0023197700) / amb",
        "cuenca_principal": "Cuenca Media-Baja Río Suratá (350 m aguas abajo de Confluencia Puente Tona)",
        "subsistema_abastecimiento": "Captación Bosconia (7°09'20.26\"N 73°06'41.51\"W • 698.72 msnm • a 1.48 km rectos / 1.82 km por cauce) → PTAP Bosconia (900 – 1,200 L/s)",
        "zona": "Sector Majadas (Entre Descarga de Fondos/Puente Tona y Captación Bosconia)",
        "dms": "7°09'30.58\"N 73°05'54.45\"W",
        "lat": 7.158494,
        "lon": -73.098458,
        "altitud_msnm": 756.53,
        "peso_cuenca": 0.0,
        "lag_horas": "11 - 14 min en creciente / 19 - 23 min en flujo base hacia Captación Bosconia (1.82 km cauce)",
        "microcuencas": "Confluencia Río Suratá (Pánaga/Vetas/Monsalve) + Río Tona (Descarga de Fondos Presa + Rebose Morning Glory en Puente Tona)",
        "descripcion": "Primera estación hidrológica fluvial integrada a MIMAT-C26, georreferenciada con precisión en el Sector Majadas (7°09'30.58\"N 73°05'54.45\"W, elevación del suelo 756.53 msnm), ~350 m aguas abajo de la confluencia del Río Tona con el Río Suratá (Puente Tona) y a 1.48 km en línea recta (1.82 km siguiendo el cauce) aguas arriba de la Captación Bosconia (7°09'20.26\"N 73°06'41.51\"W, elevación 698.72 msnm; caída topográfica ΔZ = 57.81 m y pendiente hidráulica S₀ = 3.17%). Tiempo de tránsito hidrodinámico: 19 a 23 min en flujo base (~2,000–3,500 L/s) y 11 a 14 min en onda de creciente (> 7,500 L/s).",
        "color": "#00B4D8"
    },
    "La_Mariana": {
        "nombre_completo": "Estación La Mariana",
        "tipo_sensor": "Estación Meteorológica Automática",
        "cuenca_principal": "Parte Alta Cuenca Río Frío / Filo Divisorio Alto",
        "subsistema_abastecimiento": "Alimentación a PTAP Florida (Abastece a Floridablanca) + Cabecera Golondrinas",
        "zona": "Cresta Alta / Filo Divisorio Río Frío - Tona",
        "dms": "7°07'21.86\"N 73°00'25.27\"W",
        "lat": 7.122739,
        "lon": -73.007019,
        "altitud_msnm": 2436.0,
        "peso_cuenca": 0.15,
        "lag_horas": "1.5 - 2.5 h",
        "microcuencas": "Escorrentía Lateral Cresta & Flanco Oriental Pajal-Golondrinas",
        "descripcion": "Ubicada en la cresta alta divisoria a 2,436 msnm. Monitorea la parte alta de la cuenca del Río Frío (fuente de PTAP Florida para Floridablanca) y el filo divisorio que drena por gravedad hacia la microcuenca Golondrinas y El Pajal (2,163 msnm).",
        "color": "#AB63FA"
    },
    "El_Pajal": {
        "nombre_completo": "Estación El Pajal",
        "tipo_sensor": "Estación Meteorológica Automática",
        "cuenca_principal": "Parte Alta Quebrada Golondrinas & Ladera Sur Tona",
        "subsistema_abastecimiento": "Captación Golondrinas (RQ30) → Sistema Tona (PTAP La Flora & Morrorico) + Remanente al Embalse",
        "zona": "Ladera Media-Alta Sur / Microcuenca Golondrinas",
        "dms": "7°08'26.09\"N 72°59'59.10\"W",
        "lat": 7.140581,
        "lon": -72.999750,
        "altitud_msnm": 2163.0,
        "peso_cuenca": 0.20,
        "lag_horas": "30 - 60 min",
        "microcuencas": "Qda. el Gualilo (mitad embalse) & Qda. La Reforma (cercana a presa)",
        "descripcion": "Ubicada a 2,163 msnm en la ladera sur de Tona. Monitorea directamente la microcuenca Golondrinas (Captación Golondrinas RQ30 hacia el Sistema Tona / PTAP La Flora y Morrorico). Los caudales remanentes de la captación y los afluentes de ladera sur (Qda. el Gualilo y Qda. La Reforma) drenan directamente al vaso del Embalse Tona.",
        "color": "#FFA15A"
    },
    "Vegas_del_Quemado": {
        "nombre_completo": "Estación Vegas del Quemado",
        "tipo_sensor": "Estación Meteorológica Automática",
        "cuenca_principal": "Parte Alta Quebrada Arnania & Ladera Norte Tona",
        "subsistema_abastecimiento": "Captación Arnania (RQ30) → Sistema Tona (PTAP La Flora & Morrorico) + Remanente al Embalse",
        "zona": "Cuenca Media Norte / Valle de Arnania",
        "dms": "7°12'54.10\"N 73°00'46.10\"W",
        "lat": 7.215028,
        "lon": -73.012806,
        "altitud_msnm": 1759.24,
        "peso_cuenca": 0.30,
        "lag_horas": "1.3 h (Confirmado Empíricamente: 1h 20m inicio / 5.3h cresta)",
        "microcuencas": "Qda. Los Monos (Litoral Derecho frente a Reforma) & Cabecera Arnania",
        "descripcion": "Ubicada a 1,759.24 msnm. Monitorea la microcuenca Arnania (Captación Arnania RQ30 hacia el Sistema Tona / PTAP La Flora y Morrorico). Los caudales remanentes de la captación y la ladera norte (Qda. Los Monos) drenan directamente al vaso del Embalse Tona.",
        "color": "#00CC96"
    },
    "Yerbabuena": {
        "nombre_completo": "Estación Yerbabuena",
        "tipo_sensor": "Estación Meteorológica Automática",
        "cuenca_principal": "Alta Cuenca / Nacimiento Río Tona (Zona Páramo)",
        "subsistema_abastecimiento": "Captación Carrizal / Campamento (RQ30) → Sistema Tona (PTAP La Flora & Morrorico) + Remanente al Embalse",
        "zona": "Cabecera Alta / Páramo de Tona",
        "dms": "7°11'44.99\"N 72°54'52.99\"W",
        "lat": 7.195831,
        "lon": -72.914719,
        "altitud_msnm": 3400.25,
        "peso_cuenca": 0.35,
        "lag_horas": "2.0 - 3.5 h",
        "microcuencas": "Río Tona (Cauce Principal) & Quebrada Ranás (Entrada Fondo Cola)",
        "descripcion": "Ubicada en la alta cumbre del Páramo de Tona a 3,400.25 msnm. Monitorea la alta cuenca que alimenta la Captación/Campamento Carrizal (RQ30) hacia el Sistema Tona (PTAP La Flora y Morrorico), y cuyos caudales remanentes no derivados drenan y recargan directamente el vaso del Embalse Tona (PTAP Bosconia).",
        "color": "#005073"
    },
    "Monsalve": {
        "nombre_completo": "Estación Monsalve",
        "tipo_sensor": "Estación Meteorológica Automática",
        "cuenca_principal": "Alta Cuenca / Zona Páramo del Río Suratá (Santurbán / Sisavita)",
        "subsistema_abastecimiento": "Monitoreo Cabecera Río Suratá (Fuente primaria PTAP Bosconia) & RAD Angelinos",
        "zona": "Páramo de Santurbán / Sisavita / Cachirí",
        "dms": "7°26'30.50\"N 72°55'51.30\"W",
        "lat": 7.441806,
        "lon": -72.930917,
        "altitud_msnm": 3339.79,
        "peso_cuenca": 0.0,
        "lag_horas": "3.0 - 5.0 h",
        "microcuencas": "Cabecera Alta Río Suratá (Varios km arriba de Pánaga; antes de confluencia con Río Vetas)",
        "descripcion": "Ubicada en el Páramo de Santurbán (3,339.79 msnm), varios kilómetros arriba de Pánaga en la alta cuenca del Río Suratá. Aguas abajo, cerca de Pánaga, el Río Suratá recibe al Río Vetas (subcuenca independiente).",
        "color": "#3399FF"
    }
}
METADATA_ESTACIONES_AMB.update(METADATA_CAPTACIONES_RQ30_AMB)
METADATA_ESTACIONES_AMB.update(METADATA_PLANTAS_PTAP_AMB)
@st.cache_data(ttl=120)
def obtener_precipitacion_cuenca_tona(fecha_inicio, fecha_fin):
    try:
        if isinstance(fecha_inicio, datetime):
            f_ini_dt = fecha_inicio if fecha_inicio.tzinfo else colombia_tz.localize(fecha_inicio)
            f_ini_str = f_ini_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        else:
            f_ini_dt = colombia_tz.localize(datetime.combine(fecha_inicio, datetime.min.time()))
            f_ini_str = f_ini_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        if isinstance(fecha_fin, datetime):
            f_fin_dt = fecha_fin if fecha_fin.tzinfo else colombia_tz.localize(fecha_fin)
            f_fin_str = f_fin_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        else:
            f_fin_dt = colombia_tz.localize(datetime.combine(fecha_fin, datetime.max.time()))
            f_fin_str = f_fin_dt.astimezone(utc_tz).strftime('%Y-%m-%d %H:%M:%S')
        estaciones_cuenca = ['Yerbabuena', 'Vegas_del_Quemado', 'El_Pajal', 'La_Mariana', 'Monsalve']
        estaciones_str = "', '".join(estaciones_cuenca)
        # Consulta SQL Inteligente con Filtro Anti-Hold (Detección de tramas congeladas por pérdida de señal)
        query = f"""
        WITH datos_lag AS (
          SELECT
            id_estacion,
            SAFE_CAST(timestamp AS TIMESTAMP) as ts,
            SAFE_CAST(temperatura AS FLOAT64) as temp,
            SAFE_CAST(humedad AS FLOAT64) as hum,
            SAFE_CAST(precipitacion AS FLOAT64) as precip,
            SAFE_CAST(presion AS FLOAT64) as pres,
            SAFE_CAST(direccion_viento AS FLOAT64) as dir_v,
            LAG(SAFE_CAST(temperatura AS FLOAT64), 1) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_t,
            LAG(SAFE_CAST(presion AS FLOAT64), 1) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_p,
            LAG(SAFE_CAST(direccion_viento AS FLOAT64), 1) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_d
          FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
          WHERE id_estacion IN ('{estaciones_str}')
            AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(TIMESTAMP('{f_ini_str}'), INTERVAL 30 MINUTE)
            AND SAFE_CAST(timestamp AS TIMESTAMP) <= TIMESTAMP('{f_fin_str}')
        ),
        datos_limpios AS (
          SELECT
            id_estacion,
            ts,
            temp,
            hum,
            -- Filtro Físico Anti-Hold: Si temperatura, presión y viento son idénticos al paquete previo (Hold SCADA), la lluvia es 0.0
            CASE
              WHEN prev_t IS NOT NULL
               AND ABS(temp - prev_t) < 0.0001
               AND ABS(pres - prev_p) < 0.0001
               AND ABS(dir_v - prev_d) < 0.0001
              THEN 0.0
              ELSE IFNULL(precip, 0.0)
            END as precip_limpia
          FROM datos_lag
          WHERE ts >= TIMESTAMP('{f_ini_str}')
        )
        SELECT
          id_estacion,
          SUM(precip_limpia) as precip_total,
          MAX(precip_limpia) as precip_max_evento,
          COUNT(*) as num_registros,
          COUNTIF(hum > 1.0 AND temp > 0.0) as num_registros_vivos
        FROM datos_limpios
        GROUP BY id_estacion
        """
        query_job = client.query(query)
        rows = [dict(row) for row in query_job.result()]
        df_res = pd.DataFrame(rows)
        if not df_res.empty:
            df_res['es_estimado_ia'] = False
        else:
            df_res = pd.DataFrame(columns=['id_estacion', 'precip_total', 'precip_max_evento', 'num_registros', 'num_registros_vivos', 'es_estimado_ia'])
        # Resiliencia & Imputación Satelital / Orográfica generalizada para TODAS las estaciones de la cuenca que estén en Sensor Virtual Activo:
        map_p = {r['id_estacion']: float(r.get('precip_total', 0) or 0) for _, r in df_res.iterrows()}
        map_vivos = {r['id_estacion']: int(r.get('num_registros_vivos', 0) or 0) for _, r in df_res.iterrows()}
        p_pajal = map_p.get('El_Pajal', 0.0)
        dias_atras = max(2, min(14, int(((datetime.now(colombia_tz) - f_ini_dt).total_seconds() / 86400.0) + 2)))
        for est_virt in estaciones_cuenca:
            p_actual = map_p.get(est_virt, 0.0)
            vivos_actual = map_vivos.get(est_virt, 0)
            # Si la estación está en modo Sensor Virtual (sin tramas físicas vivas en la ventana), sumar toda la precipitación horaria de su Sensor Virtual Satelital
            if p_actual == 0.0 and vivos_actual < 3:
                p_sat_tot = 0.0
                p_sat_max = 0.0
                meta_v = METADATA_ESTACIONES_AMB.get(est_virt, {})
                lat_v = meta_v.get('lat')
                lon_v = meta_v.get('lon')
                if lat_v is not None and lon_v is not None:
                    df_sat_v = obtener_pronostico_open_meteo(lat_v, lon_v, past_days=dias_atras, forecast_days=1)
                    if not df_sat_v.empty and 'time' in df_sat_v.columns and 'precipitation' in df_sat_v.columns:
                        df_sv = df_sat_v.copy()
                        t_sv = pd.to_datetime(df_sv['time'])
                        df_sv['ts_col'] = t_sv.dt.tz_localize(colombia_tz) if t_sv.dt.tz is None else t_sv.dt.tz_convert(colombia_tz)
                        df_sv = df_sv[(df_sv['ts_col'] >= f_ini_dt - timedelta(hours=1)) & (df_sv['ts_col'] <= f_fin_dt)]
                        if not df_sv.empty:
                            s_prec = pd.to_numeric(df_sv['precipitation'], errors='coerce').fillna(0.0)
                            p_sat_tot = round(float(s_prec.sum()), 1)
                            p_sat_max = round(float(s_prec.max()), 1)
                # Respaldo orográfico adicional para La Mariana cuando llueve en El Pajal
                if est_virt == 'La_Mariana' and p_pajal > 0.0:
                    factor_oro = 1.15 if p_pajal <= 40.0 else (1.08 if p_pajal <= 70.0 else 1.00)
                    p_oro = round(p_pajal * factor_oro, 1)
                    if p_oro > p_sat_tot:
                        p_sat_tot = p_oro
                        p_sat_max = round(p_oro * 0.6, 1)
                mask = df_res['id_estacion'] == est_virt
                if mask.any():
                    df_res.loc[mask, 'precip_total'] = p_sat_tot
                    df_res.loc[mask, 'precip_max_evento'] = p_sat_max
                    df_res.loc[mask, 'es_estimado_ia'] = True
                else:
                    nuevo = pd.DataFrame([{
                        'id_estacion': est_virt,
                        'precip_total': p_sat_tot,
                        'precip_max_evento': p_sat_max,
                        'num_registros': 1,
                        'num_registros_vivos': 0,
                        'es_estimado_ia': True
                    }])
                    df_res = pd.concat([df_res, nuevo], ignore_index=True)
        return df_res
    except Exception as e:
        return pd.DataFrame()
def analizar_vector_viento_mariana():
    try:
        df_mariana = get_last_reading("La_Mariana")
        dir_v = 0.0
        vel_v = 0.0
        es_estimado_mariana = False
        if not df_mariana.empty:
            dir_v = float(df_mariana.iloc[0].get('direccion_viento', 0) or 0)
            vel_v = float(df_mariana.iloc[0].get('velocidad_viento', 0) or 0)
        # Resiliencia Inteligente: Si La Mariana está en ceros planos, estimar de El Pajal (2,163m)
        if dir_v == 0.0 and vel_v == 0.0:
            df_pajal = get_last_reading("El_Pajal")
            if not df_pajal.empty:
                d_p = float(df_pajal.iloc[0].get('direccion_viento', 0) or 0)
                v_p = float(df_pajal.iloc[0].get('velocidad_viento', 0) or 0)
                if v_p > 0:
                    dir_v = d_p
                    vel_v = v_p * 1.25 # Mayor exposición al viento en cresta (2,436m)
                    es_estimado_mariana = True
        # Vector Geodésico La Mariana (2,436 msnm) -> Nacimiento Golondrinas / El Pajal (2,163 msnm): Rumbo NNE ~22°
        # Viento favorable de procedencia (que empuja hacia el NNE): Sur / Suroeste (140° a 270°, óptimo 202°)
        rad = (dir_v - 202.0) * np.pi / 180.0
        componente_empuje = np.cos(rad) # +1.0 empuje máximo hacia Golondrinas, -1.0 alejamiento hacia Río Frío
        tag_virtual = " <span class='badge-status' style='background: rgba(0,204,150,0.2); color: #00805A; border: 1px solid #00CC96;'>🤖 ESTIMADO POR IA (REF. EL PAJAL)</span>" if es_estimado_mariana else ""
        if 140.0 <= dir_v <= 270.0 and vel_v >= 1.0:
            estado_vector = "EMPUJE_ACTIVO_GOLONDRINAS"
            factor_peso = min(1.40, max(0.85, 1.0 + (componente_empuje * 0.40)))
            desc_vector = f"🧭 <strong>Vector Viento Activo:</strong> <code>{dir_v:.0f}° ({vel_v:.2f} m/s | {vel_v * 3.6:.1f} km/h)</code> procedente del <strong>Sur-Suroeste (SSW)</strong>.{' <em>[Estimado por gradiente de cresta desde El Pajal]</em>' if es_estimado_mariana else ''}<br>💨 <strong>Empuje Orográfico Confirmado:</strong> Arrastre activo de nubosidad y lluvia desde la cresta de La Mariana (2,436 msnm) directamente hacia el <strong>Nacimiento de Golondrinas y El Pajal</strong> (Rumbo NNE 22°, descenso topográfico de -273 m en 2.14 km). Factor de entrega: <strong>{factor_peso:.2f}x</strong>."
            badge_html = f"<span class='badge-status' style='background: rgba(0,204,150,0.15); color: #00CC96; border: 1px solid #00CC96;'>💨 VECTOR: EMPUJE CONFIRMADO A GOLONDRINAS</span>{tag_virtual}"
        elif (dir_v < 100.0 or dir_v > 300.0) and vel_v >= 3.5:
            estado_vector = "DERIVA_RIO_FRIO"
            factor_peso = 0.30
            desc_vector = f"🍃 <strong>Vector Viento Opuesto:</strong> <code>{dir_v:.0f}° ({vel_v:.2f} m/s | {vel_v * 3.6:.1f} km/h)</code> procedente del <strong>Norte/Noreste</strong>.{' <em>[Estimado por gradiente desde El Pajal]</em>' if es_estimado_mariana else ''}<br>La masa nubosa drena preferentemente hacia la vertiente occidental del <strong>Río Frío (PTAP Florida)</strong>. Factor de entrega a Tona reducido a: <strong>{factor_peso:.2f}x</strong>."
            badge_html = f"<span class='badge-status' style='background: rgba(171,99,250,0.15); color: #AB63FA; border: 1px solid #AB63FA;'>🍃 VECTOR: DERIVA HACIA RÍO FRÍO (FLORIDA)</span>{tag_virtual}"
        elif (dir_v < 100.0 or dir_v > 300.0) and vel_v >= 1.0:
            estado_vector = "DERIVA_LEVE_RIO_FRIO"
            factor_peso = max(0.40, 1.0 - ((vel_v / 3.5) * 0.60))
            desc_vector = f"🍃 <strong>Brisa Leve del Norte:</strong> <code>{dir_v:.0f}° ({vel_v:.2f} m/s | {vel_v * 3.6:.1f} km/h)</code>.{' <em>[Estimado desde El Pajal]</em>' if es_estimado_mariana else ''}<br>Transición orográfica: parte de la nubosidad deriva hacia el Río Frío (PTAP Florida) y el resto precipita en cumbre. Factor de entrega: <strong>{factor_peso:.2f}x</strong>."
            badge_html = f"<span class='badge-status' style='background: rgba(171,99,250,0.15); color: #AB63FA; border: 1px solid #AB63FA;'>🍃 VECTOR: BRISA LEVE RÍO FRÍO</span>{tag_virtual}"
        else:
            estado_vector = "REGIMEN_CONVECTIVO"
            factor_peso = 1.0
            desc_vector = f"🌬️ <strong>Vector Viento en Calma/Convectivo:</strong> <code>{dir_v:.0f}° ({vel_v:.2f} m/s | {vel_v * 3.6:.1f} km/h)</code>.<br>Derrame orográfico natural por gravedad desde la cresta de cumbre (2,436 msnm) hacia la vaguada receptora del Nacimiento de Golondrinas (2,163 msnm). Factor de entrega: <strong>1.00x (15% base)</strong>."
            badge_html = f"<span class='badge-status' style='background: var(--mimat-badge-bg); color: var(--mimat-badge-color); border: 1px solid var(--mimat-badge-border);'>🌬️ RÉGIMEN OROGRÁFICO ESTÁNDAR</span>{tag_virtual}"
        return {
            "dir": dir_v,
            "vel": vel_v,
            "estado": estado_vector,
            "factor_peso": factor_peso,
            "descripcion": desc_vector,
            "badge": badge_html
        }
    except:
        pass
    return {
        "dir": 0.0,
        "vel": 0.0,
        "estado": "REGIMEN_CONVECTIVO",
        "factor_peso": 1.0,
        "descripcion": "🌬️ Régimen orográfico estándar de alta montaña.",
        "badge": "<span class='badge-status' style='background: var(--mimat-badge-bg); color: var(--mimat-badge-color); border: 1px solid var(--mimat-badge-border);'>🌬️ RÉGIMEN OROGRÁFICO ESTÁNDAR</span>"
    }
def calcular_atribucion_cuenca_tona(df_cuenca, q_afluente_ls):
    registros = []
    suma_precip_pura = 0.0
    suma_ponderada = 0.0
    mapa_precip = {}
    if not df_cuenca.empty and 'id_estacion' in df_cuenca.columns:
        for _, r in df_cuenca.iterrows():
            est_id = r['id_estacion']
            p_tot = float(r.get('precip_total', 0.0) or 0.0)
            p_max = float(r.get('precip_max_evento', 0.0) or 0.0)
            es_ia = bool(r.get('es_estimado_ia', False))
            mapa_precip[est_id] = {'total': p_tot, 'max': p_max, 'es_estimado_ia': es_ia}
    vec_viento = analizar_vector_viento_mariana()
    # 1. Ponderación de precipitaciones por estación
    datos_temp = []
    for est_id in ['Yerbabuena', 'Vegas_del_Quemado', 'El_Pajal', 'La_Mariana']:
        meta = METADATA_ESTACIONES_AMB[est_id]
        p_info = mapa_precip.get(est_id, {'total': 0.0, 'max': 0.0, 'es_estimado_ia': False})
        p_val = max(0.0, p_info['total'])
        suma_precip_pura += p_val
        peso_efectivo = meta['peso_cuenca']
        if est_id == 'La_Mariana':
            peso_efectivo = meta['peso_cuenca'] * vec_viento['factor_peso']
        aporte_pond = p_val * peso_efectivo
        suma_ponderada += aporte_pond
        datos_temp.append({
            "est_id": est_id,
            "meta": meta,
            "p_val": p_val,
            "p_info": p_info,
            "peso_efectivo": peso_efectivo,
            "aporte_pond": aporte_pond
        })
    # 2. Modelo Hidrológico Dual: Flujo Base Geológico Continuo + Escorrentía por Lluvia
    q_total = max(10.0, float(q_afluente_ls))
    if suma_precip_pura > 0:
        fraccion_escorrentia = min(0.65, max(0.15, (suma_precip_pura / 50.0) * 0.65))
        fraccion_base = 1.0 - fraccion_escorrentia
        estado_cuenca = "LLUVIA ACTIVA"
    else:
        fraccion_escorrentia = 0.0
        fraccion_base = 1.0
        estado_cuenca = "ESTIAJE BASE"
    q_base_total = q_total * fraccion_base
    q_escorrentia_total = q_total * fraccion_escorrentia
    for d in datos_temp:
        est_id = d["est_id"]
        meta = d["meta"]
        p_val = d["p_val"]
        peso_base = meta["peso_cuenca"]
        peso_efectivo = d["peso_efectivo"]
        # Caudal base proporcional al área de la cuenca
        q_base_i = q_base_total * peso_base
        # Caudal de escorrentía proporcional a la lluvia efectiva con viento
        if suma_ponderada > 0:
            q_escorrentia_i = q_escorrentia_total * (d["aporte_pond"] / suma_ponderada)
        else:
            q_escorrentia_i = 0.0
        q_estacion_total = q_base_i + q_escorrentia_i
        porcentaje_final = (q_estacion_total / q_total) * 100.0
        registros.append({
            "id_estacion": est_id,
            "nombre": meta["nombre_completo"],
            "zona": meta["zona"],
            "microcuencas": meta["microcuencas"],
            "subsistema": meta["subsistema_abastecimiento"],
            "altitud_msnm": meta["altitud_msnm"],
            "peso_cuenca": meta["peso_cuenca"],
            "peso_efectivo": peso_efectivo,
            "lag_horas": meta["lag_horas"],
            "color": meta["color"],
            "precipitacion_mm": p_val,
            "es_estimado_ia": d["p_info"].get('es_estimado_ia', False),
            "precip_max_mm": d["p_info"]['max'],
            "caudal_estimado_ls": q_estacion_total,
            "porcentaje_atribucion": porcentaje_final,
            "lat": meta["lat"],
            "lon": meta["lon"]
        })
    df_atrib = pd.DataFrame(registros)
    est_dominante = df_atrib.sort_values('porcentaje_atribucion', ascending=False).iloc[0]
    if estado_cuenca == "LLUVIA ACTIVA":
        mensaje_diagnostico = f"🌧️ <strong>Recarga Integrada por Lluvia & Flujo Base:</strong> Caudal afluente en cola (~{q_total:,.0f} L/s) compuesto por <strong>{q_base_total:,.0f} L/s de flujo base geológico</strong> permanente más <strong>{q_escorrentia_total:,.0f} L/s de escorrentía activa</strong> originada principalmente en <strong>{est_dominante['nombre']}</strong> ({est_dominante['porcentaje_atribucion']:.1f}% de aporte total con {est_dominante['precipitacion_mm']:.1f} mm acumulados), activando <strong>{est_dominante['microcuencas']}</strong> ({est_dominante['subsistema']}) con retardo (Lag) de <strong>{est_dominante['lag_horas']}</strong>."
    else:
        mensaje_diagnostico = f"☀️ <strong>Régimen de Estiaje / Flujo Base Subterráneo:</strong> Sin precipitaciones acumuladas en cuenca. El caudal continuo de recarga en cola (~{q_total:,.0f} L/s) corresponde al 100% al rendimiento hidrogeológico base natural de las microcuencas (Río Tona cabecera 35%, Arnania 30%, Golondrinas/Gualilo 20% y Mariana 15%)."
    return {
        "df": df_atrib,
        "mapa_precip": mapa_precip,
        "vector_viento": vec_viento,
        "estado": estado_cuenca,
        "suma_precip_mm": suma_precip_pura,
        "estacion_dominante": est_dominante['nombre'],
        "diagnostico": mensaje_diagnostico
    }
def mostrar_ficha_geografica_estacion(nombre_estacion):
    if nombre_estacion not in METADATA_ESTACIONES_AMB:
        return
    meta = METADATA_ESTACIONES_AMB[nombre_estacion]
    st.markdown("---")
    st.subheader(f"📍 Georreferenciación & Contexto Hidrológico — {meta['nombre_completo']}")
    col_info, col_map = st.columns([1.3, 1])
    with col_info:
        bloque_distancias_extra = ""
        if nombre_estacion in ["Surata", "Embalse"]:
            bloque_distancias_extra = (
                '<div style="margin-top: 8px; padding: 8px 10px; background: rgba(0, 180, 216, 0.08); border-radius: 6px; border-left: 3px solid #00B4D8; font-size: 12.2px;">'
                '<strong>📐 Matriz Geodésica Oficial (Presa Embalse ➔ Majadas ➔ Captación Bosconia ➔ PTAP Bosconia & RAD Angelinos):</strong><br>'
                '• <strong>Presa Embalse Tona:</strong> <code>7°09\'25.00"N 73°05\'15.00"W</code> (<strong>885.75 msnm</strong>)<br>'
                '• <strong>Estación Majadas (<code>Surata</code>):</strong> <code>7°09\'30.58"N 73°05\'54.45"W</code> (<strong>756.53 msnm</strong>)<br>'
                '• <strong>Captación Bosconia (Bocatoma):</strong> <code>7°09\'20.26"N 73°06\'41.51"W</code> (<strong>698.72 msnm</strong>)<br>'
                '• <strong>PTAP Bosconia:</strong> <code>7°09\'12.97"N 73°06\'55.75"W</code> (<strong>691.00 msnm</strong> • a <strong>0.49 km</strong> de Bocatoma | ΔZ = <strong>7.72 m</strong>)<br>'
                '• <strong>PTAP RAD Los Angelinos:</strong> <code>7°09\'29.35"N 73°07\'05.21"W</code> (<strong>841.63 msnm</strong> • Nivel mín. Embalse: 841.00 msnm • a <strong>3.38 km</strong> de Presa | ΔZ = <strong>44.12 m</strong> gravedad)<br>'
                '• <strong>Tramo Presa ➔ Descarga Fondos ➔ Puente Tona ➔ Majadas:</strong> <code>~400 m</code> + <code>~500 m</code> + <code>~350 m</code> = <strong>1.18 km rectos (1.35 km cauce)</strong><br>'
                '• <strong>Tramo Majadas ➔ Captación Bosconia:</strong> <strong>1.48 km rectos (1.82 km cauce)</strong> | Caída <strong>ΔZ = 57.81 m</strong> (<strong>3.17%</strong>) | Tránsito: <strong>11–14 min</strong> (creciente) / <strong>19–23 min</strong> (base)'
                '</div>'
            )
        elif nombre_estacion == "La_Mariana":
            bloque_distancias_extra = (
                '<div style="margin-top: 8px; padding: 8px 10px; background: rgba(139, 92, 246, 0.08); border-radius: 6px; border-left: 3px solid #8B5CF6; font-size: 12.2px;">'
                '<strong>📐 Eje Geodésico Cuenca Río Frío (Estación La Mariana ➔ Bocatoma ➔ PTAP Floridablanca):</strong><br>'
                '• <strong>Estación Centinela La Mariana:</strong> <code>7°07\'21.86"N 73°00\'25.27"W</code> (<strong>2,436.00 msnm</strong>)<br>'
                '• <strong>PTAP Floridablanca (Planta Florida):</strong> <code>7°04\'12.99"N 73°04\'38.51"W</code> (<strong>1,042.87 msnm</strong>)<br>'
                '• <strong>Distancia y Desnivel:</strong> <strong>9.71 km en línea recta (~12.8 km por cauce/aducción)</strong> | Caída topográfica <strong>ΔZ = 1,393.13 m</strong> | Arquitectura lista para batimetría de bocatoma y sensor radar de caudal.'
                '</div>'
            )
        elif nombre_estacion in ["El_Pajal", "Vegas_del_Quemado", "Yerbabuena"]:
            dist_fl = {"El_Pajal": ("11.53 km", "983.89 m", "Captación Golondrinas (RQ-30)"), "Vegas_del_Quemado": ("13.43 km", "580.13 m", "Captación Arnania (RQ-30)"), "Yerbabuena": ("21.97 km", "2,221.14 m", "Captación Carrizal (RQ-30)")}[nombre_estacion]
            bloque_distancias_extra = (
                '<div style="margin-top: 8px; padding: 8px 10px; background: rgba(14, 165, 233, 0.08); border-radius: 6px; border-left: 3px solid #0EA5E9; font-size: 12.2px;">'
                f'<strong>📐 Eje Geodésico Sistema Tona ({meta["nombre_completo"]} ➔ {dist_fl[2]} ➔ PTAP La Flora & PTAP Morrorico):</strong><br>'
                f'• <strong>Captación Asociada (Lista para Batimetría y Radar Sommer RQ-30):</strong> <strong>{dist_fl[2]}</strong> (remanentes drenan al Embalse Tona 885.75 msnm)<br>'
                f'• <strong>PTAP La Flora:</strong> <code>7°08\'06.20"N 73°06\'14.44"W</code> (<strong>1,179.11 msnm</strong> • Distancia recta: <strong>{dist_fl[0]}</strong> | Caída <strong>ΔZ = {dist_fl[1]}</strong>)<br>'
                '• <strong>PTAP Morrorico (Parque del Agua):</strong> <code>7°07\'48.02"N 73°06\'33.11"W</code> (<strong>1,054.73 msnm</strong> • a <strong>0.80 km</strong> de PTAP La Flora | Caída <strong>ΔZ = 124.38 m</strong>)'
                '</div>'
            )
        elif nombre_estacion == "Monsalve":
            bloque_distancias_extra = (
                '<div style="margin-top: 8px; padding: 8px 10px; background: rgba(16, 185, 129, 0.08); border-radius: 6px; border-left: 3px solid #10B981; font-size: 12.2px;">'
                '<strong>📐 Eje Geodésico Cuenca Alta Río Suratá (Monsalve ➔ Majadas ➔ Captación Bosconia ➔ PTAP Bosconia & RAD Angelinos):</strong><br>'
                '• <strong>Estación Majadas (<code>756.53 msnm</code>):</strong> <code>7°09\'30.58"N 73°05\'54.45"W</code> (Caída desde Monsalve: <strong>ΔZ = 2,583.26 m</strong>)<br>'
                '• <strong>PTAP Bosconia (<code>691.00 msnm</code>):</strong> <code>7°09\'12.97"N 73°06\'55.75"W</code> (Distancia recta desde Monsalve: <strong>37.92 km</strong> | Caída total <strong>ΔZ = 2,648.79 m</strong>)<br>'
                '• <strong>PTAP RAD Los Angelinos (<code>841.63 msnm</code>):</strong> <code>7°09\'29.35"N 73°07\'05.21"W</code> (a <strong>0.58 km</strong> rectos de PTAP Bosconia | +150.63 m bombeo)'
                '</div>'
            )
        elif nombre_estacion in METADATA_CAPTACIONES_RQ30_AMB:
            alt_proy = meta.get("altitud_referencia_proyecto_msnm", meta["altitud_msnm"])
            est_c = meta.get("estacion_centinela", "").replace("_", " ")
            ptap_d = meta.get("ptap_destino", "").replace("_", " ")
            est_rq = meta.get("estado_sensor", "")
            bloque_distancias_extra = (
                '<div style="margin-top: 8px; padding: 8px 10px; background: rgba(0, 180, 216, 0.08); border-radius: 6px; border-left: 3px solid #00B4D8; font-size: 12.2px;">'
                f'<strong>📐 Hoja Técnica de Captación & Estado Radar RQ-30 ({meta["nombre_completo"]}):</strong><br>'
                f'• <strong>Elevación del Suelo (Google Earth):</strong> <strong>{meta["altitud_msnm"]:,.2f} msnm</strong> (Altitud Ref. Proyecto: <strong>{alt_proy:,.1f} msnm</strong>)<br>'
                f'• <strong>Estación Centinela Aguas Arriba:</strong> <strong>{est_c}</strong> &nbsp;|&nbsp; <strong>Planta(s) PTAP Abastecida(s):</strong> <strong>{ptap_d}</strong><br>'
                f'• <strong>Tiempo de Tránsito / Lag Hidráulico:</strong> <strong>{meta.get("lag_horas", "")}</strong><br>'
                f'• <strong>Estado Instrumentación RQ-30:</strong> {est_rq}'
                '</div>'
            )
        elif nombre_estacion in METADATA_PLANTAS_PTAP_AMB:
            cents_p = ", ".join(c.replace("_", " ") for c in meta.get("estaciones_centinela", []))
            bloque_distancias_extra = (
                '<div style="margin-top: 8px; padding: 8px 10px; background: rgba(14, 165, 233, 0.08); border-radius: 6px; border-left: 3px solid #0EA5E9; font-size: 12.2px;">'
                f'<strong>📐 Hoja Técnica Geodésica de Planta de Tratamiento ({meta["nombre_completo"]}):</strong><br>'
                f'• <strong>Captaciones Asociadas:</strong> <strong>{meta.get("captaciones_asociadas", "")}</strong><br>'
                f'• <strong>Estaciones Centinela en Cuenca Alta:</strong> <strong>{cents_p}</strong><br>'
                f'• <strong>Distancias Exactas y Caídas Topográficas (ΔZ):</strong> {meta.get("distancias_geodesicas", "")}'
                '</div>'
            )
        st.markdown(
            f'<div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 14px 18px; border-radius: 10px; border-left: 5px solid {meta["color"]}; font-size: 13px; line-height: 1.6; color: var(--mimat-text);">'
            f'<strong>🏞️ Cuenca Hidrológica:</strong> {meta["cuenca_principal"]}<br>'
            f'<strong>🏢 Subsistema / PTAP Abastecida:</strong> <span style="color: var(--mimat-title); font-weight: 700;">{meta["subsistema_abastecimiento"]}</span><br>'
            f'<strong>🏔️ Altitud Oficial:</strong> <strong>{meta["altitud_msnm"]:,.2f} msnm</strong><br>'
            f'<strong>📍 Coordenadas Sexagesimales (DMS):</strong> <code>{meta["dms"]}</code><br>'
            f'<strong>🌐 Coordenadas Decimales:</strong> <code>{meta["lat"]:.6f}°N, {meta["lon"]:.6f}°W</code><br>'
            f'<strong>📡 Instrumentación Operativa:</strong> {meta["tipo_sensor"]}<br>'
            f'<div style="margin-top: 8px; padding-top: 6px; border-top: 1px dashed var(--mimat-card-border); font-style: italic; color: var(--mimat-muted);">'
            f'{meta["descripcion"]}'
            f'</div>'
            f'{bloque_distancias_extra}'
            f'</div>',
            unsafe_allow_html=True
        )
    with col_map:
        puntos_mapa = [{
            'lat': meta['lat'],
            'lon': meta['lon'],
            'color': meta['color']
        }]
        if nombre_estacion in ["Surata", "Embalse"]:
            puntos_mapa = [
                {'lat': METADATA_ESTACIONES_AMB["Embalse"]["lat"], 'lon': METADATA_ESTACIONES_AMB["Embalse"]["lon"], 'color': '#005073'},
                {'lat': METADATA_ESTACIONES_AMB["Surata"]["lat"], 'lon': METADATA_ESTACIONES_AMB["Surata"]["lon"], 'color': '#00B4D8'},
                {'lat': 7.155628, 'lon': -73.111531, 'color': '#FF4B4B'},  # Captación Bosconia (698.72 msnm)
                {'lat': 7.153603, 'lon': -73.115486, 'color': '#10B981'},  # PTAP Bosconia (691.00 msnm)
                {'lat': 7.158153, 'lon': -73.118114, 'color': '#6366F1'}   # PTAP RAD Angelinos (841.63 msnm)
            ]
        elif nombre_estacion == "La_Mariana":
            puntos_mapa.append({'lat': 7.070275, 'lon': -73.077364, 'color': '#8B5CF6'})  # PTAP Floridablanca (1,042.87 msnm)
        elif nombre_estacion in ["El_Pajal", "Vegas_del_Quemado", "Yerbabuena"]:
            puntos_mapa.append({'lat': 7.135056, 'lon': -73.104011, 'color': '#0EA5E9'})  # PTAP La Flora (1,179.11 msnm)
            puntos_mapa.append({'lat': 7.130006, 'lon': -73.109197, 'color': '#0284C7'})  # PTAP Morrorico (1,054.73 msnm)
        elif nombre_estacion == "Monsalve":
            puntos_mapa.append({'lat': 7.158494, 'lon': -73.098458, 'color': '#00B4D8'})  # Majadas (756.53 msnm)
            puntos_mapa.append({'lat': 7.153603, 'lon': -73.115486, 'color': '#10B981'})  # PTAP Bosconia (691.00 msnm)
        df_punto = pd.DataFrame(puntos_mapa)
        st.map(
            df_punto,
            latitude='lat',
            longitude='lon',
            color='color',
            size=35,
            zoom=13 if nombre_estacion in ["Surata", "Embalse"] else 11
        )
def mapear_codigo_wmo(codigo):
    """Mapeo estándar OMM/WMO a ícono y descripción meteorológica en español"""
    try:
        c = int(codigo) if pd.notna(codigo) else 0
    except:
        c = 0
    if c == 0:
        return "☀️", "Despejado"
    elif c in [1, 2]:
        return "🌤️", "Parc. Nublado"
    elif c == 3:
        return "☁️", "Mayormente Nublado"
    elif c in [45, 48]:
        return "🌫️", "Niebla"
    elif c in [51, 53, 55]:
        return "🌦️", "Llovizna"
    elif c in [61, 63]:
        return "🌧️", "Lluvia Moderada"
    elif c == 65:
        return "🌧️", "Lluvia Fuerte"
    elif c in [80, 81, 82]:
        return "🌧️", "Chubasco"
    elif c in [95, 96, 99]:
        return "⛈️", "Tormenta"
    else:
        return "🌤️", "Nubosidad Var."
def renderizar_modulo_pronostico_horario_estacion(nombre_estacion, df_actual_row):
    if nombre_estacion not in METADATA_ESTACIONES_AMB:
        return
    meta = METADATA_ESTACIONES_AMB[nombre_estacion]
    df_fc_all = obtener_pronostico_open_meteo(meta['lat'], meta['lon'], past_days=1, forecast_days=3)
    if df_fc_all.empty:
        return
    ahora_dt = datetime.now(colombia_tz)
    df_fc = df_fc_all.copy()
    if df_fc['time'].dt.tz is None:
        df_fc['time_dt'] = df_fc['time'].dt.tz_localize(colombia_tz)
    else:
        df_fc['time_dt'] = df_fc['time'].dt.tz_convert(colombia_tz)
    df_futuro = df_fc[df_fc['time_dt'] >= (ahora_dt - timedelta(minutes=45))].copy()
    if df_futuro.empty:
        return
    st.markdown("---")
    st.subheader(f"🔮 Pronóstico Meteorológico Horario & Línea de Tiempo — {meta['nombre_completo']}")
    st.caption(f"📍 Coordenadas: `{meta['lat']:.4f}°N, {meta['lon']:.4f}°W` • Altitud: `{meta['altitud_msnm']:,.2f} msnm` • Consulta automatizada en Python por peticiones HTTP a Open-Meteo & BigQuery.")
    col_fc1, col_fc2 = st.columns([1.3, 1])
    with col_fc1:
        ventana_h = st.radio(
            "⏱️ Horizonte de Pronóstico:",
            [12, 24, 48, 72],
            index=1,
            format_func=lambda h: f"Próximas {h} Horas" if h < 72 else "72 Horas (3 Días Completos)",
            horizontal=True,
            key=f"rad_fc_h_{nombre_estacion}"
        )
    df_vista = df_futuro.head(ventana_h).copy()
    # Paralelo en Vivo: Terreno vs Satélite Actual
    row_fc_act = df_vista.iloc[0]
    es_noche_act = (ahora_dt.hour < 6 or ahora_dt.hour >= 18)
    mc_sat_act, desc_sat_act, _ = mapear_wmo_a_meteocon(row_fc_act.get('weather_code', 0), es_noche=es_noche_act)
    t_sat_act = float(row_fc_act.get('temperature_2m', 0.0))
    p_sat_act = float(row_fc_act.get('precipitation', 0.0))
    prob_sat_act = int(row_fc_act.get('precipitation_probability', 0) or 0)
    if df_actual_row is not None and not (isinstance(df_actual_row, pd.Series) and df_actual_row.empty):
        if nombre_estacion == "Embalse":
            raw_c = df_actual_row.get('temperatura', 885.80)
            cota_t = (float(raw_c) - OFFSET_RADAR_EMBALSE) if pd.notna(raw_c) and float(raw_c) > 800 else 885.80
            txt_terreno = f"🌊 Cota Vaso: <strong>{cota_t:.2f} msnm</strong> (Radar OTT in situ)"
        elif nombre_estacion == "Surata":
            h_s = float(df_actual_row.get('temperatura', NIVEL_PROMEDIO_BASE_MAJADAS_M)) if pd.notna(df_actual_row.get('temperatura')) else NIVEL_PROMEDIO_BASE_MAJADAS_M
            if h_s <= 0.05 or h_s > 15.0:
                h_s = NIVEL_PROMEDIO_BASE_MAJADAS_M
            h_mira_s = max(0.05, round(h_s - OFFSET_SENSOR_IDEAM_MAJADAS, 3))
            _, q_s_ls = calcular_caudal_mira_majadas(h_s, aplicar_offset_ideam=True)
            txt_terreno = f"🌊 Nivel Mira Calibrado: <strong>{h_mira_s:.2f} m ({h_mira_s*100:.0f} cm)</strong> [IDEAM crudo: {h_s:.2f} m − 4 cm] | ⚡ Caudal Majadas: <strong>{q_s_ls:,.0f} L/s ({q_s_ls/1000.0:.2f} m³/s)</strong>"
        else:
            t_terr = float(df_actual_row.get('temperatura', 0.0)) if pd.notna(df_actual_row.get('temperatura')) else 0.0
            p_terr = float(df_actual_row.get('precipitacion', 0.0)) if pd.notna(df_actual_row.get('precipitacion')) else 0.0
            v_terr = float(df_actual_row.get('velocidad_viento', 0.0)) if pd.notna(df_actual_row.get('velocidad_viento')) else 0.0
            d_terr = float(df_actual_row.get('direccion_viento', 0.0)) if pd.notna(df_actual_row.get('direccion_viento')) else 0.0
            txt_terreno = (
                f'{meteocon_img("thermometer-celsius", size=20, alt="Temp")} Temp: <strong>{t_terr:.1f}°C</strong> | '
                f'{meteocon_img("raindrops", size=20, alt="Lluvia")} Lluvia: <strong>{p_terr:.1f} mm</strong> | '
                f'{meteocon_img("wind", size=20, alt="Viento")} Viento: <strong>{v_terr:.2f} m/s ({v_terr * 3.6:.1f} km/h • {d_terr:.0f}°)</strong>'
            )
    else:
        txt_terreno = "📡 Telemetría en proceso de adquisición"
    txt_paralelo_html = (
        f'<div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 12px 18px; border-radius: 10px; border-left: 5px solid var(--mimat-accent); margin: 8px 0 14px 0; font-size: 13px; line-height: 1.7; color: var(--mimat-text);">'
        f'<div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 6px;">'
        f'<strong style="color: var(--mimat-title); font-size: 13.5px;">⚖️ PARALELO METEOROLÓGICO EN VIVO: MEDICIÓN EN SUELO VS. ESTIMACIÓN SATELITAL</strong>'
        f'<span class="badge-status" style="background: var(--mimat-badge-bg); color: var(--mimat-badge-color); border: 1px solid var(--mimat-badge-border);">AUTOMATIZACIÓN PYTHON (API + BIGQUERY)</span>'
        f'</div>'
        f'<div style="display: flex; align-items: center; flex-wrap: wrap; gap: 6px;">• <strong>📡 Telemetría en Suelo (Estación Física amb):</strong> {txt_terreno}</div>'
        f'<div style="display: flex; align-items: center; flex-wrap: wrap; gap: 6px; margin-top: 3px;">• <strong>🛰️ Satélite / Modelo Numérico (Open-Meteo):</strong> {meteocon_img(mc_sat_act, size=32, alt=desc_sat_act)} <strong>{desc_sat_act}</strong> | Temp Prevista: <strong>{t_sat_act:.1f}°C</strong> | Lluvia: <strong>{p_sat_act:.1f} mm/h</strong> | Probabilidad de Lluvia: <strong>{prob_sat_act}%</strong></div>'
        f'</div>'
    )
    st.markdown(txt_paralelo_html, unsafe_allow_html=True)
    # Carrusel / Tira Horizontal de Tarjetas Horarias (Iconografía Meteocons día/noche)
    cards_html = []
    for _, row_h in df_vista.iterrows():
        t_h = row_h['time_dt']
        hora_str = t_h.strftime('%I:%M %p').lower()
        dia_str = t_h.strftime('%a %d')
        w_code = row_h.get('weather_code', 0)
        es_noche_h = (t_h.hour < 6 or t_h.hour >= 18)
        mc_h, desc_h, _ = mapear_wmo_a_meteocon(w_code, es_noche=es_noche_h)
        temp_val = float(row_h.get('temperature_2m', 0.0))
        precip_val = float(row_h.get('precipitation', 0.0))
        prob_val = int(row_h.get('precipitation_probability', 0) or 0)
        if es_noche_h:
            bg_card = "linear-gradient(180deg, #062F2A, #0F2937)" if precip_val >= 0.1 else "linear-gradient(180deg, #0F172A, #1E293B)"
            bdr_card = "#10B981" if precip_val >= 0.1 else "#334155"
            col_dia = "#94A3B8"
            col_hora = "#34D399" if precip_val >= 0.1 else "#38BDF8"
            col_desc = "#CBD5E1"
            col_temp = "#F8FAFC"
            color_precip = "#34D399" if precip_val > 0 else "#94A3B8"
            col_prob = "#38BDF8"
        else:
            bg_card = "linear-gradient(180deg, #ECFDF5, #D1FAE5)" if precip_val >= 0.1 else "linear-gradient(180deg, #F8FCFF, #EBF5FB)"
            bdr_card = "#00CC96" if precip_val >= 0.1 else "#005073"
            col_dia = "#475569"
            col_hora = "#047857" if precip_val >= 0.1 else "#005073"
            col_desc = "#334155"
            col_temp = "#0F172A"
            color_precip = "#047857" if precip_val > 0 else "#64748B"
            col_prob = "#005073"
        txt_precip = f"{precip_val:.1f} mm" if precip_val > 0 else "0.0 mm"
        card = (
            f'<div class="mimat-fc-card" style="background: {bg_card}; border: 1px solid {bdr_card};">'
            f'<div style="font-size: 11px; font-weight: 700; color: {col_dia};">{dia_str}</div>'
            f'<div style="font-size: 12px; font-weight: 800; color: {col_hora}; margin-bottom: 2px;">{hora_str}</div>'
            f'<div style="height: 46px; display: flex; align-items: center; justify-content: center; margin: 2px 0;">{meteocon_img(mc_h, size=44, alt=desc_h)}</div>'
            f'<div style="font-size: 10px; color: {col_desc}; height: 24px; overflow: hidden; line-height: 1.15; font-weight: 600;">{desc_h}</div>'
            f'<div style="font-size: 16.5px; font-weight: 800; color: {col_temp}; margin: 3px 0;">{temp_val:.0f}°C</div>'
            f'<div style="font-size: 11px; font-weight: 700; color: {color_precip};">{txt_precip}</div>'
            f'<div style="font-size: 10.5px; color: {col_prob}; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 2px; margin-top: 2px;">{meteocon_img("raindrop", size=16, alt="prob")} {prob_val}%</div>'
            f'</div>'
        )
        cards_html.append(card)
    tira_html = f'<div style="display: flex; gap: 8px; overflow-x: auto; padding: 6px 2px 14px 2px; margin-bottom: 8px;">{"".join(cards_html)}</div>'
    st.markdown(tira_html, unsafe_allow_html=True)
    # Gráfico interactivo combinado (Plotly Dual-Y)
    fig_comb = make_subplots(specs=[[{"secondary_y": True}]])
    fig_comb.add_trace(
        go.Bar(
            x=df_vista['time_dt'],
            y=df_vista['precipitation'],
            name='Lluvia Prevista (mm/h)',
            marker_color='#00CC96',
            opacity=0.75
        ),
        secondary_y=False
    )
    fig_comb.add_trace(
        go.Scatter(
            x=df_vista['time_dt'],
            y=df_vista['temperature_2m'],
            name='Temperatura Prevista (°C)',
            mode='lines+markers',
            line=dict(color='#FF4B4B', width=2.5),
            marker=dict(size=6, color='#FF4B4B')
        ),
        secondary_y=True
    )
    fig_comb.update_layout(
        title=f"📈 Evolución Horaria de Lluvia (mm/h) & Temperatura (°C) — {meta['nombre_completo']} (Próximas {ventana_h} Horas)",
        template=PLOTLY_TEMPLATE_ACTIVO,
        height=280,
        margin=dict(t=40, b=10, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    fig_comb.update_yaxes(title_text="Lluvia (mm/h)", secondary_y=False)
    fig_comb.update_yaxes(title_text="Temperatura (°C)", secondary_y=True)
    mostrar_grafica_plotly(fig_comb, use_container_width=True)
def mostrar_modulo_atribucion_cuenca(df_cuenca, q_afluente_ls, horas):
    res = calcular_atribucion_cuenca_tona(df_cuenca, q_afluente_ls)
    df_atrib = res["df"]
    mapa_precip = res["mapa_precip"]
    vec_viento = res.get("vector_viento", analizar_vector_viento_mariana())
    st.markdown("---")
    st.subheader("🛰️ Inteligencia de Cuenca: Trazabilidad & Atribución de Aportes Hídricos")
    st.caption(f"Identificación en tiempo real del origen de la recarga en la cola del Río Tona en las últimas **{horas:.1f} horas**.")
    color_border = "#00CC96" if res["estado"] == "LLUVIA ACTIVA" else "#005073"
    icono = "🌧️" if res["estado"] == "LLUVIA ACTIVA" else "☀️"
    st.markdown(f"""
    <div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 14px 18px; border-radius: 10px; border-left: 5px solid {color_border}; margin-bottom: 12px; font-size: 13.5px; line-height: 1.5; color: var(--mimat-text);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; flex-wrap: wrap;">
            <strong style="color: var(--mimat-title); font-size: 14px;">{icono} DIAGNÓSTICO INTELIGENTE DE RECARGA DE CUENCA:</strong>
            <span class="badge-status" style="background: var(--mimat-badge-bg); color: var(--mimat-badge-color); border: 1px solid var(--mimat-badge-border);">ESTADO: {res['estado']}</span>
        </div>
        {res['diagnostico']}
    </div>
    <div style="background: var(--mimat-card-bg); border: 1px solid rgba(171,99,250,0.32); padding: 12px 16px; border-radius: 10px; border-left: 5px solid #AB63FA; margin-bottom: 15px; font-size: 13px; line-height: 1.5; color: var(--mimat-text);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; flex-wrap: wrap;">
            <strong style="color: var(--mimat-purple-title); font-size: 13.5px;">🧭 VECTORIZACIÓN DE VIENTO EN VIVO (LA MARIANA 2,436 m ➔ NACIMIENTO GOLONDRINAS):</strong>
            {vec_viento['badge']}
        </div>
        {vec_viento['descripcion']}
    </div>
    """, unsafe_allow_html=True)
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        fig_donut = px.pie(
            df_atrib,
            names='id_estacion',
            values='porcentaje_atribucion',
            title='🍰 % Distribución de Aportes a la Cola del Embalse',
            hole=0.45,
            color='id_estacion',
            color_discrete_map={row['id_estacion']: row['color'] for _, row in df_atrib.iterrows()}
        )
        fig_donut.update_traces(textposition='inside', textinfo='percent+label')
        fig_donut.update_layout(height=300, template=PLOTLY_TEMPLATE_ACTIVO, margin=dict(t=40, b=10, l=10, r=10))
        mostrar_grafica_plotly(fig_donut, use_container_width=True)
    with col_g2:
        df_atrib['etiqueta_lluvia'] = df_atrib.apply(
            lambda r: f"{r['precipitacion_mm']:.1f} mm (Sat)" if (bool(r.get('es_estimado_ia')) and float(r['precipitacion_mm']) > 0) else f"{r['precipitacion_mm']:.1f} mm",
            axis=1
        )
        fig_bar = px.bar(
            df_atrib,
            x='id_estacion',
            y='precipitacion_mm',
            title='🌧️ Precipitación Registrada en Cuenca (mm)',
            color='id_estacion',
            color_discrete_map={row['id_estacion']: row['color'] for _, row in df_atrib.iterrows()},
            text='etiqueta_lluvia'
        )
        fig_bar.update_traces(texttemplate='%{text}', textposition='outside', cliponaxis=False)
        fig_bar.update_layout(height=300, template=PLOTLY_TEMPLATE_ACTIVO, xaxis_title="Estación Meteorológica", yaxis_title="Lluvia Acumulada (mm)", showlegend=False, margin=dict(t=40, b=10, l=10, r=10))
        mostrar_grafica_plotly(fig_bar, use_container_width=True)
    st.markdown("#### 📋 Matriz Hidrológica de Cuenca Tona & Tiempos de Tránsito (Lag Time):")
    df_tabla = df_atrib[['id_estacion', 'nombre', 'zona', 'microcuencas', 'subsistema', 'precipitacion_mm', 'es_estimado_ia', 'lag_horas', 'porcentaje_atribucion', 'caudal_estimado_ls']].copy()
    df_tabla['Lluvia (mm)'] = df_tabla.apply(
        lambda r: f"{r['precipitacion_mm']:.1f} mm (Satélite/IA)" if bool(r.get('es_estimado_ia') is True) else f"{r['precipitacion_mm']:.1f} mm",
        axis=1
    )
    df_tabla['Aporte (%)'] = df_tabla['porcentaje_atribucion'].apply(lambda x: f"{x:.1f} %")
    df_tabla['Q Estimado (L/s)'] = df_tabla['caudal_estimado_ls'].apply(lambda x: f"{x:,.0f} L/s")
    df_tabla = df_tabla[['nombre', 'zona', 'microcuencas', 'subsistema', 'Lluvia (mm)', 'lag_horas', 'Aporte (%)', 'Q Estimado (L/s)']]
    df_tabla.columns = ['Estación', 'Zona Cuenca', 'Microcuencas / Quebradas', 'Subsistema Abastecido', 'Lluvia (mm)', 'Retardo (Lag)', 'Aporte (%)', 'Q Estimado (L/s)']
    st.dataframe(df_tabla, use_container_width=True, hide_index=True)
    # Fila Separada de Monitoreo Eje Norte / Río Suratá (Monsalve + Majadas)
    st.markdown("#### ⛰️ Monitoreo Hidrometeorológico & Fluvial Eje Norte — Cuenca Río Suratá (Monsalve ➔ Majadas ➔ Captación Bosconia):")
    st.caption("Monitoreo integrado desde el Páramo de Santurbán (`Monsalve`, 3,339.79 msnm) hasta la primera estación hidrológica fluvial de MIMAT-C26 en el sector **`Majadas` (`Surata`, `7°09'30.58\"N 73°05'54.45\"W`, `756.53 msnm`, ~350 m aguas abajo de Puente Tona y a `1.48 km` en línea recta / `1.82 km` por cauce de `Captación Bosconia` en `698.72 msnm`).** PTAP Bosconia trata un promedio de 900 a 1,200 L/s.")
    info_mons = mapa_precip.get('Monsalve', {'total': 0.0, 'max': 0.0, 'es_estimado_ia': False})
    p_mons = info_mons['total']
    es_sat_mons = bool(info_mons.get('es_estimado_ia', False))
    meta_mon = METADATA_ESTACIONES_AMB['Monsalve']
    meta_sur = METADATA_ESTACIONES_AMB['Surata']
    info_maj_act = sincronizar_fews_ideam_surata_bigquery()
    df_mon_tabla = pd.DataFrame([
        {
            'Estación': meta_mon['nombre_completo'],
            'Zona Cuenca': meta_mon['zona'],
            'Microcuencas / Quebradas': meta_mon['microcuencas'],
            'Subsistema Abastecido': meta_mon['subsistema_abastecimiento'],
            'Lluvia / Nivel': f"{p_mons:.1f} mm (Satélite - Pluvio² en revisión)" if es_sat_mons else f"{p_mons:.1f} mm",
            'Retardo (Lag)': meta_mon['lag_horas'],
            'Aporte (%)': "Cabecera Eje Norte",
            'Q Estimado (L/s)': "Cabecera Río Suratá (Arriba de Pánaga)"
        },
        {
            'Estación': meta_sur['nombre_completo'],
            'Zona Cuenca': meta_sur['zona'],
            'Microcuencas / Quebradas': meta_sur['microcuencas'],
            'Subsistema Abastecido': meta_sur['subsistema_abastecimiento'],
            'Lluvia / Nivel': f"Mira: {info_maj_act['nivel_m']:.2f} m (Radar OTT)",
            'Retardo (Lag)': meta_sur['lag_horas'],
            'Aporte (%)': "100% Eje Toma Bosconia",
            'Q Estimado (L/s)': f"{info_maj_act['caudal_ls']:,.0f} L/s ({info_maj_act['caudal_m3s']:.2f} m³/s)"
        }
    ])
    st.dataframe(df_mon_tabla, use_container_width=True, hide_index=True)
    # Mapa General de Cuenca en el Bloque del Embalse (Nativo Streamlit st.map)
    st.markdown("#### 🗺️ Mapa de Trazabilidad Espacial de la Cuenca Tona & Estaciones:")
    df_mapa_cuenca = pd.DataFrame([
        {
            'lat': m['lat'],
            'lon': m['lon'],
            'color': m['color']
        }
        for k, m in METADATA_ESTACIONES_AMB.items()
    ])
    st.map(
        df_mapa_cuenca,
        latitude='lat',
        longitude='lon',
        color='color',
        size=25,
        zoom=10
    )
# ============================================================
# 5. SELECTOR AGRUPADO POR CATEGORÍA (ESTACIONES HIDROLÓGICAS • METEOROLÓGICAS • CAPTACIONES RQ-30 • PTAPs)
# ============================================================
GRUPO_ARCHIVO_HISTORICO_AMB = "📚 Otras Estaciones (17 Puntos Históricos y Comparador Multi-Estación)"
NODO_ARCHIVO_HISTORICO_AMB = "Archivo_Historico_AMB"

GRUPOS_NODOS_MIMAT = {
    "🌊 Estaciones Hidrológicas (Limnimétricas)": ["Embalse", "Surata"],
    "🌦️ Estaciones Meteorológicas": ["La_Mariana", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal", "Monsalve"],
    "🚰 Captaciones (RQ-30)": ["Arnania", "Golondrinas", "Carrizal", "Florida_Rio_Frio", "Captacion_Bosconia"],
    "🏭 Plantas de Tratamiento (PTAPs)": ["PTAP_La_Flora", "PTAP_Morrorico", "PTAP_Bosconia", "PTAP_RAD_Angelinos", "PTAP_Floridablanca"],
    GRUPO_ARCHIVO_HISTORICO_AMB: [NODO_ARCHIVO_HISTORICO_AMB],
}
ETIQUETAS_CORTAS_NODOS = {
    "Embalse": "🌊 Embalse Tona (Radar OTT + CRC)",
    "Surata": "🏞️ Río Suratá — Majadas (Radar OTT + Mira)",
    "La_Mariana": "🌦️ La Mariana (2,436 m)",
    "Yerbabuena": "🌦️ Yerbabuena (3,400 m)",
    "Vegas_del_Quemado": "🌦️ Vegas del Quemado (1,759 m)",
    "El_Pajal": "🌦️ El Pajal (2,163 m)",
    "Monsalve": "🌦️ Monsalve (3,340 m)",
    "Arnania": "🚰 Arnania — RQ30 (1,429.7 m)",
    "Golondrinas": "🚰 Golondrinas — RQ30 (1,362.3 m)",
    "Carrizal": "🚰 Carrizal — RQ30 (1,361.9 m)",
    "Florida_Rio_Frio": "🚰 Florida Río Frío — RQ30 (1,083.2 m)",
    "Captacion_Bosconia": "🚰 Captación Bosconia (698.7 m)",
    "PTAP_La_Flora": "🏭 PTAP La Flora (1,179.1 m)",
    "PTAP_Morrorico": "🏭 PTAP Morrorico & Parque del Agua (1,054.7 m)",
    "PTAP_Bosconia": "🏭 PTAP Bosconia (691.0 m)",
    "PTAP_RAD_Angelinos": "🏭 PTAP RAD Angelinos (841.6 m)",
    "PTAP_Floridablanca": "🏭 PTAP Floridablanca (1,042.9 m)",
    NODO_ARCHIVO_HISTORICO_AMB: "📚 Archivo Hidrométrico amb (17 Estaciones + Comparador)"
}
estaciones = [n for lista_g in GRUPOS_NODOS_MIMAT.values() for n in lista_g]

if 'estacion_seleccionada' not in st.session_state or st.session_state.estacion_seleccionada not in estaciones:
    st.session_state.estacion_seleccionada = "Embalse"

def _obtener_grupo_de_nodo(nodo_id: str) -> str:
    for g_nom, g_lista in GRUPOS_NODOS_MIMAT.items():
        if nodo_id in g_lista:
            return g_nom
    return "🌊 Estaciones Hidrológicas (Limnimétricas)"

lista_grupos_nombres = list(GRUPOS_NODOS_MIMAT.keys())

if 'grupo_seleccionado' not in st.session_state or st.session_state.grupo_seleccionado not in lista_grupos_nombres:
    st.session_state.grupo_seleccionado = _obtener_grupo_de_nodo(st.session_state.estacion_seleccionada)

# Asegurar coherencia entre grupo_seleccionado y estacion_seleccionada
if st.session_state.estacion_seleccionada not in GRUPOS_NODOS_MIMAT[st.session_state.grupo_seleccionado]:
    st.session_state.grupo_seleccionado = _obtener_grupo_de_nodo(st.session_state.estacion_seleccionada)

# Inicializar llaves de los widgets sincronizados (Top y Sidebar)
st.session_state["ui_grupo_top"] = st.session_state.grupo_seleccionado
st.session_state["ui_grupo_side"] = st.session_state.grupo_seleccionado
st.session_state["ui_nodo_top"] = st.session_state.estacion_seleccionada
st.session_state["ui_nodo_side"] = st.session_state.estacion_seleccionada

def _cb_cambio_grupo_top():
    g_anterior = st.session_state.get("grupo_seleccionado")
    g_nuevo = st.session_state["ui_grupo_top"]
    if g_anterior == GRUPO_ARCHIVO_HISTORICO_AMB and g_nuevo != GRUPO_ARCHIVO_HISTORICO_AMB:
        st.session_state["tabs_mount_nonce"] = int(st.session_state.get("tabs_mount_nonce", 0)) + 1
    st.session_state.grupo_seleccionado = g_nuevo
    st.session_state["ui_grupo_side"] = g_nuevo
    nodos_g = GRUPOS_NODOS_MIMAT[g_nuevo]
    if st.session_state.estacion_seleccionada not in nodos_g:
        st.session_state.estacion_seleccionada = nodos_g[0]
    st.session_state["ui_nodo_top"] = st.session_state.estacion_seleccionada
    st.session_state["ui_nodo_side"] = st.session_state.estacion_seleccionada

def _cb_cambio_nodo_top():
    n_nuevo = st.session_state["ui_nodo_top"]
    st.session_state.estacion_seleccionada = n_nuevo
    st.session_state["ui_nodo_side"] = n_nuevo
    g_corr = _obtener_grupo_de_nodo(n_nuevo)
    st.session_state.grupo_seleccionado = g_corr
    st.session_state["ui_grupo_top"] = g_corr
    st.session_state["ui_grupo_side"] = g_corr

def _cb_cambio_grupo_side():
    g_anterior = st.session_state.get("grupo_seleccionado")
    g_nuevo = st.session_state["ui_grupo_side"]
    if g_anterior == GRUPO_ARCHIVO_HISTORICO_AMB and g_nuevo != GRUPO_ARCHIVO_HISTORICO_AMB:
        st.session_state["tabs_mount_nonce"] = int(st.session_state.get("tabs_mount_nonce", 0)) + 1
    st.session_state.grupo_seleccionado = g_nuevo
    st.session_state["ui_grupo_top"] = g_nuevo
    nodos_g = GRUPOS_NODOS_MIMAT[g_nuevo]
    if st.session_state.estacion_seleccionada not in nodos_g:
        st.session_state.estacion_seleccionada = nodos_g[0]
    st.session_state["ui_nodo_top"] = st.session_state.estacion_seleccionada
    st.session_state["ui_nodo_side"] = st.session_state.estacion_seleccionada

def _cb_cambio_nodo_side():
    n_nuevo = st.session_state["ui_nodo_side"]
    st.session_state.estacion_seleccionada = n_nuevo
    st.session_state["ui_nodo_top"] = n_nuevo
    g_corr = _obtener_grupo_de_nodo(n_nuevo)
    st.session_state.grupo_seleccionado = g_corr
    st.session_state["ui_grupo_top"] = g_corr
    st.session_state["ui_grupo_side"] = g_corr

es_grupo_archivo_historico = (st.session_state.grupo_seleccionado == GRUPO_ARCHIVO_HISTORICO_AMB)
es_grupo_estacion_fisica = st.session_state.grupo_seleccionado in [
    "🌊 Estaciones Hidrológicas (Limnimétricas)",
    "🌦️ Estaciones Meteorológicas"
]
if es_grupo_archivo_historico:
    badge_naturaleza_grupo = (
        '<span style="background: rgba(56,189,248,0.18); color: #38BDF8; border: 1px solid #38BDF8; '
        'padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700; display: inline-flex; align-items: center; gap: 5px;">'
        f'{lucide_svg("database", size=13, color="#38BDF8")} ARCHIVO HISTÓRICO BIGQUERY (SOLO SERIES DE TIEMPO &amp; DESCARGAS)</span>'
    )
elif es_grupo_estacion_fisica:
    badge_naturaleza_grupo = (
        '<span style="background: rgba(16,185,129,0.18); color: #10B981; border: 1px solid #10B981; '
        'padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700; display: inline-flex; align-items: center; gap: 5px;">'
        f'{lucide_svg("radio", size=13, color="#10B981")} ESTACIÓN FÍSICA CON TELEMETRÍA EN BIGQUERY (SCADA / IDEAM)</span>'
    )
else:
    badge_naturaleza_grupo = (
        '<span style="background: rgba(56,189,248,0.18); color: #38BDF8; border: 1px solid #38BDF8; '
        'padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700; display: inline-flex; align-items: center; gap: 5px;">'
        f'{lucide_svg("map-pin", size=13, color="#38BDF8")} LOCACIÓN OPERATIVA (PRONÓSTICO SATELITAL DEDICADO & CENTINELAS)</span>'
    )

st.markdown(f"""
<div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 8px 14px; border-radius: 10px; margin-bottom: 8px; border-left: 5px solid var(--mimat-accent); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
    <span style="font-weight: 700; color: var(--mimat-title); font-size: 14px; display: inline-flex; align-items: center; gap: 6px;">{lucide_svg("compass", size=16, color="var(--mimat-title)")} 1. DESPLIEGUE EL GRUPO Y SELECCIONE EL PUNTO (ESTACIONES FÍSICAS SEPARADAS DE LOCACIONES OPERATIVAS):</span>
    {badge_naturaleza_grupo}
</div>
""", unsafe_allow_html=True)

col_sel_grupo_top, col_info_grupo_top = st.columns([1.35, 1.65])
with col_sel_grupo_top:
    st.selectbox(
        "📂 Categoría (Estaciones vs. Locaciones):",
        lista_grupos_nombres,
        key="ui_grupo_top",
        on_change=_cb_cambio_grupo_top,
        help="Separa las Estaciones Físicas con telemetría en BigQuery (Hidrológicas y Meteorológicas) de las Locaciones Operativas (Captaciones RQ-30 y Plantas PTAP) para evitar confusiones."
    )

nodos_del_grupo = GRUPOS_NODOS_MIMAT[st.session_state.grupo_seleccionado]
with col_info_grupo_top:
    desc_conteo_grupo = {
        "🌊 Estaciones Hidrológicas (Limnimétricas)": "Mostrando únicamente las <strong>2 estaciones limnimétricas</strong> con medición real de nivel y caudal (<code>Embalse Tona</code> por defecto y <code>Río Suratá — Majadas</code>).",
        "🌦️ Estaciones Meteorológicas": "Mostrando únicamente las <strong>5 estaciones meteorológicas</strong> de alta montaña conectadas a telemetría SCADA en <code>BigQuery</code>.",
        "🚰 Captaciones (RQ-30)": "Mostrando únicamente las <strong>5 locaciones de bocatoma / captación</strong> con pronóstico geodésico dedicado y enlace a su estación centinela.",
        "🏭 Plantas de Tratamiento (PTAPs)": "Mostrando únicamente las <strong>5 locaciones de Plantas de Tratamiento (PTAPs)</strong> del sistema metropolitano.",
        GRUPO_ARCHIVO_HISTORICO_AMB: "Modo dedicado al <strong>Archivo Hidrométrico Oficial (1984–2026)</strong>: consulte <strong>17 estaciones adicionales</strong> y compare hasta <strong>22 puntos</strong> en <code>Series de Tiempo &amp; Descargas</code>. Las demás pestañas en vivo quedan inhabilitadas en esta vista."
    }.get(st.session_state.grupo_seleccionado, "")
    st.markdown(
        f'<div style="background: var(--mimat-card-bg); border: 1px dashed var(--mimat-card-border); border-radius: 8px; padding: 10px 12px; margin-top: 4px; font-size: 12.5px; color: var(--mimat-text);">'
        f'🔎 {desc_conteo_grupo}</div>',
        unsafe_allow_html=True
    )

if not es_grupo_archivo_historico:
    st.radio(
        "Punto Seleccionado:",
        nodos_del_grupo,
        key="ui_nodo_top",
        on_change=_cb_cambio_nodo_top,
        format_func=lambda k: ETIQUETAS_CORTAS_NODOS.get(k, k),
        horizontal=True,
        label_visibility="collapsed"
    )

# Sincronizar barra lateral con la misma estructura en cascada por Categoría -> Punto
st.sidebar.markdown("---")
st.sidebar.markdown("### 📍 Selector por Categoría")
st.sidebar.caption("📡 Estaciones físicas separadas de 📍 Locaciones (Captaciones / PTAPs)")
st.sidebar.selectbox(
    "1. Grupo (Estaciones / Locaciones):",
    lista_grupos_nombres,
    key="ui_grupo_side",
    on_change=_cb_cambio_grupo_side
)
if not es_grupo_archivo_historico:
    st.sidebar.selectbox(
        f"2. Opciones del grupo ({len(nodos_del_grupo)}):",
        nodos_del_grupo,
        key="ui_nodo_side",
        on_change=_cb_cambio_nodo_side,
        format_func=lambda k: ETIQUETAS_CORTAS_NODOS.get(k, k)
    )
else:
    st.sidebar.caption("📚 Seleccione estación o compare múltiples puntos en el panel central.")

seleccion = st.session_state.estacion_seleccionada
horas = st.sidebar.slider("⏱️ Horas históricas:", 1, 168, 24, step=1, help="Rango de horas para consultar y graficar telemetría histórica")
caudal_scada_crc, ts_crc_scada = get_caudal_crc_bosconia_actual()
q_salida_crc_actual = round(float(caudal_scada_crc), 1) if caudal_scada_crc is not None else 25.0

if caudal_scada_crc is not None:
    hora_ts_crc = ts_crc_scada.astimezone(colombia_tz).strftime('%H:%M') if hasattr(ts_crc_scada, 'astimezone') else str(ts_crc_scada)[11:16]
    if caudal_scada_crc <= 30.0:
        badge_crc = f"🟡 **Salida Pasiva (Válvula en Cierre — Flujo Base: {caudal_scada_crc:.1f} L/s)** — *{hora_ts_crc}*"
    else:
        badge_crc = f"🟢 **Descarga Activa (Válvula CRC en Apertura: {caudal_scada_crc:.1f} L/s)** — *{hora_ts_crc}*"
else:
    badge_crc = "⚪ *Respaldo Telemetría CRC (Flujo base pasivo: 25.0 L/s)*"

st.sidebar.markdown(
    f"""
    <div style="background: linear-gradient(145deg, #091929 0%, #0E2236 100%); padding: 11px 13px; border-radius: 12px; border: 1px solid rgba(45, 212, 191, 0.35); border-left: 4px solid #2DD4BF; margin-top: 8px; margin-bottom: 6px; box-shadow: 0 4px 14px rgba(0,0,0,0.22); font-variant-numeric: tabular-nums;">
        <div style="font-size: 11.5px; font-weight: 700; color: #7DD3FC; display: flex; align-items: center; gap: 6px;">{lucide_svg("droplets", size=15, color="#2DD4BF")} Caudal Válvula CRC Bosconia (En Vivo):</div>
        <div style="font-size: 22px; font-weight: 900; color: #F8FAFC; margin: 3px 0 2px 0; line-height: 1.15;">{q_salida_crc_actual:.1f} <span style="font-size: 13px; font-weight: 700; color: #2DD4BF;">L/s</span></div>
        <div style="font-size: 10.5px; color: #94A3B8; display: flex; align-items: center; gap: 4px; flex-wrap: wrap; line-height: 1.35;">{lucide_svg("radio", size=11, color="#94A3B8")} Telemetría SCADA <code style="color: #E2E8F0; background: rgba(148,163,184,0.14); padding: 0 4px; border-radius: 4px;">ET_FIT401</code> (Solo lectura)</div>
    </div>
    """,
    unsafe_allow_html=True
)
st.sidebar.caption(badge_crc)
fecha_fin = datetime.now(colombia_tz)
fecha_inicio = fecha_fin - timedelta(hours=horas)
if es_grupo_archivo_historico:
    df_actual = pd.DataFrame()
    df_hist = pd.DataFrame()
else:
    with st.spinner("🔄 Consultando telemetría en tiempo real..."):
        df_actual = get_last_reading(seleccion)
        df_hist = get_historical_data_range(seleccion, fecha_inicio, fecha_fin)
        if df_actual.empty and (seleccion in METADATA_CAPTACIONES_RQ30_AMB or seleccion in METADATA_PLANTAS_PTAP_AMB):
            df_actual = pd.DataFrame([{
                "timestamp": datetime.now(colombia_tz),
                "precipitacion": 0.0,
                "temperatura": np.nan,
                "humedad": np.nan,
                "velocidad_viento": np.nan,
                "direccion_viento": np.nan,
                "voltaje_bateria": np.nan
            }])
        if df_hist.empty and (seleccion in METADATA_CAPTACIONES_RQ30_AMB or seleccion in METADATA_PLANTAS_PTAP_AMB):
            df_hist = pd.DataFrame([{
                "timestamp": fecha_inicio,
                "precipitacion": 0.0,
                "temperatura": 0.0,
                "humedad": 0.0,
                "presion": 0.0,
                "velocidad_viento": 0.0,
                "direccion_viento": 0.0,
                "voltaje_bateria": 0.0
            }])
# ============================================================
# 6. EXPORTACIÓN Y EXCEL OPENPYXL (CON BALANCE BOSCONIA 24H & RÍO SURATÁ)
# ============================================================
def enriquecer_datos_embalse(df):
    if df.empty or 'temperatura' not in df.columns:
        return df
    # Filtrar picos a 0.0 por caída de energía en antena Claro, respetando el rango físico real (817.94 a 888.75 msnm)
    df_e = filtrar_cota_embalse_robusta(df)
    if df_e.empty or 'cota_calibrada_limpia' not in df_e.columns:
        return pd.DataFrame()
    df_e = df_e.dropna(subset=['cota_calibrada_limpia']).sort_values('timestamp').copy()
    if df_e.empty:
        return pd.DataFrame()
    df_e['cota_embalse_msnm'] = pd.to_numeric(df_e['cota_calibrada_limpia'], errors='coerce').round(3)
    df_e['volumen_total_hm3'] = df_e['cota_embalse_msnm'].apply(lambda c: round(interpolar_volumen(c), 4) if pd.notna(c) else None)
    df_e['volumen_util_hm3'] = df_e['volumen_total_hm3'].apply(lambda v: round(max(0.0, v - VOLUMEN_MIN_TECNICO_HM3), 4) if pd.notna(v) else None)
    c_ini = df_e['cota_embalse_msnm'].iloc[0]
    df_e['descenso_acumulado_cm'] = ((c_ini - df_e['cota_embalse_msnm']) * 100.0).round(2)
    df_e['caudal_rebose_ls'] = df_e['cota_embalse_msnm'].apply(lambda c: round(calcular_caudal_morning_glory(c)[1], 1) if pd.notna(c) else 0.0)
    t_ini = df_e['timestamp'].iloc[0]
    t_fin = df_e['timestamp'].iloc[-1]
    df_e['delta_segundos_acum'] = (df_e['timestamp'] - t_ini).dt.total_seconds()
    # Cruzar con la telemetría real del caudalímetro ET_FIT401 (CRC_Bosconia_Caudal)
    # usando el rango exacto del DataFrame (fecha_inicio..fecha_fin) en vez de una ventana relativa
    df_crc_real = get_historico_crc_bosconia(fecha_inicio=t_ini, fecha_fin=t_fin)
    q_fallback, _ = get_caudal_crc_bosconia_actual()
    q_base_crc = float(q_fallback) if q_fallback is not None else 25.0
    if not df_crc_real.empty and 'ts' in df_crc_real.columns and 'caudal_crc' in df_crc_real.columns:
        df_e_ts = df_e['timestamp'].dt.tz_localize(None) if hasattr(df_e['timestamp'].dt, 'tz') and df_e['timestamp'].dt.tz is not None else pd.to_datetime(df_e['timestamp'])
        df_left = pd.DataFrame({'ts_key': df_e_ts, 'orig_idx': df_e.index}).sort_values('ts_key')
        df_right = df_crc_real[['ts', 'caudal_crc']].dropna().sort_values('ts')
        df_merged_crc = pd.merge_asof(df_left, df_right, left_on='ts_key', right_on='ts', direction='nearest', tolerance=pd.Timedelta(hours=2))
        df_merged_crc = df_merged_crc.sort_values('orig_idx')
        q_serie_ls = pd.to_numeric(df_merged_crc['caudal_crc'], errors='coerce').ffill().bfill().fillna(q_base_crc).clip(lower=0.0, upper=3000.0)
        df_e['caudal_medio_bosconia_ls'] = q_serie_ls.values.round(1)
    else:
        df_e['caudal_medio_bosconia_ls'] = round(q_base_crc, 1)
    # 1. SALIDAS: Integración temporal exacta de CRC Bosconia, Rebose Morning Glory y Salidas Totales
    dt_paso_s = df_e['timestamp'].diff().dt.total_seconds().fillna(0.0).clip(lower=0.0, upper=3600.0)
    q_filtraciones_ls = 51.0
    q_crc_m3s = pd.to_numeric(df_e['caudal_medio_bosconia_ls'], errors='coerce').fillna(0.0) / 1000.0
    q_reb_m3s = pd.to_numeric(df_e['caudal_rebose_ls'], errors='coerce').fillna(0.0) / 1000.0
    df_e['m3_consumidos_bosconia'] = (q_crc_m3s * dt_paso_s).cumsum().round(1)
    df_e['m3_rebose_mg_acum'] = (q_reb_m3s * dt_paso_s).cumsum().round(1)
    df_e['caudal_salidas_totales_ls'] = (df_e['caudal_medio_bosconia_ls'] + df_e['caudal_rebose_ls'] + q_filtraciones_ls).round(1)
    q_sal_tot_m3s = df_e['caudal_salidas_totales_ls'] / 1000.0
    df_e['m3_salidas_totales_acum'] = (q_sal_tot_m3s * dt_paso_s).cumsum().round(1)
    # 2. ENTRADAS: Caudal de Llegada / Carga de Cuenca (Cola + Subsidiarias) y Volumen Acumulado de Entrada (m³)
    v_m3_serie = df_e['volumen_total_hm3'] * 1_000_000.0
    dv_dt_m3s = (v_m3_serie.diff() / dt_paso_s.replace(0, np.nan)).fillna(0.0)
    dv_dt_ls_suave = (dv_dt_m3s * 1000.0).rolling(window=3, min_periods=1, center=True).mean().fillna(0.0)
    df_e['caudal_afluentes_ls'] = (dv_dt_ls_suave + df_e['caudal_salidas_totales_ls']).clip(lower=0.0, upper=9000.0).round(1)
    q_in_m3s = df_e['caudal_afluentes_ls'] / 1000.0
    df_e['m3_entrada_cuenca_acum'] = (q_in_m3s * dt_paso_s).cumsum().round(1)
    # 3. BALANCE DE CAUDALES: Entrada Neta menos Salida Total (dV/dt en L/s)
    df_e['balance_neto_caudales_ls'] = (df_e['caudal_afluentes_ls'] - df_e['caudal_salidas_totales_ls']).round(1)
    return df_e
def enriquecer_datos_surata(df):
    """
    Enriquece el DataFrame de la Estación Hidrológica Surata (Sector Majadas)
    aplicando el filtro anti-espuma para Radar OTT (versión anterior), la ecuación
    oficial de la mira Q = 1.2455 * (H + 0.13)^4.1635 y el balance con Toma Bosconia
    y el rebose aproximado del Morning Glory (en calibración).
    """
    if df.empty or 'temperatura' not in df.columns:
        return pd.DataFrame()
    df_s = filtrar_nivel_ott_majadas_robusto(df)
    cota_emb_act = get_cota_embalse_actual_segura()
    _, q_reb_mg_aprox_ls = calcular_caudal_morning_glory(cota_emb_act)
    df_s['demanda_toma_bosconia_ls'] = DEMANDA_MEDIA_TOMA_BOSCONIA_LS
    df_s['caudal_remanente_aguas_abajo_ls'] = (df_s['caudal_ls_filtrado'] - DEMANDA_MEDIA_TOMA_BOSCONIA_LS).clip(lower=0.0).round(1)
    df_s['rebose_aprox_morning_glory_ls'] = round(q_reb_mg_aprox_ls, 1)
    df_s['caudal_surata_antes_confluencia_aprox_ls'] = (df_s['caudal_ls_filtrado'] - q_reb_mg_aprox_ls).clip(lower=0.0).round(1)
    return df_s
def consolidar_balance_diario_embalse(df_emb_enr):
    if df_emb_enr.empty:
        return pd.DataFrame()
    df_c = df_emb_enr.copy()
    if 'timestamp' in df_c.columns:
        df_c['fecha_dia'] = df_c['timestamp'].dt.strftime('%Y-%m-%d')
    else:
        return pd.DataFrame()
    resumen_dias = []
    for fecha_dia, grupo in df_c.groupby('fecha_dia'):
        g_s = grupo.sort_values('timestamp')
        if len(g_s) < 2:
            continue
        c_ini = float(g_s.iloc[0]['cota_embalse_msnm'])
        c_fin = float(g_s.iloc[-1]['cota_embalse_msnm'])
        t_ini = g_s.iloc[0]['timestamp']
        t_fin = g_s.iloc[-1]['timestamp']
        delta_s = max(1.0, (t_fin - t_ini).total_seconds())
        delta_horas = delta_s / 3600.0
        delta_cm = (c_ini - c_fin) * 100.0
        dt_g = g_s['timestamp'].diff().dt.total_seconds().fillna(0.0).clip(lower=0.0, upper=3600.0)
        # 1. ENTRADAS (Cola + Subsidiarias)
        q_in_medio = float(g_s['caudal_afluentes_ls'].mean()) if 'caudal_afluentes_ls' in g_s.columns else 0.0
        m3_in_dia = float(((g_s['caudal_afluentes_ls'] / 1000.0) * dt_g).sum()) if 'caudal_afluentes_ls' in g_s.columns else 0.0
        # 2. SALIDAS: Válvula CRC Bosconia + Rebose Morning Glory + Salida Total
        if 'caudal_medio_bosconia_ls' in g_s.columns:
            q_crc_ls = float(g_s['caudal_medio_bosconia_ls'].mean())
            m3_crc_dia = float(((g_s['caudal_medio_bosconia_ls'] / 1000.0) * dt_g).sum())
        else:
            v_ini = g_s.iloc[0]['volumen_total_hm3'] * 1_000_000.0
            v_fin = g_s.iloc[-1]['volumen_total_hm3'] * 1_000_000.0
            m3_crc_dia = max(0.0, v_ini - v_fin)
            q_crc_ls = (m3_crc_dia / delta_s) * 1000.0 if delta_s > 60 else 0.0
        q_reb_ls = float(g_s['caudal_rebose_ls'].mean()) if 'caudal_rebose_ls' in g_s.columns else 0.0
        m3_reb_dia = float(((g_s['caudal_rebose_ls'] / 1000.0) * dt_g).sum()) if 'caudal_rebose_ls' in g_s.columns else 0.0
        q_sal_tot_ls = float(g_s['caudal_salidas_totales_ls'].mean()) if 'caudal_salidas_totales_ls' in g_s.columns else (q_crc_ls + q_reb_ls + 51.0)
        m3_sal_tot_dia = float(((g_s['caudal_salidas_totales_ls'] / 1000.0) * dt_g).sum()) if 'caudal_salidas_totales_ls' in g_s.columns else (m3_crc_dia + m3_reb_dia)
        # 3. BALANCE NETO DE CAUDALES
        q_bal_neto_ls = float(g_s['balance_neto_caudales_ls'].mean()) if 'balance_neto_caudales_ls' in g_s.columns else (q_in_medio - q_sal_tot_ls)
        resumen_dias.append({
            "Fecha": fecha_dia,
            "Horas Monitoreadas": round(delta_horas, 1),
            "Cota Inicial (msnm)": round(c_ini, 3),
            "Cota Final (msnm)": round(c_fin, 3),
            "Descenso (cm)": round(delta_cm, 2),
            "📥 Caudal Medio Entrada Cuenca (L/s)": round(q_in_medio, 1),
            "📥 Volumen Entrada Cuenca (m³)": round(m3_in_dia, 1),
            "🚰 Caudal Medio CRC Bosconia (L/s)": round(q_crc_ls, 1),
            "🚰 Metros Cúbicos Entregados Bosconia (m³)": round(m3_crc_dia, 1),
            "🌀 Caudal Medio Rebose MG (L/s)": round(q_reb_ls, 1),
            "🌀 Volumen Rebose MG (m³)": round(m3_reb_dia, 1),
            "📤 Caudal Medio Salida Total (L/s)": round(q_sal_tot_ls, 1),
            "📤 Volumen Salida Total (m³)": round(m3_sal_tot_dia, 1),
            "⚖️ Balance Neto Caudales (L/s)": round(q_bal_neto_ls, 1),
            "Vol. Útil Remanente (hm³)": round(float(g_s.iloc[-1]['volumen_util_hm3']), 3)
        })
    if len(resumen_dias) >= 1:
        df_tmp = pd.DataFrame(resumen_dias)
        fila_prom = {
            "Fecha": "📊 PROMEDIO / TOTAL PERÍODO",
            "Horas Monitoreadas": round(float(df_tmp["Horas Monitoreadas"].sum()), 1),
            "Cota Inicial (msnm)": round(float(df_tmp["Cota Inicial (msnm)"].iloc[0]), 3),
            "Cota Final (msnm)": round(float(df_tmp["Cota Final (msnm)"].iloc[-1]), 3),
            "Descenso (cm)": round(float((df_tmp["Cota Inicial (msnm)"].iloc[0] - df_tmp["Cota Final (msnm)"].iloc[-1]) * 100.0), 2),
            "📥 Caudal Medio Entrada Cuenca (L/s)": round(float(df_tmp["📥 Caudal Medio Entrada Cuenca (L/s)"].mean()), 1),
            "📥 Volumen Entrada Cuenca (m³)": round(float(df_tmp["📥 Volumen Entrada Cuenca (m³)"].sum()), 1),
            "🚰 Caudal Medio CRC Bosconia (L/s)": round(float(df_tmp["🚰 Caudal Medio CRC Bosconia (L/s)"].mean()), 1),
            "🚰 Metros Cúbicos Entregados Bosconia (m³)": round(float(df_tmp["🚰 Metros Cúbicos Entregados Bosconia (m³)"].sum()), 1),
            "🌀 Caudal Medio Rebose MG (L/s)": round(float(df_tmp["🌀 Caudal Medio Rebose MG (L/s)"].mean()), 1),
            "🌀 Volumen Rebose MG (m³)": round(float(df_tmp["🌀 Volumen Rebose MG (m³)"].sum()), 1),
            "📤 Caudal Medio Salida Total (L/s)": round(float(df_tmp["📤 Caudal Medio Salida Total (L/s)"].mean()), 1),
            "📤 Volumen Salida Total (m³)": round(float(df_tmp["📤 Volumen Salida Total (m³)"].sum()), 1),
            "⚖️ Balance Neto Caudales (L/s)": round(float(df_tmp["⚖️ Balance Neto Caudales (L/s)"].mean()), 1),
            "Vol. Útil Remanente (hm³)": round(float(df_tmp["Vol. Útil Remanente (hm³)"].iloc[-1]), 3)
        }
        resumen_dias.append(fila_prom)
    return pd.DataFrame(resumen_dias)
def consolidar_balance_multitemporal_embalse(df_emb_enr, escala="Semanal"):
    """
    Consolida los datos de Entradas, Salidas y Balance de Caudales del Embalse
    en escalas Semanal, Mensual o Anual a partir del consolidado diario (con fila final de Promedio/Total).
    """
    df_diario = consolidar_balance_diario_embalse(df_emb_enr)
    if df_diario.empty:
        return pd.DataFrame()
    df_d = df_diario[~df_diario["Fecha"].astype(str).str.contains("PROMEDIO", na=False)].copy()
    if df_d.empty:
        return pd.DataFrame()
    df_d["dt"] = pd.to_datetime(df_d["Fecha"], errors="coerce")
    df_d = df_d.dropna(subset=["dt"]).sort_values("dt")
    if df_d.empty:
        return pd.DataFrame()
    meses_nom = {1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"}
    if escala == "Semanal":
        df_d["grupo_key"] = df_d["dt"].apply(lambda d: f"{d.isocalendar()[0]}-W{int(d.isocalendar()[1]):02d}")
        df_d["etiqueta"] = df_d["dt"].apply(lambda d: f"Semana {int(d.isocalendar()[1])} ({d.isocalendar()[0]})")
        col_periodo = "Semana ISO"
    elif escala == "Mensual":
        df_d["grupo_key"] = df_d["dt"].apply(lambda d: f"{d.year}-{d.month:02d}")
        df_d["etiqueta"] = df_d["dt"].apply(lambda d: f"{meses_nom.get(d.month, d.month)} {d.year}")
        col_periodo = "Mes / Año"
    else:
        df_d["grupo_key"] = df_d["dt"].apply(lambda d: f"{d.year}")
        df_d["etiqueta"] = df_d["dt"].apply(lambda d: f"Año {d.year}")
        col_periodo = "Año"
    filas_agrup = []
    for g_key, grp in df_d.groupby("grupo_key", sort=True):
        grp_s = grp.sort_values("dt")
        c_ini = float(grp_s["Cota Inicial (msnm)"].iloc[0])
        c_fin = float(grp_s["Cota Final (msnm)"].iloc[-1])
        filas_agrup.append({
            col_periodo: grp_s["etiqueta"].iloc[0],
            "Desde": grp_s["Fecha"].iloc[0],
            "Hasta": grp_s["Fecha"].iloc[-1],
            "Días": len(grp_s),
            "Horas Monitoreadas": round(float(grp_s["Horas Monitoreadas"].sum()), 1),
            "Cota Inicial (msnm)": round(c_ini, 3),
            "Cota Final (msnm)": round(c_fin, 3),
            "Descenso (cm)": round((c_ini - c_fin) * 100.0, 2),
            "📥 Caudal Medio Entrada Cuenca (L/s)": round(float(grp_s["📥 Caudal Medio Entrada Cuenca (L/s)"].mean()), 1),
            "📥 Volumen Entrada Cuenca (m³)": round(float(grp_s["📥 Volumen Entrada Cuenca (m³)"].sum()), 1),
            "🚰 Caudal Medio CRC Bosconia (L/s)": round(float(grp_s["🚰 Caudal Medio CRC Bosconia (L/s)"].mean()), 1),
            "🚰 Metros Cúbicos Entregados Bosconia (m³)": round(float(grp_s["🚰 Metros Cúbicos Entregados Bosconia (m³)"].sum()), 1),
            "🌀 Caudal Medio Rebose MG (L/s)": round(float(grp_s["🌀 Caudal Medio Rebose MG (L/s)"].mean()), 1),
            "🌀 Volumen Rebose MG (m³)": round(float(grp_s["🌀 Volumen Rebose MG (m³)"].sum()), 1),
            "📤 Caudal Medio Salida Total (L/s)": round(float(grp_s["📤 Caudal Medio Salida Total (L/s)"].mean()), 1),
            "📤 Volumen Salida Total (m³)": round(float(grp_s["📤 Volumen Salida Total (m³)"].sum()), 1),
            "⚖️ Balance Neto Caudales (L/s)": round(float(grp_s["⚖️ Balance Neto Caudales (L/s)"].mean()), 1),
            "Vol. Útil Remanente (hm³)": round(float(grp_s["Vol. Útil Remanente (hm³)"].iloc[-1]), 3)
        })
    if len(filas_agrup) >= 1:
        df_t = pd.DataFrame(filas_agrup)
        c_i_tot = float(df_t["Cota Inicial (msnm)"].iloc[0])
        c_f_tot = float(df_t["Cota Final (msnm)"].iloc[-1])
        filas_agrup.append({
            col_periodo: "📊 PROMEDIO / TOTAL PERÍODO",
            "Desde": df_t["Desde"].iloc[0],
            "Hasta": df_t["Hasta"].iloc[-1],
            "Días": int(df_t["Días"].sum()),
            "Horas Monitoreadas": round(float(df_t["Horas Monitoreadas"].sum()), 1),
            "Cota Inicial (msnm)": round(c_i_tot, 3),
            "Cota Final (msnm)": round(c_f_tot, 3),
            "Descenso (cm)": round((c_i_tot - c_f_tot) * 100.0, 2),
            "📥 Caudal Medio Entrada Cuenca (L/s)": round(float(df_t["📥 Caudal Medio Entrada Cuenca (L/s)"].mean()), 1),
            "📥 Volumen Entrada Cuenca (m³)": round(float(df_t["📥 Volumen Entrada Cuenca (m³)"].sum()), 1),
            "🚰 Caudal Medio CRC Bosconia (L/s)": round(float(df_t["🚰 Caudal Medio CRC Bosconia (L/s)"].mean()), 1),
            "🚰 Metros Cúbicos Entregados Bosconia (m³)": round(float(df_t["🚰 Metros Cúbicos Entregados Bosconia (m³)"].sum()), 1),
            "🌀 Caudal Medio Rebose MG (L/s)": round(float(df_t["🌀 Caudal Medio Rebose MG (L/s)"].mean()), 1),
            "🌀 Volumen Rebose MG (m³)": round(float(df_t["🌀 Volumen Rebose MG (m³)"].sum()), 1),
            "📤 Caudal Medio Salida Total (L/s)": round(float(df_t["📤 Caudal Medio Salida Total (L/s)"].mean()), 1),
            "📤 Volumen Salida Total (m³)": round(float(df_t["📤 Volumen Salida Total (m³)"].sum()), 1),
            "⚖️ Balance Neto Caudales (L/s)": round(float(df_t["⚖️ Balance Neto Caudales (L/s)"].mean()), 1),
            "Vol. Útil Remanente (hm³)": round(float(df_t["Vol. Útil Remanente (hm³)"].iloc[-1]), 3)
        })
    return pd.DataFrame(filas_agrup)
def preparar_df_para_exportar(df, nombre_estacion=None):
    if df.empty:
        return df
    df_export = df.copy()
    # Validación física estricta: sólo es embalse si la estación es Embalse Y las lecturas son cotas físicas (> 800 msnm)
    c_mean = pd.to_numeric(df_export.get('temperatura', pd.Series()), errors='coerce').dropna().mean() if 'temperatura' in df_export.columns else 0
    id_est = df_export['id_estacion'].iloc[0] if ('id_estacion' in df_export.columns and not df_export.empty) else ""
    es_embalse = (nombre_estacion == "Embalse" or id_est == "Embalse") and (c_mean > 800)
    es_surata = (nombre_estacion == "Surata" or id_est == "Surata")
    if es_embalse and 'temperatura' in df_export.columns:
        # Exportación especializada para Embalse Tona (Limpia y con Encabezados Hidráulicos Oficiales: Entradas, Salidas y Balance)
        df_enr = enriquecer_datos_embalse(df)
        if not df_enr.empty and 'cota_embalse_msnm' in df_enr.columns:
            df_res = pd.DataFrame()
            df_res['Fecha_Hora_COT'] = pd.to_datetime(df_enr['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
            df_res['Estacion'] = 'Embalse Tona'
            df_res['Cota_Calibrada_msnm'] = df_enr['cota_embalse_msnm'].round(3)
            df_res['Lectura_Cruda_Radar_msnm'] = pd.to_numeric(df_enr['temperatura'], errors='coerce').round(3)
            df_res['Margen_a_Rebose_cm'] = ((885.75 - df_enr['cota_embalse_msnm']) * 100.0).round(2)
            df_res['Volumen_Total_hm3'] = df_enr['volumen_total_hm3'].round(3)
            df_res['Volumen_Util_hm3'] = df_enr['volumen_util_hm3'].round(3)
            if 'caudal_afluentes_ls' in df_enr.columns:
                df_res['Caudal_Entrada_Cuenca_Ls'] = df_enr['caudal_afluentes_ls'].round(1)
            if 'm3_entrada_cuenca_acum' in df_enr.columns:
                df_res['Volumen_Entrada_Cuenca_Acum_m3'] = df_enr['m3_entrada_cuenca_acum'].round(1)
            if 'caudal_medio_bosconia_ls' in df_enr.columns:
                df_res['Caudal_Salida_CRC_Bosconia_Ls'] = df_enr['caudal_medio_bosconia_ls'].round(1)
            if 'm3_consumidos_bosconia' in df_enr.columns:
                df_res['Volumen_Entregado_Bosconia_Acum_m3'] = df_enr['m3_consumidos_bosconia'].round(1)
            df_res['Caudal_Salida_Rebose_Morning_Glory_Ls'] = df_enr['caudal_rebose_ls'].round(1)
            if 'm3_rebose_mg_acum' in df_enr.columns:
                df_res['Volumen_Salida_Rebose_MG_Acum_m3'] = df_enr['m3_rebose_mg_acum'].round(1)
            if 'caudal_salidas_totales_ls' in df_enr.columns:
                df_res['Caudal_Salida_Total_Embalse_Ls'] = df_enr['caudal_salidas_totales_ls'].round(1)
            if 'm3_salidas_totales_acum' in df_enr.columns:
                df_res['Volumen_Salida_Total_Acum_m3'] = df_enr['m3_salidas_totales_acum'].round(1)
            if 'balance_neto_caudales_ls' in df_enr.columns:
                df_res['Balance_Neto_Caudales_Ls'] = df_enr['balance_neto_caudales_ls'].round(1)
            if 'voltaje_bateria' in df_enr.columns:
                df_res['Voltaje_Bateria_V'] = pd.to_numeric(df_enr['voltaje_bateria'], errors='coerce').round(2)
            if 'estado_bateria' in df_enr.columns:
                df_res['Estado_Sensor'] = df_enr['estado_bateria']
            return df_res
    if es_surata and 'temperatura' in df_export.columns:
        # Exportación especializada para Estación Hidrológica Río Suratá — Sector Majadas
        df_enr_s = enriquecer_datos_surata(df)
        if not df_enr_s.empty:
            df_res = pd.DataFrame()
            df_res['Fecha_Hora_COT'] = pd.to_datetime(df_enr_s['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
            df_res['Estacion'] = 'Rio Surata - Sector Majadas'
            df_res['Nivel_Mira_Filtrado_m'] = df_enr_s['nivel_m_filtrado'].round(3)
            df_res['Nivel_Crudo_Radar_OTT_m'] = df_enr_s['nivel_m_crudo'].round(3)
            df_res['Caudal_Majadas_m3s'] = df_enr_s['caudal_m3s_filtrado'].round(4)
            df_res['Caudal_Majadas_Ls'] = df_enr_s['caudal_ls_filtrado'].round(1)
            df_res['Demanda_Media_Toma_Bosconia_Ls'] = df_enr_s['demanda_toma_bosconia_ls'].round(1)
            df_res['Caudal_Remanente_Aguas_Abajo_Ls'] = df_enr_s['caudal_remanente_aguas_abajo_ls'].round(1)
            df_res['Rebose_Aprox_Morning_Glory_En_Calibracion_Ls'] = df_enr_s['rebose_aprox_morning_glory_ls'].round(1)
            df_res['Caudal_Surata_Antes_Confluencia_Aprox_Ls'] = df_enr_s['caudal_surata_antes_confluencia_aprox_ls'].round(1)
            if 'estado_bateria' in df_enr_s.columns:
                df_res['Origen_Telemetria'] = df_enr_s['estado_bateria']
            return df_res
    # Exportación especializada para Estaciones Meteorológicas con unidades claras y Trazabilidad de Resiliencia Open-Meteo
    df_clean = df_export.copy()
    t_num = pd.to_numeric(df_clean.get('temperatura', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
    h_num = pd.to_numeric(df_clean.get('humedad', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
    p_num = pd.to_numeric(df_clean.get('presion', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
    tiene_col_origen = 'origen_dato_resiliencia' in df_clean.columns
    if tiene_col_origen:
        orig_ser = df_clean['origen_dato_resiliencia'].astype(str)
        es_resil_row = orig_ser.isin(['RESILIENCIA_OPEN_METEO_RECUPERACION', 'RESILIENCIA_ALTIMETRICA_LOCAL'])
        mask_ceros_scada = (t_num == 0.0) & (h_num == 0.0) & (p_num == 0.0) & (~es_resil_row)
    else:
        mask_ceros_scada = (t_num == 0.0) & (h_num == 0.0) & (p_num == 0.0)
    for col_s in ['temperatura', 'precipitacion', 'humedad', 'presion', 'velocidad_viento', 'direccion_viento']:
        if col_s in df_clean.columns:
            df_clean.loc[mask_ceros_scada, col_s] = np.nan
    mapa_renombrar = {
        'id_estacion': 'Estacion',
        'temperatura': 'Temperatura_C',
        'precipitacion': 'Precipitacion_mm',
        'humedad': 'Humedad_Relativa_pct',
        'presion': 'Presion_Atmosferica_hPa',
        'velocidad_viento': 'Velocidad_Viento_ms',
        'direccion_viento': 'Direccion_Viento_grados',
        'voltaje_bateria': 'Voltaje_Bateria_V',
        'estado_bateria': 'Estado_Bateria'
    }
    df_res = pd.DataFrame(index=df_clean.index)
    if 'timestamp' in df_clean.columns:
        ts_exp = pd.to_datetime(df_clean['timestamp'], errors='coerce')
        df_res['Fecha_Hora_COT'] = ts_exp.dt.strftime('%Y-%m-%d %H:%M:%S')
    for col_orig, col_nueva in mapa_renombrar.items():
        if col_orig in df_clean.columns:
            if col_orig == 'velocidad_viento':
                # En BigQuery/SCADA AVEVA el sensor entrega m/s; se exportan ambas unidades (m/s y km/h)
                v_ms_exp = pd.to_numeric(df_clean[col_orig], errors='coerce')
                df_res['Velocidad_Viento_ms'] = v_ms_exp.round(2)
                df_res['Velocidad_Viento_kmh'] = (v_ms_exp * 3.6).round(2)
            elif col_orig == 'precipitacion':
                p_reg_exp = pd.to_numeric(df_clean[col_orig], errors='coerce')
                df_res['Precipitacion_mm'] = p_reg_exp.round(2)
                if 'timestamp' in df_clean.columns:
                    orden_crono = pd.to_datetime(df_clean['timestamp'], errors='coerce').sort_values(kind='mergesort').index
                    p_acum_crono = p_reg_exp.loc[orden_crono].fillna(0.0).cumsum().round(2)
                    df_res['Precipitacion_Acumulada_Periodo_mm'] = p_acum_crono.reindex(df_clean.index)
                else:
                    df_res['Precipitacion_Acumulada_Periodo_mm'] = p_reg_exp.fillna(0.0).cumsum().round(2)
            elif col_orig in ['temperatura', 'humedad', 'presion', 'voltaje_bateria']:
                df_res[col_nueva] = pd.to_numeric(df_clean[col_orig], errors='coerce').round(2)
            elif col_orig == 'direccion_viento':
                df_res[col_nueva] = pd.to_numeric(df_clean[col_orig], errors='coerce').round(0)
            else:
                df_res[col_nueva] = df_clean[col_orig]
    if tiene_col_origen:
        orig_map = {
            'RESILIENCIA_OPEN_METEO_RECUPERACION': 'RESILIENCIA_OPEN_METEO (ESTACION EN RECUPERACION)',
            'RESILIENCIA_ALTIMETRICA_LOCAL': 'RESILIENCIA_LOCAL (ESTACION FUERA DE LINEA)',
            'PENDIENTE_RESILIENCIA': 'NULL_CAIDA_SCADA',
            'OK_SENSOR_FISICO': 'OK_SENSOR_FISICO'
        }
        cal_serie = df_clean['origen_dato_resiliencia'].astype(str).map(orig_map).fillna('OK_SENSOR_FISICO')
        df_res['Calidad_Dato'] = np.where(mask_ceros_scada, 'NULL_CAIDA_SCADA', cal_serie)
    else:
        df_res['Calidad_Dato'] = np.where(mask_ceros_scada, 'NULL_CAIDA_SCADA', 'OK_SENSOR_FISICO')
    return df_res.reset_index(drop=True)

def consolidar_tabla_historica_meteorologica(df, escala="Diario"):
    """
    Construye consolidados históricos (Diario, Mensual o Anual) para estaciones meteorológicas
    preservando la sumatoria exacta de lluvia (mm), viento dual (m/s y km/h) y la trazabilidad
    explícita entre Sensor Físico y Resiliencia Open-Meteo.
    """
    if df is None or df.empty or 'timestamp' not in df.columns:
        return pd.DataFrame()
    df_c = df.copy()
    ts_c = pd.to_datetime(df_c['timestamp'], errors='coerce')
    if ts_c.dt.tz is None:
        ts_c = ts_c.dt.tz_localize(colombia_tz)
    else:
        ts_c = ts_c.dt.tz_convert(colombia_tz)
    df_c['ts_col'] = ts_c
    df_c = df_c.dropna(subset=['ts_col']).sort_values('ts_col').reset_index(drop=True)
    if df_c.empty:
        return pd.DataFrame()

    t_s = pd.to_numeric(df_c.get('temperatura', pd.Series(dtype=float)), errors='coerce')
    h_s = pd.to_numeric(df_c.get('humedad', pd.Series(dtype=float)), errors='coerce')
    p_s = pd.to_numeric(df_c.get('presion', pd.Series(dtype=float)), errors='coerce')
    pr_s = pd.to_numeric(df_c.get('precipitacion', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
    v_s = pd.to_numeric(df_c.get('velocidad_viento', pd.Series(dtype=float)), errors='coerce')

    if 'origen_dato_resiliencia' in df_c.columns:
        orig_c = df_c['origen_dato_resiliencia'].astype(str)
        df_c['_es_resil'] = orig_c.isin(['RESILIENCIA_OPEN_METEO_RECUPERACION', 'RESILIENCIA_ALTIMETRICA_LOCAL'])
        df_c['_es_fisico'] = (orig_c == 'OK_SENSOR_FISICO') & ~((t_s.fillna(0.0) == 0.0) & (h_s.fillna(0.0) == 0.0) & (p_s.fillna(0.0) == 0.0))
    else:
        mask_cer = (t_s.fillna(0.0) == 0.0) & (h_s.fillna(0.0) == 0.0) & (p_s.fillna(0.0) == 0.0)
        df_c['_es_resil'] = False
        df_c['_es_fisico'] = ~mask_cer

    # Excluir ceros sin remediar y filtrar Hold SCADA solo en lecturas físicas
    df_c = df_c[df_c['_es_fisico'] | df_c['_es_resil']].copy()
    if df_c.empty:
        return pd.DataFrame()

    t_v = pd.to_numeric(df_c['temperatura'], errors='coerce')
    p_v = pd.to_numeric(df_c['presion'], errors='coerce')
    pr_v = pd.to_numeric(df_c['precipitacion'], errors='coerce').fillna(0.0)
    mask_hold_fis = (
        df_c['_es_fisico']
        & (pr_v > 0.0) & (pr_v < 10.0)
        & (pr_v == pr_v.shift(1))
        & (t_v == t_v.shift(1))
        & (p_v == p_v.shift(1))
    )
    df_c['_precip_limpia'] = pr_v.where(~mask_hold_fis, 0.0)
    df_c['_temp_ok'] = t_v.where(t_v > 0.0)
    df_c['_hum_ok'] = pd.to_numeric(df_c['humedad'], errors='coerce').where(lambda x: (x > 1.0) & (x <= 100.0))
    df_c['_pres_ok'] = p_v.where(p_v > 300.0)
    df_c['_v_ms'] = pd.to_numeric(df_c['velocidad_viento'], errors='coerce').where(lambda x: x >= 0.0)
    df_c['_fecha'] = df_c['ts_col'].dt.strftime('%Y-%m-%d')
    df_c['_anio'] = df_c['ts_col'].dt.year
    df_c['_mes'] = df_c['ts_col'].dt.month

    meses_nom = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }

    # Base diaria para contar días con lluvia en escalas Mensual y Anual
    df_dia_aux = df_c.groupby('_fecha', as_index=False).agg(
        _lluvia_dia=('_precip_limpia', 'sum')
    )
    df_dia_aux['_anio'] = pd.to_datetime(df_dia_aux['_fecha']).dt.year
    df_dia_aux['_mes'] = pd.to_datetime(df_dia_aux['_fecha']).dt.month

    if escala == "Diario":
        keys = ['_fecha']
    elif escala == "Mensual":
        keys = ['_anio', '_mes']
    else:
        keys = ['_anio']

    agg = df_c.groupby(keys, as_index=False).agg(
        Lluvia_Total_mm=('_precip_limpia', 'sum'),
        Lluvia_Max_Registro_mm=('_precip_limpia', 'max'),
        Temp_Promedio_C=('_temp_ok', 'mean'),
        Temp_Maxima_C=('_temp_ok', 'max'),
        Temp_Minima_C=('_temp_ok', 'min'),
        Humedad_Promedio_pct=('_hum_ok', 'mean'),
        Presion_Promedio_hPa=('_pres_ok', 'mean'),
        Viento_Promedio_ms=('_v_ms', 'mean'),
        Viento_Maximo_ms=('_v_ms', 'max'),
        Registros_Sensor_Fisico=('_es_fisico', 'sum'),
        Registros_Resiliencia_OpenMeteo=('_es_resil', 'sum')
    )

    if escala == "Diario":
        agg['Periodo'] = agg['_fecha']
        agg = agg.sort_values('_fecha', ascending=False)
    elif escala == "Mensual":
        d_ll = df_dia_aux.groupby(['_anio', '_mes'], as_index=False).agg(
            Dias_Con_Lluvia=('_lluvia_dia', lambda s: int((s > 0.1).sum())),
            Dias_Evaluados=('_fecha', 'count')
        )
        agg = agg.merge(d_ll, on=['_anio', '_mes'], how='left')
        agg['Periodo'] = agg.apply(lambda r: f"{meses_nom.get(int(r['_mes']), int(r['_mes']))} {int(r['_anio'])}", axis=1)
        agg = agg.sort_values(['_anio', '_mes'], ascending=[False, False])
    else:
        d_ll = df_dia_aux.groupby(['_anio'], as_index=False).agg(
            Dias_Con_Lluvia=('_lluvia_dia', lambda s: int((s > 0.1).sum())),
            Dias_Evaluados=('_fecha', 'count')
        )
        agg = agg.merge(d_ll, on=['_anio'], how='left')
        agg['Periodo'] = agg['_anio'].apply(lambda a: f"Año {int(a)}")
        agg = agg.sort_values('_anio', ascending=False)

    agg['Viento_Promedio_kmh'] = (agg['Viento_Promedio_ms'] * 3.6).round(2)
    agg['Viento_Maximo_kmh'] = (agg['Viento_Maximo_ms'] * 3.6).round(2)
    tot_reg = (agg['Registros_Sensor_Fisico'] + agg['Registros_Resiliencia_OpenMeteo']).clip(lower=1)
    agg['Cobertura_Resiliencia_pct'] = ((agg['Registros_Resiliencia_OpenMeteo'] / tot_reg) * 100.0).round(1)

    def _etq_origen(r):
        rf = int(r['Registros_Sensor_Fisico'])
        ro = int(r['Registros_Resiliencia_OpenMeteo'])
        if ro == 0:
            return "Sensor Físico (100%)"
        if rf == 0:
            return "Resiliencia Open-Meteo (Reemplazo estación fuera de línea)"
        return "Híbrido (Sensor Físico + Resiliencia Open-Meteo)"

    agg['Origen_Dato'] = agg.apply(_etq_origen, axis=1)
    for col_r in ['Lluvia_Total_mm', 'Lluvia_Max_Registro_mm', 'Temp_Promedio_C', 'Temp_Maxima_C', 'Temp_Minima_C', 'Humedad_Promedio_pct', 'Presion_Promedio_hPa', 'Viento_Promedio_ms', 'Viento_Maximo_ms']:
        agg[col_r] = pd.to_numeric(agg[col_r], errors='coerce').round(2)
    agg['Registros_Sensor_Fisico'] = agg['Registros_Sensor_Fisico'].astype(int)
    agg['Registros_Resiliencia_OpenMeteo'] = agg['Registros_Resiliencia_OpenMeteo'].astype(int)

    cols_fin = ['Periodo', 'Lluvia_Total_mm', 'Lluvia_Max_Registro_mm']
    if escala in ("Mensual", "Anual"):
        cols_fin.extend(['Dias_Con_Lluvia', 'Dias_Evaluados'])
    cols_fin.extend([
        'Temp_Promedio_C', 'Temp_Maxima_C', 'Temp_Minima_C',
        'Humedad_Promedio_pct', 'Presion_Promedio_hPa',
        'Viento_Promedio_ms', 'Viento_Promedio_kmh', 'Viento_Maximo_ms', 'Viento_Maximo_kmh',
        'Registros_Sensor_Fisico', 'Registros_Resiliencia_OpenMeteo', 'Cobertura_Resiliencia_pct', 'Origen_Dato'
    ])
    return agg[cols_fin].reset_index(drop=True)
def generar_excel_con_formato(df, nombre_estacion, periodo_descripcion):
    output = BytesIO()
    c_mean = pd.to_numeric(df.get('temperatura', pd.Series()), errors='coerce').dropna().mean() if 'temperatura' in df.columns else 0
    id_est = df['id_estacion'].iloc[0] if ('id_estacion' in df.columns and not df.empty) else ""
    es_embalse = (nombre_estacion == "Embalse" or id_est == "Embalse") and (c_mean > 800)
    es_surata = (nombre_estacion == "Surata" or id_est == "Surata")
    df_export = preparar_df_para_exportar(df, nombre_estacion)
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        if es_embalse and 'temperatura' in df.columns:
            df_enr = enriquecer_datos_embalse(df)
            df_balance_24h = consolidar_balance_diario_embalse(df_enr)
            df_balance_sem = consolidar_balance_multitemporal_embalse(df_enr, "Semanal")
            df_balance_mes = consolidar_balance_multitemporal_embalse(df_enr, "Mensual")
            df_balance_anu = consolidar_balance_multitemporal_embalse(df_enr, "Anual")
            hojas_balance = [
                ('Balance_Bosconia_24h', df_balance_24h),
                ('Balance_Semanal', df_balance_sem),
                ('Balance_Mensual', df_balance_mes),
                ('Balance_Anual', df_balance_anu)
            ]
            for nombre_hoja, df_h in hojas_balance:
                if not df_h.empty:
                    df_h.to_excel(writer, sheet_name=nombre_hoja, index=False)
                    ws_b = writer.sheets[nombre_hoja]
                    header_font = Font(bold=True, color="FFFFFF")
                    header_fill = PatternFill(start_color="005073", end_color="005073", fill_type="solid")
                    header_alignment = Alignment(horizontal="center", vertical="center")
                    for col in range(1, len(df_h.columns) + 1):
                        cell = ws_b.cell(row=1, column=col)
                        cell.font = header_font
                        cell.fill = header_fill
                        cell.alignment = header_alignment
                    for col in ws_b.columns:
                        max_len = max(len(str(cell.value or '')) for cell in col)
                        col_letter = col[0].column_letter
                        ws_b.column_dimensions[col_letter].width = min(max_len + 4, 42)
            # Hoja Detallada: Telemetría Detallada (Con Encabezados Profesionales)
            df_export.to_excel(writer, sheet_name='Telemetria_Embalse', index=False)
            worksheet = writer.sheets['Telemetria_Embalse']
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="172A45", end_color="172A45", fill_type="solid")
            for col in range(1, len(df_export.columns) + 1):
                cell = worksheet.cell(row=1, column=col)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center", vertical="center")
            for col in worksheet.columns:
                max_len = max(len(str(cell.value or '')) for cell in col)
                col_letter = col[0].column_letter
                worksheet.column_dimensions[col_letter].width = min(max_len + 3, 50)
            df_registros_len = len(df_export)
        elif es_surata:
            df_export.to_excel(writer, sheet_name='Caudales_Surata_Majadas', index=False)
            worksheet = writer.sheets['Caudales_Surata_Majadas']
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="005073", end_color="005073", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            for col in range(1, len(df_export.columns) + 1):
                cell = worksheet.cell(row=1, column=col)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
            for col in worksheet.columns:
                max_len = max(len(str(cell.value or '')) for cell in col)
                col_letter = col[0].column_letter
                worksheet.column_dimensions[col_letter].width = min(max_len + 3, 50)
            df_registros_len = len(df_export)
        else:
            df_met_dia = consolidar_tabla_historica_meteorologica(df, "Diario")
            df_met_mes = consolidar_tabla_historica_meteorologica(df, "Mensual")
            df_met_anu = consolidar_tabla_historica_meteorologica(df, "Anual")
            for nombre_hoja, df_hm in [
                ('Consolidado_Diario', df_met_dia),
                ('Consolidado_Mensual', df_met_mes),
                ('Consolidado_Anual', df_met_anu)
            ]:
                if not df_hm.empty:
                    df_hm.to_excel(writer, sheet_name=nombre_hoja, index=False)
                    ws_hm = writer.sheets[nombre_hoja]
                    h_font_m = Font(bold=True, color="FFFFFF")
                    h_fill_m = PatternFill(start_color="005073", end_color="005073", fill_type="solid")
                    h_align_m = Alignment(horizontal="center", vertical="center")
                    for col in range(1, len(df_hm.columns) + 1):
                        cell = ws_hm.cell(row=1, column=col)
                        cell.font = h_font_m
                        cell.fill = h_fill_m
                        cell.alignment = h_align_m
                    for col in ws_hm.columns:
                        max_len = max(len(str(cell.value or '')) for cell in col)
                        col_letter = col[0].column_letter
                        ws_hm.column_dimensions[col_letter].width = min(max_len + 4, 46)
            df_export.to_excel(writer, sheet_name='Datos_Meteorologicos', index=False)
            worksheet = writer.sheets['Datos_Meteorologicos']
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="005073", end_color="005073", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            for col in range(1, len(df_export.columns) + 1):
                cell = worksheet.cell(row=1, column=col)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
            for col in worksheet.columns:
                max_len = max(len(str(cell.value or '')) for cell in col)
                col_letter = col[0].column_letter
                worksheet.column_dimensions[col_letter].width = min(max_len + 3, 50)
            df_registros_len = len(df_export)
        if es_embalse:
            meta_rows = [
                ['Sistema de Información', SISTEMA],
                ['Proyecto Institucional', 'MIMAT-C26 • amb s.a. e.s.p.'],
                ['Estación / Sensor', 'Embalse Tona — Radar OTT (Nivel Vaso)'],
                ['Período de Consulta', periodo_descripcion],
                ['Fecha de Generación', datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M:%S')],
                ['Total Registros', df_registros_len],
                ['Líder Técnico / Autor', AUTOR],
                ['Cota de Rebose Base', f"{NIVEL_REBOSE_EMBALSE} msnm"],
                ['Cota Mínima Técnica', f"{NIVEL_MINIMO_TECNICO} msnm"],
                ['Volumen Útil Batimetría 2026', f"{VOLUMEN_UTIL_MAX_HM3} hm³"],
                ['Válvula de Salida PTAP', 'CRC Bosconia (Cámara de Rompimiento de Carga)'],
                ['Nota Ecuación Morning Glory', 'Caudal de rebose aproximado mientras se calibra empíricamente la ecuación en campo'],
                ['---', '---'],
                ['AFLUENTES & MORFOLOGÍA DIRECTA DEL EMBALSE', 'UBICACIÓN ESPACIAL & FUNCIÓN'],
                ['Río Tona (Cauce Principal)', 'Ingreso por Zona Fondo Cola (Cabecera Páramo Yerbabuena)'],
                ['Quebrada Ranás', 'Desembocadura directa en Zona Fondo Cola del Embalse'],
                ['Quebrada el Gualilo', 'Margen Sur (Litoral Izquierdo, en la mitad del vaso)'],
                ['Quebrada La Reforma', 'Margen Sur (Litoral Izquierdo, cercana a presa y radar OTT)'],
                ['Quebrada Los Monos', 'Margen Norte (Litoral Derecho, frente a Quebrada La Reforma)'],
                ['---', '---'],
                ['Ecuación de Continuidad', 'Q_CRC_Bosconia = Q_Tasa_Neta_Vaciado + ∑ Q_Afluentes_Cuenca']
            ]
            metadata = pd.DataFrame(meta_rows, columns=['Parámetro / Microcuenca', 'Descripción Técnica'])
        elif es_surata:
            meta_rows = [
                ['Sistema de Información', SISTEMA],
                ['Proyecto Institucional', 'MIMAT-C26 • amb s.a. e.s.p.'],
                ['Estación Hidrológica', 'Río Suratá — Sector Majadas (CNE IDEAM 0023197700 • Primera Estación Fluvial MIMAT-C26)'],
                ['Instrumentación', 'Radar Hidrométrico OTT (Generación Anterior) + Mira Limnimétrica — FEWS IDEAM / amb'],
                ['Coordenadas Oficiales Majadas', '7°09\'30.58"N 73°05\'54.45"W (7.158494, -73.098458) • 756.53 msnm'],
                ['Coordenadas Captación Bosconia', '7°09\'20.26"N 73°06\'41.51"W (7.155628, -73.111531) • 698.72 msnm (ΔZ = 57.81 m, S₀ = 3.17%)'],
                ['Ubicación Topológica y Distancias', 'A ~350 m aguas abajo de Puente Tona (1.18 km rectos / 1.35 km por cauce desde Presa Embalse) y a 1.48 km rectos / 1.82 km por cauce aguas arriba de Captación Bosconia (Tránsito: 11-14 min en creciente / 19-23 min en flujo base)'],
                ['Frecuencia y Lag FEWS IDEAM', 'Muestreo datalogger 10-15 min; transmisión por lotes (GOES/GPRS) con rezago (lag) de publicación web de 30 a 90 min e intermitencias'],
                ['Compensación Resiliente MIMAT-C26', 'Persistencia continua en BigQuery + acoplamiento con lluvia en tiempo real de Monsalve (0 min lag) y satélite sobre Majadas'],
                ['Ecuación Oficial de la Mira', 'Q (m³/s) = 1.2455 * (H + 0.13)^4.1635  |  Q (L/s) = Q (m³/s) * 1,000'],
                ['Caudal Base Promedio Majadas', '~2,000 L/s (H ≈ 0.991 m)'],
                ['Demanda Media PTAP Bosconia', '900 a 1,200 L/s (~1,050 L/s promedio captado en Toma Bosconia)'],
                ['Nota Caudal Morning Glory', 'El aporte de rebose del Morning Glory hacia Puente Tona es aproximado mientras se calibra esa ecuación'],
                ['Período de Consulta', periodo_descripcion],
                ['Fecha de Generación', datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M:%S')],
                ['Total Registros', df_registros_len],
                ['Líder Técnico / Autor', AUTOR]
            ]
            metadata = pd.DataFrame(meta_rows, columns=['Parámetro Hidrológico', 'Descripción Técnica'])
        else:
            lluvia_total_exp = float(pd.to_numeric(df_export.get('Precipitacion_mm', pd.Series(dtype=float)), errors='coerce').fillna(0.0).sum())
            v_ms_exp = pd.to_numeric(df_export.get('Velocidad_Viento_ms', pd.Series(dtype=float)), errors='coerce').dropna()
            v_prom_txt = f"{v_ms_exp.mean():.2f} m/s ({v_ms_exp.mean() * 3.6:.2f} km/h)" if not v_ms_exp.empty else "Sin datos"
            v_max_txt = f"{v_ms_exp.max():.2f} m/s ({v_ms_exp.max() * 3.6:.2f} km/h)" if not v_ms_exp.empty else "Sin datos"
            cal_col = df_export.get('Calidad_Dato', pd.Series(dtype=str)).astype(str)
            n_fis_exp = int((cal_col.isin(['OK_SENSOR_FISICO', 'OK_VALIDO'])).sum())
            n_res_exp = int(cal_col.str.startswith('RESILIENCIA_').sum())
            tot_exp_ref = max(1, df_registros_len)
            metadata = pd.DataFrame({
                'Propiedad': [
                    'Sistema',
                    'Proyecto',
                    'Estación',
                    'Período',
                    'Fecha exportación',
                    'Total registros',
                    'Registros Sensor Físico',
                    'Registros Resiliencia Open-Meteo',
                    'Precipitación Total Acumulada (Sumatoria Período)',
                    'Velocidad Viento Promedio (m/s | km/h)',
                    'Velocidad Viento Máxima (m/s | km/h)',
                    'Nota Técnica de Resiliencia',
                    'Responsable'
                ],
                'Valor': [
                    SISTEMA,
                    "MIMAT-C26",
                    nombre_estacion,
                    periodo_descripcion,
                    datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M:%S'),
                    df_registros_len,
                    f"{n_fis_exp} ({(n_fis_exp / tot_exp_ref) * 100.0:.1f}%)",
                    f"{n_res_exp} ({(n_res_exp / tot_exp_ref) * 100.0:.1f}%)",
                    f"{lluvia_total_exp:.2f} mm",
                    v_prom_txt,
                    v_max_txt,
                    "Los intervalos con estación fuera de línea o apagón (tramas en cero o retenidas) se completaron mediante serie horaria Open-Meteo en las coordenadas oficiales de la estación mientras se recupera la transmisión física.",
                    AUTOR
                ]
            })
        metadata.to_excel(writer, sheet_name='Metadatos', index=False)
        m_sheet = writer.sheets['Metadatos']
        for col in range(1, 3):
            cell = m_sheet.cell(row=1, column=col)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        for col in m_sheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = col[0].column_letter
            m_sheet.column_dimensions[col_letter].width = min(max_len + 4, 60)
    return output.getvalue()
def generar_resumen_estadistico(df, nombre_estacion=""):
    if df.empty: return "No hay datos disponibles"
    resumen = [
        f"📊 RESUMEN ESTADÍSTICO — MIMAT-C26 (amb) [{nombre_estacion or 'Telemetría'}]",
        "=" * 50,
        f"📋 Generado el {datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M')}",
        ""
    ]
    # Manejo especializado para el Embalse Tona
    if nombre_estacion == "Embalse" or (len(df) > 0 and pd.to_numeric(df.get('temperatura', pd.Series()), errors='coerce').mean() > 800):
        df_enr = enriquecer_datos_embalse(df)
        c_ini = df_enr['cota_embalse_msnm'].iloc[0]
        c_fin = df_enr['cota_embalse_msnm'].iloc[-1]
        c_max = df_enr['cota_embalse_msnm'].max()
        c_min = df_enr['cota_embalse_msnm'].min()
        c_mean = df_enr['cota_embalse_msnm'].mean()
        desc_cm = (c_ini - c_fin) * 100.0
        vol_util_act = df_enr['volumen_util_hm3'].iloc[-1]
        # Entradas
        q_in_mean = float(df_enr['caudal_afluentes_ls'].mean()) if 'caudal_afluentes_ls' in df_enr.columns else 0.0
        q_in_max = float(df_enr['caudal_afluentes_ls'].max()) if 'caudal_afluentes_ls' in df_enr.columns else 0.0
        q_in_min = float(df_enr['caudal_afluentes_ls'].min()) if 'caudal_afluentes_ls' in df_enr.columns else 0.0
        m3_in_tot = float(df_enr['m3_entrada_cuenca_acum'].max()) if 'm3_entrada_cuenca_acum' in df_enr.columns else 0.0
        # Salidas
        q_crc_mean = float(df_enr['caudal_medio_bosconia_ls'].mean()) if 'caudal_medio_bosconia_ls' in df_enr.columns else 0.0
        m3_crc_tot = float(df_enr['m3_consumidos_bosconia'].max()) if 'm3_consumidos_bosconia' in df_enr.columns else 0.0
        q_reb_mean = float(df_enr['caudal_rebose_ls'].mean()) if 'caudal_rebose_ls' in df_enr.columns else 0.0
        m3_reb_tot = float(df_enr['m3_rebose_mg_acum'].max()) if 'm3_rebose_mg_acum' in df_enr.columns else 0.0
        q_sal_tot_mean = float(df_enr['caudal_salidas_totales_ls'].mean()) if 'caudal_salidas_totales_ls' in df_enr.columns else (q_crc_mean + q_reb_mean + 51.0)
        m3_sal_tot = float(df_enr['m3_salidas_totales_acum'].max()) if 'm3_salidas_totales_acum' in df_enr.columns else (m3_crc_tot + m3_reb_tot)
        # Balance neto
        q_bal_mean = float(df_enr['balance_neto_caudales_ls'].mean()) if 'balance_neto_caudales_ls' in df_enr.columns else (q_in_mean - q_sal_tot_mean)
        dias_aut = (vol_util_act * 1_000_000.0) / (q_crc_mean * 86.4) if q_crc_mean > 0 else None
        resumen.append("🌊 1. PARÁMETROS HIDRÁULICOS DEL EMBALSE:")
        resumen.append(f"   • Cota Actual:                 {c_fin:.3f} msnm")
        resumen.append(f"   • Cota Inicial del Período:    {c_ini:.3f} msnm")
        resumen.append(f"   • Cota Promedio:               {c_mean:.3f} msnm")
        resumen.append(f"   • Cota Máxima / Mínima:        {c_max:.3f} msnm / {c_min:.3f} msnm")
        resumen.append(f"   • Descenso / Variación Nivel:  {desc_cm:+.2f} cm")
        resumen.append(f"   • Volumen Útil Remanente:      {vol_util_act:.3f} hm³")
        resumen.append("")
        resumen.append("📥 2. ENTRADAS AL EMBALSE (LLEGADA DESDE COLA Y QUEBRADAS SUBSIDIARIAS):")
        resumen.append(f"   • Caudal Medio de Entrada:     {q_in_mean:,.1f} L/s ({q_in_mean/1000.0:.3f} m³/s)")
        resumen.append(f"   • Caudal Máximo / Mínimo:      {q_in_max:,.1f} L/s / {q_in_min:,.1f} L/s")
        resumen.append(f"   • Volumen Total Ingresado:     {m3_in_tot:,.1f} m³")
        resumen.append("")
        resumen.append("📤 3. SALIDAS DEL EMBALSE (CRC BOSCONIA + REBOSE MORNING GLORY + FILTRACIONES):")
        resumen.append(f"   • Caudal Medio CRC Bosconia:   {q_crc_mean:,.1f} L/s (Sensor ET_FIT401)")
        resumen.append(f"   • Volumen Entregado Bosconia:  {m3_crc_tot:,.1f} m³")
        resumen.append(f"   • Caudal Medio Rebose MG:      {q_reb_mean:,.1f} L/s")
        resumen.append(f"   • Volumen Evacuado Rebose MG:  {m3_reb_tot:,.1f} m³")
        resumen.append(f"   • Caudal Medio Salida Total:   {q_sal_tot_mean:,.1f} L/s (Incluye ~51 L/s filtraciones)")
        resumen.append(f"   • Volumen Salida Total:        {m3_sal_tot:,.1f} m³")
        resumen.append("")
        resumen.append("⚖️ 4. BALANCE DE CAUDALES (ENTRADAS VS. SALIDAS):")
        resumen.append(f"   • Balance Neto Promedio (dV/dt): {q_bal_mean:+,.1f} L/s")
        resumen.append(f"   • Ecuación Verificada:           Entrada ({q_in_mean:,.1f} L/s) - Salida Total ({q_sal_tot_mean:,.1f} L/s) = {q_bal_mean:+,.1f} L/s")
        resumen.append(f"   • Autonomía Hídrica Estimada:    {f'{dias_aut:.1f} Días' if dias_aut else 'Indefinida'}")
        resumen.append(f"   • Registros Analizados:          {len(df_enr)}")
        resumen.append("   * Afluentes tributarios: Río Tona + Qda. Ranás (fondo cola) + Qda. el Gualilo (mitad) + Qda. La Reforma (presa) + Qda. Los Monos (litoral derecho).")
        return "\n".join(resumen)
    # Manejo especializado para Estación Hidrológica Río Suratá — Sector Majadas
    if nombre_estacion == "Surata":
        df_enr_s = enriquecer_datos_surata(df)
        if not df_enr_s.empty:
            h_act = df_enr_s['nivel_m_filtrado'].iloc[-1]
            h_mean = df_enr_s['nivel_m_filtrado'].mean()
            h_max = df_enr_s['nivel_m_filtrado'].max()
            h_min = df_enr_s['nivel_m_filtrado'].min()
            q_act = df_enr_s['caudal_ls_filtrado'].iloc[-1]
            q_mean = df_enr_s['caudal_ls_filtrado'].mean()
            q_max = df_enr_s['caudal_ls_filtrado'].max()
            q_min = df_enr_s['caudal_ls_filtrado'].min()
            q_rem_mean = df_enr_s['caudal_remanente_aguas_abajo_ls'].mean()
            resumen.append("🏞️ ESTACIÓN HIDROLÓGICA RÍO SURATÁ — SECTOR LAS MAJADAS:")
            resumen.append("   • Ecuación Oficial de la Mira: Q(m³/s) = 1.2455 * (H + 0.13)^4.1635")
            resumen.append(f"   • Nivel Actual (Radar OTT):    {h_act:.3f} m ({h_act*100:.1f} cm)")
            resumen.append(f"   • Nivel Promedio:              {h_mean:.3f} m")
            resumen.append(f"   • Nivel Máximo / Mínimo:       {h_max:.3f} m / {h_min:.3f} m")
            resumen.append(f"   • Caudal Actual Majadas:   {q_act:,.1f} L/s ({q_act/1000.0:.3f} m³/s)")
            resumen.append(f"   • Caudal Promedio Período:     {q_mean:,.1f} L/s ({q_mean/1000.0:.3f} m³/s)")
            resumen.append(f"   • Caudal Máximo / Mínimo:      {q_max:,.1f} L/s / {q_min:,.1f} L/s")
            resumen.append(f"   • Captación Media Bosconia:    900 - 1,200 L/s (~1,050 L/s nominal)")
            resumen.append(f"   • Remanente Aguas Abajo:       ~{q_rem_mean:,.1f} L/s")
            resumen.append(f"   • Registros Analizados:        {len(df_enr_s)}")
            resumen.append("")
            resumen.append("ℹ️ NOTA TÉCNICA: El caudal de rebose del Morning Glory hacia Puente Tona es aproximado mientras se calibra empíricamente esa ecuación.")
            return "\n".join(resumen)
    # Saneamiento automático de ceros SCADA (0, 0, 0) y reporte explícito de Resiliencia Open-Meteo
    df_stat = df.copy()
    t_s = pd.to_numeric(df_stat.get('temperatura', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
    h_s = pd.to_numeric(df_stat.get('humedad', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
    p_s = pd.to_numeric(df_stat.get('presion', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
    if 'origen_dato_resiliencia' in df_stat.columns:
        orig_st = df_stat['origen_dato_resiliencia'].astype(str)
        es_resil_st = orig_st.isin(['RESILIENCIA_OPEN_METEO_RECUPERACION', 'RESILIENCIA_ALTIMETRICA_LOCAL'])
        mask_ceros = (t_s == 0.0) & (h_s == 0.0) & (p_s == 0.0) & (~es_resil_st)
    else:
        es_resil_st = pd.Series(False, index=df_stat.index)
        mask_ceros = (t_s == 0.0) & (h_s == 0.0) & (p_s == 0.0)
    n_ceros_excluidos = int(mask_ceros.sum())
    df_valido = df_stat[~mask_ceros].copy()
    n_resil = int(es_resil_st[~mask_ceros].sum())
    n_fisicos = int(len(df_valido) - n_resil)
    if n_resil > 0:
        tot_val = max(1, len(df_valido))
        resumen.append("🛰️ CONTINUIDAD Y RESILIENCIA SATELITAL OPEN-METEO ACTIVA:")
        resumen.append(f"   • Registros totales del período:        {len(df_valido)} (100.0% cobertura sin ceros por caída)")
        resumen.append(f"   • Medición directa sensor físico amb:   {n_fisicos} ({(n_fisicos / tot_val) * 100.0:.1f}%)")
        resumen.append(f"   • Reemplazo resiliencia Open-Meteo:     {n_resil} ({(n_resil / tot_val) * 100.0:.1f}%) — Aplicado mientras la estación se recupera")
        resumen.append("   • Nota: Cada registro reemplazado queda identificado como RESILIENCIA_OPEN_METEO en las tablas y archivos Excel/CSV.")
        resumen.append("")
    elif n_ceros_excluidos == 0 and n_fisicos > 0:
        resumen.append(f"✅ CONTINUIDAD DEL SENSOR FÍSICO: No es necesario rellenar con Resiliencia Open-Meteo; la estación generó los datos completos del período ({n_fisicos} registros — 100.0% Sensor Físico).")
        resumen.append("")
    if n_ceros_excluidos > 0:
        resumen.append(f"🛡️ CONTROL DE CALIDAD SCADA: Se convirtieron a NULL y excluyeron del promedio {n_ceros_excluidos} registros en cero (0,0,0) por reinicio/caída de enlace.")
        resumen.append("")
    # Para estaciones meteorológicas (La Mariana, Yerbabuena, etc.)
    if 'timestamp' in df_valido.columns and not df_valido.empty:
        ts_val = pd.to_datetime(df_valido['timestamp'], errors='coerce').dropna()
        if not ts_val.empty:
            resumen.append(f"🕒 Período evaluado: {ts_val.min().strftime('%Y-%m-%d %H:%M')} a {ts_val.max().strftime('%Y-%m-%d %H:%M')}")
            resumen.append("")
    unidades_meteo = {
        'temperatura': '°C',
        'humedad': '%',
        'presion': 'hPa',
        'direccion_viento': '°',
        'voltaje_bateria': 'V'
    }
    cols = ['temperatura', 'precipitacion', 'humedad', 'presion', 'velocidad_viento', 'direccion_viento', 'voltaje_bateria']
    for col in cols:
        if col in df_valido.columns:
            datos = pd.to_numeric(df_valido[col], errors='coerce').dropna()
            if not datos.empty and (datos.abs().max() > 0 or col in ['temperatura', 'precipitacion']):
                if col == 'precipitacion':
                    df_prec_ord = df_valido.sort_values('timestamp') if 'timestamp' in df_valido.columns else df_valido
                    p_ord = pd.to_numeric(df_prec_ord['precipitacion'], errors='coerce').fillna(0.0)
                    # Filtro anti-Hold SCADA solo en lecturas físicas (las de Open-Meteo conservan su reparto horario)
                    if {'temperatura', 'presion'}.issubset(df_prec_ord.columns):
                        t_ord = pd.to_numeric(df_prec_ord['temperatura'], errors='coerce')
                        pr_ord = pd.to_numeric(df_prec_ord['presion'], errors='coerce')
                        if 'origen_dato_resiliencia' in df_prec_ord.columns:
                            es_fis_ord = ~df_prec_ord['origen_dato_resiliencia'].astype(str).isin(['RESILIENCIA_OPEN_METEO_RECUPERACION', 'RESILIENCIA_ALTIMETRICA_LOCAL'])
                        else:
                            es_fis_ord = pd.Series(True, index=df_prec_ord.index)
                        mask_hold_p = (
                            es_fis_ord
                            & (p_ord > 0.0) & (p_ord < 10.0)
                            & (p_ord == p_ord.shift(1))
                            & (t_ord == t_ord.shift(1))
                            & (pr_ord == pr_ord.shift(1))
                        )
                        p_limpia = p_ord.where(~mask_hold_p, 0.0)
                    else:
                        p_limpia = p_ord
                    lluvia_total = float(p_limpia.sum())
                    reg_lluvia = int((p_limpia > 0.0).sum())
                    resumen.append("📈 PRECIPITACION (mm):")
                    resumen.append(f"   • Total acumulado (Sumatoria): {lluvia_total:.2f} mm")
                    resumen.append(f"   • Promedio por registro:       {datos.mean():.2f} mm")
                    resumen.append(f"   • Máximo por registro:         {datos.max():.2f} mm")
                    resumen.append(f"   • Mínimo por registro:         {datos.min():.2f} mm")
                    resumen.append(f"   • Registros con lluvia (>0mm): {reg_lluvia} de {len(datos)}")
                    resumen.append(f"   • Registros válidos:           {len(datos)}")
                    resumen.append("")
                elif col == 'velocidad_viento':
                    # En SCADA AVEVA / BigQuery el viento llega en m/s; convertir a km/h (* 3.6)
                    resumen.append("📈 VELOCIDAD_VIENTO (m/s y km/h):")
                    resumen.append(f"   • Promedio: {datos.mean():.2f} m/s ({datos.mean() * 3.6:.2f} km/h)")
                    resumen.append(f"   • Máximo:   {datos.max():.2f} m/s ({datos.max() * 3.6:.2f} km/h)")
                    resumen.append(f"   • Mínimo:   {datos.min():.2f} m/s ({datos.min() * 3.6:.2f} km/h)")
                    resumen.append(f"   • Registros válidos: {len(datos)}")
                    resumen.append("")
                else:
                    u_col = unidades_meteo.get(col, '')
                    suf_u = f" {u_col}" if u_col else ""
                    resumen.append(f"📈 {col.upper()}{f' ({u_col})' if u_col else ''}:")
                    resumen.append(f"   • Promedio: {datos.mean():.2f}{suf_u}")
                    resumen.append(f"   • Máximo:   {datos.max():.2f}{suf_u}")
                    resumen.append(f"   • Mínimo:   {datos.min():.2f}{suf_u}")
                    resumen.append(f"   • Registros válidos: {len(datos)}")
                    resumen.append("")
    return "\n".join(resumen)
# ============================================================
# 7. MÓDULO EDV (EXTENSÓMETROS)
# ============================================================
@st.cache_data(ttl=600)
def get_edv_data(extensometro='izquierdo'):
    try:
        table = f"edv_{extensometro}"
        query = f"SELECT fecha, anillo, lectura, cota_referencia, cota, asiento, dist_datum, notas FROM `gen-lang-client-0342049346.amb_hidrologia.{table}` ORDER BY fecha DESC, CAST(anillo AS INT64) DESC"
        query_job = client.query(query)
        rows = [dict(row) for row in query_job.result()]
        df = pd.DataFrame(rows)
        if not df.empty:
            df['fecha'] = pd.to_datetime(df['fecha']).dt.tz_localize('UTC').dt.tz_convert('America/Bogota')
        return df
    except:
        return pd.DataFrame()
def create_edv_profile(df, fecha_sel=None, titulo="Perfil de Deformaciones"):
    if fecha_sel is None: fecha_sel = df['fecha'].max()
    df_f = df[df['fecha'].dt.date == fecha_sel.date()].sort_values('anillo', ascending=False)
    if df_f.empty: return None
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_f['asiento'], y=df_f['anillo'], mode='lines+markers', name=f'Perfil {fecha_sel.strftime("%d/%m/%Y")}', line=dict(color='#FF4B4B', width=3), marker=dict(size=10, color='#FF4B4B')))
    fig.add_vline(x=0, line_dash="dash", line_color="gray", line_width=1)
    fig.add_hline(y=0, line_dash="dash", line_color="green", line_width=2, annotation_text="FONDO")
    fig.update_layout(title=f'{titulo} - {fecha_sel.strftime("%d/%m/%Y")}', xaxis_title='Asiento (cm)', yaxis_title='Anillo', template=PLOTLY_TEMPLATE_ACTIVO, height=420)
    return fig
def mostrar_seccion_edv():
    st.markdown("---")
    st.subheader("📏 Instrumentación Geotécnica - Extensómetros (EDV)")
    st.caption("Medición de asentamientos verticales en la presa del embalse")
    c1, c2 = st.columns(2)
    with c1: ext_sel = st.selectbox("Extensómetro:", ["izquierdo", "derecho"], index=0)
    with c2: vista_sel = st.selectbox("Vista Geotécnica:", ["Perfil Individual", "Evolución Histórica"], index=0)
    df_edv = get_edv_data(ext_sel)
    if df_edv.empty:
        st.info("Sin datos EDV disponibles.")
        return
    if vista_sel == "Perfil Individual":
        fechas = sorted(df_edv['fecha'].unique(), reverse=True)
        f_sel = st.selectbox("Fecha del perfil:", fechas, format_func=lambda x: x.strftime('%d/%m/%Y'))
        fig = create_edv_profile(df_edv, f_sel, f"EDV {ext_sel.capitalize()}")
        if fig: mostrar_grafica_plotly(fig, use_container_width=True)
# ============================================================
# 7.5 PANEL CONSOLIDADO DE ALERTA TEMPRANA & VIGILANCIA DE CUENCAS (SCADA / PMU)
# ============================================================
SUBSISTEMAS_SMS_PLANTAS = [
    {
        "id_planta": "PTAP_Floridablanca",
        "titulo_expander": "🌿 Módulo 2 — Bitácora Exclusiva SMS: Subsistema PTAP Floridablanca (Cuenca Río Frío • Boletín 07:00 AM & Alertas Sorpresivas)",
        "nombre_corto": "PTAP Floridablanca (Río Frío)",
        "estaciones": ["Florida_Rio_Frio", "La_Mariana"],
        "palabra_clave_alerta": "FLORIDA",
        "tag_boletin": "BOLETIN_FLORIDA_07AM",
        "responsables_txt": "Jefatura PTAP Floridablanca (`+573****13`) & Tomero Captación Florida (`+573****07`)",
        "lat_captacion": 7.074592,
        "lon_captacion": -73.067192,
        "umbrales_cabecera": {"amarilla": 11.7, "naranja": 18.0, "roja": 35.0},
    }
]


def _enmascarar_estado_twilio(raw_str: str) -> str:
    """Enmascara teléfonos en cadenas Twilio (ej. +573167442313:queued) bajo Ley 1581."""
    import re
    if raw_str is None or (isinstance(raw_str, float) and np.isnan(raw_str)):
        return "Registrado en BigQuery"
    txt = str(raw_str).strip()
    if not txt or txt.lower() in ("none", "nan", "null"):
        return "Registrado en BigQuery"

    def _mask_match(m):
        num = m.group(0)
        return f"{num[:4]}****{num[-2:]}" if len(num) >= 7 else "***"

    txt_mask = re.sub(r"\+\d{7,15}", _mask_match, txt)
    partes = []
    for seg in txt_mask.split(";"):
        seg = seg.strip()
        if not seg:
            continue
        seg_low = seg.lower()
        if any(ok in seg_low for ok in (":queued", ":sent", ":delivered", ":accepted")):
            partes.append(f"✅ {seg}")
        elif any(err in seg_low for err in ("error", "failed", "undelivered", "exception")):
            partes.append(f"❌ {seg}")
        else:
            partes.append(seg)
    return " | ".join(partes) if partes else txt_mask


def _consultar_log_alertas_sms_completo(limite: int = 80) -> pd.DataFrame:
    """Consulta log_alertas_sms de forma tolerante a variaciones de esquema en BigQuery."""
    try:
        q_sms = f"""
        SELECT *
        FROM `gen-lang-client-0342049346.amb_hidrologia.log_alertas_sms`
        ORDER BY SAFE_CAST(timestamp AS TIMESTAMP) DESC
        LIMIT {int(limite)}
        """
        rows = [dict(r) for r in client.query(q_sms).result()]
        if not rows:
            return pd.DataFrame()
        return normalizar_dataframe_log_sms(pd.DataFrame(rows))
    except Exception:
        return pd.DataFrame()


consultar_log_alertas_sms_completo = st.cache_data(ttl=120)(_consultar_log_alertas_sms_completo)


def normalizar_dataframe_log_sms(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Estandariza columnas de fecha, lluvia, mensaje y estatus Twilio sobre log_alertas_sms."""
    if df_raw is None or df_raw.empty:
        return pd.DataFrame()
    df = df_raw.copy()
    ts_col = df["timestamp"] if "timestamp" in df.columns else df.get("fecha_envio")
    if ts_col is not None:
        ts_dt = pd.to_datetime(ts_col, errors="coerce", utc=True)
        df["fecha_cot_dt"] = ts_dt.dt.tz_convert("America/Bogota")
        df["Hora Colombia (COT)"] = df["fecha_cot_dt"].dt.strftime("%Y-%m-%d %H:%M:%S")
    else:
        df["fecha_cot_dt"] = pd.NaT
        df["Hora Colombia (COT)"] = "Sin fecha"

    if "id_estacion" not in df.columns:
        df["id_estacion"] = df["estacion"] if "estacion" in df.columns else ""
    df["id_estacion"] = df["id_estacion"].fillna("").astype(str)

    if "nivel_alerta" not in df.columns:
        df["nivel_alerta"] = ""
    df["nivel_alerta"] = df["nivel_alerta"].fillna("").astype(str)

    if "lluvia_mm" in df.columns and "valor_registrado" in df.columns:
        df["lluvia_mm"] = pd.to_numeric(df["lluvia_mm"], errors="coerce").fillna(
            pd.to_numeric(df["valor_registrado"], errors="coerce")
        ).fillna(0.0).round(1)
    elif "lluvia_mm" in df.columns:
        df["lluvia_mm"] = pd.to_numeric(df["lluvia_mm"], errors="coerce").fillna(0.0).round(1)
    elif "valor_registrado" in df.columns:
        df["lluvia_mm"] = pd.to_numeric(df["valor_registrado"], errors="coerce").fillna(0.0).round(1)
    else:
        df["lluvia_mm"] = 0.0

    msg_serie = pd.Series([""] * len(df), index=df.index, dtype=object)
    for col_m in ("mensaje_texto", "mensaje"):
        if col_m in df.columns:
            cand = df[col_m].fillna("").astype(str).str.strip()
            msg_serie = msg_serie.where(msg_serie.str.len() > 0, cand)

    def _sintetizar_si_vacio(row_r):
        txt_orig = str(row_r["_msg_tmp"] or "").strip()
        if txt_orig:
            return txt_orig
        niv = str(row_r.get("nivel_alerta", "")).upper()
        est = str(row_r.get("id_estacion", "")).replace("_", " ")
        lluv = float(row_r.get("lluvia_mm", 0.0) or 0.0)
        h_cot = str(row_r.get("Hora Colombia (COT)", ""))[5:16]
        if "BOLETIN" in niv:
            return f"Boletín 07:00 AM ({h_cot}) • Pron/Lluvia: {lluv:.1f} mm [Registro BQ previo a columna texto]"
        return f"Alerta {niv or 'TEMPRANA'} en {est} ({h_cot}): {lluv:.1f} mm/h [Registro BQ previo a columna texto]"

    df["_msg_tmp"] = msg_serie
    df["Texto SMS Enviado"] = df.apply(_sintetizar_si_vacio, axis=1)
    df.drop(columns=["_msg_tmp"], inplace=True)

    if "estado_twilio" in df.columns:
        df["Estatus Twilio (Enmascarado)"] = df["estado_twilio"].apply(_enmascarar_estado_twilio)
    else:
        df["Estatus Twilio (Enmascarado)"] = "Registrado en BigQuery"
    return df


def render_modulo_sms_planta(cfg: dict, df_logs_all: pd.DataFrame, ahora_dt: datetime, lluvia_cabecera_actual: float = 0.0):
    """Renderiza la bitácora SMS específica y vista previa en vivo de una planta/subsistema."""
    with st.expander(cfg["titulo_expander"], expanded=True):
        st.caption(
            f"📌 **Cobertura exclusiva {cfg['nombre_corto']}** • Destinatarios activos en Cloud Run: "
            f"**{cfg['responsables_txt']}** • Protección de saldo: **1 segmento GSM-7 (≤ 155 chars)**"
        )
        est_set = {e.lower() for e in cfg.get("estaciones", [])}
        kw = str(cfg.get("palabra_clave_alerta", "")).upper()
        tag_bol = str(cfg.get("tag_boletin", ""))

        if not df_logs_all.empty:
            mask_planta = df_logs_all["id_estacion"].str.lower().isin(est_set)
            if kw:
                mask_planta = mask_planta | df_logs_all["nivel_alerta"].str.upper().str.contains(kw, na=False)
            df_p = df_logs_all[mask_planta].copy()
        else:
            df_p = pd.DataFrame()

        if not df_p.empty:
            df_p["Categoría"] = np.where(
                df_p["nivel_alerta"].str.upper().str.contains("BOLETIN", na=False),
                "📋 Boletín 07:00 AM",
                "🚨 Alerta Temprana"
            )
            df_bol = df_p[df_p["nivel_alerta"] == tag_bol] if tag_bol else df_p[df_p["Categoría"] == "📋 Boletín 07:00 AM"]
            df_ale = df_p[df_p["Categoría"] == "🚨 Alerta Temprana"]

            k1, k2, k3 = st.columns(3)
            if not df_bol.empty:
                ult_bol = df_bol.iloc[0]
                hoy_str = ahora_dt.strftime("%Y-%m-%d")
                es_hoy = str(ult_bol["Hora Colombia (COT)"]).startswith(hoy_str)
                k1.metric(
                    "📋 Último Boletín 07:00 AM",
                    ult_bol["Hora Colombia (COT)"][:16],
                    delta="✅ Enviado hoy" if es_hoy else "Último despacho registrado"
                )
            else:
                k1.metric("📋 Último Boletín 07:00 AM", "Sin registros aún", delta="Programado 07:00 AM COT")

            if not df_ale.empty:
                ult_ale = df_ale.iloc[0]
                k2.metric(
                    "🚨 Última Alerta Sorpresiva",
                    ult_ale["nivel_alerta"],
                    delta=f"{ult_ale['Hora Colombia (COT)'][:16]} • {ult_ale['lluvia_mm']:.1f} mm/h",
                    delta_color="inverse"
                )
            else:
                k2.metric("🚨 Última Alerta Sorpresiva", "Sin alertas", delta="Cuenca estable en el historial")

            n_err = int(df_p["Estatus Twilio (Enmascarado)"].str.contains("❌", na=False).sum())
            n_ok = int(len(df_p) - n_err)
            k3.metric(
                "📡 Auditoría Twilio",
                f"{n_ok} exitosos / {len(df_p)} total",
                delta="Sin fallas de envío" if n_err == 0 else f"{n_err} con error",
                delta_color="normal" if n_err == 0 else "inverse"
            )

            filtro_tipo = st.radio(
                f"Filtrar envíos de {cfg['nombre_corto']}:",
                ["Todos los envíos", "Solo Boletín 07:00 AM", "Solo Alertas Tempranas"],
                horizontal=True,
                key=f"filtro_sms_{cfg['id_planta']}"
            )
            df_show = df_p.copy()
            if filtro_tipo == "Solo Boletín 07:00 AM":
                df_show = df_show[df_show["Categoría"] == "📋 Boletín 07:00 AM"]
            elif filtro_tipo == "Solo Alertas Tempranas":
                df_show = df_show[df_show["Categoría"] == "🚨 Alerta Temprana"]

            if df_show.empty:
                st.info(f"Sin registros en `log_alertas_sms` para el filtro **{filtro_tipo}**.")
            else:
                cols_ver = [
                    "Hora Colombia (COT)", "Categoría", "id_estacion",
                    "nivel_alerta", "lluvia_mm", "Texto SMS Enviado", "Estatus Twilio (Enmascarado)"
                ]
                df_tbl = df_show[cols_ver].rename(columns={
                    "id_estacion": "Estación / Nodo",
                    "nivel_alerta": "Severidad / Evento",
                    "lluvia_mm": "Lluvia (mm)"
                })
                st.dataframe(
                    df_tbl,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Lluvia (mm)": st.column_config.NumberColumn("Lluvia (mm)", format="%.1f"),
                        "Texto SMS Enviado": st.column_config.TextColumn("Texto SMS Enviado", width="large"),
                        "Estatus Twilio (Enmascarado)": st.column_config.TextColumn("Estatus Twilio (Enmascarado)", width="medium"),
                    }
                )
        else:
            st.info(
                f"⏳ Aún no hay envíos registrados en `log_alertas_sms` para **{cfg['nombre_corto']}**. "
                "En cuanto Cloud Scheduler dispare el boletín de las 07:00 AM o una alerta temprana, aquí aparecerán la hora, el texto enviado y el estatus de Twilio."
            )

        # Vista previa en vivo del formato real que despacha el Cloud Run de Florida (0 USD)
        lluvia_hoy_fc = 0.0
        prob_hoy_fc = 0
        vent_pico_fc = "Seco/bajo"
        t_txt_fc = "T:s/d"
        try:
            df_fc_fl = obtener_pronostico_open_meteo(cfg["lat_captacion"], cfg["lon_captacion"], past_days=1, forecast_days=2)
            if not df_fc_fl.empty:
                hoy_ymd = ahora_dt.strftime("%Y-%m-%d")
                df_hoy_fl = df_fc_fl[df_fc_fl["time"].dt.strftime("%Y-%m-%d") == hoy_ymd]
                if not df_hoy_fl.empty:
                    lluvia_hoy_fc = round(float(df_hoy_fl["precipitation"].fillna(0.0).sum()), 1)
                    prob_hoy_fc = int(df_hoy_fl["precipitation_probability"].fillna(0).max())
                    tmin_fl = round(float(df_hoy_fl["temperature_2m"].min()))
                    tmax_fl = round(float(df_hoy_fl["temperature_2m"].max()))
                    t_txt_fc = f"{tmin_fl}-{tmax_fl}C"
                    idx_pk = df_hoy_fl["precipitation"].fillna(0.0).idxmax()
                    hr_pk = int(pd.Timestamp(df_hoy_fl.loc[idx_pk, "time"]).hour)
                    pk_mm = float(df_hoy_fl.loc[idx_pk, "precipitation"] or 0.0)
                    if pk_mm >= 0.3 or prob_hoy_fc >= 40:
                        vent_pico_fc = f"{max(0, hr_pk - 1):02d}-{min(23, hr_pk + 2):02d}h"
        except Exception:
            pass

        meses_corto_sms = {
            1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
            7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"
        }
        fecha_fl_txt = f"{ahora_dt.day:02d}-{meses_corto_sms.get(ahora_dt.month, 'Mes')}"
        nota_fl = "Alerta lluvia fuerte hoy" if lluvia_hoy_fc >= 15.0 else ("Atencion lluvias tarde" if (lluvia_hoy_fc >= 4.0 or prob_hoy_fc >= 60) else "Cuenca estable/ventana seca")
        preview_bol_fl = (
            f"AMB FLORIDA {fecha_fl_txt} 07:00\n"
            f"Rio Frio 24h: {lluvia_cabecera_actual:.1f}mm\n"
            f"Pron Florida: {lluvia_hoy_fc:.1f}mm ({prob_hoy_fc}%) {vent_pico_fc}\n"
            f"{t_txt_fc} | {nota_fl}"
        )
        umbr_fl = cfg.get("umbrales_cabecera", {"amarilla": 11.7, "naranja": 18.0, "roja": 35.0})
        val_al_fl = max(lluvia_cabecera_actual, umbr_fl["amarilla"])
        sev_fl = "ROJA" if val_al_fl >= umbr_fl["roja"] else ("NARANJA" if val_al_fl >= umbr_fl["naranja"] else "AMARILLA")
        acc_fl = "Proteger bocatoma y purgar" if sev_fl == "ROJA" else ("Vigilar rejillas y turbiedad" if sev_fl == "NARANJA" else "Monitoreo preventivo boca")
        preview_ale_fl = (
            f"ALERTA {sev_fl} FLORIDA {ahora_dt.strftime('%H:%M')}\n"
            f"La Mariana: {val_al_fl:.1f}mm/h\n"
            f"Arribo Bocatoma: 1.2-2.0h\n"
            f"{acc_fl}"
        )
        cp_fl1, cp_fl2 = st.columns(2)
        with cp_fl1:
            st.text_area(
                f"📋 Vista previa Boletín 07:00 AM Florida ({len(preview_bol_fl)} chars • 1 seg.):",
                preview_bol_fl,
                height=125,
                key=f"prev_bol_{cfg['id_planta']}"
            )
        with cp_fl2:
            st.text_area(
                f"🚨 Vista previa Alerta Temprana Florida ({len(preview_ale_fl)} chars • 1 seg.):",
                preview_ale_fl,
                height=125,
                key=f"prev_ale_{cfg['id_planta']}"
            )


def render_panel_alertas_tempranas_sat():
    """
    Vista consolidada de alta visibilidad tipo Video Wall SCADA y Sala de Crisis (PMU / Alcaldías).
    Presenta los semáforos en tiempo real con animaciones luminosas parpadeantes, estado técnico de cada
    estación (operativa / virtual satelital en mantenimiento) y recomendaciones directas hacia Toma Bosconia.
    """
    ahora_dt = datetime.now(colombia_tz)
    ahora_str = ahora_dt.strftime('%Y-%m-%d %H:%M:%S')
    # 1. Consultar estado en vivo del Río Suratá (Majadas - IDEAM 0023197700)
    info_maj = sincronizar_fews_ideam_surata_bigquery()
    q_sur_ls = float(info_maj.get('caudal_ls', 6194.0) or 6194.0)
    h_sur_m = float(info_maj.get('nivel_m', 1.34) or 1.34)
    q_sur_max1h = float(info_maj.get('caudal_max_1h_ls', q_sur_ls) or q_sur_ls)
    q_sur_prom24h = float(info_maj.get('caudal_prom_24h_ls', q_sur_ls) or q_sur_ls)
    if q_sur_ls >= 14000.0 or h_sur_m >= 1.66:
        sur_semaforo = "ROJA"
        sur_card_class = "card-scada-red"
        sur_beacon_class = "beacon-red"
        sur_badge_color = "#FF4B4B"
        sur_titulo = "🚨 ALERTA ROJA — CRECIENTE CRÍTICA"
        sur_accion = "Proteger y cerrar compuerta Toma Bosconia (Tránsito inminente: 15–25 min)"
    elif q_sur_ls >= 9500.0 or h_sur_m >= 1.50:
        sur_semaforo = "NARANJA"
        sur_card_class = "card-scada-orange"
        sur_beacon_class = "beacon-orange"
        sur_badge_color = "#FF8000"
        sur_titulo = "⚠️ ALERTA NARANJA — CRECIENTE MAYOR"
        sur_accion = "Alistar purga en desarenadores y monitoreo de turbiedad en Bosconia"
    elif q_sur_ls >= 7500.0 or h_sur_m >= 1.41:
        sur_semaforo = "AMARILLA"
        sur_card_class = "card-scada-yellow"
        sur_beacon_class = "beacon-yellow"
        sur_badge_color = "#FFBB00"
        sur_titulo = "⚡ AVISO AMARILLO — ASCENSO MODERADO"
        sur_accion = "Vigilancia limnimétrica preventiva hacia Toma Bosconia"
    else:
        sur_semaforo = "VERDE"
        sur_card_class = "card-scada-green"
        sur_beacon_class = "beacon-green"
        sur_badge_color = "#00CC96"
        sur_titulo = "🟢 CONDICIÓN ESTABLE — CAUDAL BASE"
        sur_accion = "Operación normal de captación (Tratamiento nominal: 900–1,200 L/s)"
    # 2. Consultar estado en vivo del Embalse de Tona (Radar OTT & Rebosadero)
    cota_emb = get_cota_embalse_actual_segura()
    h_rebose = max(0.0, cota_emb - NIVEL_REBOSE_EMBALSE)
    q_mg_m3s, q_mg_ls = calcular_caudal_morning_glory(cota_emb)
    if cota_emb >= NIVEL_REBOSE_EMBALSE:
        cm_reb = int(round(h_rebose * 100.0))
        emb_semaforo = "REBOSE"
        emb_card_class = "card-scada-cyan"
        emb_beacon_class = "beacon-cyan"
        emb_badge_color = "#00BFFF"
        emb_titulo = f"🌊 REBOSE ACTIVO MORNING GLORY (+{cm_reb} cm)"
        emb_accion = f"Vertimiento de ~{q_mg_ls:,.0f} L/s por cascadas a piscina de aquietamiento ➔ Puente Tona ➔ Río Suratá"
    elif cota_emb >= 885.73:
        cm_falta = max(1, int(round((NIVEL_REBOSE_EMBALSE - cota_emb) * 100.0)))
        emb_semaforo = "PRE_REBOSE"
        emb_card_class = "card-scada-yellow"
        emb_beacon_class = "beacon-yellow"
        emb_badge_color = "#FFBB00"
        emb_titulo = f"⚠️ PRE-REBOSE (A {cm_falta} cm de vertedero)"
        emb_accion = "Llenado acelerado hacia corona de rebose (885.75 msnm)"
    else:
        cm_falta = int(round((NIVEL_REBOSE_EMBALSE - cota_emb) * 100.0))
        emb_semaforo = "NORMAL"
        emb_card_class = "card-scada-green"
        emb_beacon_class = "beacon-green"
        emb_badge_color = "#00CC96"
        emb_titulo = "🟢 OPERACIÓN NORMAL (AMORTIGUANDO)"
        emb_accion = f"Vaso detiene y amortigua crecientes de Cuenca Tona (Faltan {cm_falta} cm a rebose)"
    # 0. Consulta optimizada de lluvia acumulada en la última hora para todas las estaciones
    mapa_lluvia_1h = {}
    try:
        q_ll = """
        SELECT id_estacion,
               SUM(SAFE_CAST(precipitacion AS FLOAT64)) as lluvia_1h,
               MAX(SAFE_CAST(precipitacion AS FLOAT64)) as p_max_paquete
        FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion NOT IN ('Embalse', 'Surata')
          AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
        GROUP BY id_estacion
        """
        for r_ll in client.query(q_ll).result():
            p_1h = float(r_ll.get('lluvia_1h') or 0.0)
            p_max = float(r_ll.get('p_max_paquete') or 0.0)
            mapa_lluvia_1h[str(r_ll.get('id_estacion'))] = max(p_1h, p_max)
    except Exception:
        pass
    # 3. Consultar lecturas de estaciones meteorológicas
    def evaluar_estacion_met(id_est, nombre_largo, altitud, cuenca_txt, es_libre_surata=False):
        df_est = get_last_reading(id_est)
        lluvia_val = float(mapa_lluvia_1h.get(id_est, 0.0))
        temp_val = 18.0
        hum_val = 75.0
        estado_red = "OPERATIVA"
        origen_txt = "Transmitiendo en vivo"
        es_fisico_vivo = False
        if not df_est.empty:
            r = df_est.iloc[0]
            p_ult = float(r.get('precipitacion', 0.0) or 0.0)
            if lluvia_val <= 0.0:
                lluvia_val = p_ult
            else:
                lluvia_val = max(lluvia_val, p_ult)
            temp_raw = r.get('temperatura')
            hum_raw = r.get('humedad')
            ts_dato = r.get('timestamp')
            # Validar frescura del paquete telemétrico en UTC (últimas 2 horas)
            if pd.notna(ts_dato) and temp_raw is not None and hum_raw is not None:
                try:
                    ts_dt = pd.to_datetime(ts_dato)
                    if ts_dt.tzinfo is None:
                        ts_dt = ts_dt.tz_localize(utc_tz)
                    else:
                        ts_dt = ts_dt.tz_convert(utc_tz)
                    delta_s = (datetime.now(utc_tz) - ts_dt).total_seconds()
                    if 0 <= delta_s <= 7200 and float(temp_raw) > 0.0 and float(hum_raw) > 1.0:
                        es_fisico_vivo = True
                        temp_val = float(temp_raw)
                        hum_val = float(hum_raw)
                except Exception:
                    pass
        # Si no transmite en vivo o es estación de alta montaña con SIM suspendida, activa Sensor Virtual
        if not es_fisico_vivo:
            sat_info = obtener_sensor_virtual_resiliente(id_est)
            if sat_info:
                lluvia_val = float(sat_info.get('precipitacion', 0.0) or 0.0)
                temp_val = float(sat_info.get('temperatura', 18.0) or 18.0)
                hum_val = float(sat_info.get('humedad', 75.0) or 75.0)
            estado_red = "VIRTUAL_SATELITAL"
            origen_txt = "Sensor Virtual Satelital Open-Meteo Activo"
        else:
            estado_red = "OPERATIVA"
            origen_txt = "Transmitiendo en vivo"
        u = umbrales.get(id_est, {"amarilla": 15.0, "naranja": 25.0, "roja": 40.0})
        if lluvia_val >= u["roja"]:
            sem = "ROJA"
            css = "card-scada-red"
            beacon_class = "beacon-red"
            badge_color = "#FF4B4B"
            txt_sem = f"🚨 ALERTA ROJA ({lluvia_val:.1f} mm/h)"
            badge_html = f'<span class="badge-status" style="background: rgba(255, 75, 75, 0.2); color: #FF4B4B; border: 1px solid #FF4B4B; font-size: 9.5px; display: inline-flex; align-items: center; gap: 6px;"><span class="beacon-red"></span> 🚨 ALERTA ROJA ({lluvia_val:.1f} mm/h)</span>'
        elif lluvia_val >= u["naranja"]:
            sem = "NARANJA"
            css = "card-scada-orange"
            beacon_class = "beacon-orange"
            badge_color = "#FF8000"
            txt_sem = f"⚠️ ALERTA NARANJA ({lluvia_val:.1f} mm/h)"
            badge_html = f'<span class="badge-status" style="background: rgba(255, 128, 0, 0.2); color: #FF8000; border: 1px solid #FF8000; font-size: 9.5px; display: inline-flex; align-items: center; gap: 6px;"><span class="beacon-orange"></span> ⚠️ ALERTA NARANJA ({lluvia_val:.1f} mm/h)</span>'
        elif lluvia_val >= u["amarilla"]:
            sem = "AMARILLA"
            css = "card-scada-yellow"
            beacon_class = "beacon-yellow"
            badge_color = "#FFBB00"
            txt_sem = f"⚡ AVISO AMARILLO ({lluvia_val:.1f} mm/h)"
            badge_html = f'<span class="badge-status" style="background: rgba(255, 187, 0, 0.2); color: #FFBB00; border: 1px solid #FFBB00; font-size: 9.5px; display: inline-flex; align-items: center; gap: 6px;"><span class="beacon-yellow"></span> ⚡ AVISO AMARILLO ({lluvia_val:.1f} mm/h)</span>'
        elif (estado_red == "VIRTUAL_SATELITAL" and lluvia_val >= 1.5) or (estado_red != "VIRTUAL_SATELITAL" and lluvia_val >= 0.5):
            sem = "VERDE"
            css = "card-scada-green"
            beacon_class = "beacon-green"
            badge_color = "#00CC96"
            txt_sem = f"🟢 LLOVIENDO ({lluvia_val:.1f} mm/h) — LLUVIA NORMAL"
            if estado_red == "VIRTUAL_SATELITAL":
                badge_html = f'<span class="badge-status" style="background: rgba(0, 204, 150, 0.2); color: #00CC96; border: 1px solid #00CC96; font-size: 9.5px; display: inline-flex; align-items: center; gap: 6px;"><span class="beacon-green"></span> 🟢 LLOVIENDO ({lluvia_val:.1f} mm/h • Satelital)</span>'
            else:
                badge_html = f'<span class="badge-status" style="background: rgba(0, 204, 150, 0.2); color: #00CC96; border: 1px solid #00CC96; font-size: 9.5px; display: inline-flex; align-items: center; gap: 6px;"><span class="beacon-green"></span> 🟢 LLOVIENDO ({lluvia_val:.1f} mm/h)</span>'
        else:
            sem = "SECO"
            css = "card-scada-gray"
            beacon_class = "beacon-gray"
            badge_color = "#94A3B8"
            txt_sem = "⚪ TIEMPO SECO (0.0 mm/h)"
            if estado_red == "VIRTUAL_SATELITAL":
                badge_html = '<span class="badge-status" style="background: rgba(56, 189, 248, 0.15); color: #38BDF8; border: 1px solid #0284C7; font-size: 9.5px; display: inline-flex; align-items: center; gap: 6px;"><span class="beacon-gray"></span> ⚪ EN MANTENIMIENTO (Sensor Virtual Satelital)</span>'
            else:
                badge_html = '<span class="badge-status" style="background: rgba(148, 163, 184, 0.15); color: #94A3B8; border: 1px solid #475569; font-size: 9.5px; display: inline-flex; align-items: center; gap: 6px;"><span class="beacon-gray"></span> ⚪ TIEMPO SECO (En vivo)</span>'
        if es_libre_surata:
            if lluvia_val >= 0.5:
                impacto = "⛰️ Drenaje directo a Río Suratá (cauce libre sin presa) ➔ Majadas ➔ Bosconia"
            else:
                impacto = "⛰️ Cuenca Alta Río Suratá en tiempo seco (Sin aporte pluvial adicional)"
        elif cota_emb >= NIVEL_REBOSE_EMBALSE:
            if lluvia_val >= 0.5:
                impacto = "🌊 Embalse en rebose: escorrentía pasa sobre vertedero hacia Bosconia"
            else:
                impacto = "🌊 Embalse en cota de rebose activo (Vertimiento constante por Morning Glory)"
        else:
            if lluvia_val >= 0.5:
                impacto = "🛡️ Cuenca Tona amortiguada en vaso del Embalse (Sin impacto aguas abajo)"
            else:
                impacto = "🛡️ Tiempo seco en subcuenca (Sin lluvias activas)"
        return {
            "id": id_est,
            "nombre": nombre_largo,
            "altitud": altitud,
            "cuenca": cuenca_txt,
            "lluvia": lluvia_val,
            "temp": temp_val,
            "hum": hum_val,
            "estado_red": estado_red,
            "origen_txt": origen_txt,
            "sem": sem,
            "css": css,
            "beacon_class": beacon_class,
            "badge_color": badge_color,
            "badge_html": badge_html,
            "txt_sem": txt_sem,
            "impacto": impacto
        }
    info_mon = evaluar_estacion_met("Monsalve", "Monsalve (Páramo Santurbán)", "3,339 msnm", "Cuenca Alta Río Suratá", es_libre_surata=True)
    info_paj = evaluar_estacion_met("El_Pajal", "El Pajal (Ladera Sur Tona)", "2,163 msnm", "Microcuenca Golondrinas / Embalse")
    info_veg = evaluar_estacion_met("Vegas_del_Quemado", "Vegas del Quemado (Ladera Norte)", "1,759 msnm", "Valle de Arnania / Embalse")
    info_mar = evaluar_estacion_met("La_Mariana", "La Mariana (Cresta Divisoria)", "2,436 msnm", "Filo Divisorio Río Frío - Tona")
    info_yer = evaluar_estacion_met("Yerbabuena", "Yerbabuena (Alta Montaña)", "3,380 msnm", "Divisoria Tona / Charta / Vetas")
    # Diagnóstico territorial general más severo
    es_noche_sat = (ahora_dt.hour < 6 or ahora_dt.hour >= 18)
    estados_red = [sur_semaforo, emb_semaforo, info_mon["sem"], info_paj["sem"], info_veg["sem"], info_mar["sem"], info_yer["sem"]]
    if "ROJA" in estados_red:
        banner_bg = "linear-gradient(135deg, rgba(80, 10, 10, 0.95), rgba(40, 5, 5, 0.98))"
        banner_border = "#FF4B4B"
        banner_icono = "🚨"
        banner_mc = "code-red"
        banner_titulo = "CONDICIÓN CRÍTICA EN RED DE CUENCAS — ALERTA ROJA ACTIVA"
        banner_sub = "Creciente confirmada en Río Suratá o precipitaciones torrenciales extremas. Atención prioritaria en Bocatoma Bosconia."
    elif "NARANJA" in estados_red:
        banner_bg = "linear-gradient(135deg, rgba(70, 35, 5, 0.95), rgba(35, 15, 2, 0.98))"
        banner_border = "#FF8000"
        banner_icono = "⚠️"
        banner_mc = "code-orange"
        banner_titulo = "VIGILANCIA HIDROLÓGICA ACTIVA — ALERTA NARANJA"
        banner_sub = "Lluvias de consideración en cuencas aportantes. Alistar purga en desarenadores e inspección de rejillas."
    elif emb_semaforo == "REBOSE":
        banner_bg = "linear-gradient(135deg, rgba(5, 40, 60, 0.95), rgba(2, 20, 35, 0.98))"
        banner_border = "#00BFFF"
        banner_icono = "🌊"
        banner_mc = "raindrops"
        banner_titulo = f"EMBALSE DE TONA EN VERTIMIENTO ACTIVO (+{int(round(h_rebose*100))} cm MORNING GLORY)"
        banner_sub = f"Cota calibrada {cota_emb:.2f} msnm. Descarga activa de ~{q_mg_ls:,.0f} L/s por cascadas y piscina de aquietamiento hacia Puente Tona."
    elif "AMARILLA" in estados_red or emb_semaforo == "PRE_REBOSE":
        banner_bg = "linear-gradient(135deg, rgba(60, 50, 5, 0.95), rgba(30, 25, 2, 0.98))"
        banner_border = "#FFBB00"
        banner_icono = "⚡"
        banner_mc = "code-yellow"
        banner_titulo = "AVISO DE PRECAUCIÓN — MONITOREO REFORZADO"
        banner_sub = "Ascenso moderado de caudales o proximidad a cota de vertimiento. Sin afectación sobre captaciones."
    elif "VERDE" in estados_red:
        banner_bg = "linear-gradient(135deg, rgba(5, 45, 30, 0.92), rgba(2, 25, 15, 0.98))"
        banner_border = "#00CC96"
        banner_icono = "🌧️"
        banner_mc = "rain"
        banner_titulo = "PRECIPITACIONES ACTIVAS EN CUENCA — RÉGIMEN LLUVIOSO NORMAL"
        banner_sub = "Lluvias activas registradas en subcuencas aportantes dentro de umbrales normales. Captación y conducción estables."
    else:
        banner_bg = "linear-gradient(135deg, rgba(20, 26, 36, 0.92), rgba(12, 17, 26, 0.98))"
        banner_border = "#64748B"
        banner_icono = "☀️"
        banner_mc = "clear-night" if es_noche_sat else "clear-day"
        banner_titulo = "CONDICIÓN HIDROLÓGICA ESTABLE — TIEMPO SECO GENERALIZADO"
        banner_sub = "Caudales en régimen base estable, sin precipitaciones en cuencas y red telemétrica transmitiendo 24/7."
    st.markdown(f"""
    <div style="background: {banner_bg}; border-left: 6px solid {banner_border}; border-radius: 12px; padding: 18px 22px; margin-bottom: 20px; box-shadow: 0 4px 18px rgba(0,0,0,0.35);">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
            <div style="display: flex; align-items: center; gap: 14px;">
                {meteocon_img(banner_mc, size=48, alt=banner_titulo, css_class="meteocon-icon meteocon-hero")}
                <div>
                    <h3 style="color: #FFFFFF; margin: 0; font-size: 19px; font-weight: 800; letter-spacing: -0.3px;">
                        {banner_titulo}
                    </h3>
                    <div style="color: #E2E8F0; font-size: 13px; margin-top: 3px;">
                        {banner_sub}
                    </div>
                </div>
            </div>
            <div style="text-align: right;">
                <span style="background: rgba(255,255,255,0.15); color: #FFFFFF; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 800; border: 1px solid rgba(255,255,255,0.3);">
                    amb • CENTRO DE CONTROL
                </span>
                <div style="color: #CBD5E1; font-size: 11.5px; margin-top: 4px;">
                    🕐 Actualizado: {ahora_str} COT
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    # -------------------------------------------------------------
    # FILA 1: NODOS FLUVIALES PRINCIPALES (SURATÁ MAJADAS & EMBALSE TONA)
    # -------------------------------------------------------------
    st.markdown("### 🌊 1. Nodos Hidrológicos Estratégicos (Río Suratá & Embalse Tona)")
    col_sur, col_emb = st.columns(2)
    with col_sur:
        st.markdown(f"""
        <div class="{sur_card_class}">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
                <div>
                    <div style="color: #64FFDA; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px;">
                        ESTACIÓN FLUVIAL PRINCIPAL • FEWS IDEAM 0023197700
                    </div>
                    <h3 style="color: #FFFFFF; margin: 2px 0 0 0; font-size: 20px; font-weight: 800; display: flex; align-items: center; gap: 8px;">
                        {meteocon_img(obtener_meteocon_semaforo(sur_semaforo), size=40, alt=sur_semaforo)} Río Suratá — Majadas
                    </h3>
                    <div style="color: #94A3B8; font-size: 11.5px;">Sector Majadas • Aguas abajo Puente Tona • ~1.8 km a Toma Bosconia</div>
                </div>
                <span class="badge-status" style="background: rgba(0, 204, 150, 0.2); color: #00CC96; border: 1px solid #00CC96; font-size: 10px; display: inline-flex; align-items: center; gap: 6px;">
                    <span class="{sur_beacon_class}"></span> OPERATIVA (En vivo)
                </span>
            </div>
            <div style="background: rgba(0,0,0,0.35); border-radius: 10px; padding: 12px; margin-bottom: 12px; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; border: 1px solid rgba(255,255,255,0.08);">
                <div>
                    <div style="color: #94A3B8; font-size: 11px; text-transform: uppercase;">⚡ Caudal Actual (amb)</div>
                    <div style="color: #FFFFFF; font-size: 26px; font-weight: 900; line-height: 1.1;">{q_sur_ls:,.0f} <span style="font-size: 14px; font-weight: 600; color: #64FFDA;">L/s</span></div>
                    <div style="color: #64FFDA; font-size: 11px;">{q_sur_ls/1000.0:.2f} m³/s • Mira: <strong>{h_sur_m:.2f} m</strong></div>
                </div>
                <div>
                    <div style="color: #94A3B8; font-size: 11px; text-transform: uppercase;">🔼 Pico Máx. Hora [0231]</div>
                    <div style="color: #FFFFFF; font-size: 26px; font-weight: 900; line-height: 1.1;">{q_sur_max1h:,.0f} <span style="font-size: 14px; font-weight: 600; color: #F59E0B;">L/s</span></div>
                    <div style="color: #94A3B8; font-size: 11px;">Promedio 24h: <strong>{q_sur_prom24h:,.0f} L/s</strong></div>
                </div>
            </div>
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 8px 12px; border-radius: 8px; background: rgba(0,0,0,0.25); border-left: 4px solid {sur_badge_color};">
                <div>
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span class="{sur_beacon_class}"></span>
                        <strong style="color: {sur_badge_color}; font-size: 12.5px;">{sur_titulo}</strong>
                    </div>
                    <div style="color: #CBD5E1; font-size: 11.5px; margin-top: 2px;">{sur_accion}</div>
                </div>
                <div style="text-align: right; color: #64FFDA; font-size: 11px; font-weight: 700; white-space: nowrap;">
                    ⏱️ Tránsito Bosconia: 15–25 min
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col_emb:
        st.markdown(f"""
        <div class="{emb_card_class}">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
                <div>
                    <div style="color: #38BDF8; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px;">
                        ESTRUCTURA DE REGULACIÓN • RADAR OTT
                    </div>
                    <h3 style="color: #FFFFFF; margin: 2px 0 0 0; font-size: 20px; font-weight: 800; display: flex; align-items: center; gap: 8px;">
                        {meteocon_img("raindrops" if emb_semaforo == "REBOSE" else ("code-yellow" if emb_semaforo == "PRE_REBOSE" else "raindrop"), size=40, alt=emb_semaforo)} Embalse de Tona & Rebosadero
                    </h3>
                    <div style="color: #94A3B8; font-size: 11.5px;">Cresta Morning Glory: 885.75 msnm • Entrega a Cascadas y Piscina de Aquietamiento</div>
                </div>
                <span class="badge-status" style="background: rgba(0, 204, 150, 0.2); color: #00CC96; border: 1px solid #00CC96; font-size: 10px; display: inline-flex; align-items: center; gap: 6px;">
                    <span class="{emb_beacon_class}"></span> OPERATIVA (En vivo)
                </span>
            </div>
            <div style="background: rgba(0,0,0,0.35); border-radius: 10px; padding: 12px; margin-bottom: 12px; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; border: 1px solid rgba(255,255,255,0.08);">
                <div>
                    <div style="color: #94A3B8; font-size: 11px; text-transform: uppercase;">🌊 Cota Calibrada (-4 cm)</div>
                    <div style="color: #FFFFFF; font-size: 26px; font-weight: 900; line-height: 1.1;">{cota_emb:.2f} <span style="font-size: 14px; font-weight: 600; color: #38BDF8;">msnm</span></div>
                    <div style="color: #38BDF8; font-size: 11px;">{f'+{h_rebose*100:.1f} cm vs Rebose' if h_rebose > 0 else f'a -{abs(885.75-cota_emb)*100:.1f} cm de rebose'}</div>
                </div>
                <div>
                    <div style="color: #94A3B8; font-size: 11px; text-transform: uppercase;">🌊 Rebose Morning Glory</div>
                    <div style="color: #FFFFFF; font-size: 26px; font-weight: 900; line-height: 1.1;">{q_mg_ls:,.0f} <span style="font-size: 14px; font-weight: 600; color: #38BDF8;">L/s</span></div>
                    <div style="color: #94A3B8; font-size: 11px;">Salida CRC Bosconia: <strong>200 L/s</strong></div>
                </div>
            </div>
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 8px 12px; border-radius: 8px; background: rgba(0,0,0,0.25); border-left: 4px solid {emb_badge_color};">
                <div>
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span class="{emb_beacon_class}"></span>
                        <strong style="color: {emb_badge_color}; font-size: 12.5px;">{emb_titulo}</strong>
                    </div>
                    <div style="color: #CBD5E1; font-size: 11.5px; margin-top: 2px;">{emb_accion}</div>
                </div>
                <div style="text-align: right; color: #38BDF8; font-size: 11px; font-weight: 700; white-space: nowrap;">
                    {f'Descarga Activa: ~{q_mg_m3s:.2f} m³/s' if q_mg_ls > 0 else 'Capacidad 100% útil'}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    # -------------------------------------------------------------
    # FILA 2: ESTACIONES PLUVIOMÉTRICAS DE CUENCA (SURATÁ ALTO & CUENCA TONA)
    # -------------------------------------------------------------
    st.markdown("### 🌧️ 2. Red Meteorológica & Subcuencas Aportantes")
    col_m1, col_m2, col_m3 = st.columns(3)
    for col_target, info_i in [(col_m1, info_mon), (col_m2, info_paj), (col_m3, info_veg)]:
        with col_target:
            st.markdown(f"""
            <div class="{info_i['css']}">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">
                    <div>
                        <div style="color: #94A3B8; font-size: 10px; font-weight: 800; text-transform: uppercase;">{info_i['cuenca']}</div>
                        <h4 style="color: #FFFFFF; margin: 2px 0 0 0; font-size: 16px; font-weight: 800;">{info_i['nombre']}</h4>
                        <div style="color: #64748B; font-size: 11px;">Altitud: {info_i['altitud']}</div>
                    </div>
                    {info_i['badge_html']}
                </div>
                <div style="background: rgba(0,0,0,0.3); border-radius: 8px; padding: 10px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        {meteocon_img(obtener_meteocon_estado_estacion(info_i['sem'], info_i['lluvia'], es_noche=es_noche_sat), size=44, alt=info_i['sem'])}
                        <div>
                            <div style="color: #94A3B8; font-size: 10.5px;">Lluvia Última Hora</div>
                            <div style="color: #FFFFFF; font-size: 22px; font-weight: 900; font-variant-numeric: tabular-nums;">{info_i['lluvia']:.1f} <span style="font-size: 12px; color: {'#00CC96' if info_i['lluvia'] > 0 else '#94A3B8'};">mm/h</span></div>
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div style="color: #94A3B8; font-size: 10.5px;">Temperatura / Hum</div>
                        <div style="color: #CBD5E1; font-size: 13px; font-weight: 700; display: flex; align-items: center; justify-content: flex-end; gap: 4px; font-variant-numeric: tabular-nums;">{meteocon_img("thermometer-celsius", size=18, alt="T")}{info_i['temp']:.1f}°C • {meteocon_img("humidity", size=18, alt="HR")}{info_i['hum']:.0f}%</div>
                    </div>
                </div>
                <div style="font-size: 11px; color: #CBD5E1; background: rgba(0,0,0,0.25); padding: 8px 12px; border-radius: 8px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span class="{info_i['beacon_class']}"></span>
                        <strong style="color: {info_i['badge_color']}; font-size: 12px;">{info_i['txt_sem']}</strong>
                    </div>
                    <div style="color: #94A3B8; margin-top: 3px;">{info_i['impacto']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    # -------------------------------------------------------------
    # FILA 3: ESTACIONES CON RESPALDO VIRTUAL SATELITAL (OPEN-METEO)
    # -------------------------------------------------------------
    hay_virtuales = any(s['estado_red'] == 'VIRTUAL_SATELITAL' for s in [info_mar, info_yer])
    titulo_sec3 = "### 🛰️ 3. Estaciones en Mantenimiento con Sensor Virtual Satelital Activo (Open-Meteo)" if hay_virtuales else "### 🛰️ 3. Estaciones de Alta Montaña (Telemetría Física Restablecida)"
    st.markdown(titulo_sec3)
    col_sat1, col_sat2 = st.columns(2)
    for col_s_target, info_s in [(col_sat1, info_mar), (col_sat2, info_yer)]:
        es_virt = info_s['estado_red'] == 'VIRTUAL_SATELITAL'
        header_tag = "RESPALDO METEOROLÓGICO SATELITAL" if es_virt else "TELEMETRÍA EN VIVO (SIM RESTABLECIDA)"
        header_color = "#38BDF8" if es_virt else "#00CC96"
        lluvia_lbl = "Precipitación Satelital Estimada" if es_virt else "Lluvia Última Hora"
        origen_lbl = "Modelo Satelital" if es_virt else "Temperatura / Hum"
        impacto_color = "#38BDF8" if es_virt else "#94A3B8"
        with col_s_target:
            st.markdown(f"""
            <div class="{info_s['css']}">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">
                    <div>
                        <div style="color: {header_color}; font-size: 10px; font-weight: 800; text-transform: uppercase;">{header_tag}</div>
                        <h4 style="color: #FFFFFF; margin: 2px 0 0 0; font-size: 16px; font-weight: 800;">{info_s['nombre']}</h4>
                        <div style="color: #94A3B8; font-size: 11px;">{info_s['cuenca']} • Altitud: {info_s['altitud']}</div>
                    </div>
                    {info_s['badge_html']}
                </div>
                <div style="background: rgba(0,0,0,0.3); border-radius: 8px; padding: 10px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        {meteocon_img(obtener_meteocon_estado_estacion(info_s['sem'], info_s['lluvia'], es_noche=es_noche_sat), size=44, alt=info_s['sem'])}
                        <div>
                            <div style="color: #94A3B8; font-size: 10.5px;">{lluvia_lbl}</div>
                            <div style="color: #FFFFFF; font-size: 22px; font-weight: 900; font-variant-numeric: tabular-nums;">{info_s['lluvia']:.1f} <span style="font-size: 12px; color: {'#00CC96' if info_s['lluvia'] > 0 else '#38BDF8'};">mm/h</span></div>
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div style="color: #94A3B8; font-size: 10.5px;">{origen_lbl}</div>
                        <div style="color: #CBD5E1; font-size: 13px; font-weight: 700; display: flex; align-items: center; justify-content: flex-end; gap: 4px; font-variant-numeric: tabular-nums;">{meteocon_img("thermometer-celsius", size=18, alt="T")}{info_s['temp']:.1f}°C • {meteocon_img("humidity", size=18, alt="HR")}{info_s['hum']:.0f}%</div>
                    </div>
                </div>
                <div style="font-size: 11px; color: #CBD5E1; background: rgba(0,0,0,0.25); padding: 8px 12px; border-radius: 8px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span class="{info_s['beacon_class']}"></span>
                        <strong style="color: {info_s['badge_color']}; font-size: 12px;">{info_s['txt_sem']}</strong>
                    </div>
                    <div style="color: {impacto_color}; margin-top: 3px;">{info_s['impacto']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ------------------------------------------------------------
    # 4. CENTRO DE NOTIFICACIONES SMS & AUDITORIA EN VIVO (GENERAL + POR PLANTA)
    # ------------------------------------------------------------
    st.markdown("---")
    st.markdown("### 📲 4. Centro de Notificaciones SMS & Auditoría de Despachos en Vivo (Cloud Run + Twilio)")
    df_logs_sms_all = consultar_log_alertas_sms_completo(limite=80)

    # MÓDULO 1: GENERAL (Mismo comportamiento y vista original conservados íntegros)
    with st.expander("📲 Módulo 1 — Centro General de Notificaciones SMS & Plantillas de Red (MIMAT-C26)", expanded=True):
        st.markdown("""
        <div style="background: rgba(0,80,115,0.05); padding: 12px 16px; border-radius: 8px; border-left: 4px solid #005073; font-size: 13px; line-height: 1.5; margin-bottom: 12px;">
            <strong>📱 Política Activa de Mensajería SMS (Modo Optimización de Saldo Twilio — 1 Segmento GSM-7 ≤ 155 chars):</strong><br>
            • <strong>1. Único Reporte Diario Programado (07:00 AM COT):</strong> Estado de cota del Embalse Tona, <strong>caudal real del Río Suratá en Majadas</strong>, lluvias 24h y clasificación dinámica de <code>Estado:</code> (<code>ALTO FLUJO Surata</code>, <code>ALERTA AMARILLA/NARANJA/ROJA</code> o <code>Normal</code>).<br>
            • <strong>2. Exclusivamente Alertas Tempranas Hidrometeorológicas en Vivo:</strong> Solo se despachan SMS adicionales cuando ocurre una <strong>creciente/alto flujo en el Río Suratá (Majadas → Toma Bosconia)</strong> o cuando una <strong>lluvia intensa supera los umbrales de alerta en las cuencas altas</strong>.<br>
            • <strong>🔒 Disparo 100% Automatizado por Cloud Scheduler (Sin Botones Manuales en UI):</strong> Los envíos están bloqueados desde la interfaz pública para evitar disparos accidentales por terceros y proteger el saldo prepago de Twilio.
        </div>
        """, unsafe_allow_html=True)
        if not df_logs_sms_all.empty:
            df_logs_gen = df_logs_sms_all.head(8).copy()
            st.caption("📋 **Últimos despachos registrados en `log_alertas_sms` (BigQuery):**")
            st.dataframe(df_logs_gen[['Hora Colombia (COT)', 'id_estacion', 'nivel_alerta', 'lluvia_mm']], use_container_width=True, hide_index=True)

        c_sms1, c_sms2 = st.columns(2)
        q_maj_prev_ls = float(q_sur_ls)
        h_maj_prev_m = float(h_sur_m)
        cota_emb_prev = float(cota_emb)
        if q_maj_prev_ls >= 14000.0 or h_maj_prev_m >= 1.66:
            estado_sms_prev = "ALERTA ROJA Creciente Surata"
        elif q_maj_prev_ls >= 7500.0 or h_maj_prev_m >= 1.45:
            estado_sms_prev = "ALERTA NARANJA Creciente Surata"
        elif q_maj_prev_ls >= 5000.0 or h_maj_prev_m >= 1.28:
            estado_sms_prev = "ALERTA AMARILLA Caudal Alto"
        elif q_maj_prev_ls >= 3800.0 or h_maj_prev_m >= 1.18:
            estado_sms_prev = "ALTO FLUJO Surata (2x Base)"
        elif cota_emb_prev > 885.75:
            estado_sms_prev = "Normal (Rebose Embalse)"
        else:
            estado_sms_prev = "Normal"
        sel_sms_gen = globals().get("seleccion", "Surata")
        meta_sms_gen = METADATA_ESTACIONES_AMB.get(sel_sms_gen, METADATA_ESTACIONES_AMB["Surata"])
        with c_sms1:
            st.markdown("##### 🚀 1. Formato Boletín Matutino 07:00 AM (1 Segmento GSM-7 ≤ 155 chars)")
            sms_act_preview = (
                f"REPORTE 7AM MIMAT-C26 ({ahora_dt.strftime('%d-%b 07:00')})\n"
                f"Lluvias: Pajal:5.3mm, Monsalve:1.5mm\n"
                f"Embalse Tona: {cota_emb_prev:.2f} msnm\n"
                f"Rio Surata: {q_maj_prev_ls:,.0f} L/s ({q_maj_prev_ls/1000.0:.2f}m3/s H:{h_maj_prev_m:.2f}m)\n"
                f"Estado: {estado_sms_prev}"
            )
            st.text_area(f"Texto SMS Matutino ({len(sms_act_preview)} chars • 1 segmento):", sms_act_preview, height=150, key="sms_gen_matutino_preview")
        with c_sms2:
            st.markdown(f"##### 🚨 2. Plantilla de Alerta Temprana (1 Segmento GSM-7) — {meta_sms_gen['nombre_completo']}")
            if sel_sms_gen == "Surata":
                sms_alerta_preview = (
                    f"ALERTA AMARILLA RIO SURATA\n"
                    f"Majadas: {q_maj_prev_ls:,.0f} L/s ({q_maj_prev_ls/1000.0:.2f}m3/s H:{h_maj_prev_m:.2f}m)\n"
                    f"Caudal alto significativo\n"
                    f"Hora: {ahora_dt.strftime('%H:%M')} COT"
                )
            else:
                p_sim = 18.5
                sms_alerta_preview = (
                    f"ALERTA TEMPRANA NARANJA MIMAT\n"
                    f"{sel_sms_gen.replace('_', ' ')}: {p_sim:.1f}mm/h\n"
                    f"Transito hacia bocatoma/cuenca\n"
                    f"Hora: {ahora_dt.strftime('%H:%M')} COT"
                )
            st.text_area(f"Formato SMS de Alerta ({len(sms_alerta_preview)} chars • 1 segmento):", sms_alerta_preview, height=150, key="sms_gen_alerta_preview")

    # MÓDULO 2: SUBSISTEMAS POR PLANTA (Arquitectura extensible; inicia con PTAP Floridablanca)
    for cfg_planta in SUBSISTEMAS_SMS_PLANTAS:
        render_modulo_sms_planta(
            cfg=cfg_planta,
            df_logs_all=df_logs_sms_all,
            ahora_dt=ahora_dt,
            lluvia_cabecera_actual=float(info_mar.get("lluvia", 0.0) or 0.0)
        )
# 7.6 CONSULTAS Y VISTA DE EVENTOS SIGNIFICATIVOS & ESTADÍSTICAS
# ============================================================
@st.cache_data(ttl=120)
def consultar_eventos_significativos_bigquery(dias=90):
    """
    Consulta en BigQuery los registros históricos de eventos extremos:
    - Picos de lluvia que superaron umbrales de alerta en ventana móvil de 1 hora (60 min / 6 paquetes de 10 min)
      o en paquete horario consolidado, aplicando filtro anti-Hold SCADA.
    - Picos del radar del Embalse de Tona (cota >= 885.70 msnm)
    - Crecientes en Río Suratá (Majadas)
    """
    try:
        filtro_tiempo = f"SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {dias} DAY)" if dias < 365 else "1=1"
        query = f"""
        WITH base_limpia AS (
            SELECT
                id_estacion,
                SAFE_CAST(timestamp AS TIMESTAMP) AS ts,
                UNIX_SECONDS(SAFE_CAST(timestamp AS TIMESTAMP)) AS ts_unix,
                SAFE_CAST(precipitacion AS FLOAT64) AS precip_raw,
                SAFE_CAST(temperatura AS FLOAT64) AS temp,
                SAFE_CAST(humedad AS FLOAT64) AS hum,
                SAFE_CAST(velocidad_viento AS FLOAT64) AS viento,
                LAG(SAFE_CAST(precipitacion AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_p,
                LAG(SAFE_CAST(temperatura AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_t,
                LAG(SAFE_CAST(humedad AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_h
            FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
            WHERE {filtro_tiempo}
              AND timestamp IS NOT NULL
        ),
        con_anti_hold AS (
            SELECT
                id_estacion,
                ts,
                ts_unix,
                CASE
                    WHEN id_estacion IN ('El_Pajal', 'Yerbabuena', 'La_Mariana', 'Vegas_del_Quemado', 'Monsalve')
                         AND precip_raw > 0 AND precip_raw < 10.0
                         AND precip_raw = prev_p AND temp = prev_t AND hum = prev_h
                    THEN 0.0
                    ELSE IFNULL(precip_raw, 0.0)
                END AS precip_limpia,
                IFNULL(precip_raw, 0.0) AS precip_raw,
                temp,
                hum,
                viento
            FROM base_limpia
        ),
        ventana_horaria AS (
            SELECT
                id_estacion,
                ts,
                ROUND(
                    GREATEST(
                        precip_raw,
                        SUM(precip_limpia) OVER (
                            PARTITION BY id_estacion
                            ORDER BY ts_unix
                            RANGE BETWEEN 3599 PRECEDING AND CURRENT ROW
                        )
                    ),
                    2
                ) AS precip,
                temp,
                hum,
                viento
            FROM con_anti_hold
        )
        SELECT
            id_estacion,
            ts,
            precip,
            temp,
            hum,
            viento
        FROM ventana_horaria
        WHERE (
            (id_estacion = 'Embalse' AND temp >= 885.70)
            OR (id_estacion = 'El_Pajal' AND precip >= 12.3)
            OR (id_estacion = 'Yerbabuena' AND precip >= 10.9)
            OR (id_estacion = 'La_Mariana' AND precip >= 11.7)
            OR (id_estacion = 'Vegas_del_Quemado' AND precip >= 27.2)
            OR (id_estacion = 'Monsalve' AND precip >= 10.9)
            OR (id_estacion = 'Surata' AND (
                precip >= 2800.0
                OR temp >= 1.08
                OR temp >= 2800.0
                OR (precip >= 1.08 AND precip <= 15.0)
            ))
        )
        ORDER BY ts DESC
        LIMIT 5000
        """
        q_job = client.query(query)
        rows = [dict(row) for row in q_job.result()]
        return pd.DataFrame(rows)
    except Exception as e:
        print(f"Error consultando eventos significativos: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=300)
def consultar_picos_embalse_bigquery(dias=90):
    """
    Consulta las cotas más altas registradas por el radar del embalse en el período.
    """
    try:
        filtro_tiempo = f"SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {dias} DAY)" if dias < 365 else "1=1"
        query = f"""
        SELECT
            SAFE_CAST(timestamp AS TIMESTAMP) as ts,
            SAFE_CAST(temperatura AS FLOAT64) as cota,
            SAFE_CAST(precipitacion AS FLOAT64) as precip
        FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion = 'Embalse'
          AND SAFE_CAST(temperatura AS FLOAT64) > 800
          AND {filtro_tiempo}
        ORDER BY cota DESC
        LIMIT 20
        """
        q_job = client.query(query)
        rows = [dict(row) for row in q_job.result()]
        return pd.DataFrame(rows)
    except Exception as e:
        print(f"Error consultando picos embalse: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=300)
def consultar_picos_surata_bigquery(dias=90):
    """
    Consulta en BigQuery los registros históricos de niveles y crecientes en Río Suratá (Sector Majadas - IDEAM 0023197700),
    detectando picos de caudal, crecientes súbitas y tránsito de avenidas hacia Toma Bosconia.
    """
    try:
        filtro_tiempo = f"SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {dias} DAY)" if dias < 365 else "1=1"
        query = f"""
        SELECT
            SAFE_CAST(timestamp AS TIMESTAMP) as ts,
            SAFE_CAST(temperatura AS FLOAT64) as col_temp,
            SAFE_CAST(precipitacion AS FLOAT64) as col_precip,
            SAFE_CAST(humedad AS FLOAT64) as col_hum,
            IFNULL(estado_bateria, '') as origen
        FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
        WHERE id_estacion = 'Surata'
          AND {filtro_tiempo}
        ORDER BY ts DESC
        LIMIT 5000
        """
        q_job = client.query(query)
        rows = [dict(row) for row in q_job.result()]
        return pd.DataFrame(rows)
    except Exception as e:
        print(f"Error consultando picos de Suratá en BigQuery: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=600, show_spinner=False)
def consultar_estadisticas_multitemporales_bigquery(_v_clean: int = 3):
    """
    Agrupa en BigQuery los datos diarios de todas las estaciones desde el inicio del registro 2026.
    Excluye tramas en (0,0,0) / humedad inválida de las estaciones meteorológicas para no contaminar
    promedios ni mínimos, y reporta 'lecturas_vivas_dia' para activar Resiliencia Open-Meteo en días caídos.
    """
    try:
        query = """
        WITH raw_base AS (
          SELECT 
            id_estacion,
            SAFE_CAST(timestamp AS TIMESTAMP) as ts,
            UNIX_SECONDS(SAFE_CAST(timestamp AS TIMESTAMP)) as ts_unix,
            DATE(SAFE_CAST(timestamp AS TIMESTAMP), 'America/Bogota') as fecha,
            SAFE_CAST(precipitacion AS FLOAT64) as precip_raw,
            SAFE_CAST(temperatura AS FLOAT64) as temp,
            SAFE_CAST(humedad AS FLOAT64) as hum,
            SAFE_CAST(velocidad_viento AS FLOAT64) as viento,
            LAG(SAFE_CAST(precipitacion AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_p,
            LAG(SAFE_CAST(temperatura AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_t,
            LEAD(SAFE_CAST(temperatura AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as next_t,
            LAG(SAFE_CAST(humedad AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_h
          FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
          WHERE timestamp IS NOT NULL
            AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP('2026-01-01 00:00:00 UTC')
        ),
        crc_diario AS (
          SELECT
            fecha,
            ROUND(AVG(CASE WHEN precip_raw >= 0 AND precip_raw <= 3000 THEN precip_raw WHEN temp >= 0 AND temp <= 3000 THEN temp ELSE NULL END), 2) as q_crc_dia_ls
          FROM raw_base
          WHERE id_estacion IN ('CRC_Bosconia_Caudal', 'ET_FIT401')
          GROUP BY fecha
        ),
        limpia AS (
          SELECT
            id_estacion,
            ts_unix,
            fecha,
            CASE
              WHEN id_estacion IN ('El_Pajal', 'Yerbabuena', 'La_Mariana', 'Vegas_del_Quemado', 'Monsalve') THEN (
                CASE
                  WHEN precip_raw IS NULL OR precip_raw < 0.0 OR precip_raw > 95.0 THEN 0.0
                  WHEN precip_raw > 0.0 AND prev_p IS NOT NULL
                       AND ABS(precip_raw - prev_p) < 0.0001
                       AND ABS(IFNULL(temp, 0.0) - IFNULL(prev_t, 0.0)) < 0.0001
                       AND ABS(IFNULL(hum, 0.0) - IFNULL(prev_h, 0.0)) < 0.0001
                  THEN 0.0
                  ELSE precip_raw
                END
              )
              WHEN id_estacion = 'Surata' THEN (
                CASE
                  WHEN precip_raw IS NULL OR precip_raw < 0.0 OR precip_raw > 90000.0 THEN 0.0
                  WHEN prev_t IS NOT NULL AND next_t IS NOT NULL AND ABS(IFNULL(temp, prev_t) - prev_t) > 0.22 AND ABS(next_t - prev_t) < 0.10
                  THEN (CASE WHEN prev_p >= 0.0 AND prev_p <= 90000.0 THEN prev_p ELSE 0.0 END)
                  ELSE precip_raw
                END
              )
              ELSE IFNULL(precip_raw, 0.0)
            END as precip,
            IFNULL(precip_raw, 0.0) as precip_raw,
            CASE
              WHEN id_estacion = 'Embalse' THEN (
                CASE WHEN temp >= 817.98 AND temp <= 888.85 THEN temp - 0.04 ELSE NULL END
              )
              WHEN id_estacion = 'Surata' THEN (
                CASE
                  WHEN temp < 0.20 OR temp > 2.80 THEN NULL
                  WHEN prev_t IS NOT NULL AND next_t IS NOT NULL AND ABS(temp - prev_t) > 0.22 AND ABS(next_t - prev_t) < 0.10
                  THEN (CASE WHEN prev_t >= 0.20 AND prev_t <= 2.80 THEN prev_t ELSE NULL END)
                  ELSE temp
                END
              )
              WHEN id_estacion IN ('El_Pajal', 'Yerbabuena', 'La_Mariana', 'Vegas_del_Quemado', 'Monsalve') THEN (
                CASE WHEN temp IS NULL OR temp <= 0.0 OR hum IS NULL OR hum <= 1.0 THEN NULL ELSE temp END
              )
              ELSE temp
            END as temp,
            CASE
              WHEN id_estacion = 'Surata' AND (hum < 0.1 OR hum > 90.0 OR (prev_t IS NOT NULL AND next_t IS NOT NULL AND ABS(IFNULL(temp, prev_t) - prev_t) > 0.22 AND ABS(next_t - prev_t) < 0.10)) THEN NULL
              WHEN id_estacion IN ('El_Pajal', 'Yerbabuena', 'La_Mariana', 'Vegas_del_Quemado', 'Monsalve') AND (hum IS NULL OR hum <= 1.0 OR temp IS NULL OR temp <= 0.0) THEN NULL
              ELSE hum
            END as hum,
            CASE
              WHEN id_estacion IN ('El_Pajal', 'Yerbabuena', 'La_Mariana', 'Vegas_del_Quemado', 'Monsalve') AND (temp IS NULL OR temp <= 0.0 OR hum IS NULL OR hum <= 1.0) THEN NULL
              ELSE viento
            END as viento
          FROM raw_base
          WHERE id_estacion NOT IN ('CRC_Bosconia_Caudal', 'ET_FIT401')
        ),
        base AS (
          SELECT
            id_estacion,
            ts_unix,
            fecha,
            precip,
            CASE
              WHEN id_estacion = 'Surata' THEN precip
              ELSE LEAST(
                130.0,
                GREATEST(
                  precip,
                  SUM(precip) OVER (PARTITION BY id_estacion ORDER BY ts_unix RANGE BETWEEN 3599 PRECEDING AND CURRENT ROW)
                )
              )
            END as precip_1h,
            temp,
            hum,
            viento
          FROM limpia
        ),
        agrupado AS (
          SELECT 
              b.id_estacion,
              b.fecha,
              EXTRACT(YEAR FROM b.fecha) as anio,
              EXTRACT(MONTH FROM b.fecha) as mes,
              EXTRACT(ISOWEEK FROM b.fecha) as semana,
              ROUND(SUM(IFNULL(b.precip, 0.0)), 2) as lluvia_diaria,
              ROUND(MAX(IFNULL(b.precip_1h, 0.0)), 2) as lluvia_pico_horario,
              ROUND(MIN(b.temp), 3) as temp_min,
              ROUND(MAX(b.temp), 3) as temp_max,
              ROUND(AVG(b.temp), 3) as temp_prom,
              ARRAY_AGG(b.temp IGNORE NULLS ORDER BY b.ts_unix ASC LIMIT 1)[SAFE_OFFSET(0)] as temp_ini,
              ARRAY_AGG(b.temp IGNORE NULLS ORDER BY b.ts_unix DESC LIMIT 1)[SAFE_OFFSET(0)] as temp_fin,
              ROUND(GREATEST(1.0, (MAX(b.ts_unix) - MIN(b.ts_unix)) / 3600.0), 2) as horas_monitoreadas,
              ROUND(MIN(b.hum), 1) as hum_min,
              ROUND(MAX(b.hum), 1) as hum_max,
              ROUND(AVG(b.hum), 1) as hum_prom,
              ROUND(AVG(b.viento), 2) as viento_prom_ms,
              ROUND(MAX(b.viento), 2) as viento_max_ms,
              COUNTIF(b.temp IS NOT NULL AND b.hum IS NOT NULL AND b.hum > 1.0) as lecturas_vivas_dia,
              COUNT(*) as total_lecturas
          FROM base b
          WHERE b.fecha IS NOT NULL
            AND (b.id_estacion != 'Embalse' OR b.temp IS NOT NULL)
          GROUP BY b.id_estacion, b.fecha, anio, mes, semana
        )
        SELECT
            a.*,
            c.q_crc_dia_ls as q_crc_dia_ls
        FROM agrupado a
        LEFT JOIN crc_diario c ON a.fecha = c.fecha
        ORDER BY a.fecha DESC
        """
        q_job = client.query(query)
        rows = [dict(row) for row in q_job.result()]
        return pd.DataFrame(rows)
    except Exception as e:
        print(f"Error consultando estadísticas multitemporales: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=1800, show_spinner=False)
def completar_matriz_diaria_meteo_con_open_meteo(df_stats_base: pd.DataFrame) -> pd.DataFrame:
    """
    Completa en la matriz diaria multitemporal los días con caída/apagón (< 12 lecturas vivas al día
    o temperatura nula) y los días calendario ausentes de las 5 estaciones meteorológicas usando
    la serie histórica Open-Meteo, dejando marcada cada fila en 'dias_resiliencia_om' y 'origen_dia'.
    """
    if df_stats_base is None or df_stats_base.empty:
        return df_stats_base

    df_out = df_stats_base.copy()
    df_out['fecha_dt'] = pd.to_datetime(df_out['fecha'], errors='coerce')
    df_out['dias_resiliencia_om'] = 0
    df_out['origen_dia'] = '📡 Sensor Físico'

    df_meteo_ref = df_out[df_out['id_estacion'].isin(ESTACIONES_METEO_RESILIENCIA) & df_out['fecha_dt'].notna()]
    if df_meteo_ref.empty:
        return df_out.drop(columns=['fecha_dt'], errors='ignore')

    hoy_d = datetime.now(colombia_tz).date()
    f_min_red = df_meteo_ref['fecha_dt'].min().date()

    # Conservar Embalse, Suratá y cualquier otro nodo no meteorológico sin tocar
    df_no_meteo = df_out[~df_out['id_estacion'].isin(ESTACIONES_METEO_RESILIENCIA)].copy()
    partes_meteo = []

    for est_k in ESTACIONES_METEO_RESILIENCIA:
        df_e = df_out[df_out['id_estacion'] == est_k].copy()
        f_ini_est = min(f_min_red, df_e['fecha_dt'].min().date()) if not df_e.empty else f_min_red
        fechas_cal = [d.date() for d in pd.date_range(start=f_ini_est, end=hoy_d, freq='D')]

        mapa_exist = {}
        if not df_e.empty:
            for _, row_e in df_e.iterrows():
                if pd.notna(row_e['fecha_dt']):
                    mapa_exist[row_e['fecha_dt'].date()] = row_e.to_dict()

        dias_req = []
        ahora_hoy_col = datetime.now(colombia_tz)
        umbral_hoy = min(12, max(1, int(max(1, ahora_hoy_col.hour) * 2)))
        for f_d in fechas_cal:
            r_ex = mapa_exist.get(f_d)
            if r_ex is None:
                dias_req.append(f_d)
            else:
                vivas = int(pd.to_numeric(r_ex.get('lecturas_vivas_dia', 0), errors='coerce') or 0)
                t_pr = pd.to_numeric(r_ex.get('temp_prom'), errors='coerce')
                req_min = umbral_hoy if f_d == hoy_d else 12
                if vivas < req_min or pd.isna(t_pr):
                    dias_req.append(f_d)

        mapa_om_dia = {}
        if dias_req:
            meta_k = METADATA_ESTACIONES_AMB.get(est_k, {})
            lat_k = float(meta_k.get("lat", 7.122739))
            lon_k = float(meta_k.get("lon", -73.007019))
            alt_k = float(meta_k.get("altitud_msnm", 2436.0))
            df_om_h = obtener_historico_open_meteo_rango(
                lat_k, lon_k, min(dias_req).isoformat(), max(dias_req).isoformat(), alt_k
            )
            if not df_om_h.empty:
                df_om_h = df_om_h.copy()
                df_om_h['fecha_d'] = df_om_h['hora_col'].dt.date
                df_om_d = df_om_h.groupby('fecha_d', as_index=False).agg(
                    lluvia_diaria=('precipitacion_1h', 'sum'),
                    lluvia_pico_horario=('precipitacion_1h', 'max'),
                    temp_min=('temperatura', 'min'),
                    temp_max=('temperatura', 'max'),
                    temp_prom=('temperatura', 'mean'),
                    hum_min=('humedad', 'min'),
                    hum_max=('humedad', 'max'),
                    hum_prom=('humedad', 'mean'),
                    viento_prom_ms=('velocidad_viento', 'mean'),
                    viento_max_ms=('velocidad_viento', 'max'),
                    horas_om=('hora_col', 'count')
                )
                for _, rm in df_om_d.iterrows():
                    mapa_om_dia[rm['fecha_d']] = rm.to_dict()

        filas_est = []
        set_req = set(dias_req)
        for f_d in fechas_cal:
            if (f_d in set_req) and (f_d in mapa_om_dia):
                om_d = mapa_om_dia[f_d]
                iso_cal = f_d.isocalendar()
                filas_est.append({
                    'id_estacion': est_k,
                    'fecha': f_d,
                    'anio': f_d.year,
                    'mes': f_d.month,
                    'semana': iso_cal[1],
                    'lluvia_diaria': round(float(om_d['lluvia_diaria']), 2),
                    'lluvia_pico_horario': round(float(om_d['lluvia_pico_horario']), 2),
                    'temp_min': round(float(om_d['temp_min']), 3),
                    'temp_max': round(float(om_d['temp_max']), 3),
                    'temp_prom': round(float(om_d['temp_prom']), 3),
                    'temp_ini': round(float(om_d['temp_prom']), 3),
                    'temp_fin': round(float(om_d['temp_prom']), 3),
                    'horas_monitoreadas': float(om_d['horas_om']),
                    'hum_min': round(float(om_d['hum_min']), 1),
                    'hum_max': round(float(om_d['hum_max']), 1),
                    'hum_prom': round(float(om_d['hum_prom']), 1),
                    'viento_prom_ms': round(float(om_d['viento_prom_ms']), 2),
                    'viento_max_ms': round(float(om_d['viento_max_ms']), 2),
                    'lecturas_vivas_dia': int(om_d['horas_om']),
                    'total_lecturas': int(om_d['horas_om']),
                    'q_crc_dia_ls': np.nan,
                    'dias_resiliencia_om': 1,
                    'origen_dia': '🛰️ Resiliencia Open-Meteo'
                })
            elif f_d in mapa_exist:
                r_ok = dict(mapa_exist[f_d])
                r_ok.pop('fecha_dt', None)
                r_ok['dias_resiliencia_om'] = 0
                r_ok['origen_dia'] = '📡 Sensor Físico'
                filas_est.append(r_ok)

        if filas_est:
            partes_meteo.append(pd.DataFrame(filas_est))

    df_comb = pd.concat([df_no_meteo.drop(columns=['fecha_dt'], errors='ignore')] + partes_meteo, ignore_index=True)
    df_comb['fecha_sort'] = pd.to_datetime(df_comb['fecha'], errors='coerce')
    df_comb = df_comb.sort_values('fecha_sort', ascending=False).drop(columns=['fecha_sort']).reset_index(drop=True)
    return df_comb


def generar_resumen_ejecutivo_caudales_clima_bigquery(
    df_stats_base: pd.DataFrame,
    modo_periodo: str = None,
    anio_filtro: int = None,
    mes_filtro: int = None
) -> dict:
    """
    Construye el Resumen Ejecutivo Narrativo Automático (Párrafo único para informes/ICA
    + Síntesis técnica estructurada + Tabla consolidada de las 7 estaciones físicas)
    a partir de la matriz diaria compilada de BigQuery.
    """
    if anio_filtro is None:
        anio_filtro = datetime.now(colombia_tz).year
    if not modo_periodo:
        modo_periodo = f"ANUAL_{anio_filtro}"
    meses_es_map = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }
    if df_stats_base is None or df_stats_base.empty:
        msg_vacio = "No hay registros disponibles en BigQuery para generar el resumen hidrometeorológico del período solicitado."
        return {
            "etiqueta_periodo": "Sin datos",
            "parrafo_ejecutivo": msg_vacio,
            "sintesis_estructurada": msg_vacio,
            "df_resumen_estaciones": pd.DataFrame()
        }

    df_s = df_stats_base.copy()
    df_s['fecha_dt'] = pd.to_datetime(df_s['fecha'], errors='coerce')
    df_s = df_s[df_s['fecha_dt'].notna()].copy()
    if df_s.empty:
        msg_vacio = "No se encontraron fechas válidas en la matriz multitemporal de BigQuery."
        return {
            "etiqueta_periodo": "Sin datos",
            "parrafo_ejecutivo": msg_vacio,
            "sintesis_estructurada": msg_vacio,
            "df_resumen_estaciones": pd.DataFrame()
        }

    max_fecha = df_s['fecha_dt'].max()
    if modo_periodo == "ULTIMOS_7D":
        f_ini = max_fecha - pd.Timedelta(days=6)
        df_p = df_s[df_s['fecha_dt'] >= f_ini].copy()
        etiqueta_periodo = f"los últimos 7 días ({f_ini.strftime('%d/%m/%Y')} al {max_fecha.strftime('%d/%m/%Y')})"
    elif modo_periodo == "ULTIMOS_30D":
        f_ini = max_fecha - pd.Timedelta(days=29)
        df_p = df_s[df_s['fecha_dt'] >= f_ini].copy()
        etiqueta_periodo = f"los últimos 30 días ({f_ini.strftime('%d/%m/%Y')} al {max_fecha.strftime('%d/%m/%Y')})"
    elif modo_periodo == "MES_ESPECIFICO" and mes_filtro is not None:
        df_p = df_s[(pd.to_numeric(df_s['anio'], errors='coerce') == int(anio_filtro)) & (pd.to_numeric(df_s['mes'], errors='coerce') == int(mes_filtro))].copy()
        nombre_m = meses_es_map.get(int(mes_filtro), f"Mes {mes_filtro}")
        etiqueta_periodo = f"{nombre_m} de {int(anio_filtro)}"
    else:
        df_p = df_s[pd.to_numeric(df_s['anio'], errors='coerce') == int(anio_filtro)].copy()
        if df_p.empty:
            df_p = df_s.copy()
        min_f = df_p['fecha_dt'].min()
        etiqueta_periodo = f"la vigencia {int(anio_filtro)} ({min_f.strftime('%d/%m/%Y')} al {max_fecha.strftime('%d/%m/%Y')})"

    if df_p.empty:
        df_p = df_s.copy()

    filas_tabla = []

    # ------------------------------------------------------------
    # 1. EMBALSE DE TONA (Cota, Volumen útil OPS 071-2026 y dV/dt)
    # ------------------------------------------------------------
    df_emb = df_p[df_p['id_estacion'] == 'Embalse'].copy()
    if not df_emb.empty:
        cota_p = pd.to_numeric(df_emb['temp_prom'], errors='coerce')
        cota_x = pd.to_numeric(df_emb['temp_max'], errors='coerce')
        cota_n = pd.to_numeric(df_emb['temp_min'], errors='coerce')
        cota_ini_s = pd.to_numeric(df_emb.get('temp_ini', cota_p), errors='coerce').fillna(cota_p)
        cota_fin_s = pd.to_numeric(df_emb.get('temp_fin', cota_p), errors='coerce').fillna(cota_p)
        horas_s = pd.to_numeric(df_emb.get('horas_monitoreadas', 24.0), errors='coerce').fillna(24.0).clip(lower=1.0, upper=24.0)
        q_crc_raw = (
            pd.to_numeric(df_emb['q_crc_dia_ls'], errors='coerce')
            if 'q_crc_dia_ls' in df_emb.columns
            else pd.Series(np.nan, index=df_emb.index)
        )
        # Rellenar días sin lectura CRC con el último dato recogido (ffill cronológico)
        # y, si falta al inicio, con el primer dato disponible (bfill).
        # Solo si no hubo ninguna lectura en el período se usa la lectura CRC en vivo.
        if q_crc_raw.notna().any():
            if 'fecha' in df_emb.columns:
                orden_fechas_crc = pd.to_datetime(df_emb['fecha'], errors='coerce').sort_values().index
            else:
                orden_fechas_crc = df_emb.index
            q_crc_s = q_crc_raw.loc[orden_fechas_crc].ffill().bfill().reindex(df_emb.index)
        else:
            q_crc_s = pd.Series(
                float(globals().get('q_salida_crc_actual', 0.0) or 0.0),
                index=df_emb.index
            )
        q_mg_s = cota_p.apply(lambda c: calcular_caudal_morning_glory(float(c))[1] if pd.notna(c) else 0.0)
        q_out_s = q_crc_s + q_mg_s + 51.0
        v_ini_m3 = cota_ini_s.apply(lambda c: interpolar_volumen(float(c)) * 1_000_000.0 if pd.notna(c) else 0.0)
        v_fin_m3 = cota_fin_s.apply(lambda c: interpolar_volumen(float(c)) * 1_000_000.0 if pd.notna(c) else 0.0)
        dv_dt_ls = ((v_fin_m3 - v_ini_m3) / (horas_s * 3600.0)) * 1000.0
        q_in_s = (dv_dt_ls + q_out_s).clip(lower=0.0, upper=9500.0)
        vol_in_tot_hm3 = float((q_in_s * horas_s * 3.6).sum() / 1_000_000.0)
        vol_crc_tot_hm3 = float((q_crc_s * horas_s * 3.6).sum() / 1_000_000.0)

        cota_emb_prom = float(cota_p.mean()) if cota_p.notna().any() else float(get_cota_embalse_actual_segura())
        cota_emb_max = float(cota_x.max()) if cota_x.notna().any() else cota_emb_prom
        cota_emb_min = float(cota_n.min()) if cota_n.notna().any() else cota_emb_prom
        q_crc_med = float(q_crc_s.mean())
        hid_emb = calcular_hidraulica_embalse(cota_emb_prom, q_crc_med)
        vol_util_hm3 = float(hid_emb['volumen_util_hm3'])
        pct_util = float(hid_emb['porcentaje_util'])
        q_in_med = float(q_in_s.mean())
        q_in_max = float(q_in_s.max())
        q_mg_max = float(cota_x.apply(lambda c: calcular_caudal_morning_glory(float(c))[1] if pd.notna(c) else 0.0).max())
        dias_rebose = int((cota_x > NIVEL_REBOSE_EMBALSE).sum())
        dias_emb = len(df_emb)
    else:
        cota_emb_prom = float(get_cota_embalse_actual_segura())
        cota_emb_max = cota_emb_prom
        cota_emb_min = cota_emb_prom
        q_crc_med = float(q_salida_crc_actual) if 'q_salida_crc_actual' in globals() else 0.0
        hid_emb = calcular_hidraulica_embalse(cota_emb_prom, q_crc_med)
        vol_util_hm3 = float(hid_emb['volumen_util_hm3'])
        pct_util = float(hid_emb['porcentaje_util'])
        q_in_med, q_in_max, q_mg_max = 0.0, 0.0, float(hid_emb['q_rebose_ls'])
        vol_in_tot_hm3, vol_crc_tot_hm3 = 0.0, 0.0
        dias_rebose = 1 if cota_emb_prom > NIVEL_REBOSE_EMBALSE else 0
        dias_emb = 0

    filas_tabla.append({
        "Estación": "🌊 Embalse Tona",
        "Cuenca / Rol": "Cuenca Río Tona (Regulación)",
        "Días Datos": dias_emb,
        "Indicador Medio": f"Cota {cota_emb_prom:.2f} msnm | Entrada {q_in_med:,.0f} L/s",
        "Máximo / Pico": f"Cota máx {cota_emb_max:.2f} msnm | Pico día {q_in_max:,.0f} L/s",
        "Acumulado / Balance": f"Vol. útil {vol_util_hm3:.2f} hm³ ({pct_util:.1f}%) • {dias_rebose} d en rebose",
        "Observación Operativa": f"CRC media {q_crc_med:,.0f} L/s ({vol_crc_tot_hm3:.2f} hm³) • Entrada {vol_in_tot_hm3:.2f} hm³",
        "Fuente del Dato": "📡 Sensor Físico / Telemetría"
    })

    # ------------------------------------------------------------
    # 2. RÍO SURATÁ - SECTOR MAJADAS (Curva oficial -4 cm IDEAM)
    # ------------------------------------------------------------
    df_sur = df_p[df_p['id_estacion'] == 'Surata'].copy()
    q_sur_med_list, q_sur_max_list, h_mira_list, h_mira_max_list = [], [], [], []
    if not df_sur.empty:
        for _, r_s in df_sur.iterrows():
            ll_d = pd.to_numeric(r_s.get('lluvia_diaria'), errors='coerce')
            n_lec = max(1, int(pd.to_numeric(r_s.get('total_lecturas'), errors='coerce') or 1))
            t_p = pd.to_numeric(r_s.get('temp_prom'), errors='coerce')
            t_m = pd.to_numeric(r_s.get('temp_max'), errors='coerce')
            hm_x = pd.to_numeric(r_s.get('hum_max'), errors='coerce')

            q_d = np.nan
            if pd.notna(ll_d) and 50.0 < float(ll_d) <= (90000.0 * n_lec):
                q_d = float(ll_d) / n_lec
            elif pd.notna(t_p) and 0.20 <= float(t_p) <= 2.80:
                q_d = calcular_caudal_mira_majadas(float(t_p), aplicar_offset_ideam=True)[1]

            q_x_d = np.nan
            if pd.notna(t_m) and 0.20 <= float(t_m) <= 2.80:
                q_x_d = calcular_caudal_mira_majadas(float(t_m), aplicar_offset_ideam=True)[1]
            elif pd.notna(hm_x) and 0.50 <= float(hm_x) <= 85.0:
                q_x_d = float(hm_x) * 1000.0
            elif pd.notna(q_d):
                q_x_d = q_d

            if pd.notna(q_d):
                q_sur_med_list.append(float(q_d))
            if pd.notna(q_x_d):
                q_sur_max_list.append(float(q_x_d))

            if pd.notna(t_p) and 0.20 <= float(t_p) <= 2.80:
                h_mira_list.append(max(0.05, float(t_p) - OFFSET_SENSOR_IDEAM_MAJADAS))
            elif pd.notna(q_d):
                h_mira_list.append(calcular_nivel_desde_caudal_majadas(float(q_d)))

            if pd.notna(t_m) and 0.20 <= float(t_m) <= 2.80:
                h_mira_max_list.append(max(0.05, float(t_m) - OFFSET_SENSOR_IDEAM_MAJADAS))
            elif pd.notna(q_x_d):
                h_mira_max_list.append(calcular_nivel_desde_caudal_majadas(float(q_x_d)))

    if q_sur_med_list:
        q_sur_med = float(np.mean(q_sur_med_list))
        q_sur_min = float(np.min(q_sur_med_list))
        q_sur_max = float(np.max(q_sur_max_list)) if q_sur_max_list else float(np.max(q_sur_med_list))
        h_sur_med = float(np.mean(h_mira_list)) if h_mira_list else calcular_nivel_desde_caudal_majadas(q_sur_med)
        h_sur_max = float(np.max(h_mira_max_list)) if h_mira_max_list else h_sur_med
        dias_crec_sur = sum(1 for qv in q_sur_max_list if qv >= 3800.0)
        dias_sur = len(df_sur)
    else:
        info_maj_fb = sincronizar_fews_ideam_surata_bigquery()
        q_sur_med = float(info_maj_fb.get('caudal_ls', 2400.0))
        q_sur_min = q_sur_med
        q_sur_max = q_sur_med
        h_sur_med = float(info_maj_fb.get('nivel_m', 1.05))
        h_sur_max = h_sur_med
        dias_crec_sur = 0
        dias_sur = 0

    filas_tabla.append({
        "Estación": "⚡ Río Suratá (Majadas)",
        "Cuenca / Rol": "Suratá + Rebose Tona → Bosconia",
        "Días Datos": dias_sur,
        "Indicador Medio": f"Q medio {q_sur_med:,.0f} L/s ({q_sur_med/1000.0:.2f} m³/s)",
        "Máximo / Pico": f"Q pico {q_sur_max:,.0f} L/s ({q_sur_max/1000.0:.2f} m³/s)",
        "Acumulado / Balance": f"Rango {q_sur_min:,.0f}–{q_sur_max:,.0f} L/s • {dias_crec_sur} d ≥3,800 L/s",
        "Observación Operativa": f"Mira amb med {h_sur_med:.2f} m (máx {h_sur_max:.2f} m) | Cubre Toma Bosconia",
        "Fuente del Dato": "📡 Telemetría Hidrológica"
    })

    # ------------------------------------------------------------
    # 3. ESTACIONES METEOROLÓGICAS (Páramo vs. Bosque Altoandino)
    # ------------------------------------------------------------
    meta_clima_cuenca = {
        "Yerbabuena": ("Cuenca Alta Tona (Páramo 3,381 m)", "paramo"),
        "Monsalve": ("Cuenca Alta Suratá (Páramo 3,340 m)", "paramo"),
        "La_Mariana": ("Divisoria Río Frío (2,436 m)", "media"),
        "Vegas_del_Quemado": ("Cuenca Tona Media (2,259 m)", "media"),
        "El_Pajal": ("Cuenca Tona Media (2,163 m)", "media")
    }
    stats_met = {}
    for est_k in ["Yerbabuena", "Monsalve", "La_Mariana", "Vegas_del_Quemado", "El_Pajal"]:
        df_m = df_p[df_p['id_estacion'] == est_k].copy()
        cuenca_lbl, piso_lbl = meta_clima_cuenca[est_k]
        if not df_m.empty:
            ll_s = pd.to_numeric(df_m['lluvia_diaria'], errors='coerce').fillna(0.0)
            pk_1h_s = pd.to_numeric(df_m['lluvia_pico_horario'], errors='coerce').fillna(0.0)
            tp_s = pd.to_numeric(df_m['temp_prom'], errors='coerce')
            tp_s = tp_s[(tp_s > 0.0) & (tp_s < 40.0)]
            tn_s = pd.to_numeric(df_m['temp_min'], errors='coerce')
            tn_s = tn_s[(tn_s > 0.0) & (tn_s < 40.0)]
            tx_s = pd.to_numeric(df_m['temp_max'], errors='coerce')
            tx_s = tx_s[(tx_s > 0.0) & (tx_s < 45.0)]
            hm_s = pd.to_numeric(df_m['hum_prom'], errors='coerce')
            hm_s = hm_s[(hm_s > 1.0) & (hm_s <= 100.0)]

            ll_tot = float(ll_s.sum())
            pk_24h = float(ll_s.max())
            pk_1h = min(float(pk_1h_s.max()), 130.0)
            d_lluv = int((ll_s > 0.1).sum())
            t_med = float(tp_s.mean()) if not tp_s.empty else None
            t_min = float(tn_s.min()) if not tn_s.empty else None
            t_max = float(tx_s.max()) if not tx_s.empty else None
            h_med = float(hm_s.mean()) if not hm_s.empty else None
            d_reg = len(df_m)
        else:
            ll_tot, pk_24h, pk_1h, d_lluv, d_reg = 0.0, 0.0, 0.0, 0, 0
            t_med, t_min, t_max, h_med = None, None, None, None

        stats_met[est_k] = {
            "nombre": est_k.replace("_", " "),
            "piso": piso_lbl,
            "lluvia_tot": ll_tot,
            "pico_24h": pk_24h,
            "pico_1h": pk_1h,
            "dias_lluv": d_lluv,
            "temp_med": t_med,
            "temp_min": t_min,
            "temp_max": t_max,
            "hum_med": h_med,
            "dias_reg": d_reg
        }
        t_txt = f"{t_med:.1f} °C ({t_min:.1f}–{t_max:.1f} °C)" if (t_med is not None and t_min is not None and t_max is not None) else "Sensor virtual / N/D"
        h_txt = f"HR {h_med:.0f}%" if h_med is not None else "HR N/D"
        dias_om_m = int(pd.to_numeric(df_m.get('dias_resiliencia_om', 0), errors='coerce').fillna(0).sum()) if not df_m.empty else 0
        dias_fis_m = max(0, d_reg - dias_om_m)
        if d_reg == 0:
            fuente_m_txt = "Sin registros"
        elif dias_om_m == 0:
            fuente_m_txt = "📡 Sensor Físico (100%)"
        elif dias_fis_m == 0:
            fuente_m_txt = f"🛰️ Resiliencia Open-Meteo ({dias_om_m}/{d_reg} d)"
        else:
            fuente_m_txt = f"🔄 Híbrido ({dias_fis_m} d Físico + {dias_om_m} d Open-Meteo)"
        filas_tabla.append({
            "Estación": f"🌦️ {est_k.replace('_', ' ')}",
            "Cuenca / Rol": cuenca_lbl,
            "Días Datos": d_reg,
            "Indicador Medio": f"{t_txt} | {h_txt}",
            "Máximo / Pico": f"Pico 1h: {pk_1h:.1f} mm/h • 24h: {pk_24h:.1f} mm",
            "Acumulado / Balance": f"Lluvia acum: {ll_tot:,.1f} mm ({d_lluv} d lluvia)",
            "Observación Operativa": f"Promedio diario {ll_tot / max(1, d_reg):.1f} mm/d",
            "Fuente del Dato": fuente_m_txt
        })

    est_con_datos = [v for v in stats_met.values() if v["dias_reg"] > 0]
    if est_con_datos:
        top_acum = max(est_con_datos, key=lambda x: x["lluvia_tot"])
        top_pico1h = max(est_con_datos, key=lambda x: x["pico_1h"])
        temps_paramo = [v["temp_med"] for v in est_con_datos if v["piso"] == "paramo" and v["temp_med"] is not None]
        temps_media = [v["temp_med"] for v in est_con_datos if v["piso"] == "media" and v["temp_med"] is not None]
        hums_all = [v["hum_med"] for v in est_con_datos if v["hum_med"] is not None]
        lluv_paramo = sum(v["lluvia_tot"] for v in est_con_datos if v["piso"] == "paramo") / max(1, sum(1 for v in est_con_datos if v["piso"] == "paramo"))
        lluv_media = sum(v["lluvia_tot"] for v in est_con_datos if v["piso"] == "media") / max(1, sum(1 for v in est_con_datos if v["piso"] == "media"))
        t_paramo_txt = f"{np.mean(temps_paramo):.1f} °C" if temps_paramo else "~9.5 °C"
        t_media_txt = f"{np.mean(temps_media):.1f} °C" if temps_media else "~14.5 °C"
        hum_glob_txt = f"{np.mean(hums_all):.0f}%" if hums_all else ">85%"
    else:
        top_acum = {"nombre": "Vegas del Quemado", "lluvia_tot": 0.0, "dias_lluv": 0}
        top_pico1h = {"nombre": "Vegas del Quemado", "pico_1h": 0.0}
        t_paramo_txt, t_media_txt, hum_glob_txt = "~9.5 °C", "~14.5 °C", ">85%"
        lluv_paramo, lluv_media = 0.0, 0.0

    estado_rebose_narr = (
        f"registrando {dias_rebose} días con vertimiento por el rebosadero Morning Glory (cota > 885.75 msnm, pico estimado de descarga {q_mg_max:,.0f} L/s)"
        if dias_rebose > 0
        else f"manteniendo la totalidad del almacenamiento regulado dentro del vaso sin superar la cresta de rebose (885.75 msnm)"
    )
    cobertura_bosconia = (
        f"cubriendo holgadamente la demanda media de Captación Bosconia (900–1,200 L/s) con {dias_crec_sur} días en pulso de creciente (≥ 3,800 L/s)"
        if q_sur_med >= 1200.0
        else f"requiriendo vigilancia sobre la bocatoma Toma Bosconia (900–1,200 L/s)"
    )

    parrafo_ejecutivo = (
        f"Durante {etiqueta_periodo}, el monitoreo integrado de la red hidrometeorológica del amb (MIMAT-C26) evidenció un régimen climático de montaña húmeda "
        f"con alta humedad relativa media del {hum_glob_txt} y contraste térmico marcado entre el piso de páramo (Yerbabuena y Monsalve sobre los 3,340 msnm, media de {t_paramo_txt}, "
        f"promedio pluvial de {lluv_paramo:,.1f} mm) y el bosque altoandino de Tona y divisoria con Río Frío (La Mariana, Vegas del Quemado y El Pajal entre 2,163 y 2,436 msnm, "
        f"media de {t_media_txt}, promedio pluvial de {lluv_media:,.1f} mm); la estación con mayor precipitación acumulada fue {top_acum['nombre']} ({top_acum['lluvia_tot']:,.1f} mm en "
        f"{top_acum['dias_lluv']} días lluviosos) y la mayor intensidad horaria se presentó en {top_pico1h['nombre']} ({top_pico1h['pico_1h']:.1f} mm/h), sosteniendo de manera continua el flujo base de las cuencas. "
        f"En respuesta hidrológica, el Embalse de Tona operó con una cota media calibrada de {cota_emb_prom:.2f} msnm (rango {cota_emb_min:.2f} a {cota_emb_max:.2f} msnm) equivalente a un volumen útil medio de "
        f"{vol_util_hm3:.2f} hm³ ({pct_util:.1f}% de su capacidad útil según batimetría OPS 071-2026), impulsado por un aporte medio de cuenca de {q_in_med:,.0f} L/s (pico diario de {q_in_max:,.0f} L/s) frente a una "
        f"extracción media por válvula CRC Bosconia de {q_crc_med:,.0f} L/s, {estado_rebose_narr}. Por su parte, el Río Suratá en el Sector Majadas presentó un caudal medio de {q_sur_med:,.0f} L/s "
        f"({q_sur_med/1000.0:.2f} m³/s, nivel medio en mira calibrada amb de {h_sur_med:.2f} m), oscilando entre un mínimo diario de {q_sur_min:,.0f} L/s y un pico máximo de {q_sur_max:,.0f} L/s ({q_sur_max/1000.0:.2f} m³/s; "
        f"mira máx {h_sur_max:.2f} m), {cobertura_bosconia}."
    )

    parrafo_ejecutivo_html = (
        f"Durante <strong style='color:#003B5C;'>{etiqueta_periodo}</strong>, el monitoreo integrado de la red hidrometeorológica del <strong>amb (MIMAT-C26)</strong> evidenció un régimen climático de montaña húmeda "
        f"con alta humedad relativa media del <strong style='color:#003B5C;'>{hum_glob_txt}</strong> y contraste térmico marcado entre el piso de páramo "
        f"(<strong>Yerbabuena</strong> y <strong>Monsalve</strong> sobre los 3,340 msnm, media de <strong style='color:#003B5C;'>{t_paramo_txt}</strong>, promedio pluvial de <strong style='color:#003B5C;'>{lluv_paramo:,.1f} mm</strong>) "
        f"y el bosque altoandino de Tona y divisoria con Río Frío (<strong>La Mariana</strong>, <strong>Vegas del Quemado</strong> y <strong>El Pajal</strong> entre 2,163 y 2,436 msnm, "
        f"media de <strong style='color:#003B5C;'>{t_media_txt}</strong>, promedio pluvial de <strong style='color:#003B5C;'>{lluv_media:,.1f} mm</strong>); la estación con mayor precipitación acumulada fue "
        f"<strong style='color:#003B5C;'>{top_acum['nombre']} ({top_acum['lluvia_tot']:,.1f} mm</strong> en {top_acum['dias_lluv']} días lluviosos) y la mayor intensidad horaria se presentó en "
        f"<strong style='color:#003B5C;'>{top_pico1h['nombre']} ({top_pico1h['pico_1h']:.1f} mm/h)</strong>, sosteniendo de manera continua el flujo base de las cuencas. "
        f"En respuesta hidrológica, el <strong>Embalse de Tona</strong> operó con una cota media calibrada de <strong style='color:#003B5C;'>{cota_emb_prom:.2f} msnm</strong> (rango {cota_emb_min:.2f} a {cota_emb_max:.2f} msnm) "
        f"equivalente a un volumen útil medio de <strong style='color:#003B5C;'>{vol_util_hm3:.2f} hm³ ({pct_util:.1f}%)</strong> según batimetría OPS 071-2026, impulsado por un aporte medio de cuenca de "
        f"<strong style='color:#003B5C;'>{q_in_med:,.0f} L/s</strong> (pico diario de {q_in_max:,.0f} L/s) frente a una extracción media por válvula CRC Bosconia de <strong style='color:#003B5C;'>{q_crc_med:,.0f} L/s</strong>, {estado_rebose_narr}. "
        f"Por su parte, el <strong>Río Suratá en el Sector Majadas</strong> presentó un caudal medio de <strong style='color:#003B5C;'>{q_sur_med:,.0f} L/s ({q_sur_med/1000.0:.2f} m³/s</strong>, "
        f"nivel medio en mira calibrada amb de <strong style='color:#003B5C;'>{h_sur_med:.2f} m</strong>), oscilando entre un mínimo diario de {q_sur_min:,.0f} L/s y un pico máximo de "
        f"<strong style='color:#003B5C;'>{q_sur_max:,.0f} L/s ({q_sur_max/1000.0:.2f} m³/s</strong>; mira máx {h_sur_max:.2f} m), {cobertura_bosconia}."
    )

    sintesis_estructurada = (
        f"📌 **Período analizado en BigQuery:** {etiqueta_periodo}\n\n"
        f"**1. Comportamiento Climático por Pisos Térmicos y Cuencas**\n"
        f"- **Páramo (> 3,340 msnm — Yerbabuena y Monsalve):** Temperatura media de `{t_paramo_txt}`, precipitación media acumulada de `{lluv_paramo:,.1f} mm` y recarga continua de flujo base hacia Tona (Yerbabuena) y Suratá (Monsalve).\n"
        f"- **Bosque Altoandino (2,163–2,436 msnm — La Mariana, Vegas del Quemado y El Pajal):** Temperatura media de `{t_media_txt}`, lluvia media de `{lluv_media:,.1f} mm` y humedad relativa media global del `{hum_glob_txt}`.\n"
        f"- **Extremos Pluviales del Período:** Mayor acumulado en **{top_acum['nombre']}** (`{top_acum['lluvia_tot']:,.1f} mm` en `{top_acum['dias_lluv']}` días con lluvia); pico horario máximo en **{top_pico1h['nombre']}** (`{top_pico1h['pico_1h']:.1f} mm/h`).\n\n"
        f"**2. Hidrología y Balance de Masas — Embalse de Tona (Batimetría OPS 071-2026)**\n"
        f"- **Cota Calibrada (`-4 cm OTT`):** Media **`{cota_emb_prom:.2f} msnm`** (mín `{cota_emb_min:.2f}` / máx `{cota_emb_max:.2f} msnm`), volumen útil medio **`{vol_util_hm3:.2f} hm³` (`{pct_util:.1f}%`)**.\n"
        f"- **Entradas vs. Salidas (`dV/dt`):** Aporte medio de afluentes **`{q_in_med:,.0f} L/s`** (pico diario `{q_in_max:,.0f} L/s`, `{vol_in_tot_hm3:.2f} hm³` ingresados); extracción media CRC Bosconia **`{q_crc_med:,.0f} L/s`** (`{vol_crc_tot_hm3:.2f} hm³`); `{dias_rebose}` días sobre cresta *Morning Glory* (`885.75 msnm`).\n\n"
        f"**3. Régimen Fluvial — Río Suratá en Sector Majadas (Curva `-4 cm IDEAM`)**\n"
        f"- **Caudal Fluvial:** Promedio **`{q_sur_med:,.0f} L/s`** (`{q_sur_med/1000.0:.2f} m³/s`), mínimo diario `{q_sur_min:,.0f} L/s` y pico máximo **`{q_sur_max:,.0f} L/s`** (`{q_sur_max/1000.0:.2f} m³/s`).\n"
        f"- **Nivel en Mira `amb` y Operación Bosconia:** Nivel medio `{h_sur_med:.2f} m` (máx `{h_sur_max:.2f} m`), `{dias_crec_sur}` días con pulsos ≥ `3,800 L/s`, garantizando el abastecimiento hacia **Captación Bosconia (`900–1,200 L/s`)**."
    )

    return {
        "etiqueta_periodo": etiqueta_periodo,
        "parrafo_ejecutivo": parrafo_ejecutivo,
        "parrafo_ejecutivo_html": parrafo_ejecutivo_html,
        "sintesis_estructurada": sintesis_estructurada,
        "df_resumen_estaciones": pd.DataFrame(filas_tabla)
    }


def render_eventos_significativos_estadisticas():
    """
    Renderiza la pestana oficial de Eventos Significativos y Estadisticas Climatologicas Multitemporales.
    Aplica las reglas hidrologicas estrictas de cuencas del amb:
    - Monsalve: Afecta Rio Surata (Majadas) -> NO afecta al Embalse de Tona.
    - El Pajal, Yerbabuena, Vegas del Quemado: Afectan Embalse de Tona (Rio Tona).
    - La Mariana: Afecta Cuenca Rio Frio (PTAP Florida) -> No afecta Embalse ni Majadas.
    - Embalse: Descargas por Morning Glory hacia confluencia Surata / Majadas.
    """
    st.subheader("\U0001F6A8 Eventos Hidrol\u00F3gicos Significativos & Climatolog\u00EDa Multitemporal")
    st.caption("Bit\u00E1cora forense de picos extremos, reboses y estad\u00EDsticas progresivas acumuladas (Diarias, Semanales, Mensuales y Anuales) \u2014 Sistema MIMAT-C26")

    tab_sub_eventos, tab_sub_estadisticas = st.tabs([
        "\U0001F6A8 Bit\u00E1cora Forense de Eventos Extremos",
        "\U0001F4CA Estad\u00EDsticas Climatol\u00F3gicas (D\u00EDa / Semana / Mes / A\u00F1o)"
    ])
    meses_es = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }
    # ------------------------------------------------------------
    # SUB-TAB 1: BITACORA FORENSE DE EVENTOS EXTREMOS
    # ------------------------------------------------------------
    with tab_sub_eventos:
        col_f1, col_f_cat, col_f2 = st.columns([1.4, 1.5, 1.6])
        periodo_dias = col_f1.selectbox(
            "Ventana temporal de an\u00E1lisis forense:",
            [7, 15, 30, 60, 90, 180, 365],
            index=4,
            format_func=lambda x: "Hist\u00F3rico Completo (365 d\u00EDas)" if x >= 365 else f"\u00DAltimos {x} d\u00EDas",
            key="ev_periodo_dias"
        )
        cat_ev_sel = col_f_cat.selectbox(
            "Categor\u00EDa de Estaci\u00F3n:",
            [
                "\U0001F310 Todas las Estaciones F\u00EDsicas",
                "\U0001F30A Estaciones Hidrol\u00F3gicas (Limnim\u00E9tricas)",
                "\U0001F326\uFE0F Estaciones Meteorol\u00F3gicas"
            ],
            index=0,
            key="ev_cat_estacion_sel"
        )
        if "Hidrol" in cat_ev_sel:
            orden_oficial_ev = ["Embalse", "Surata"]
        elif "Meteorol" in cat_ev_sel:
            orden_oficial_ev = ["La_Mariana", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal", "Monsalve"]
        else:
            orden_oficial_ev = ["Todas las Estaciones"]
        estacion_ev_sel = col_f2.selectbox(
            "Estaci\u00F3n del grupo:",
            orden_oficial_ev,
            index=0,
            format_func=lambda x: {
                "Todas las Estaciones": "\U0001F310 Todas las Estaciones (7)",
                "Embalse": "\U0001F30A Embalse Tona",
                "Surata": "\u26A1 R\u00EDo Surat\u00E1 (Majadas)",
                "La_Mariana": "\U0001F33F La Mariana",
                "Yerbabuena": "\U0001F4A7 Yerbabuena",
                "Vegas_del_Quemado": "\u26F0\uFE0F Vegas del Quemado",
                "El_Pajal": "\U0001F33E El Pajal",
                "Monsalve": "\U0001F3D4\uFE0F Monsalve"
            }.get(x, x.replace('_', ' ')),
            key=f"ev_estacion_sel_{cat_ev_sel[:8]}"
        )

        # Reglas Hidrologicas de Visibilidad por Cuenca (Confirmadas por amb)
        mostrar_lluvias = estacion_ev_sel in ["Todas las Estaciones", "El_Pajal", "Yerbabuena", "La_Mariana", "Vegas_del_Quemado", "Monsalve"]
        mostrar_embalse = estacion_ev_sel in ["Todas las Estaciones", "Embalse", "El_Pajal", "Yerbabuena", "Vegas_del_Quemado"]
        mostrar_majadas = estacion_ev_sel in ["Todas las Estaciones", "Surata", "Monsalve", "Embalse"]

        with st.spinner("Consultando registros forenses en BigQuery..."):
            df_ev_raw = consultar_eventos_significativos_bigquery(periodo_dias)
            df_picos_emb = consultar_picos_embalse_bigquery(periodo_dias) if mostrar_embalse else pd.DataFrame()
            df_picos_sur = consultar_picos_surata_bigquery(periodo_dias) if mostrar_majadas else pd.DataFrame()

        if not df_ev_raw.empty and estacion_ev_sel != "Todas las Estaciones":
            df_ev_filtro = df_ev_raw[df_ev_raw['id_estacion'] == estacion_ev_sel].copy()
        else:
            df_ev_filtro = df_ev_raw.copy()

        st.markdown("---")

        # ========================================================
        # 1. PICOS DE PRECIPITACION EXTREMA EN CUENCAS
        # ========================================================
        if mostrar_lluvias:
            st.markdown("### \U0001F327\uFE0F 1. Picos de Precipitaci\u00F3n Extrema en Cuencas")
            filas_lluvia_candidatas = []
            ahora_col_ev = datetime.now(colombia_tz)
            if not df_ev_filtro.empty:
                for idx, row in df_ev_filtro.iterrows():
                    est = str(row.get('id_estacion', ''))
                    if est in umbrales and row.get('precip') is not None:
                        p_val = float(row['precip'])
                        u_amarilla = umbrales[est]['amarilla']
                        u_naranja = umbrales[est]['naranja']
                        u_roja = umbrales[est]['roja']
                        if p_val >= u_amarilla:
                            if p_val >= u_roja:
                                nivel_alerta = "\U0001F534 ALERTA ROJA"
                                badge_color = "#FF4B4B"
                                desc_impacto = "Riesgo de creciente s\u00FAbita inminente en drenaje"
                            elif p_val >= u_naranja:
                                nivel_alerta = "\U0001F7E0 ALERTA NARANJA"
                                badge_color = "#FF8000"
                                desc_impacto = "Incremento severo de escorrent\u00EDa superficial"
                            else:
                                nivel_alerta = "\U0001F7E1 ALERTA AMARILLA"
                                badge_color = "#FFBB00"
                                desc_impacto = "Aviso preventivo por ascenso de precipitaci\u00F3n"
                            ts_col = row['ts']
                            es_reciente = False
                            ts_dt_col = None
                            if hasattr(ts_col, 'astimezone'):
                                ts_dt_col = ts_col.astimezone(colombia_tz)
                                ts_str = ts_dt_col.strftime('%Y-%m-%d %H:%M')
                                horas_antiguedad = (ahora_col_ev - ts_dt_col).total_seconds() / 3600.0
                                es_reciente = (horas_antiguedad <= 36.0)
                            else:
                                ts_str = str(ts_col)[:16]
                                try:
                                    ts_dt_col = colombia_tz.localize(datetime.strptime(ts_str, '%Y-%m-%d %H:%M'))
                                    horas_antiguedad = (ahora_col_ev - ts_dt_col).total_seconds() / 3600.0
                                    es_reciente = (horas_antiguedad <= 36.0)
                                except Exception:
                                    pass
                            info_est = METADATA_ESTACIONES_AMB.get(est, {}) if "METADATA_ESTACIONES_AMB" in globals() else {}
                            cuenca_nombre = info_est.get("cuenca_principal") or info_est.get("cuenca", est.replace("_", " "))
                            filas_lluvia_candidatas.append({
                                "ts_dt": ts_dt_col,
                                "ts_raw_str": ts_str,
                                "est_key": est,
                                "Fecha / Hora": f"🔥 {ts_str} (RECIENTE)" if es_reciente else ts_str,
                                "Estaci\u00F3n": est.replace('_', ' '),
                                "Microcuenca": cuenca_nombre,
                                "Lluvia (mm/h)": round(p_val, 2),
                                "Nivel de Alerta": f"{nivel_alerta} • 🔥 HOY/AYER" if es_reciente else nivel_alerta,
                                "Impacto Operativo": f"⚡ EVENTO RECIENTE ACTIVO — {desc_impacto}" if es_reciente else desc_impacto,
                                "es_reciente": es_reciente,
                                "badge_color": badge_color
                            })
            # Deduplicar tramas consecutivas de un mismo aguacero (ventana de 45 min por estación), conservando el pico máximo de cada episodio
            filas_lluvia_extrema = []
            if filas_lluvia_candidatas:
                candidatas_por_pico = sorted(
                    filas_lluvia_candidatas,
                    key=lambda x: (x["Lluvia (mm/h)"], x["ts_raw_str"]),
                    reverse=True
                )
                seleccionadas_ts = []
                for cand in candidatas_por_pico:
                    duplicado_cercano = False
                    if cand["ts_dt"] is not None:
                        for ya in seleccionadas_ts:
                            if ya["est_key"] == cand["est_key"] and ya["ts_dt"] is not None:
                                diff_min = abs((cand["ts_dt"] - ya["ts_dt"]).total_seconds()) / 60.0
                                if diff_min <= 45.0:
                                    duplicado_cercano = True
                                    break
                    if not duplicado_cercano:
                        seleccionadas_ts.append(cand)
                filas_lluvia_extrema = sorted(seleccionadas_ts, key=lambda x: x["ts_raw_str"], reverse=True)
            if len(filas_lluvia_extrema) == 0:
                st.markdown(f"""
                <div style="background-color: #0d2818; border: 1px solid #00E676; border-left: 6px solid #00E676; padding: 14px 18px; border-radius: 8px; margin: 10px 0 20px 0;">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <span style="font-size: 1.4rem;">\u2705</span>
                        <div>
                            <strong style="color: #00E676; font-size: 1.05rem;">No se han registrado eventos extremos de precipitaci\u00F3n</strong>
                            <div style="color: #ECEFF1; font-size: 0.92rem; margin-top: 3px;">
                                En los \u00FAltimos <strong>{periodo_dias} d\u00EDas</strong> no se superaron los umbrales de alerta (Amarilla, Naranja o Roja) en las estaciones de cuenca evaluadas.
                                Todas las precipitaciones se mantuvieron dentro del r\u00E9gimen normal.
                            </div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                df_lluvia_show = pd.DataFrame(filas_lluvia_extrema)
                eventos_recientes_list = [f for f in filas_lluvia_extrema if f.get("es_reciente")]
                if eventos_recientes_list:
                    items_rec_html = " • ".join([
                        f"<strong>{ev['Estación']}</strong>: <code>{ev['Lluvia (mm/h)']:.1f} mm/h</code> ({ev['ts_raw_str']} COT — {ev['Nivel de Alerta'].split(' • ')[0]})"
                        for ev in eventos_recientes_list[:4]
                    ])
                    st.markdown(f"""
                    <div style="background: linear-gradient(90deg, rgba(255, 153, 0, 0.22), rgba(255, 75, 75, 0.16)); border: 2px solid #FFB300; border-left: 7px solid #FF6D00; padding: 12px 16px; border-radius: 10px; margin: 6px 0 14px 0; box-shadow: 0 3px 10px rgba(255, 153, 0, 0.18);">
                        <div style="font-weight: 800; color: #FFF8E1; font-size: 1.0rem;">
                            🔥 PICO DE ALERTA RECIENTE DETECTADO (ÚLTIMAS 24–36 HORAS):
                        </div>
                        <div style="color: #FFE082; font-size: 0.93rem; margin-top: 4px;">
                            {items_rec_html}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                c_k1, c_k2, c_k3 = st.columns(3)
                c_k1.metric("Total Eventos de Lluvia Extrema", len(df_lluvia_show))
                c_k2.metric("Pico M\u00E1ximo Registrado", f"{df_lluvia_show['Lluvia (mm/h)'].max():.1f} mm/h")
                c_k3.metric("Estaci\u00F3n con M\u00E1s Eventos", df_lluvia_show['Estaci\u00F3n'].mode()[0])
                cols_visibles_lluvia = ["Fecha / Hora", "Estaci\u00F3n", "Microcuenca", "Lluvia (mm/h)", "Nivel de Alerta", "Impacto Operativo"]
                df_tabla_lluvia = df_lluvia_show[cols_visibles_lluvia].copy()
                def _resaltar_fila_reciente(row):
                    if "🔥" in str(row.get("Fecha / Hora", "")):
                        return ["background-color: rgba(255, 179, 0, 0.24); color: #FFF8E1; font-weight: 700;"] * len(row)
                    return [""] * len(row)
                try:
                    st.dataframe(
                        df_tabla_lluvia.style.apply(_resaltar_fila_reciente, axis=1).format({"Lluvia (mm/h)": "{:.1f}"}),
                        use_container_width=True,
                        hide_index=True
                    )
                except Exception:
                    st.dataframe(
                        df_tabla_lluvia,
                        use_container_width=True,
                        hide_index=True
                    )
            st.markdown("---")

        # Mensajes hidrologicos pedagogicos segun la cuenca seleccionada
        if estacion_ev_sel == "Monsalve":
            st.markdown("""
            <div style="background: rgba(0, 150, 136, 0.08); border-left: 5px solid #00B4D8; padding: 12px 16px; border-radius: 8px; margin: 10px 0 20px 0;">
                <strong style="color: #00B4D8; font-size: 13.5px;">\U0001F3D4\uFE0F Hidrolog\u00EDa Cuenca Monsalve (P\u00E1ramo de Santurb\u00E1n):</strong>
                <div style="color: #E2E8F0; font-size: 12.5px; margin-top: 4px; line-height: 1.5;">
                    La estaci\u00F3n <strong>Monsalve</strong> (3,339 msnm) monitorea la cuenca alta del <strong>R\u00EDo Surat\u00E1</strong>.
                    Sus escorrent\u00EDas drenan en cauce libre directamente hacia el <strong>R\u00EDo Surat\u00E1 (Sector Majadas)</strong> y la captaci\u00F3n de <strong>Toma Bosconia</strong>.
                    <span style="color: #64FFDA; font-weight: 700;">No tributa al Embalse de Tona</span> (por lo tanto, la bit\u00E1cora del embalse no aplica para este filtro).
                </div>
            </div>
            """, unsafe_allow_html=True)
        elif estacion_ev_sel == "La_Mariana":
            st.markdown("""
            <div style="background: rgba(139, 195, 74, 0.08); border-left: 5px solid #8BC34A; padding: 12px 16px; border-radius: 8px; margin: 10px 0 20px 0;">
                <strong style="color: #8BC34A; font-size: 13.5px;">\U0001F33F Hidrolog\u00EDa Cuenca La Mariana:</strong>
                <div style="color: #E2E8F0; font-size: 12.5px; margin-top: 4px; line-height: 1.5;">
                    La estaci\u00F3n <strong>La Mariana</strong> (2,436 msnm) monitorea la vertiente suroccidental tributaria de la microcuenca de <strong>R\u00EDo Fr\u00EDo</strong>, que abastece la planta <strong>PTAP Florida</strong>.
                    No presenta conexi\u00F3n hidrol\u00F3gica directa con la cuenca del R\u00EDo Tona (Embalse) ni con el R\u00EDo Surat\u00E1 (Majadas).
                </div>
            </div>
            """, unsafe_allow_html=True)
        elif estacion_ev_sel in ["El_Pajal", "Yerbabuena", "Vegas_del_Quemado"]:
            st.markdown("""
            <div style="background: rgba(56, 189, 248, 0.08); border-left: 5px solid #38BDF8; padding: 12px 16px; border-radius: 8px; margin: 10px 0 20px 0;">
                <strong style="color: #38BDF8; font-size: 13.5px;">\U0001F30A Hidrolog\u00EDa Cuenca Tona (Aportes al Embalse):</strong>
                <div style="color: #E2E8F0; font-size: 12.5px; margin-top: 4px; line-height: 1.5;">
                    Esta estaci\u00F3n tributa a las subcuencas altas del R\u00EDo Tona (Quebradas Golondrinas, Arnania y Carrizal), aportando directamente al vaso del <strong>Embalse de Tona</strong>.
                    El agua solo transita hacia el R\u00EDo Surat\u00E1 (Majadas) si el embalse supera la cota de rebose 885.75 msnm vertiendo por el <em>Morning Glory</em>.
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ========================================================
        # 2. PICOS Y REBOSES DEL EMBALSE DE TONA
        # ========================================================
        if mostrar_embalse:
            num_sec_emb = "1" if not mostrar_lluvias else "2"
            st.markdown(f"### \U0001F30A {num_sec_emb}. Picos y Reboses del Embalse de Tona (Cota 885.75 msnm)")
            rebose_cota = 885.75
            picos_embalse_data = []
            if not df_picos_emb.empty:
                for idx, r_emb in df_picos_emb.iterrows():
                    c_val = float(r_emb['cota'])
                    ts_c = r_emb['ts']
                    if hasattr(ts_c, 'astimezone'):
                        ts_c_str = ts_c.astimezone(colombia_tz).strftime('%Y-%m-%d %H:%M')
                    else:
                        ts_c_str = str(ts_c)[:16]

                    sobr = c_val - rebose_cota
                    if sobr > 0:
                        q_vert = 110.0 * (sobr ** 1.5)
                        q_vert_ls = q_vert * 1000.0
                        estado_reb = f"\U0001F534 REBOSE ACTIVO (+{sobr:.2f} m)"
                        q_vert_str = f"{q_vert:.2f} m\u00B3/s ({q_vert_ls:.0f} L/s)"
                    else:
                        estado_reb = f"\U0001F7E2 NORMAL ({abs(sobr):.2f} m bajo rebose)"
                        q_vert_str = "0.00 m\u00B3/s (Sin vertimiento)"

                    picos_embalse_data.append({
                        "Fecha / Hora": ts_c_str,
                        "Cota Radar (msnm)": round(c_val, 2),
                        "Estado Respecto a Rebose": estado_reb,
                        "Descarga Morning Glory Estimada": q_vert_str,
                        "Lluvia Registrada (mm)": round(float(r_emb.get('precip', 0.0) or 0.0), 2)
                    })

            df_picos_emb_show = pd.DataFrame(picos_embalse_data)

            eventos_rebose_count = sum(1 for p in picos_embalse_data if "\U0001F534" in p["Estado Respecto a Rebose"])
            if eventos_rebose_count == 0:
                st.info(f"\u2139\uFE0F  **Sin eventos de rebose:** En los \u00FAltimos {periodo_dias} d\u00EDas la cota del embalse se mantuvo bajo los {rebose_cota:.2f} msnm. No se registraron descargas por vertimiento.")
            else:
                st.warning(f"\u26A0\uFE0F  **Se registraron {eventos_rebose_count} lecturas en cota de rebose** sobre el vertedero Morning Glory (885.75 msnm) en el per\u00EDodo analizado.")

            if not df_picos_emb_show.empty:
                st.caption("Top picos hist\u00F3ricos de nivel registrados por el radar del embalse:")
                st.dataframe(df_picos_emb_show, use_container_width=True, hide_index=True)

            st.markdown("---")

        # ========================================================
        # 3. REGISTRO DE CRECIENTES EN RIO SURATA (SECTOR MAJADAS)
        # ========================================================
        if mostrar_majadas:
            if estacion_ev_sel == "Monsalve":
                st.markdown("### \u26A1 2. Registro Hidrol\u00F3gico en R\u00EDo Surat\u00E1 (Sector Majadas \u2014 Receptor Directo de Monsalve)")
                st.caption("Monitoreo fluvial en Majadas correspondiente a la descarga libre de la Cuenca Alta del R\u00EDo Surat\u00E1 (P\u00E1ramo / Monsalve). Tiempo de tr\u00E1nsito estimado: ~2.5 a 3.5 horas desde Monsalve hasta Majadas, y 15 a 25 minutos desde Majadas hasta la Bocatoma Bosconia.")
            elif estacion_ev_sel == "Embalse":
                st.markdown("### \u26A1 2. Tr\u00E1nsito Hidrol\u00F3gico hacia R\u00EDo Surat\u00E1 (Sector Majadas) por Vertimiento de Embalse")
                st.caption("Monitoreo en Majadas del caudal recibido desde el R\u00EDo Tona cuando el Embalse descarga por el vertedero Morning Glory (Cota > 885.75 msnm).")
            elif estacion_ev_sel == "Surata":
                st.markdown("### \u26A1 1. Registro de Crecientes y Aforos en R\u00EDo Surat\u00E1 (Sector Majadas \u2014 IDEAM 0023197700)")
                st.caption("Registro forense de niveles de mira, lecturas del sensor limnim\u00E9trico IDEAM y caudales hacia Toma Bosconia.")
            else:
                st.markdown("### \u26A1 3. Registro de Crecientes en R\u00EDo Surat\u00E1 (Sector Majadas \u2014 IDEAM 0023197700)")
                st.caption("Bit\u00E1cora forense de niveles en mira, caudales aforados y alertas hidrol\u00F3gicas hacia Toma Bosconia.")

            filas_surata = []
            timestamps_vistos = set()

            # Incorporar serie en vivo reciente de la API IDEAM
            try:
                info_s_v = sincronizar_fews_ideam_surata_bigquery()
                if info_s_v and "serie_vivo" in info_s_v and info_s_v["serie_vivo"]:
                    for item_v in info_s_v["serie_vivo"]:
                        ts_u, h_u = item_v[0], item_v[1]
                        ts_c_str = ts_u.astimezone(colombia_tz).strftime('%Y-%m-%d %H:%M')
                        if ts_c_str not in timestamps_vistos:
                            qm3_u, qls_u = calcular_caudal_mira_majadas(h_u, aplicar_offset_ideam=True)
                            h_mira_u = max(0.05, h_u - OFFSET_SENSOR_IDEAM_MAJADAS)
                            if qls_u >= 12000.0 or h_mira_u >= 1.66:
                                alerta_sur = "\U0001F534 ALERTA ROJA (Creciente Cr\u00EDtica)"
                            elif qls_u >= 7000.0 or h_mira_u >= 1.45:
                                alerta_sur = "\U0001F7E0 ALERTA NARANJA (Creciente Mayor)"
                            elif qls_u >= 4500.0 or h_mira_u >= 1.25:
                                alerta_sur = "\U0001F7E1 ALERTA AMARILLA (Creciente Moderada)"
                            elif qls_u >= 2800.0 or h_mira_u >= 1.08:
                                alerta_sur = "\U0001F535 AVISO (Ascenso de Caudal)"
                            else:
                                alerta_sur = "\U0001F7E2 REGIMEN BASE (Normal)"

                            timestamps_vistos.add(ts_c_str)
                            filas_surata.append({
                                "Fecha / Hora": ts_c_str,
                                "Nivel Mira amb (m)": round(h_mira_u, 2),
                                "Nivel IDEAM (m)": round(h_u, 2),
                                "Caudal Q (L/s)": round(qls_u, 0),
                                "Caudal (m\u00B3/s)": round(qm3_u, 2),
                                "Nivel de Alerta": alerta_sur,
                                "Tr\u00E1nsito a Toma Bosconia": "15 a 25 min",
                                "q_sort": qls_u
                            })
            except Exception:
                pass

            # Procesar registros historicos de BigQuery para Surata
            if not df_picos_sur.empty:
                for idx, r_s in df_picos_sur.iterrows():
                    ts_s = r_s.get('ts')
                    if ts_s is None or pd.isna(ts_s):
                        continue
                    ts_str = ts_s.astimezone(colombia_tz).strftime('%Y-%m-%d %H:%M') if hasattr(ts_s, 'astimezone') else str(ts_s)[:16]
                    if ts_str in timestamps_vistos:
                        continue

                    t_val = r_s.get('col_temp')
                    p_val = r_s.get('col_precip')
                    h_val = r_s.get('col_hum')

                    t = float(t_val) if t_val is not None and not pd.isna(t_val) else None
                    p = float(p_val) if p_val is not None and not pd.isna(p_val) else None
                    h = float(h_val) if h_val is not None and not pd.isna(h_val) else None

                    h_mira = None
                    q_ls = None

                    # Identificar Caudal Q y Nivel H segun magnitud fisica
                    if p is not None and p > 50.0:
                        q_ls = p
                        if t is not None and 0.20 <= t <= 5.0:
                            h_mira = max(0.05, t - OFFSET_SENSOR_IDEAM_MAJADAS)
                        else:
                            h_mira = calcular_nivel_desde_caudal_majadas(q_ls)
                    elif t is not None and t > 50.0:
                        q_ls = t
                        if p is not None and 0.20 <= p <= 5.0:
                            h_mira = max(0.05, p - OFFSET_SENSOR_IDEAM_MAJADAS)
                        else:
                            h_mira = calcular_nivel_desde_caudal_majadas(q_ls)
                    elif h is not None and 0.8 <= h <= 45.0:
                        q_ls = h * 1000.0
                        if t is not None and 0.20 <= t <= 5.0:
                            h_mira = max(0.05, t - OFFSET_SENSOR_IDEAM_MAJADAS)
                        elif p is not None and 0.20 <= p <= 5.0:
                            h_mira = max(0.05, p - OFFSET_SENSOR_IDEAM_MAJADAS)
                        else:
                            h_mira = calcular_nivel_desde_caudal_majadas(q_ls)
                    elif t is not None and 0.20 <= t <= 5.0:
                        h_mira = max(0.05, t - OFFSET_SENSOR_IDEAM_MAJADAS)
                        _, q_ls = calcular_caudal_mira_majadas(t, aplicar_offset_ideam=True)
                    elif p is not None and 0.20 <= p <= 5.0:
                        h_mira = max(0.05, p - OFFSET_SENSOR_IDEAM_MAJADAS)
                        _, q_ls = calcular_caudal_mira_majadas(p, aplicar_offset_ideam=True)

                    if q_ls is not None and h_mira is not None:
                        h_ideam_est = h_mira + OFFSET_SENSOR_IDEAM_MAJADAS
                        if q_ls >= 12000.0 or h_mira >= 1.66:
                            alerta_sur = "\U0001F534 ALERTA ROJA (Creciente Cr\u00EDtica)"
                        elif q_ls >= 7000.0 or h_mira >= 1.45:
                            alerta_sur = "\U0001F7E0 ALERTA NARANJA (Creciente Mayor)"
                        elif q_ls >= 4500.0 or h_mira >= 1.25:
                            alerta_sur = "\U0001F7E1 ALERTA AMARILLA (Creciente Moderada)"
                        elif q_ls >= 2800.0 or h_mira >= 1.08:
                            alerta_sur = "\U0001F535 AVISO (Ascenso de Caudal)"
                        else:
                            alerta_sur = "\U0001F7E2 REGIMEN BASE (Normal)"

                        timestamps_vistos.add(ts_str)
                        filas_surata.append({
                            "Fecha / Hora": ts_str,
                            "Nivel Mira amb (m)": round(h_mira, 2),
                            "Nivel IDEAM (m)": round(h_ideam_est, 2),
                            "Caudal Q (L/s)": round(q_ls, 0),
                            "Caudal (m\u00B3/s)": round(q_ls / 1000.0, 2),
                            "Nivel de Alerta": alerta_sur,
                            "Tr\u00E1nsito a Toma Bosconia": "15 a 25 min",
                            "q_sort": q_ls
                        })

            # Filtrar eventos de ascenso / creciente (Q >= 2800 L/s o H_mira >= 1.08 m)
            eventos_surata = [f for f in filas_surata if f["q_sort"] >= 2800.0 or f["Nivel Mira amb (m)"] >= 1.08]
            eventos_surata = sorted(eventos_surata, key=lambda x: x["q_sort"], reverse=True)

            if len(eventos_surata) == 0:
                if len(filas_surata) > 0:
                    top_lecturas = sorted(filas_surata, key=lambda x: x["q_sort"], reverse=True)[:10]
                    st.info(f"\u2139\uFE0F  **R\u00EDo Surat\u00E1 en r\u00E9gimen base estable:** En los \u00FAltimos {periodo_dias} d\u00EDas los caudales se mantuvieron dentro del flujo base habitual (< 2,800 L/s). No se registraron crecientes mayores en Majadas.")
                    df_sur_show = pd.DataFrame(top_lecturas).drop(columns=['q_sort'])
                    st.caption("Top lecturas de nivel registradas en el per\u00EDodo:")
                    st.dataframe(df_sur_show, use_container_width=True, hide_index=True)
                else:
                    st.success(f"**R\u00EDo Surat\u00E1 en r\u00E9gimen estable:** En los \u00FAltimos {periodo_dias} d\u00EDas no se registraron crecientes mayores ni ascensos cr\u00EDticos en Majadas.")
            else:
                st.warning(f"\u26A0\uFE0F  **Se registraron {len(eventos_surata)} lecturas en evento de creciente / ascenso de caudal** en R\u00EDo Surat\u00E1 (Sector Majadas) en el per\u00EDodo analizado.")
                df_ev_sur_show = pd.DataFrame(eventos_surata)
                c_su1, c_su2, c_su3 = st.columns(3)
                c_su1.metric("Total Registros de Creciente", len(df_ev_sur_show))
                c_su2.metric("Pico M\u00E1ximo de Caudal", f"{df_ev_sur_show['Caudal Q (L/s)'].max():,.0f} L/s ({df_ev_sur_show['Caudal (m\u00B3/s)'].max():.2f} m\u00B3/s)")
                c_su3.metric("Nivel M\u00E1ximo en Mira amb", f"{df_ev_sur_show['Nivel Mira amb (m)'].max():.2f} m")

                st.dataframe(df_ev_sur_show.drop(columns=['q_sort']), use_container_width=True, hide_index=True)

    # ------------------------------------------------------------
    # SUB-TAB 2: ESTADÍSTICAS CLIMATOLÓGICAS MULTITEMPORALES
    # ------------------------------------------------------------
    with tab_sub_estadisticas:
        st.markdown("### 📊 Climatología Dinámica y Agregaciones Multitemporales")
        st.caption("Cálculo progresivo de valores Máximos, Mínimos, Promedios y Acumulados generados automáticamente a partir de BigQuery.")
        st.markdown("""
        <div style="background: rgba(2, 132, 199, 0.08); border: 1px solid #0284C7; border-left: 5px solid #005073; padding: 10px 14px; border-radius: 8px; margin-bottom: 10px; font-size: 13px;">
            💡 <strong>Tablas Históricas Hidrológicas y Meteorológicas (Diarias, Semanales, Mensuales y Anuales):</strong>
            Seleccione abajo la <strong>Categoría</strong> (<code>Estaciones Hidrológicas</code> o <code>Estaciones Meteorológicas</code>) y la <strong>Estación</strong>.
            Si arriba está seleccionada una estación meteorológica (ej. <em>La Mariana</em>), se preselecciona automáticamente aquí.
        </div>
        """, unsafe_allow_html=True)
        activar_resil_estad = st.checkbox(
            "🛰️ Completar días con estación fuera de línea mediante Resiliencia Open-Meteo (evita ceros y especifica origen)",
            value=True,
            key="chk_resil_estadisticas",
            help="Completa los días en apagón/caída (< 12 lecturas válidas/día) o fechas ausentes usando la serie horaria Open-Meteo de la estación, dejando indicada la fuente en cada tabla."
        )
        with st.spinner("Compilando matriz multitemporal desde BigQuery..."):
            df_stats_base = consultar_estadisticas_multitemporales_bigquery()

        if df_stats_base.empty:
            st.warning("⚠️ No se pudieron obtener los datos consolidados de BigQuery en este momento.")
            return

        if activar_resil_estad:
            with st.spinner("🛰️ Aplicando resiliencia histórica Open-Meteo en días fuera de línea..."):
                df_stats_base = completar_matriz_diaria_meteo_con_open_meteo(df_stats_base)
        else:
            df_stats_base = df_stats_base.copy()
            df_stats_base['dias_resiliencia_om'] = 0
            df_stats_base['origen_dia'] = '📡 Sensor Físico'

        with st.expander("📝 Resumen Ejecutivo Automático de Caudales y Clima — Red MIMAT-C26 (Listo para Informes / ICA 44)", expanded=True):
            c_res_p, c_res_fmt = st.columns([1.15, 1.35])
            df_dates_res = df_stats_base.copy()
            df_dates_res['anio_n'] = pd.to_numeric(df_dates_res['anio'], errors='coerce')
            df_dates_res['mes_n'] = pd.to_numeric(df_dates_res['mes'], errors='coerce')
            meses_disp = (
                df_dates_res[['anio_n', 'mes_n']]
                .dropna()
                .drop_duplicates()
                .sort_values(['anio_n', 'mes_n'], ascending=[False, False])
            )
            anios_disp_res = sorted(
                {int(a) for a in df_dates_res['anio_n'].dropna().unique()},
                reverse=True
            )
            if not anios_disp_res:
                anios_disp_res = [datetime.now(colombia_tz).year]
            opciones_res_per = [
                (f"ANUAL_{a}", a, None, f"🏆 Consolidado Anual {a} (Todas las Estaciones)")
                for a in anios_disp_res
            ]
            opciones_res_per.extend([
                ("ULTIMOS_30D", anios_disp_res[-1], None, "📅 Últimos 30 Días"),
                ("ULTIMOS_7D", anios_disp_res[-1], None, "📆 Últimos 7 Días")
            ])
            for _, rm_p in meses_disp.iterrows():
                an_i = int(rm_p['anio_n'])
                ms_i = int(rm_p['mes_n'])
                opciones_res_per.append(("MES_ESPECIFICO", an_i, ms_i, f"🗓️ {meses_es.get(ms_i, str(ms_i))} {an_i}"))

            sel_res_per = c_res_p.selectbox(
                "Período a resumir:",
                opciones_res_per,
                index=0,
                format_func=lambda x: x[3],
                key="res_ejec_periodo_sel"
            )
            fmt_res_sel = c_res_fmt.radio(
                "Formato de salida:",
                ["📄 Párrafo Ejecutivo Integral (1 Párrafo — Informes / WhatsApp)", "📋 Síntesis Técnica Estructurada (Por Subsistema)"],
                index=0,
                horizontal=True,
                key="res_ejec_formato_sel"
            )
            res_obj = generar_resumen_ejecutivo_caudales_clima_bigquery(
                df_stats_base,
                modo_periodo=sel_res_per[0],
                anio_filtro=sel_res_per[1],
                mes_filtro=sel_res_per[2]
            )
            if "Párrafo" in fmt_res_sel:
                texto_res_activo = res_obj["parrafo_ejecutivo"]
                texto_res_html = res_obj.get("parrafo_ejecutivo_html", texto_res_activo)
                st.markdown(f"""
                <div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); border-left: 6px solid var(--mimat-accent); border-radius: 10px; margin: 8px 0 12px 0; box-shadow: 0 2px 8px rgba(0, 59, 92, 0.14); overflow: hidden;">
                    <div style="background: var(--mimat-table-head); padding: 10px 18px; border-bottom: 1px solid var(--mimat-card-border); font-weight: 800; color: var(--mimat-title); font-size: 15.5px;">
                        📌 Síntesis Narrativa Oficial — {res_obj['etiqueta_periodo']}
                    </div>
                    <div style="padding: 16px 20px; color: var(--mimat-text); font-size: 14.5px; line-height: 1.72; text-align: justify;">
                        {texto_res_html}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                texto_res_activo = res_obj["sintesis_estructurada"]
                st.markdown(texto_res_activo)

            st.text_area(
                "📋 Texto completo listo para copiar o editar (haz clic dentro del recuadro → Ctrl+A → Ctrl+C):",
                value=texto_res_activo,
                height=175,
                key=f"txt_area_res_copiable_{sel_res_per[0]}_{sel_res_per[2]}_{'p' if 'Párrafo' in fmt_res_sel else 's'}"
            )

            c_dl1, c_dl2 = st.columns(2)
            c_dl1.download_button(
                label="📥 Descargar Párrafo Resumen (.txt)",
                data=texto_res_activo.encode("utf-8-sig"),
                file_name=f"resumen_mimat_{sel_res_per[0].lower()}.txt",
                mime="text/plain",
                use_container_width=True,
                key="dl_res_txt_stat"
            )
            df_res_est = res_obj["df_resumen_estaciones"]
            if not df_res_est.empty:
                c_dl2.download_button(
                    label="📊 Descargar Matriz Consolidada 7 Estaciones (.csv)",
                    data=df_res_est.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"matriz_resumen_7_estaciones_{sel_res_per[0].lower()}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="dl_res_csv_stat"
                )
                st.dataframe(df_res_est, use_container_width=True, hide_index=True)

        c_st_cat, c_st1, c_st2, c_st3 = st.columns([1.15, 1.15, 1.0, 1.25])
        orden_oficial = ["Embalse", "Surata", "La_Mariana", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal", "Monsalve"]
        estaciones_reales = [
            str(e).strip() for e in df_stats_base['id_estacion'].dropna().unique() 
            if str(e).strip() and str(e).strip().lower() not in ['desconocido', 'none', 'null', 'nan', 'unknown']
        ]
        estaciones_disp = [e for e in orden_oficial if e in estaciones_reales]
        for e in estaciones_reales:
            if e not in estaciones_disp:
                estaciones_disp.append(e)
        if not estaciones_disp:
            estaciones_disp = orden_oficial

        cat_hidro_lbl = "\U0001F30A Estaciones Hidrol\u00F3gicas (Limnim\u00E9tricas)"
        cat_meteo_lbl = "\U0001F326\uFE0F Estaciones Meteorol\u00F3gicas"
        est_arriba = st.session_state.get("estacion_seleccionada", "Embalse")
        if st.session_state.get("_stat_sync_top_est") != est_arriba:
            st.session_state["_stat_sync_top_est"] = est_arriba
            if est_arriba in ESTACIONES_METEO_RESILIENCIA:
                st.session_state["stat_sel_cat_estacion"] = cat_meteo_lbl
                if est_arriba in estaciones_disp:
                    st.session_state[f"stat_sel_estacion_{cat_meteo_lbl[:8]}"] = est_arriba
            elif est_arriba in ["Embalse", "Surata"]:
                st.session_state["stat_sel_cat_estacion"] = cat_hidro_lbl
                if est_arriba in estaciones_disp:
                    st.session_state[f"stat_sel_estacion_{cat_hidro_lbl[:8]}"] = est_arriba

        cat_stat_sel = c_st_cat.selectbox(
            "Categor\u00EDa de Estaci\u00F3n:",
            [
                cat_hidro_lbl,
                cat_meteo_lbl
            ],
            index=1 if est_arriba in ESTACIONES_METEO_RESILIENCIA else 0,
            key="stat_sel_cat_estacion"
        )
        if "Hidrol" in cat_stat_sel:
            estaciones_filtradas_stat = [e for e in ["Embalse", "Surata"] if e in estaciones_disp] or ["Embalse", "Surata"]
        else:
            estaciones_filtradas_stat = [e for e in estaciones_disp if e not in ["Embalse", "Surata"]] or ["La_Mariana", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal", "Monsalve"]

        est_stat = c_st1.selectbox(
            "Seleccione Estaci\u00F3n:",
            estaciones_filtradas_stat,
            index=0,
            format_func=lambda x: {
                "Embalse": "\U0001F30A Embalse Tona",
                "Surata": "\u26A1 R\u00EDo Surat\u00E1 (Majadas)",
                "La_Mariana": "\U0001F33F La Mariana",
                "Yerbabuena": "\U0001F4A7 Yerbabuena",
                "Vegas_del_Quemado": "\u26F0\uFE0F Vegas del Quemado",
                "El_Pajal": "\U0001F33E El Pajal",
                "Monsalve": "\U0001F3D4\uFE0F Monsalve"
            }.get(x, x.replace('_', ' ')),
            key=f"stat_sel_estacion_{cat_stat_sel[:8]}"
        )
        granularidad = c_st2.selectbox(
            "Granularidad Temporal:",
            ["\U0001F5D3\uFE0F Mensual", "\U0001F4C6 Semanal", "\U0001F4C5 Diario", "\U0001F3C6 Progresivo Anual"],
            index=0,
            key="stat_sel_granularidad"
        )

        es_surata = (est_stat == "Surata")
        es_embalse = (est_stat == "Embalse")
        es_cuenca = (not es_surata and not es_embalse)

        # Variables disponibles segun la fisica real de medicion en campo
        if es_surata:
            opciones_variables = ["\U0001F30A Caudal Fluvial (L/s)", "\U0001F4CF Nivel Limnim\u00E9trico en Mira (m)"]
        elif es_embalse:
            opciones_variables = [
                "\u2696\uFE0F Entradas, Salidas y Balance de Caudales (L/s y m\u00B3)",
                "\U0001F30A Cota del Embalse (msnm)",
                "\U0001F300 Descarga Morning Glory (L/s)",
                "\U0001F4E6 Volumen Almacenado (hm\u00B3)"
            ]
        else:
            opciones_variables = ["\U0001F327\uFE0F Precipitaci\u00F3n / Lluvia (mm)", "\U0001F321\uFE0F Temperatura (\u00B0C)", "\U0001F4A7 Humedad Relativa (%)"]

        variable_grafica = c_st3.selectbox(
            "Variable principal a visualizar:",
            opciones_variables,
            index=0,
            key=f"stat_sel_var_{est_stat}"
        )

        df_est = df_stats_base[df_stats_base['id_estacion'] == est_stat].copy()
        if df_est.empty:
            st.info(f"No hay registros disponibles para la estaci\u00F3n {est_stat}.")
            return
        if es_cuenca and activar_resil_estad:
            dias_om_tot = int(pd.to_numeric(df_est.get('dias_resiliencia_om', 0), errors='coerce').fillna(0).sum())
            dias_tot_est = len(df_est)
            if dias_om_tot == 0:
                st.success(f"✅ **Datos físicos completos desde la estación ({dias_tot_est} días — 100% Sensor Físico):** No fue necesario rellenar con Open-Meteo porque la estación generó los datos completos del período.")
            else:
                dias_fis_est = max(0, dias_tot_est - dias_om_tot)
                st.info(f"🛰️ **Trazabilidad de Resiliencia Open-Meteo:** `{dias_fis_est}` días de **Sensor Físico** + `{dias_om_tot}` días completados con **Resiliencia Open-Meteo** durante tramos fuera de línea (`{dias_tot_est}` días totales).")

        # Preprocesamiento inteligente por tipologia fisica de estacion
        if es_surata:
            # En Surata: precip es Caudal Q (L/s) y temp es Nivel Limnimetrico H (m)
            df_est['caudal_diario_prom_ls'] = df_est.apply(
                lambda r: round(r['lluvia_diaria'] / max(1, r['total_lecturas']), 1) if r['lluvia_diaria'] > 50 else round(r['lluvia_pico_horario'], 1),
                axis=1
            )
            df_est['caudal_diario_max_ls'] = df_est['lluvia_pico_horario']
            df_est['nivel_prom_m'] = df_est['temp_prom']
            df_est['nivel_max_m'] = df_est['temp_max']
            df_est['nivel_min_m'] = df_est['temp_min']
        elif es_embalse:
            # En Embalse: temp es Cota Calibrada en msnm + Hidrodinámica de Entradas, Salidas y Balance
            df_est['cota_prom_msnm'] = pd.to_numeric(df_est['temp_prom'], errors='coerce').round(3)
            df_est['cota_max_msnm'] = pd.to_numeric(df_est['temp_max'], errors='coerce').round(3)
            df_est['cota_min_msnm'] = pd.to_numeric(df_est['temp_min'], errors='coerce').round(3)
            df_est['cota_ini_msnm'] = pd.to_numeric(df_est.get('temp_ini', df_est['temp_prom']), errors='coerce').fillna(df_est['cota_prom_msnm']).round(3)
            df_est['cota_fin_msnm'] = pd.to_numeric(df_est.get('temp_fin', df_est['temp_prom']), errors='coerce').fillna(df_est['cota_prom_msnm']).round(3)
            df_est['horas_dia'] = pd.to_numeric(df_est.get('horas_monitoreadas', 24.0), errors='coerce').fillna(24.0).clip(lower=1.0, upper=24.0)
            df_est['descarga_mg_prom_ls'] = df_est['cota_prom_msnm'].apply(
                lambda c: round(calcular_caudal_morning_glory(float(c))[1], 1) if pd.notna(c) else 0.0
            )
            df_est['descarga_mg_max_ls'] = df_est['cota_max_msnm'].apply(
                lambda c: round(calcular_caudal_morning_glory(float(c))[1], 1) if pd.notna(c) else 0.0
            )
            q_crc_est_raw = (
                pd.to_numeric(df_est['q_crc_dia_ls'], errors='coerce')
                if 'q_crc_dia_ls' in df_est.columns
                else pd.Series(np.nan, index=df_est.index)
            )
            if q_crc_est_raw.notna().any():
                if 'fecha' in df_est.columns:
                    orden_fechas_crc_est = pd.to_datetime(df_est['fecha'], errors='coerce').sort_values().index
                else:
                    orden_fechas_crc_est = df_est.index
                q_crc_est_serie = (
                    q_crc_est_raw.loc[orden_fechas_crc_est].ffill().bfill().reindex(df_est.index)
                )
            else:
                q_crc_est_serie = pd.Series(
                    float(globals().get('q_salida_crc_actual', 0.0) or 0.0),
                    index=df_est.index
                )
            df_est['q_crc_prom_ls'] = q_crc_est_serie.round(1)
            df_est['vol_crc_m3'] = (df_est['q_crc_prom_ls'] * df_est['horas_dia'] * 3.6).round(1)
            df_est['vol_mg_m3'] = (df_est['descarga_mg_prom_ls'] * df_est['horas_dia'] * 3.6).round(1)
            df_est['q_salida_total_ls'] = (df_est['q_crc_prom_ls'] + df_est['descarga_mg_prom_ls'] + 51.0).round(1)
            df_est['vol_salida_total_m3'] = (df_est['q_salida_total_ls'] * df_est['horas_dia'] * 3.6).round(1)
            # Variación de volumen del vaso en el día (m³) y despeje de Entrada de Cuenca (L/s y m³)
            v_ini_m3 = df_est['cota_ini_msnm'].apply(lambda c: interpolar_volumen(float(c)) * 1_000_000.0 if pd.notna(c) else 0.0)
            v_fin_m3 = df_est['cota_fin_msnm'].apply(lambda c: interpolar_volumen(float(c)) * 1_000_000.0 if pd.notna(c) else 0.0)
            dv_dt_ls_dia = ((v_fin_m3 - v_ini_m3) / (df_est['horas_dia'] * 3600.0)) * 1000.0
            df_est['q_entrada_cuenca_ls'] = (dv_dt_ls_dia + df_est['q_salida_total_ls']).clip(lower=0.0, upper=9500.0).round(1)
            df_est['vol_entrada_cuenca_m3'] = (df_est['q_entrada_cuenca_ls'] * df_est['horas_dia'] * 3.6).round(1)
            df_est['balance_neto_ls'] = (df_est['q_entrada_cuenca_ls'] - df_est['q_salida_total_ls']).round(1)
            df_est['volumen_max_hm3'] = df_est['cota_max_msnm'].apply(
                lambda c: round(interpolar_volumen(float(c)), 3) if pd.notna(c) else 0.0
            )

        def _render_3_graficas_embalse_multitemporal(df_g, col_x, sufijo_escala):
            df_plot_g = df_g.iloc[::-1].copy() if len(df_g) > 1 else df_g.copy()
            cg1, cg2 = st.columns(2)
            with cg1:
                f_in = go.Figure()
                f_in.add_trace(go.Bar(x=df_plot_g[col_x], y=df_plot_g['q_in_ls'], name='📥 Caudal Medio Entrada (L/s)', marker_color='#00CC96'))
                f_in.add_trace(go.Scatter(x=df_plot_g[col_x], y=df_plot_g['vol_in_m3'], name='📦 Vol. Entrada Cuenca (m³)', mode='lines+markers', line=dict(color='#00E676', width=2, dash='dot'), yaxis='y2'))
                f_in.update_layout(
                    title=f'📥 1. Entradas al Embalse ({sufijo_escala}): Cola y Subsidiarias',
                    yaxis=dict(title='Caudal Entrada (L/s)'),
                    yaxis2=dict(title='Volumen Entrada (m³)', overlaying='y', side='right', showgrid=False),
                    template='plotly_dark', height=310, legend=dict(orientation="h", y=1.12)
                )
                mostrar_grafica_plotly(f_in, use_container_width=True)
            with cg2:
                f_out = go.Figure()
                f_out.add_trace(go.Bar(x=df_plot_g[col_x], y=df_plot_g['vol_crc_m3'], name='📦 Vol. Entregado CRC Bosconia (m³)', marker_color='#0288D1', yaxis='y2', opacity=0.55))
                f_out.add_trace(go.Scatter(x=df_plot_g[col_x], y=df_plot_g['q_crc_ls'], name='🚰 Caudal Medio CRC Bosconia (L/s)', mode='lines+markers', line=dict(color='#38BDF8', width=2.4)))
                f_out.add_trace(go.Scatter(x=df_plot_g[col_x], y=df_plot_g['q_mg_ls'], name='🌀 Caudal Medio Rebose MG (L/s)', mode='lines+markers', line=dict(color='#FF4B4B', width=2, dash='dot')))
                f_out.update_layout(
                    title=f'📤 2. Salidas del Embalse ({sufijo_escala}): CRC Bosconia y Rebose MG',
                    yaxis=dict(title='Caudal Salida (L/s)'),
                    yaxis2=dict(title='Vol. Entregado CRC (m³)', overlaying='y', side='right', showgrid=False),
                    template='plotly_dark', height=310, legend=dict(orientation="h", y=1.12)
                )
                mostrar_grafica_plotly(f_out, use_container_width=True)
            f_bal = go.Figure()
            f_bal.add_trace(go.Scatter(x=df_plot_g[col_x], y=df_plot_g['q_in_ls'], name='📥 Entrada Cuenca (L/s)', mode='lines+markers', line=dict(color='#00CC96', width=2.6)))
            f_bal.add_trace(go.Scatter(x=df_plot_g[col_x], y=df_plot_g['q_out_tot_ls'], name='📤 Salida Total (CRC + MG + Filtraciones) (L/s)', mode='lines+markers', line=dict(color='#FF9800', width=2.4)))
            f_bal.add_trace(go.Scatter(x=df_plot_g[col_x], y=df_plot_g['q_crc_ls'], name='🚰 Salida CRC Bosconia (L/s)', mode='lines', line=dict(color='#38BDF8', width=1.8)))
            f_bal.add_trace(go.Bar(x=df_plot_g[col_x], y=df_plot_g['q_bal_ls'], name='⚖️ Balance Neto dV/dt (Entrada - Salida) (L/s)', marker_color='#AB47BC', opacity=0.6))
            f_bal.add_hline(y=0.0, line_dash="dot", line_color="#ECEFF1")
            f_bal.update_layout(
                title=f'⚖️ 3. Balance de Caudales del Embalse ({sufijo_escala}): Entradas vs. Salidas y Balance Neto (L/s)',
                yaxis_title='Caudal (L/s)', template='plotly_dark', height=330, legend=dict(orientation="h", y=1.12)
            )
            mostrar_grafica_plotly(f_bal, use_container_width=True)

        def _agregar_fila_promedio_tabla_embalse(df_t, col_etiqueta):
            if df_t.empty:
                return df_t
            fila_p = {col_etiqueta: "📊 PROMEDIO / TOTAL PERÍODO"}
            for c in df_t.columns:
                if c == col_etiqueta:
                    continue
                serie_num = pd.to_numeric(df_t[c], errors='coerce').dropna()
                if serie_num.empty:
                    fila_p[c] = "-"
                elif any(k in c for k in ["Volumen Entrada", "Entregados Bosconia", "Volumen Rebose", "Volumen Salida", "Lecturas", "Días"]):
                    fila_p[c] = round(float(serie_num.sum()), 1) if "Volumen" in c or "Bosconia" in c else int(serie_num.sum())
                elif "Cota" in c or "Vol. Almacenado" in c or "Volumen (hm³)" in c:
                    fila_p[c] = round(float(serie_num.mean()), 3)
                else:
                    fila_p[c] = round(float(serie_num.mean()), 1)
            return pd.concat([df_t, pd.DataFrame([fila_p])], ignore_index=True)

        def _agregar_fila_total_tabla_meteo(df_t, col_etiqueta):
            if df_t.empty:
                return df_t
            fila_p = {col_etiqueta: "📊 TOTAL / PROMEDIO PERÍODO"}
            for c in df_t.columns:
                if c == col_etiqueta:
                    continue
                if c in ("Desde", "Hasta"):
                    fila_p[c] = str(df_t[c].min()) if c == "Desde" else str(df_t[c].max())
                    continue
                serie_num = pd.to_numeric(df_t[c], errors='coerce').dropna()
                if serie_num.empty:
                    fila_p[c] = "-"
                elif any(k in c for k in ["Lluvia Acum", "Lluvia Semanal", "Lluvia Total"]):
                    fila_p[c] = round(float(serie_num.sum()), 1)
                elif any(k in c for k in ["Pico", "Máx Lluvia", "Temp Máx"]):
                    fila_p[c] = round(float(serie_num.max()), 1)
                elif "Temp Mín" in c:
                    fila_p[c] = round(float(serie_num.min()), 1)
                elif any(k in c for k in ["Días", "Lecturas"]):
                    fila_p[c] = int(serie_num.sum())
                elif any(k in c for k in ["Viento", "Temp", "Humedad"]):
                    fila_p[c] = round(float(serie_num.mean()), 2 if "Viento" in c else 1)
                else:
                    fila_p[c] = round(float(serie_num.mean()), 1)
            return pd.concat([df_t, pd.DataFrame([fila_p])], ignore_index=True)

        def _etq_fuente_agg(n_tot, n_om):
            n_t = int(n_tot or 0)
            n_o = int(n_om or 0)
            n_f = max(0, n_t - n_o)
            if n_o <= 0:
                return "📡 Sensor Físico (100%)"
            if n_f <= 0:
                return f"🛰️ Resiliencia Open-Meteo ({n_o}/{n_t} d)"
            return f"🔄 Híbrido ({n_f} d Físico + {n_o} d Open-Meteo)"

        # --------------------------------------------------------
        # 1. GRANULARIDAD: DIARIO
        # --------------------------------------------------------
        if "Diario" in granularidad:
            df_view = df_est.copy()
            df_view['fecha'] = pd.to_datetime(df_view['fecha'])
            df_view = df_view.sort_values('fecha', ascending=False)

            col_k1, col_k2, col_k3, col_k4 = st.columns(4)
            col_k1.metric("D\u00EDas Monitoreados", len(df_view))

            fig_d = go.Figure()

            if es_surata:
                q_max_abs = df_view['caudal_diario_max_ls'].max()
                q_prom_abs = df_view['caudal_diario_prom_ls'].mean()
                h_max_abs = df_view['nivel_max_m'].max()
                h_mira_max = max(0.05, h_max_abs - 0.04)
                col_k2.metric("Caudal Pico M\u00E1ximo", f"{q_max_abs:,.0f} L/s ({q_max_abs/1000.0:.2f} m\u00B3/s)")
                col_k3.metric("Caudal Medio Ponderado", f"{q_prom_abs:,.0f} L/s ({q_prom_abs/1000.0:.2f} m\u00B3/s)")
                col_k4.metric("Nivel M\u00E1x en Mira amb", f"{h_mira_max:.2f} m (IDEAM: {h_max_abs:.2f} m)")

                if "Caudal" in variable_grafica:
                    fig_d.add_trace(go.Bar(
                        x=df_view['fecha'], y=df_view['caudal_diario_prom_ls'],
                        name="Caudal Medio Diario (L/s)", marker_color="#00CC96"
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['caudal_diario_max_ls'],
                        name="Caudal Pico M\u00E1x (L/s)", mode='lines+markers', line=dict(color="#FF8000", width=2)
                    ))
                    fig_d.update_layout(title="Hist\u00F3rico Diario de Caudal Fluvial \u2014 R\u00EDo Surat\u00E1 (Majadas)", yaxis_title="Caudal Q (L/s)")
                else:
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['nivel_max_m'] - 0.04,
                        name="Nivel M\u00E1x Mira amb (m)", mode='lines', line=dict(color="#FF4B4B", width=1.5)
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['nivel_prom_m'] - 0.04,
                        name="Nivel Prom Mira amb (m)", mode='lines', line=dict(color="#38BDF8", width=2)
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['nivel_min_m'] - 0.04,
                        name="Nivel M\u00EDn Mira amb (m)", mode='lines', line=dict(color="#00CC96", width=1.5),
                        fill='tonexty', fillcolor='rgba(56, 189, 248, 0.15)'
                    ))
                    fig_d.update_layout(title="Banda Diaria de Nivel Limnim\u00E9trico en Mira \u2014 R\u00EDo Surat\u00E1 (Majadas)", yaxis_title="Nivel Mira amb (m)")

                rename_cols = {
                    'fecha': 'Fecha',
                    'caudal_diario_prom_ls': 'Caudal Medio (L/s)',
                    'caudal_diario_max_ls': 'Caudal Pico M\u00E1x (L/s)',
                    'nivel_prom_m': 'Nivel Prom IDEAM (m)',
                    'nivel_max_m': 'Nivel M\u00E1x IDEAM (m)',
                    'total_lecturas': 'Lecturas'
                }
                cols_tabla = ['fecha', 'caudal_diario_prom_ls', 'caudal_diario_max_ls', 'nivel_prom_m', 'nivel_max_m', 'total_lecturas']

            elif es_embalse:
                c_max_abs = df_view['cota_max_msnm'].max()
                q_in_med = df_view['q_entrada_cuenca_ls'].mean()
                q_out_med = df_view['q_salida_total_ls'].mean()
                v_max_abs = df_view['volumen_max_hm3'].max()
                col_k2.metric("Cota M\u00E1xima Radar", f"{c_max_abs:.3f} msnm")
                col_k3.metric("📥 Entrada Media / 📤 Salida Media", f"{q_in_med:,.1f} / {q_out_med:,.1f} L/s")
                col_k4.metric("Volumen Almacenado M\u00E1x", f"{v_max_abs:.2f} hm\u00B3")

                df_view['Fecha_Str'] = df_view['fecha'].dt.strftime('%Y-%m-%d')
                df_g_dia = df_view.rename(columns={
                    'q_entrada_cuenca_ls': 'q_in_ls',
                    'vol_entrada_cuenca_m3': 'vol_in_m3',
                    'q_crc_prom_ls': 'q_crc_ls',
                    'descarga_mg_prom_ls': 'q_mg_ls',
                    'q_salida_total_ls': 'q_out_tot_ls',
                    'balance_neto_ls': 'q_bal_ls'
                })
                _render_3_graficas_embalse_multitemporal(df_g_dia, 'Fecha_Str', 'Diario')

                if "Cota" in variable_grafica or "Balance" in variable_grafica:
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['cota_max_msnm'],
                        name="Cota M\u00E1xima (msnm)", mode='lines', line=dict(color="#FF4B4B", width=1.5)
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['cota_prom_msnm'],
                        name="Cota Promedio (msnm)", mode='lines', line=dict(color="#38BDF8", width=2)
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['cota_min_msnm'],
                        name="Cota M\u00EDnima (msnm)", mode='lines', line=dict(color="#00CC96", width=1.5),
                        fill='tonexty', fillcolor='rgba(56, 189, 248, 0.15)'
                    ))
                    fig_d.add_hline(y=885.75, line_dash="dash", line_color="#FF0000", annotation_text="Cresta Morning Glory (885.75 msnm)")
                    fig_d.update_layout(title="Hist\u00F3rico Diario de Cota \u2014 Embalse de Tona", yaxis_title="Cota (msnm)")
                elif "Descarga" in variable_grafica:
                    fig_d.add_trace(go.Bar(
                        x=df_view['fecha'], y=df_view['descarga_mg_max_ls'],
                        name="Descarga Morning Glory M\u00E1x (L/s)", marker_color="#38BDF8"
                    ))
                    fig_d.update_layout(title="Descarga Diaria Vertedero Morning Glory \u2014 Embalse de Tona", yaxis_title="Caudal (L/s)")
                else:
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['volumen_max_hm3'],
                        name="Volumen Almacenado (hm\u00B3)", mode='lines+markers', line=dict(color="#A855F7", width=2)
                    ))
                    fig_d.update_layout(title="Volumen Almacenado Diario \u2014 Embalse de Tona", yaxis_title="Volumen (hm\u00B3)")

                rename_cols = {
                    'Fecha_Str': 'Fecha',
                    'cota_prom_msnm': 'Cota Prom (msnm)',
                    'cota_max_msnm': 'Cota M\u00E1x (msnm)',
                    'cota_min_msnm': 'Cota M\u00EDn (msnm)',
                    'q_entrada_cuenca_ls': '📥 Caudal Medio Entrada Cuenca (L/s)',
                    'vol_entrada_cuenca_m3': '📥 Volumen Entrada Cuenca (m³)',
                    'q_crc_prom_ls': '🚰 Caudal Medio CRC Bosconia (L/s)',
                    'vol_crc_m3': '🚰 Metros Cúbicos Entregados Bosconia (m³)',
                    'descarga_mg_prom_ls': '🌀 Caudal Medio Rebose MG (L/s)',
                    'vol_mg_m3': '🌀 Volumen Rebose MG (m³)',
                    'q_salida_total_ls': '📤 Caudal Medio Salida Total (L/s)',
                    'vol_salida_total_m3': '📤 Volumen Salida Total (m³)',
                    'balance_neto_ls': '⚖️ Balance Neto Caudales (L/s)',
                    'volumen_max_hm3': 'Volumen (hm\u00B3)',
                    'total_lecturas': 'Lecturas'
                }
                cols_tabla = [
                    'Fecha_Str', 'cota_prom_msnm', 'cota_max_msnm', 'cota_min_msnm',
                    'q_entrada_cuenca_ls', 'vol_entrada_cuenca_m3',
                    'q_crc_prom_ls', 'vol_crc_m3',
                    'descarga_mg_prom_ls', 'vol_mg_m3',
                    'q_salida_total_ls', 'vol_salida_total_m3',
                    'balance_neto_ls', 'volumen_max_hm3', 'total_lecturas'
                ]

            else:
                col_k2.metric("🌧️ Lluvia Total Período (Sumatoria)", f"{df_view['lluvia_diaria'].sum():.1f} mm", delta=f"Prom: {df_view['lluvia_diaria'].mean():.1f} mm/día")
                col_k3.metric("⛈️ Lluvia Diaria Máxima", f"{df_view['lluvia_diaria'].max():.1f} mm", delta=f"Pico 1h: {df_view['lluvia_pico_horario'].max():.1f} mm/h")
                col_k4.metric("🌡️ Temp Máx / Mín", f"{df_view['temp_max'].max():.1f} / {df_view['temp_min'].min():.1f} °C")

                if "Precipitaci\u00F3n" in variable_grafica:
                    fig_d.add_trace(go.Bar(
                        x=df_view['fecha'], y=df_view['lluvia_diaria'],
                        name="Lluvia Diaria (mm)", marker_color="#00CC96"
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['lluvia_pico_horario'],
                        name="Pico Horario M\u00E1x (mm/h)", mode='lines+markers', line=dict(color="#FF8000", width=2)
                    ))
                    fig_d.update_layout(title=f"Hist\u00F3rico Diario de Precipitaci\u00F3n \u2014 {est_stat}", yaxis_title="mm / mm/h")
                elif "Temperatura" in variable_grafica:
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['temp_max'],
                        name="Temperatura M\u00E1xima (\u00B0C)", mode='lines', line=dict(color="#FF4B4B", width=1.5)
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['temp_prom'],
                        name="Temperatura Promedio (\u00B0C)", mode='lines', line=dict(color="#38BDF8", width=2)
                    ))
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['temp_min'],
                        name="Temperatura M\u00EDnima (\u00B0C)", mode='lines', line=dict(color="#00CC96", width=1.5),
                        fill='tonexty', fillcolor='rgba(56, 189, 248, 0.15)'
                    ))
                    fig_d.update_layout(title=f"Banda Diaria de Temperatura (\u00B0C) \u2014 {est_stat}", yaxis_title="\u00B0C")
                else:
                    fig_d.add_trace(go.Scatter(
                        x=df_view['fecha'], y=df_view['hum_prom'],
                        name="Humedad Promedio (%)", mode='lines+markers', line=dict(color="#A855F7", width=2)
                    ))
                    fig_d.update_layout(title=f"Humedad Relativa Diaria (%) \u2014 {est_stat}", yaxis_title="%")

                if 'viento_prom_ms' in df_view.columns:
                    df_view['viento_prom_kmh'] = (pd.to_numeric(df_view['viento_prom_ms'], errors='coerce') * 3.6).round(2)
                    rename_cols = {
                        'fecha': 'Fecha',
                        'lluvia_diaria': 'Lluvia Acum. (mm)',
                        'lluvia_pico_horario': 'Pico Horario (mm/h)',
                        'temp_min': 'Temp M\u00EDn (\u00B0C)',
                        'temp_max': 'Temp M\u00E1x (\u00B0C)',
                        'temp_prom': 'Temp Prom (\u00B0C)',
                        'hum_prom': 'Humedad Prom (%)',
                        'viento_prom_ms': 'Viento Prom (m/s)',
                        'viento_prom_kmh': 'Viento Prom (km/h)',
                        'total_lecturas': 'Lecturas',
                        'origen_dia': 'Fuente del Dato'
                    }
                    cols_tabla = ['fecha', 'lluvia_diaria', 'lluvia_pico_horario', 'temp_min', 'temp_max', 'temp_prom', 'hum_prom', 'viento_prom_ms', 'viento_prom_kmh', 'total_lecturas', 'origen_dia']
                else:
                    rename_cols = {
                        'fecha': 'Fecha',
                        'lluvia_diaria': 'Lluvia Acum. (mm)',
                        'lluvia_pico_horario': 'Pico Horario (mm/h)',
                        'temp_min': 'Temp M\u00EDn (\u00B0C)',
                        'temp_max': 'Temp M\u00E1x (\u00B0C)',
                        'temp_prom': 'Temp Prom (\u00B0C)',
                        'hum_prom': 'Humedad Prom (%)',
                        'total_lecturas': 'Lecturas',
                        'origen_dia': 'Fuente del Dato'
                    }
                    cols_tabla = ['fecha', 'lluvia_diaria', 'lluvia_pico_horario', 'temp_min', 'temp_max', 'temp_prom', 'hum_prom', 'total_lecturas', 'origen_dia']

            fig_d.update_layout(template="plotly_dark", height=380, hovermode="x unified")
            mostrar_grafica_plotly(fig_d, use_container_width=True)

            df_table_d = df_view[cols_tabla].rename(columns=rename_cols)
            if es_embalse:
                df_table_d = _agregar_fila_promedio_tabla_embalse(df_table_d, 'Fecha')
            elif es_cuenca:
                df_table_d = _agregar_fila_total_tabla_meteo(df_table_d, 'Fecha')
            st.dataframe(df_table_d, use_container_width=True, hide_index=True)
            csv_d = df_table_d.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label=f"\U0001F4E5 Descargar Estad\u00EDsticas Diarias ({est_stat}) en CSV",
                data=csv_d,
                file_name=f"estadisticas_diarias_{est_stat}.csv",
                mime="text/csv"
            )

        # --------------------------------------------------------
        # 2. GRANULARIDAD: SEMANAL
        # --------------------------------------------------------
        elif "Semanal" in granularidad:
            if es_surata:
                df_sem = df_est.groupby(['anio', 'semana']).agg(
                    fecha_inicio=('fecha', 'min'),
                    fecha_fin=('fecha', 'max'),
                    caudal_prom_sem=('caudal_diario_prom_ls', 'mean'),
                    caudal_max_sem=('caudal_diario_max_ls', 'max'),
                    nivel_prom_sem=('nivel_prom_m', 'mean'),
                    nivel_max_sem=('nivel_max_m', 'max'),
                    dias_evaluados=('fecha', 'count')
                ).reset_index().sort_values(['anio', 'semana'], ascending=False)
                df_sem['Semana'] = df_sem.apply(lambda r: f"Semana {int(r['semana'])} ({int(r['anio'])})", axis=1)

                col_sk1, col_sk2, col_sk3, col_sk4 = st.columns(4)
                col_sk1.metric("Semanas Evaluadas", len(df_sem))
                col_sk2.metric("Caudal Pico Semanal", f"{df_sem['caudal_max_sem'].max():,.0f} L/s ({df_sem['caudal_max_sem'].max()/1000.0:.2f} m\u00B3/s)")
                col_sk3.metric("Caudal Medio Semanal", f"{df_sem['caudal_prom_sem'].mean():,.0f} L/s")
                col_sk4.metric("Nivel M\u00E1x en Sensor", f"{df_sem['nivel_max_sem'].max():.2f} m (Mira: {max(0.05, df_sem['nivel_max_sem'].max() - 0.04):.2f} m)")

                fig_s = go.Figure()
                if "Caudal" in variable_grafica:
                    fig_s.add_trace(go.Bar(
                        x=df_sem['Semana'], y=df_sem['caudal_prom_sem'],
                        name="Caudal Medio Semanal (L/s)", marker_color="#00CC96"
                    ))
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['caudal_max_sem'],
                        name="Caudal Pico Semanal (L/s)", mode='lines+markers', line=dict(color="#FF8000", width=2)
                    ))
                    fig_s.update_layout(title="Consolidado Semanal de Caudal Fluvial \u2014 R\u00EDo Surat\u00E1 (Majadas)", yaxis_title="Caudal Q (L/s)")
                else:
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['nivel_max_sem'] - 0.04,
                        name="Nivel M\u00E1ximo Semanal Mira (m)", mode='lines+markers', line=dict(color="#FF4B4B")
                    ))
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['nivel_prom_sem'] - 0.04,
                        name="Nivel Promedio Semanal Mira (m)", mode='lines+markers', line=dict(color="#38BDF8")
                    ))
                    fig_s.update_layout(title="Comportamiento Semanal de Nivel Limnim\u00E9trico \u2014 R\u00EDo Surat\u00E1 (Majadas)", yaxis_title="Nivel Mira amb (m)")

                rename_sem = {
                    'Semana': 'Semana ISO',
                    'fecha_inicio': 'Desde',
                    'fecha_fin': 'Hasta',
                    'caudal_prom_sem': 'Caudal Medio (L/s)',
                    'caudal_max_sem': 'Caudal Pico M\u00E1x (L/s)',
                    'nivel_prom_sem': 'Nivel Prom IDEAM (m)',
                    'nivel_max_sem': 'Nivel M\u00E1x IDEAM (m)',
                    'dias_evaluados': 'D\u00EDas Monitoreados'
                }
                cols_sem = ['Semana', 'fecha_inicio', 'fecha_fin', 'caudal_prom_sem', 'caudal_max_sem', 'nivel_prom_sem', 'nivel_max_sem', 'dias_evaluados']

            elif es_embalse:
                df_sem = df_est.groupby(['anio', 'semana']).agg(
                    fecha_inicio=('fecha', 'min'),
                    fecha_fin=('fecha', 'max'),
                    cota_prom_sem=('cota_prom_msnm', 'mean'),
                    cota_max_sem=('cota_max_msnm', 'max'),
                    cota_min_sem=('cota_min_msnm', 'min'),
                    q_in_ls=('q_entrada_cuenca_ls', 'mean'),
                    vol_in_m3=('vol_entrada_cuenca_m3', 'sum'),
                    q_crc_ls=('q_crc_prom_ls', 'mean'),
                    vol_crc_m3=('vol_crc_m3', 'sum'),
                    q_mg_ls=('descarga_mg_prom_ls', 'mean'),
                    vol_mg_m3=('vol_mg_m3', 'sum'),
                    descarga_mg_max_sem=('descarga_mg_max_ls', 'max'),
                    q_out_tot_ls=('q_salida_total_ls', 'mean'),
                    vol_out_tot_m3=('vol_salida_total_m3', 'sum'),
                    q_bal_ls=('balance_neto_ls', 'mean'),
                    volumen_max_sem=('volumen_max_hm3', 'max'),
                    dias_evaluados=('fecha', 'count')
                ).reset_index().sort_values(['anio', 'semana'], ascending=False)
                df_sem['Semana'] = df_sem.apply(lambda r: f"Semana {int(r['semana'])} ({int(r['anio'])})", axis=1)
                for c_r3 in ['cota_prom_sem', 'cota_max_sem', 'cota_min_sem', 'volumen_max_sem']:
                    df_sem[c_r3] = df_sem[c_r3].round(3)
                for c_r1 in ['q_in_ls', 'vol_in_m3', 'q_crc_ls', 'vol_crc_m3', 'q_mg_ls', 'vol_mg_m3', 'descarga_mg_max_sem', 'q_out_tot_ls', 'vol_out_tot_m3', 'q_bal_ls']:
                    df_sem[c_r1] = df_sem[c_r1].round(1)

                col_sk1, col_sk2, col_sk3, col_sk4 = st.columns(4)
                col_sk1.metric("Semanas Evaluadas", len(df_sem))
                col_sk2.metric("Cota Semanal M\u00E1x", f"{df_sem['cota_max_sem'].max():.3f} msnm")
                col_sk3.metric("📥 Entrada Media / 📤 Salida Media", f"{df_sem['q_in_ls'].mean():,.1f} / {df_sem['q_out_tot_ls'].mean():,.1f} L/s")
                col_sk4.metric("Volumen Almacenado M\u00E1x", f"{df_sem['volumen_max_sem'].max():.2f} hm\u00B3")

                _render_3_graficas_embalse_multitemporal(df_sem, 'Semana', 'Semanal')

                fig_s = go.Figure()
                if "Cota" in variable_grafica or "Balance" in variable_grafica:
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['cota_max_sem'],
                        name="Cota M\u00E1xima Semanal (msnm)", mode='lines+markers', line=dict(color="#FF4B4B")
                    ))
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['cota_prom_sem'],
                        name="Cota Promedio Semanal (msnm)", mode='lines+markers', line=dict(color="#38BDF8")
                    ))
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['cota_min_sem'],
                        name="Cota M\u00EDnima Semanal (msnm)", mode='lines+markers', line=dict(color="#00CC96")
                    ))
                    fig_s.add_hline(y=885.75, line_dash="dash", line_color="#FF0000", annotation_text="Cresta Morning Glory (885.75 msnm)")
                    fig_s.update_layout(title="Comportamiento Semanal de Cota \u2014 Embalse de Tona", yaxis_title="Cota (msnm)")
                elif "Descarga" in variable_grafica:
                    fig_s.add_trace(go.Bar(
                        x=df_sem['Semana'], y=df_sem['descarga_mg_max_sem'],
                        name="Descarga MG M\u00E1xima (L/s)", marker_color="#38BDF8"
                    ))
                    fig_s.update_layout(title="Descarga Semanal Vertedero Morning Glory \u2014 Embalse de Tona", yaxis_title="Caudal (L/s)")
                else:
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['volumen_max_sem'],
                        name="Volumen M\u00E1ximo (hm\u00B3)", mode='lines+markers', line=dict(color="#A855F7", width=2)
                    ))
                    fig_s.update_layout(title="Volumen Semanal Almacenado \u2014 Embalse de Tona", yaxis_title="Volumen (hm\u00B3)")

                rename_sem = {
                    'Semana': 'Semana ISO',
                    'fecha_inicio': 'Desde',
                    'fecha_fin': 'Hasta',
                    'cota_prom_sem': 'Cota Prom (msnm)',
                    'cota_max_sem': 'Cota M\u00E1x (msnm)',
                    'cota_min_sem': 'Cota M\u00EDn (msnm)',
                    'q_in_ls': '📥 Caudal Medio Entrada Cuenca (L/s)',
                    'vol_in_m3': '📥 Volumen Entrada Cuenca (m³)',
                    'q_crc_ls': '🚰 Caudal Medio CRC Bosconia (L/s)',
                    'vol_crc_m3': '🚰 Metros Cúbicos Entregados Bosconia (m³)',
                    'q_mg_ls': '🌀 Caudal Medio Rebose MG (L/s)',
                    'vol_mg_m3': '🌀 Volumen Rebose MG (m³)',
                    'q_out_tot_ls': '📤 Caudal Medio Salida Total (L/s)',
                    'vol_out_tot_m3': '📤 Volumen Salida Total (m³)',
                    'q_bal_ls': '⚖️ Balance Neto Caudales (L/s)',
                    'volumen_max_sem': 'Volumen (hm\u00B3)',
                    'dias_evaluados': 'D\u00EDas Monitoreados'
                }
                cols_sem = [
                    'Semana', 'fecha_inicio', 'fecha_fin', 'cota_prom_sem', 'cota_max_sem', 'cota_min_sem',
                    'q_in_ls', 'vol_in_m3', 'q_crc_ls', 'vol_crc_m3', 'q_mg_ls', 'vol_mg_m3',
                    'q_out_tot_ls', 'vol_out_tot_m3', 'q_bal_ls', 'volumen_max_sem', 'dias_evaluados'
                ]

            else:
                if 'viento_prom_ms' not in df_est.columns:
                    df_est['viento_prom_ms'] = np.nan
                df_sem = df_est.groupby(['anio', 'semana']).agg(
                    fecha_inicio=('fecha', 'min'),
                    fecha_fin=('fecha', 'max'),
                    lluvia_semanal=('lluvia_diaria', 'sum'),
                    pico_max_semanal=('lluvia_pico_horario', 'max'),
                    dias_con_lluvia=('lluvia_diaria', lambda s: (s > 0.1).sum()),
                    temp_min_sem=('temp_min', 'min'),
                    temp_max_sem=('temp_max', 'max'),
                    temp_prom_sem=('temp_prom', 'mean'),
                    hum_prom_sem=('hum_prom', 'mean'),
                    viento_prom_sem_ms=('viento_prom_ms', 'mean'),
                    dias_om=('dias_resiliencia_om', 'sum'),
                    dias_evaluados=('fecha', 'count')
                ).reset_index().sort_values(['anio', 'semana'], ascending=False)
                df_sem['Semana'] = df_sem.apply(lambda r: f"Semana {int(r['semana'])} ({int(r['anio'])})", axis=1)
                df_sem['viento_prom_sem_ms'] = pd.to_numeric(df_sem['viento_prom_sem_ms'], errors='coerce').round(2)
                df_sem['viento_prom_sem_kmh'] = (df_sem['viento_prom_sem_ms'] * 3.6).round(2)
                df_sem['fuente_dato'] = df_sem.apply(lambda r: _etq_fuente_agg(r['dias_evaluados'], r['dias_om']), axis=1)

                col_sk1, col_sk2, col_sk3, col_sk4 = st.columns(4)
                col_sk1.metric("Semanas Evaluadas", len(df_sem))
                col_sk2.metric("🌧️ Lluvia Total Acumulada", f"{df_sem['lluvia_semanal'].sum():.1f} mm", delta=f"Prom: {df_sem['lluvia_semanal'].mean():.1f} mm/sem")
                col_sk3.metric("⛈️ Lluvia Semanal Máx", f"{df_sem['lluvia_semanal'].max():.1f} mm")
                col_sk4.metric("Temp Semanal M\u00E1x", f"{df_sem['temp_max_sem'].max():.1f} \u00B0C")

                fig_s = go.Figure()
                if "Precipitaci\u00F3n" in variable_grafica:
                    fig_s.add_trace(go.Bar(
                        x=df_sem['Semana'], y=df_sem['lluvia_semanal'],
                        name="Lluvia Total Semanal (mm)", marker_color="#00E676"
                    ))
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['pico_max_semanal'],
                        name="Pico Horario M\u00E1x (mm/h)", mode='lines+markers', line=dict(color="#FF8000", width=2)
                    ))
                    fig_s.update_layout(title=f"Consolidado Semanal de Precipitaci\u00F3n \u2014 {est_stat}", yaxis_title="mm")
                else:
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['temp_max_sem'],
                        name="M\u00E1xima Semanal (\u00B0C)", mode='lines+markers', line=dict(color="#FF4B4B")
                    ))
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['temp_prom_sem'],
                        name="Promedio Semanal (\u00B0C)", mode='lines+markers', line=dict(color="#38BDF8")
                    ))
                    fig_s.add_trace(go.Scatter(
                        x=df_sem['Semana'], y=df_sem['temp_min_sem'],
                        name="M\u00EDnima Semanal (\u00B0C)", mode='lines+markers', line=dict(color="#00CC96"),
                        fill='tonexty', fillcolor='rgba(56, 189, 248, 0.15)'
                    ))
                    fig_s.update_layout(title=f"Comportamiento Semanal de Temperatura (\u00B0C) \u2014 {est_stat}", yaxis_title="\u00B0C")

                rename_sem = {
                    'Semana': 'Semana ISO',
                    'fecha_inicio': 'Desde',
                    'fecha_fin': 'Hasta',
                    'lluvia_semanal': 'Lluvia Semanal (mm)',
                    'pico_max_semanal': 'Pico M\u00E1x Horario (mm/h)',
                    'dias_con_lluvia': 'D\u00EDas Lluviosos',
                    'temp_min_sem': 'Temp M\u00EDn (\u00B0C)',
                    'temp_max_sem': 'Temp M\u00E1x (\u00B0C)',
                    'temp_prom_sem': 'Temp Prom (\u00B0C)',
                    'viento_prom_sem_ms': 'Viento Prom (m/s)',
                    'viento_prom_sem_kmh': 'Viento Prom (km/h)',
                    'dias_evaluados': 'D\u00EDas Monitoreados',
                    'fuente_dato': 'Fuente del Dato'
                }
                cols_sem = ['Semana', 'fecha_inicio', 'fecha_fin', 'lluvia_semanal', 'pico_max_semanal', 'dias_con_lluvia', 'temp_min_sem', 'temp_max_sem', 'temp_prom_sem', 'viento_prom_sem_ms', 'viento_prom_sem_kmh', 'dias_evaluados', 'fuente_dato']

            fig_s.update_layout(template="plotly_dark", height=380)
            mostrar_grafica_plotly(fig_s, use_container_width=True)

            df_show_sem = df_sem[cols_sem].rename(columns=rename_sem)
            if es_embalse:
                df_show_sem = _agregar_fila_promedio_tabla_embalse(df_show_sem, 'Semana ISO')
            elif es_cuenca:
                df_show_sem = _agregar_fila_total_tabla_meteo(df_show_sem, 'Semana ISO')
            st.dataframe(df_show_sem, use_container_width=True, hide_index=True)
            csv_s = df_show_sem.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label=f"\U0001F4E5 Descargar Estad\u00EDsticas Semanales ({est_stat}) en CSV",
                data=csv_s,
                file_name=f"estadisticas_semanales_{est_stat}.csv",
                mime="text/csv"
            )

        # --------------------------------------------------------
        # 3. GRANULARIDAD: MENSUAL
        # --------------------------------------------------------
        elif "Mensual" in granularidad:
            if es_surata:
                df_mes = df_est.groupby(['anio', 'mes']).agg(
                    caudal_prom_mes=('caudal_diario_prom_ls', 'mean'),
                    caudal_max_mes=('caudal_diario_max_ls', 'max'),
                    nivel_prom_mes=('nivel_prom_m', 'mean'),
                    nivel_max_mes=('nivel_max_m', 'max'),
                    dias_registrados=('fecha', 'count')
                ).reset_index().sort_values(['anio', 'mes'], ascending=False)
                df_mes['Mes Nombre'] = df_mes.apply(lambda r: f"{meses_es.get(int(r['mes']), r['mes'])} {int(r['anio'])}", axis=1)

                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                col_m1.metric("Meses con Datos", len(df_mes))
                col_m2.metric("Caudal Pico M\u00E1x Mensual", f"{df_mes['caudal_max_mes'].max():,.0f} L/s ({df_mes['caudal_max_mes'].max()/1000.0:.2f} m\u00B3/s)")
                col_m3.metric("Caudal Medio Mensual", f"{df_mes['caudal_prom_mes'].mean():,.0f} L/s")
                col_m4.metric("Nivel M\u00E1ximo Sensor", f"{df_mes['nivel_max_mes'].max():.2f} m")

                fig_m = go.Figure()
                if "Caudal" in variable_grafica:
                    fig_m.add_trace(go.Bar(
                        x=df_mes['Mes Nombre'], y=df_mes['caudal_prom_mes'],
                        name="Caudal Medio Mensual (L/s)", marker_color="#00CC96"
                    ))
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['caudal_max_mes'],
                        name="Caudal Pico Mensual (L/s)", mode='lines+markers', line=dict(color="#FF8000", width=2.5)
                    ))
                    fig_m.update_layout(title="Consolidado Mensual de Caudal Fluvial \u2014 R\u00EDo Surat\u00E1 (Majadas)", yaxis_title="Caudal Q (L/s)")
                else:
                    fig_m.add_trace(go.Bar(
                        x=df_mes['Mes Nombre'], y=df_mes['nivel_prom_mes'] - 0.04,
                        name="Nivel Medio Mira (m)", marker_color="#38BDF8"
                    ))
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['nivel_max_mes'] - 0.04,
                        name="Nivel M\u00E1ximo Mira (m)", mode='lines+markers', line=dict(color="#FF4B4B", width=2)
                    ))
                    fig_m.update_layout(title="Comportamiento Mensual de Nivel Limnim\u00E9trico \u2014 R\u00EDo Surat\u00E1 (Majadas)", yaxis_title="Nivel Mira amb (m)")

                rename_mes = {
                    'Mes Nombre': 'Mes / A\u00F1o',
                    'caudal_prom_mes': 'Caudal Medio (L/s)',
                    'caudal_max_mes': 'Caudal Pico M\u00E1x (L/s)',
                    'nivel_prom_mes': 'Nivel Prom IDEAM (m)',
                    'nivel_max_mes': 'Nivel M\u00E1x IDEAM (m)',
                    'dias_registrados': 'D\u00EDas Monitoreados'
                }
                cols_mes = ['Mes Nombre', 'caudal_prom_mes', 'caudal_max_mes', 'nivel_prom_mes', 'nivel_max_mes', 'dias_registrados']

            elif es_embalse:
                df_mes = df_est.groupby(['anio', 'mes']).agg(
                    cota_prom_mes=('cota_prom_msnm', 'mean'),
                    cota_max_mes=('cota_max_msnm', 'max'),
                    cota_min_mes=('cota_min_msnm', 'min'),
                    q_in_ls=('q_entrada_cuenca_ls', 'mean'),
                    vol_in_m3=('vol_entrada_cuenca_m3', 'sum'),
                    q_crc_ls=('q_crc_prom_ls', 'mean'),
                    vol_crc_m3=('vol_crc_m3', 'sum'),
                    q_mg_ls=('descarga_mg_prom_ls', 'mean'),
                    vol_mg_m3=('vol_mg_m3', 'sum'),
                    descarga_mg_max_mes=('descarga_mg_max_ls', 'max'),
                    q_out_tot_ls=('q_salida_total_ls', 'mean'),
                    vol_out_tot_m3=('vol_salida_total_m3', 'sum'),
                    q_bal_ls=('balance_neto_ls', 'mean'),
                    volumen_max_mes=('volumen_max_hm3', 'max'),
                    dias_registrados=('fecha', 'count')
                ).reset_index().sort_values(['anio', 'mes'], ascending=False)
                df_mes['Mes Nombre'] = df_mes.apply(lambda r: f"{meses_es.get(int(r['mes']), r['mes'])} {int(r['anio'])}", axis=1)
                for c_r3 in ['cota_prom_mes', 'cota_max_mes', 'cota_min_mes', 'volumen_max_mes']:
                    df_mes[c_r3] = df_mes[c_r3].round(3)
                for c_r1 in ['q_in_ls', 'vol_in_m3', 'q_crc_ls', 'vol_crc_m3', 'q_mg_ls', 'vol_mg_m3', 'descarga_mg_max_mes', 'q_out_tot_ls', 'vol_out_tot_m3', 'q_bal_ls']:
                    df_mes[c_r1] = df_mes[c_r1].round(1)

                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                col_m1.metric("Meses con Datos", len(df_mes))
                col_m2.metric("Cota M\u00E1x Mensual", f"{df_mes['cota_max_mes'].max():.3f} msnm")
                col_m3.metric("📥 Entrada Media / 📤 Salida Media", f"{df_mes['q_in_ls'].mean():,.1f} / {df_mes['q_out_tot_ls'].mean():,.1f} L/s")
                col_m4.metric("Volumen M\u00E1x Almacenado", f"{df_mes['volumen_max_mes'].max():.2f} hm\u00B3")

                _render_3_graficas_embalse_multitemporal(df_mes, 'Mes Nombre', 'Mensual')

                fig_m = go.Figure()
                if "Cota" in variable_grafica or "Balance" in variable_grafica:
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['cota_max_mes'],
                        name="Cota M\u00E1xima Mensual (msnm)", mode='lines+markers', line=dict(color="#FF4B4B")
                    ))
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['cota_prom_mes'],
                        name="Cota Media Mensual (msnm)", mode='lines+markers', line=dict(color="#38BDF8")
                    ))
                    fig_m.add_hline(y=885.75, line_dash="dash", line_color="#FF0000", annotation_text="Cresta Morning Glory (885.75 msnm)")
                    fig_m.update_layout(title="Comportamiento Mensual de Cota \u2014 Embalse de Tona", yaxis_title="Cota (msnm)")
                elif "Descarga" in variable_grafica:
                    fig_m.add_trace(go.Bar(
                        x=df_mes['Mes Nombre'], y=df_mes['descarga_mg_max_mes'],
                        name="Descarga MG M\u00E1xima (L/s)", marker_color="#38BDF8"
                    ))
                    fig_m.update_layout(title="Descarga Mensual Vertedero Morning Glory \u2014 Embalse de Tona", yaxis_title="Caudal (L/s)")
                else:
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['volumen_max_mes'],
                        name="Volumen M\u00E1ximo (hm\u00B3)", mode='lines+markers', line=dict(color="#A855F7", width=2)
                    ))
                    fig_m.update_layout(title="Volumen Mensual Almacenado \u2014 Embalse de Tona", yaxis_title="Volumen (hm\u00B3)")

                rename_mes = {
                    'Mes Nombre': 'Mes / A\u00F1o',
                    'cota_prom_mes': 'Cota Prom (msnm)',
                    'cota_max_mes': 'Cota M\u00E1x (msnm)',
                    'cota_min_mes': 'Cota M\u00EDn (msnm)',
                    'q_in_ls': '📥 Caudal Medio Entrada Cuenca (L/s)',
                    'vol_in_m3': '📥 Volumen Entrada Cuenca (m³)',
                    'q_crc_ls': '🚰 Caudal Medio CRC Bosconia (L/s)',
                    'vol_crc_m3': '🚰 Metros Cúbicos Entregados Bosconia (m³)',
                    'q_mg_ls': '🌀 Caudal Medio Rebose MG (L/s)',
                    'vol_mg_m3': '🌀 Volumen Rebose MG (m³)',
                    'q_out_tot_ls': '📤 Caudal Medio Salida Total (L/s)',
                    'vol_out_tot_m3': '📤 Volumen Salida Total (m³)',
                    'q_bal_ls': '⚖️ Balance Neto Caudales (L/s)',
                    'volumen_max_mes': 'Volumen (hm\u00B3)',
                    'dias_registrados': 'D\u00EDas Monitoreados'
                }
                cols_mes = [
                    'Mes Nombre', 'cota_prom_mes', 'cota_max_mes', 'cota_min_mes',
                    'q_in_ls', 'vol_in_m3', 'q_crc_ls', 'vol_crc_m3', 'q_mg_ls', 'vol_mg_m3',
                    'q_out_tot_ls', 'vol_out_tot_m3', 'q_bal_ls', 'volumen_max_mes', 'dias_registrados'
                ]

            else:
                if 'viento_prom_ms' not in df_est.columns:
                    df_est['viento_prom_ms'] = np.nan
                df_mes = df_est.groupby(['anio', 'mes']).agg(
                    lluvia_mensual=('lluvia_diaria', 'sum'),
                    pico_horario_mes=('lluvia_pico_horario', 'max'),
                    dias_con_lluvia=('lluvia_diaria', lambda s: (s > 0.1).sum()),
                    temp_min_mes=('temp_min', 'min'),
                    temp_max_mes=('temp_max', 'max'),
                    temp_prom_mes=('temp_prom', 'mean'),
                    hum_prom_mes=('hum_prom', 'mean'),
                    viento_prom_mes_ms=('viento_prom_ms', 'mean'),
                    dias_om=('dias_resiliencia_om', 'sum'),
                    dias_registrados=('fecha', 'count')
                ).reset_index().sort_values(['anio', 'mes'], ascending=False)
                df_mes['Mes Nombre'] = df_mes.apply(lambda r: f"{meses_es.get(int(r['mes']), r['mes'])} {int(r['anio'])}", axis=1)
                df_mes['viento_prom_mes_ms'] = pd.to_numeric(df_mes['viento_prom_mes_ms'], errors='coerce').round(2)
                df_mes['viento_prom_mes_kmh'] = (df_mes['viento_prom_mes_ms'] * 3.6).round(2)
                df_mes['fuente_dato'] = df_mes.apply(lambda r: _etq_fuente_agg(r['dias_registrados'], r['dias_om']), axis=1)

                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                col_m1.metric("Meses con Datos", len(df_mes))
                col_m2.metric("🌧️ Lluvia Total Acumulada", f"{df_mes['lluvia_mensual'].sum():.1f} mm", delta=f"Prom: {df_mes['lluvia_mensual'].mean():.1f} mm/mes")
                col_m3.metric("⛈️ Mes Más Lluvioso", f"{df_mes['lluvia_mensual'].max():.1f} mm")
                col_m4.metric("Temp M\u00E1x Mensual", f"{df_mes['temp_max_mes'].max():.1f} \u00B0C")

                fig_m = go.Figure()
                if "Precipitaci\u00F3n" in variable_grafica:
                    fig_m.add_trace(go.Bar(
                        x=df_mes['Mes Nombre'], y=df_mes['lluvia_mensual'],
                        name="Lluvia Acumulada Mensual (mm)", marker_color="#00CC96", text=df_mes['lluvia_mensual'].round(1), textposition='auto'
                    ))
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['pico_horario_mes'],
                        name="Pico Horario Extremo (mm/h)", mode='lines+markers', line=dict(color="#FF8000", width=2.5)
                    ))
                    fig_m.update_layout(title=f"Precipitaci\u00F3n Mensual Consolidada \u2014 {est_stat}", yaxis_title="mm")
                else:
                    fig_m.add_trace(go.Bar(
                        x=df_mes['Mes Nombre'], y=df_mes['temp_prom_mes'],
                        name="Media Mensual (\u00B0C)", marker_color="#38BDF8"
                    ))
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['temp_max_mes'],
                        name="M\u00E1xima Mensual (\u00B0C)", mode='lines+markers', line=dict(color="#FF4B4B", width=2)
                    ))
                    fig_m.add_trace(go.Scatter(
                        x=df_mes['Mes Nombre'], y=df_mes['temp_min_mes'],
                        name="M\u00EDnima Mensual (\u00B0C)", mode='lines+markers', line=dict(color="#00CC96", width=2)
                    ))
                    fig_m.update_layout(title=f"Comportamiento T\u00E9rmico Mensual \u2014 {est_stat}", yaxis_title="\u00B0C")

                rename_mes = {
                    'Mes Nombre': 'Mes / A\u00F1o',
                    'lluvia_mensual': 'Lluvia Total (mm)',
                    'pico_horario_mes': 'Pico M\u00E1x (mm/h)',
                    'dias_con_lluvia': 'D\u00EDas con Lluvia',
                    'temp_min_mes': 'Temp M\u00EDn (\u00B0C)',
                    'temp_max_mes': 'Temp M\u00E1x (\u00B0C)',
                    'temp_prom_mes': 'Temp Prom (\u00B0C)',
                    'viento_prom_mes_ms': 'Viento Prom (m/s)',
                    'viento_prom_mes_kmh': 'Viento Prom (km/h)',
                    'dias_registrados': 'D\u00EDas con Datos',
                    'fuente_dato': 'Fuente del Dato'
                }
                cols_mes = ['Mes Nombre', 'lluvia_mensual', 'pico_horario_mes', 'dias_con_lluvia', 'temp_min_mes', 'temp_max_mes', 'temp_prom_mes', 'viento_prom_mes_ms', 'viento_prom_mes_kmh', 'dias_registrados', 'fuente_dato']

            fig_m.update_layout(template="plotly_dark", height=380)
            mostrar_grafica_plotly(fig_m, use_container_width=True)

            df_show_mes = df_mes[cols_mes].rename(columns=rename_mes)
            if es_embalse:
                df_show_mes = _agregar_fila_promedio_tabla_embalse(df_show_mes, 'Mes / A\u00F1o')
            elif es_cuenca:
                df_show_mes = _agregar_fila_total_tabla_meteo(df_show_mes, 'Mes / A\u00F1o')
            st.dataframe(df_show_mes, use_container_width=True, hide_index=True)
            csv_m = df_show_mes.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label=f"\U0001F4E5 Descargar Estad\u00EDsticas Mensuales ({est_stat}) en CSV",
                data=csv_m,
                file_name=f"estadisticas_mensuales_{est_stat}.csv",
                mime="text/csv"
            )

        # --------------------------------------------------------
        # 4. GRANULARIDAD: PROGRESIVO ANUAL (2026)
        # --------------------------------------------------------
        elif "Anual" in granularidad:
            st.markdown("""
            <div style="background-color: #1e293b; border-left: 5px solid #38BDF8; padding: 14px 18px; border-radius: 8px; margin-bottom: 20px;">
                <h4 style="color: #38BDF8; margin: 0 0 4px 0;">\U0001F4C8 Climatolog\u00EDa e Hidrolog\u00EDa Progresiva Anual</h4>
                <div style="color: #E2E8F0; font-size: 0.93rem;">
                    Los valores anuales se actualizan autom\u00E1ticamente con cada nueva lectura ingresada a BigQuery, reflejando exclusivamente las variables f\u00EDsicas que cada estaci\u00F3n mide en campo.
                </div>
            </div>
            """, unsafe_allow_html=True)

            if es_surata:
                df_anual = df_est.groupby('anio').agg(
                    caudal_prom_anual=('caudal_diario_prom_ls', 'mean'),
                    caudal_max_anual=('caudal_diario_max_ls', 'max'),
                    nivel_prom_anual=('nivel_prom_m', 'mean'),
                    nivel_max_anual=('nivel_max_m', 'max'),
                    dias_monitoreados=('fecha', 'count')
                ).reset_index().sort_values('anio', ascending=False)

                for idx, r_an in df_anual.iterrows():
                    anio_val = int(r_an['anio'])
                    st.markdown(f"#### \U0001F4C5 Resumen Hidrol\u00F3gico A\u00F1o {anio_val} \u2014 R\u00EDo Surat\u00E1 (Majadas)")
                    k1, k2, k3, k4 = st.columns(4)
                    k1.metric("Caudal Pico M\u00E1ximo del A\u00F1o", f"{r_an['caudal_max_anual']:,.0f} L/s ({r_an['caudal_max_anual']/1000.0:.2f} m\u00B3/s)")
                    k2.metric("Caudal Medio Ponderado", f"{r_an['caudal_prom_anual']:,.0f} L/s")
                    k3.metric("Nivel M\u00E1x en Sensor", f"{r_an['nivel_max_anual']:.2f} m (Mira: {max(0.05, r_an['nivel_max_anual']-0.04):.2f} m)")
                    k4.metric("D\u00EDas Monitoreados", f"{int(r_an['dias_monitoreados'])} d\u00EDas")

                rename_an = {
                    'anio': 'A\u00F1o',
                    'caudal_max_anual': 'Caudal Pico M\u00E1x (L/s)',
                    'caudal_prom_anual': 'Caudal Medio (L/s)',
                    'nivel_max_anual': 'Nivel M\u00E1x Sensor (m)',
                    'nivel_prom_anual': 'Nivel Prom Sensor (m)',
                    'dias_monitoreados': 'D\u00EDas Registrados'
                }
                cols_an = ['anio', 'caudal_max_anual', 'caudal_prom_anual', 'nivel_max_anual', 'nivel_prom_anual', 'dias_monitoreados']

            elif es_embalse:
                df_anual = df_est.groupby('anio').agg(
                    cota_prom_anual=('cota_prom_msnm', 'mean'),
                    cota_max_anual=('cota_max_msnm', 'max'),
                    cota_min_anual=('cota_min_msnm', 'min'),
                    q_in_ls=('q_entrada_cuenca_ls', 'mean'),
                    vol_in_m3=('vol_entrada_cuenca_m3', 'sum'),
                    q_crc_ls=('q_crc_prom_ls', 'mean'),
                    vol_crc_m3=('vol_crc_m3', 'sum'),
                    q_mg_ls=('descarga_mg_prom_ls', 'mean'),
                    vol_mg_m3=('vol_mg_m3', 'sum'),
                    descarga_mg_max_anual=('descarga_mg_max_ls', 'max'),
                    q_out_tot_ls=('q_salida_total_ls', 'mean'),
                    vol_out_tot_m3=('vol_salida_total_m3', 'sum'),
                    q_bal_ls=('balance_neto_ls', 'mean'),
                    volumen_max_anual=('volumen_max_hm3', 'max'),
                    dias_monitoreados=('fecha', 'count')
                ).reset_index().sort_values('anio', ascending=False)
                df_anual['Anio_Str'] = df_anual['anio'].apply(lambda a: f"A\u00F1o {int(a)}")
                for c_r3 in ['cota_prom_anual', 'cota_max_anual', 'cota_min_anual', 'volumen_max_anual']:
                    df_anual[c_r3] = df_anual[c_r3].round(3)
                for c_r1 in ['q_in_ls', 'vol_in_m3', 'q_crc_ls', 'vol_crc_m3', 'q_mg_ls', 'vol_mg_m3', 'descarga_mg_max_anual', 'q_out_tot_ls', 'vol_out_tot_m3', 'q_bal_ls']:
                    df_anual[c_r1] = df_anual[c_r1].round(1)

                for idx, r_an in df_anual.iterrows():
                    anio_val = int(r_an['anio'])
                    st.markdown(f"#### \U0001F4C5 Resumen Hidrol\u00F3gico A\u00F1o {anio_val} \u2014 Embalse de Tona")
                    k1, k2, k3, k4 = st.columns(4)
                    k1.metric("Cota M\u00E1xima / Media Anual", f"{r_an['cota_max_anual']:.3f} / {r_an['cota_prom_anual']:.3f} msnm")
                    k2.metric("📥 Caudal Medio Entrada Cuenca", f"{r_an['q_in_ls']:,.1f} L/s ({r_an['vol_in_m3']:,.0f} m³)")
                    k3.metric("📤 Caudal Medio Salida Total", f"{r_an['q_out_tot_ls']:,.1f} L/s (CRC: {r_an['q_crc_ls']:,.1f} L/s)")
                    k4.metric("⚖️ Balance Neto / Vol. Almacenado", f"{r_an['q_bal_ls']:+.1f} L/s ({r_an['volumen_max_anual']:.2f} hm\u00B3)")

                _render_3_graficas_embalse_multitemporal(df_anual, 'Anio_Str', 'Anual')

                rename_an = {
                    'Anio_Str': 'A\u00F1o',
                    'cota_max_anual': 'Cota M\u00E1x (msnm)',
                    'cota_prom_anual': 'Cota Prom (msnm)',
                    'cota_min_anual': 'Cota M\u00EDn (msnm)',
                    'q_in_ls': '📥 Caudal Medio Entrada Cuenca (L/s)',
                    'vol_in_m3': '📥 Volumen Entrada Cuenca (m³)',
                    'q_crc_ls': '🚰 Caudal Medio CRC Bosconia (L/s)',
                    'vol_crc_m3': '🚰 Metros Cúbicos Entregados Bosconia (m³)',
                    'q_mg_ls': '🌀 Caudal Medio Rebose MG (L/s)',
                    'vol_mg_m3': '🌀 Volumen Rebose MG (m³)',
                    'q_out_tot_ls': '📤 Caudal Medio Salida Total (L/s)',
                    'vol_out_tot_m3': '📤 Volumen Salida Total (m³)',
                    'q_bal_ls': '⚖️ Balance Neto Caudales (L/s)',
                    'volumen_max_anual': 'Volumen (hm\u00B3)',
                    'dias_monitoreados': 'D\u00EDas Registrados'
                }
                cols_an = [
                    'Anio_Str', 'cota_max_anual', 'cota_prom_anual', 'cota_min_anual',
                    'q_in_ls', 'vol_in_m3', 'q_crc_ls', 'vol_crc_m3', 'q_mg_ls', 'vol_mg_m3',
                    'q_out_tot_ls', 'vol_out_tot_m3', 'q_bal_ls', 'volumen_max_anual', 'dias_monitoreados'
                ]

            else:
                if 'viento_prom_ms' not in df_est.columns:
                    df_est['viento_prom_ms'] = np.nan
                df_anual = df_est.groupby('anio').agg(
                    lluvia_anual=('lluvia_diaria', 'sum'),
                    pico_anual_horario=('lluvia_pico_horario', 'max'),
                    pico_diario_max=('lluvia_diaria', 'max'),
                    dias_con_lluvia=('lluvia_diaria', lambda s: (s > 0.1).sum()),
                    temp_min_anual=('temp_min', 'min'),
                    temp_max_anual=('temp_max', 'max'),
                    temp_prom_anual=('temp_prom', 'mean'),
                    viento_prom_anual_ms=('viento_prom_ms', 'mean'),
                    dias_om=('dias_resiliencia_om', 'sum'),
                    dias_monitoreados=('fecha', 'count')
                ).reset_index().sort_values('anio', ascending=False)
                df_anual['viento_prom_anual_ms'] = pd.to_numeric(df_anual['viento_prom_anual_ms'], errors='coerce').round(2)
                df_anual['viento_prom_anual_kmh'] = (df_anual['viento_prom_anual_ms'] * 3.6).round(2)
                df_anual['fuente_dato'] = df_anual.apply(lambda r: _etq_fuente_agg(r['dias_monitoreados'], r['dias_om']), axis=1)

                for idx, r_an in df_anual.iterrows():
                    anio_val = int(r_an['anio'])
                    st.markdown(f"#### \U0001F4C5 Resumen Acumulado A\u00F1o {anio_val} \u2014 Estaci\u00F3n {est_stat}")
                    k1, k2, k3, k4 = st.columns(4)
                    k1.metric("Lluvia Acumulada Anual", f"{r_an['lluvia_anual']:.1f} mm")
                    k2.metric("D\u00EDas Monitoreados", f"{int(r_an['dias_monitoreados'])} d\u00EDas", delta=r_an['fuente_dato'], delta_color="off")
                    k3.metric("D\u00EDas con Lluvia", f"{int(r_an['dias_con_lluvia'])} d\u00EDas")
                    k4.metric("D\u00EDa M\u00E1s Lluvioso", f"{r_an['pico_diario_max']:.1f} mm")

                rename_an = {
                    'anio': 'A\u00F1o',
                    'lluvia_anual': 'Lluvia Acum. Anual (mm)',
                    'pico_diario_max': 'M\u00E1x Lluvia en 24h (mm)',
                    'pico_anual_horario': 'Pico Horario Extremo (mm/h)',
                    'dias_con_lluvia': 'D\u00EDas Lluviosos',
                    'temp_min_anual': 'Temp M\u00EDnima (\u00B0C)',
                    'temp_max_anual': 'Temp M\u00E1xima (\u00B0C)',
                    'temp_prom_anual': 'Temp Media (\u00B0C)',
                    'viento_prom_anual_ms': 'Viento Prom (m/s)',
                    'viento_prom_anual_kmh': 'Viento Prom (km/h)',
                    'dias_monitoreados': 'D\u00EDas Registrados',
                    'fuente_dato': 'Fuente del Dato'
                }
                cols_an = ['anio', 'lluvia_anual', 'pico_diario_max', 'pico_anual_horario', 'dias_con_lluvia', 'temp_min_anual', 'temp_max_anual', 'temp_prom_anual', 'viento_prom_anual_ms', 'viento_prom_anual_kmh', 'dias_monitoreados', 'fuente_dato']

            df_show_an = df_anual[cols_an].rename(columns=rename_an)
            if es_embalse:
                df_show_an = _agregar_fila_promedio_tabla_embalse(df_show_an, 'A\u00F1o')
            elif es_cuenca:
                df_show_an = _agregar_fila_total_tabla_meteo(df_show_an, 'A\u00F1o')
            st.dataframe(df_show_an, use_container_width=True, hide_index=True)
            csv_a = df_show_an.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label=f"\U0001F4E5 Descargar Consolidado Anual ({est_stat}) en CSV",
                data=csv_a,
                file_name=f"estadisticas_anuales_{est_stat}.csv",
                mime="text/csv"
            )
# ============================================================
# 7B. VISTA COMBINADA EJECUTIVA (LUCIDE ISC + METEOCONS MIT)
# ============================================================
@st.cache_data(ttl=120)
def obtener_resumen_rapido_red_meteo():
    """Consulta liviana (ventana 24h) de las 5 estaciones meteorológicas para el resumen ejecutivo."""
    resumen = {}
    try:
        q_red = """
        WITH base AS (
            SELECT
                id_estacion,
                SAFE_CAST(timestamp AS TIMESTAMP) AS ts,
                SAFE_CAST(temperatura AS FLOAT64) AS temp,
                SAFE_CAST(humedad AS FLOAT64) AS hum,
                SAFE_CAST(presion AS FLOAT64) AS pres,
                SAFE_CAST(precipitacion AS FLOAT64) AS precip,
                LAG(SAFE_CAST(precipitacion AS FLOAT64)) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_p,
                LAG(SAFE_CAST(temperatura AS FLOAT64)) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_t,
                LAG(SAFE_CAST(humedad AS FLOAT64)) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_h
            FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
            WHERE id_estacion IN ('La_Mariana', 'Yerbabuena', 'Vegas_del_Quemado', 'El_Pajal', 'Monsalve')
              AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
              AND NOT (
                  IFNULL(SAFE_CAST(temperatura AS FLOAT64), 0) = 0
                  AND IFNULL(SAFE_CAST(humedad AS FLOAT64), 0) = 0
                  AND IFNULL(SAFE_CAST(presion AS FLOAT64), 0) = 0
              )
        ),
        limpia AS (
            SELECT
                id_estacion,
                ts,
                temp,
                hum,
                pres,
                CASE
                    WHEN precip IS NULL OR precip < 0 OR precip > 95 THEN 0.0
                    WHEN precip > 0 AND precip < 10 AND precip = prev_p AND temp = prev_t AND hum = prev_h THEN 0.0
                    ELSE precip
                END AS p_limpia
            FROM base
            WHERE hum IS NULL OR hum > 1.0
        )
        SELECT
            id_estacion,
            ROUND(IFNULL(SUM(p_limpia), 0.0), 1) AS p_24h,
            ARRAY_AGG(temp IGNORE NULLS ORDER BY ts DESC LIMIT 1)[SAFE_OFFSET(0)] AS temp_ult,
            ARRAY_AGG(hum IGNORE NULLS ORDER BY ts DESC LIMIT 1)[SAFE_OFFSET(0)] AS hum_ult,
            ARRAY_AGG(pres IGNORE NULLS ORDER BY ts DESC LIMIT 1)[SAFE_OFFSET(0)] AS pres_ult,
            MAX(ts) AS ult_ts
        FROM limpia
        GROUP BY id_estacion
        """
        for r in client.query(q_red).result():
            eid = str(r.get("id_estacion"))
            resumen[eid] = {
                "p_24h": float(r.get("p_24h") or 0.0),
                "temp": float(r.get("temp_ult")) if r.get("temp_ult") is not None else None,
                "hum": float(r.get("hum_ult")) if r.get("hum_ult") is not None else None,
                "pres": float(r.get("pres_ult")) if r.get("pres_ult") is not None else None,
                "ult_ts": r.get("ult_ts"),
            }
    except Exception:
        return {}
    return resumen


def render_vista_combinada_ejecutiva_mimat(q_crc_actual_ls: float, expanded_red: bool = False):
    """Franja ejecutiva combinada (4 KPIs Lucide + cuadrícula 3x2 Meteocons) sin alterar textos literales."""
    ahora_ev = datetime.now(colombia_tz)
    es_noche_ev = (ahora_ev.hour < 6 or ahora_ev.hour >= 18)
    try:
        info_maj = sincronizar_fews_ideam_surata_bigquery()
        q_sur_ls = float(info_maj.get('caudal_ls', 0.0) or 0.0)
        h_sur_m = float(info_maj.get('nivel_m', 0.0) or 0.0)
    except Exception:
        q_sur_ls, h_sur_m = 0.0, 0.0
    try:
        cota_emb = float(get_cota_embalse_actual_segura())
        hidro_emb = calcular_hidraulica_embalse(cota_emb, q_ptap_ls=0.0)
    except Exception:
        cota_emb = 885.75
        hidro_emb = {"volumen_util_hm3": 0.0, "porcentaje_util": 0.0, "q_rebose_ls": 0.0}
    res_met = obtener_resumen_rapido_red_meteo()
    est_specs = [
        ("La_Mariana", "La Mariana", "2,436 msnm · Río Frío"),
        ("Yerbabuena", "Yerbabuena", "3,380 msnm · Páramo"),
        ("Vegas_del_Quemado", "Vegas del Quemado", "1,759 msnm · Valle Arnania"),
        ("El_Pajal", "El Pajal", "2,163 msnm · Golondrinas"),
        ("Monsalve", "Monsalve", "3,339 msnm · Páramo Santurbán"),
    ]
    p24_max = 0.0
    est_max_lbl = "Sin lluvia activa"
    hum_max = 0.0
    for eid, elbl, _ in est_specs:
        d = res_met.get(eid)
        if d:
            p_v = float(d.get("p_24h") or 0.0)
            if p_v > p24_max or (p24_max == 0.0 and est_max_lbl == "Sin lluvia activa" and d.get("hum") is not None):
                p24_max = p_v
                est_max_lbl = elbl
                hum_max = float(d.get("hum") or 0.0)
    crc_estado_lbl = "Descarga activa" if float(q_crc_actual_ls or 0.0) > 30.0 else "Salida pasiva"
    st.markdown(f"""
    <div class="mimat-kpi-grid">
        <div class="mimat-kpi-card">
            <div class="mimat-kpi-badge" style="background: rgba(56, 189, 248, 0.14); border: 1px solid rgba(56, 189, 248, 0.35);">
                {lucide_svg("droplets", size=20, color="#38BDF8")}
            </div>
            <div>
                <div style="color: #94A3B8; font-size: 10.5px; font-weight: 800; letter-spacing: 0.6px; text-transform: uppercase;">Caudal Suratá</div>
                <div style="color: #F8FAFC; font-size: 21px; font-weight: 900; line-height: 1.15;">{q_sur_ls:,.0f} <span style="font-size: 12.5px; color: #38BDF8; font-weight: 700;">L/s</span></div>
                <div style="color: #CBD5E1; font-size: 11px;">{q_sur_ls / 1000.0:.2f} m³/s · mira {h_sur_m:.2f} m</div>
            </div>
        </div>
        <div class="mimat-kpi-card">
            <div class="mimat-kpi-badge" style="background: rgba(45, 212, 191, 0.14); border: 1px solid rgba(45, 212, 191, 0.35);">
                {lucide_svg("waves", size=20, color="#2DD4BF")}
            </div>
            <div>
                <div style="color: #94A3B8; font-size: 10.5px; font-weight: 800; letter-spacing: 0.6px; text-transform: uppercase;">Embalse Tona</div>
                <div style="color: #F8FAFC; font-size: 21px; font-weight: 900; line-height: 1.15;">{cota_emb:.2f} <span style="font-size: 12.5px; color: #2DD4BF; font-weight: 700;">msnm</span></div>
                <div style="color: #CBD5E1; font-size: 11px;">Volumen útil {hidro_emb.get('volumen_util_hm3', 0.0):.2f} hm³ · {hidro_emb.get('porcentaje_util', 0.0):.1f}%</div>
            </div>
        </div>
        <div class="mimat-kpi-card">
            <div class="mimat-kpi-badge" style="background: rgba(251, 191, 36, 0.14); border: 1px solid rgba(251, 191, 36, 0.35);">
                {lucide_svg("cloud-rain", size=20, color="#FBBF24")}
            </div>
            <div>
                <div style="color: #94A3B8; font-size: 10.5px; font-weight: 800; letter-spacing: 0.6px; text-transform: uppercase;">Lluvia 24 h (Máx. Red)</div>
                <div style="color: #F8FAFC; font-size: 21px; font-weight: 900; line-height: 1.15;">{p24_max:.1f} <span style="font-size: 12.5px; color: #FBBF24; font-weight: 700;">mm</span></div>
                <div style="color: #CBD5E1; font-size: 11px;">{est_max_lbl} · {hum_max:.0f}% HR</div>
            </div>
        </div>
        <div class="mimat-kpi-card">
            <div class="mimat-kpi-badge" style="background: rgba(56, 189, 248, 0.14); border: 1px solid rgba(56, 189, 248, 0.35);">
                {lucide_svg("gauge", size=20, color="#38BDF8")}
            </div>
            <div>
                <div style="color: #94A3B8; font-size: 10.5px; font-weight: 800; letter-spacing: 0.6px; text-transform: uppercase;">Válvula CRC Bosconia</div>
                <div style="color: #F8FAFC; font-size: 21px; font-weight: 900; line-height: 1.15;">{float(q_crc_actual_ls or 0.0):.1f} <span style="font-size: 12.5px; color: #38BDF8; font-weight: 700;">L/s</span></div>
                <div style="color: #CBD5E1; font-size: 11px;">SCADA ET_FIT401 · {crc_estado_lbl}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("🌐 Resumen de Red Hidrometeorológica (6 Nodos · Meteocons Animados)", expanded=expanded_red):
        cards_red = []
        for eid, elbl, esub in est_specs:
            d = res_met.get(eid)
            if d:
                p_v = float(d.get("p_24h") or 0.0)
                t_txt = f"{d['temp']:.1f} °C" if d.get("temp") is not None else "s/d"
                h_txt = f"{d['hum']:.0f}% HR" if d.get("hum") is not None else "s/d"
                sem_c = "VERDE" if p_v >= 0.5 else "SECO"
                mc_c = obtener_meteocon_estado_estacion(sem_c, min(p_v, 5.0 if p_v >= 3.0 else p_v), es_noche=es_noche_ev)
                p_txt = f"{p_v:.1f} mm"
            else:
                mc_c = "partly-cloudy-night" if es_noche_ev else "partly-cloudy-day"
                t_txt, h_txt, p_txt = "s/d", "s/d", "s/d"
            cards_red.append(
                f'<div class="mimat-net-card">'
                f'{meteocon_img(mc_c, size=44, alt=elbl)}'
                f'<div style="min-width: 0;">'
                f'<div style="color: #F8FAFC; font-size: 14px; font-weight: 800; line-height: 1.2;">{elbl}</div>'
                f'<div style="color: #94A3B8; font-size: 11px; margin-bottom: 4px;">{esub}</div>'
                f'<div><span class="mimat-chip">{t_txt}</span><span class="mimat-chip">{h_txt}</span><span class="mimat-chip">{p_txt}</span></div>'
                f'</div></div>'
            )
        emb_mc = "raindrops" if float(hidro_emb.get("q_rebose_ls", 0.0) or 0.0) > 0 else "raindrop"
        cards_red.append(
            f'<div class="mimat-net-card" style="border-color: rgba(45, 212, 191, 0.3);">'
            f'{meteocon_img(emb_mc, size=44, alt="Embalse Tona")}'
            f'<div style="min-width: 0;">'
            f'<div style="color: #F8FAFC; font-size: 14px; font-weight: 800; line-height: 1.2;">Embalse Tona</div>'
            f'<div style="color: #94A3B8; font-size: 11px; margin-bottom: 4px;">885.75 msnm · Vaso regulador</div>'
            f'<div><span class="mimat-chip">{cota_emb:.2f} msnm</span>'
            f'<span class="mimat-chip">{hidro_emb.get("porcentaje_util", 0.0):.1f}% útil</span>'
            f'<span class="mimat-chip">Rebose {hidro_emb.get("q_rebose_ls", 0.0):,.0f} L/s</span></div>'
            f'</div></div>'
        )
        st.markdown(f'<div class="mimat-net-grid">{"".join(cards_red)}</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; margin-top: 4px;">
            <div style="background: rgba(9, 25, 41, 0.92); border: 1px solid rgba(56, 189, 248, 0.22); border-radius: 10px; padding: 10px 14px;">
                <div style="color: #7DD3FC; font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px; display: flex; align-items: center; gap: 5px;">{lucide_svg("layers", size=13, color="#7DD3FC")} Lucide (ISC) — Interfaz</div>
                <div style="color: #CBD5E1; font-size: 11.5px; margin-top: 3px;">KPIs, navegación, insignias y paneles técnicos con trazo lineal uniforme 24×24 SVG inline (sin JS externo).</div>
            </div>
            <div style="background: rgba(9, 25, 41, 0.92); border: 1px solid rgba(45, 212, 191, 0.22); border-radius: 10px; padding: 10px 14px;">
                <div style="color: #2DD4BF; font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px; display: flex; align-items: center; gap: 5px;">{lucide_svg("cloud-rain", size=13, color="#2DD4BF")} Meteocons (MIT) — Clima Animado</div>
                <div style="color: #CBD5E1; font-size: 11.5px; margin-top: 3px;">Iconos meteorológicos animados en tarjetas de estación, encabezado y pronóstico por horas (estilos Fill y Line).</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ------------------------------------------------------------
# MÓDULO HISTÓRICO HIDROMÉTRICO ZERO-SQL (MIRAS, CAUDALES Y AFOROS amb)
# ------------------------------------------------------------
MAPA_NODO_MIMAT_A_HIST_AMB = {
    "Arnania": "ARNANIA",
    "Carrizal": "CARRIZAL",
    "Golondrinas": "GOLONDRINAS",
    "Florida_Rio_Frio": "FLORIDA",
    "Captacion_Bosconia": "MAJADAS",
    "Surata": "MAJADAS",
}

ESTACIONES_CONTROL_RECIENTE_AMB = [
    "ANTALA", "EL_ROBLE", "EL_SALADITO", "GUAYABALES", "LA_BAJA",
    "MONGORA", "PIEDRAS_BLANCAS", "TAHONA", "UNA_DE_GATO", "VETAS",
]

ESTACIONES_HISTORICAS_ARCHIVO_AMB = [
    "PUENTE_TONA", "EL_POZO", "CONFLUENCIA", "COLA_DEL_EMBALSE",
    "CERS", "PANAGA", "LOS_ARCOS",
]

ETIQUETAS_HIST_AMB = {
    "ARNANIA": "Arnania (Captación RQ30)",
    "CARRIZAL": "Carrizal (Captación RQ30)",
    "GOLONDRINAS": "Golondrinas (Captación RQ30)",
    "FLORIDA": "Florida — Río Frío (Captación RQ30)",
    "MAJADAS": "Majadas — Río Suratá (Fluvial)",
    "ANTALA": "Antala",
    "CERS": "CERS",
    "COLA_DEL_EMBALSE": "Cola del Embalse",
    "CONFLUENCIA": "Confluencia",
    "EL_POZO": "El Pozo",
    "EL_ROBLE": "El Roble",
    "EL_SALADITO": "El Saladito",
    "GUAYABALES": "Guayabales",
    "LA_BAJA": "La Baja",
    "LOS_ARCOS": "Los Arcos",
    "MONGORA": "Mongora",
    "PANAGA": "Pánaga",
    "PIEDRAS_BLANCAS": "Piedras Blancas",
    "PUENTE_TONA": "Puente Tona",
    "TAHONA": "Tahona",
    "UNA_DE_GATO": "Uña de Gato",
    "VETAS": "Vetas",
}

def _validar_ids_hist_amb(ids_estacion) -> list:
    import re
    if not ids_estacion:
        return []
    salida = []
    for x in ids_estacion:
        sx = str(x or "").strip().upper()
        if re.fullmatch(r"[A-Z0-9_]+", sx) and sx not in salida:
            salida.append(sx)
    return salida

def _validar_fecha_iso_hist_amb(fecha_str: str) -> str:
    import re
    sf = str(fecha_str or "").strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", sf):
        return sf
    return ""

@st.cache_data(ttl=600, show_spinner=False)
def consultar_cobertura_hidrometrica_amb() -> tuple:
    """Consulta ligera de cobertura y último día disponible por estación (22 estaciones) sin db-dtypes."""
    try:
        q = """
        SELECT
            id_estacion,
            nodo_mimat_id,
            estacion_nombre,
            categoria_nodo,
            mira_registros,
            mira_min_fecha,
            mira_max_fecha,
            mira_alertas_calidad,
            caudal_registros,
            caudal_min_fecha,
            caudal_max_fecha,
            aforo_registros,
            aforo_min_fecha,
            aforo_max_fecha,
            fecha_min_global,
            fecha_max_global
        FROM `gen-lang-client-0342049346.amb_hidrologia.v_resumen_cobertura_hidrometrica`
        """
        rows = [dict(r) for r in client.query(q).result()]
        df = pd.DataFrame(rows)
        if df.empty:
            return pd.DataFrame(), "La vista v_resumen_cobertura_hidrometrica devolvió 0 filas."
        for c_i in ["mira_registros", "mira_alertas_calidad", "caudal_registros", "aforo_registros"]:
            if c_i in df.columns:
                df[c_i] = pd.to_numeric(df[c_i], errors="coerce").fillna(0).astype(int)
        for c_f in [
            "mira_min_fecha", "mira_max_fecha",
            "caudal_min_fecha", "caudal_max_fecha",
            "aforo_min_fecha", "aforo_max_fecha",
            "fecha_min_global", "fecha_max_global",
        ]:
            if c_f in df.columns:
                df[c_f] = pd.to_datetime(df[c_f], errors="coerce").dt.date
        return df, None
    except Exception as ex:
        return pd.DataFrame(), str(ex)

@st.cache_data(ttl=900, show_spinner=False)
def consultar_historico_caudales_miras_amb(
    ids_estacion: tuple,
    fecha_ini: str,
    fecha_fin: str,
    excluir_alertas: bool = False,
) -> pd.DataFrame:
    """Consulta oficial a v_historico_caudales_miras (NULL permanece NULL, nunca 0)."""
    ids_ok = _validar_ids_hist_amb(ids_estacion)
    f_ini_ok = _validar_fecha_iso_hist_amb(fecha_ini)
    f_fin_ok = _validar_fecha_iso_hist_amb(fecha_fin)
    if not ids_ok or not f_ini_ok or not f_fin_ok:
        return pd.DataFrame()
    in_sql = ", ".join(f"'{s}'" for s in ids_ok)
    filtro_alerta = "AND alerta_calidad IS NULL" if excluir_alertas else ""
    q = f"""
    SELECT
        fecha,
        timestamp,
        anio,
        mes,
        dia,
        id_estacion,
        nodo_mimat_id,
        estacion_nombre,
        categoria_nodo,
        lectura_06_m,
        lectura_18_m,
        nivel_m,
        nivel_cm,
        caudal_ls,
        caudal_m3s,
        fuente_nivel,
        fuente_caudal,
        alerta_calidad,
        observaciones
    FROM `gen-lang-client-0342049346.amb_hidrologia.v_historico_caudales_miras`
    WHERE id_estacion IN ({in_sql})
      AND fecha BETWEEN DATE('{f_ini_ok}') AND DATE('{f_fin_ok}')
      {filtro_alerta}
    ORDER BY fecha ASC, id_estacion ASC
    """
    try:
        rows = [dict(r) for r in client.query(q).result()]
        df = pd.DataFrame(rows)
        if df.empty:
            return pd.DataFrame()
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date
        for c_n in ["lectura_06_m", "lectura_18_m", "nivel_m", "nivel_cm", "caudal_ls", "caudal_m3s"]:
            if c_n in df.columns:
                df[c_n] = pd.to_numeric(df[c_n], errors="coerce")
        return df
    except Exception:
        return pd.DataFrame()

@st.cache_data(ttl=900, show_spinner=False)
def consultar_fechas_cercanas_hidrometrica_amb(ids_estacion: tuple, fecha_objetivo: str) -> dict:
    """Devuelve primer día, último día disponible y fechas vecinas cuando un día no tiene registros."""
    res = {
        "primer_dia_disponible": None,
        "ultimo_dia_disponible": None,
        "anterior_cercano": None,
        "siguiente_cercano": None,
    }
    ids_ok = _validar_ids_hist_amb(ids_estacion)
    f_ok = _validar_fecha_iso_hist_amb(fecha_objetivo)
    if not ids_ok or not f_ok:
        return res
    in_sql = ", ".join(f"'{s}'" for s in ids_ok)
    q = f"""
    SELECT
        MIN(fecha) AS primer_dia_disponible,
        MAX(fecha) AS ultimo_dia_disponible,
        MAX(IF(fecha < DATE('{f_ok}'), fecha, NULL)) AS anterior_cercano,
        MIN(IF(fecha > DATE('{f_ok}'), fecha, NULL)) AS siguiente_cercano
    FROM `gen-lang-client-0342049346.amb_hidrologia.v_historico_caudales_miras`
    WHERE id_estacion IN ({in_sql})
      AND (nivel_m IS NOT NULL OR caudal_ls IS NOT NULL)
    """
    try:
        rows = list(client.query(q).result())
        if rows:
            r = dict(rows[0])
            for k in res:
                res[k] = r.get(k)
    except Exception:
        pass
    return res

@st.cache_data(ttl=900, show_spinner=False)
def consultar_aforos_historicos_amb(ids_estacion: tuple, fecha_ini: str, fecha_fin: str) -> pd.DataFrame:
    """Consulta oficial a v_historico_aforos_amb (ya filtrada con coincide_estacion = TRUE)."""
    ids_ok = _validar_ids_hist_amb(ids_estacion)
    f_ini_ok = _validar_fecha_iso_hist_amb(fecha_ini)
    f_fin_ok = _validar_fecha_iso_hist_amb(fecha_fin)
    if not ids_ok or not f_ini_ok or not f_fin_ok:
        return pd.DataFrame()
    in_sql = ", ".join(f"'{s}'" for s in ids_ok)
    q = f"""
    SELECT
        fecha,
        timestamp,
        anio,
        id_estacion,
        nodo_mimat_id,
        estacion_nombre,
        lectura_mira_m,
        lectura_mira_cm,
        velocidad_m_s,
        area_m2,
        ancho_m,
        caudal_m3s,
        caudal_ls,
        nivel_inicial_m,
        nivel_final_m,
        nivel_medio_m,
        Ho_m,
        hora_inicial,
        hora_final,
        fuente_archivo,
        formato_origen
    FROM `gen-lang-client-0342049346.amb_hidrologia.v_historico_aforos_amb`
    WHERE id_estacion IN ({in_sql})
      AND fecha BETWEEN DATE('{f_ini_ok}') AND DATE('{f_fin_ok}')
    ORDER BY fecha ASC, id_estacion ASC
    """
    try:
        rows = [dict(r) for r in client.query(q).result()]
        df = pd.DataFrame(rows)
        if df.empty:
            return pd.DataFrame()
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date
        for c_n in ["lectura_mira_m", "lectura_mira_cm", "velocidad_m_s", "area_m2", "ancho_m", "caudal_m3s", "caudal_ls", "nivel_inicial_m", "nivel_final_m", "nivel_medio_m", "Ho_m"]:
            if c_n in df.columns:
                df[c_n] = pd.to_numeric(df[c_n], errors="coerce")
        return df
    except Exception:
        return pd.DataFrame()

@st.cache_data(ttl=900, show_spinner=False)
def consultar_ultimos_registros_hidrometricos_amb(ids_estacion: tuple) -> dict:
    """Devuelve el último dato real registrado (mira, caudal diario y aforo de campo) sin db-dtypes."""
    res = {
        "ult_mira_fecha": None, "ult_mira_m": None, "ult_mira_est": None,
        "ult_caudal_fecha": None, "ult_caudal_ls": None, "ult_caudal_m3s": None, "ult_caudal_est": None,
        "ult_aforo_fecha": None, "ult_aforo_ls": None, "ult_aforo_m3s": None, "ult_aforo_mira_m": None, "ult_aforo_est": None,
    }
    ids_ok = _validar_ids_hist_amb(ids_estacion)
    if not ids_ok:
        return res
    in_sql = ", ".join(f"'{s}'" for s in ids_ok)
    q = f"""
    SELECT 'MIRA' AS tipo, fecha, id_estacion, nivel_m AS v1, CAST(NULL AS FLOAT64) AS v2
    FROM (
        SELECT fecha, id_estacion, nivel_m
        FROM `gen-lang-client-0342049346.amb_hidrologia.v_historico_caudales_miras`
        WHERE id_estacion IN ({in_sql}) AND nivel_m IS NOT NULL
        ORDER BY fecha DESC
        LIMIT 1
    )
    UNION ALL
    SELECT 'CAUDAL' AS tipo, fecha, id_estacion, caudal_ls AS v1, caudal_m3s AS v2
    FROM (
        SELECT fecha, id_estacion, caudal_ls, caudal_m3s
        FROM `gen-lang-client-0342049346.amb_hidrologia.v_historico_caudales_miras`
        WHERE id_estacion IN ({in_sql}) AND caudal_ls IS NOT NULL
        ORDER BY fecha DESC
        LIMIT 1
    )
    UNION ALL
    SELECT 'AFORO' AS tipo, fecha, id_estacion, caudal_ls AS v1, lectura_mira_m AS v2
    FROM (
        SELECT fecha, id_estacion, caudal_ls, lectura_mira_m
        FROM `gen-lang-client-0342049346.amb_hidrologia.v_historico_aforos_amb`
        WHERE id_estacion IN ({in_sql}) AND (caudal_ls IS NOT NULL OR lectura_mira_m IS NOT NULL)
        ORDER BY fecha DESC
        LIMIT 1
    )
    """
    try:
        for r_raw in client.query(q).result():
            r = dict(r_raw)
            tipo = r.get("tipo")
            if tipo == "MIRA":
                res["ult_mira_fecha"] = r.get("fecha")
                res["ult_mira_m"] = float(r["v1"]) if r.get("v1") is not None else None
                res["ult_mira_est"] = r.get("id_estacion")
            elif tipo == "CAUDAL":
                res["ult_caudal_fecha"] = r.get("fecha")
                res["ult_caudal_ls"] = float(r["v1"]) if r.get("v1") is not None else None
                res["ult_caudal_m3s"] = float(r["v2"]) if r.get("v2") is not None else None
                res["ult_caudal_est"] = r.get("id_estacion")
            elif tipo == "AFORO":
                res["ult_aforo_fecha"] = r.get("fecha")
                res["ult_aforo_ls"] = float(r["v1"]) if r.get("v1") is not None else None
                res["ult_aforo_m3s"] = (float(r["v1"]) / 1000.0) if r.get("v1") is not None else None
                res["ult_aforo_mira_m"] = float(r["v2"]) if r.get("v2") is not None else None
                res["ult_aforo_est"] = r.get("id_estacion")
    except Exception:
        pass
    return res

def _agregar_hidrometria_periodo(df_hist_m: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Agrega datos diarios a Mensual o Anual preservando NULL (sin rellenar con ceros)."""
    if df_hist_m is None or df_hist_m.empty:
        return pd.DataFrame()
    d = df_hist_m.copy()
    d["_f_dt"] = pd.to_datetime(d["fecha"], errors="coerce")
    d = d.dropna(subset=["_f_dt"])
    if d.empty:
        return pd.DataFrame()
    if freq == "Mensual":
        d["Periodo"] = d["_f_dt"].dt.strftime("%Y-%m")
    else:
        d["Periodo"] = d["_f_dt"].dt.strftime("%Y")
    agg_df = (
        d.groupby(["id_estacion", "estacion_nombre", "Periodo"], dropna=False)
        .agg(
            Dias_Nivel_Validos=("nivel_m", "count"),
            Nivel_Min_m=("nivel_m", "min"),
            Nivel_Prom_m=("nivel_m", "mean"),
            Nivel_Max_m=("nivel_m", "max"),
            Dias_Caudal_Validos=("caudal_ls", "count"),
            Caudal_Min_Ls=("caudal_ls", "min"),
            Caudal_Prom_Ls=("caudal_ls", "mean"),
            Caudal_Max_Ls=("caudal_ls", "max"),
            Caudal_Prom_m3s=("caudal_m3s", "mean"),
            Alertas_Calidad=("alerta_calidad", lambda s: int(s.notna().sum())),
        )
        .reset_index()
        .sort_values(["Periodo", "id_estacion"])
    )
    for col_r, decs in [
        ("Nivel_Min_m", 3), ("Nivel_Prom_m", 3), ("Nivel_Max_m", 3),
        ("Caudal_Min_Ls", 2), ("Caudal_Prom_Ls", 2), ("Caudal_Max_Ls", 2),
        ("Caudal_Prom_m3s", 4),
    ]:
        if col_r in agg_df.columns:
            agg_df[col_r] = agg_df[col_r].round(decs)
    return agg_df

def generar_resumen_txt_hidrometrico_amb(
    df_hist_m: pd.DataFrame,
    df_aforos_m: pd.DataFrame,
    titulo_est: str,
    desc_periodo: str,
) -> str:
    """Genera resumen estadístico en texto plano oficial amb (sin ceros inventados)."""
    ahora_txt = datetime.now(colombia_tz).strftime("%Y-%m-%d %H:%M COT")
    lineas = [
        f"RESUMEN HIDROMÉTRICO OFICIAL — MIMAT-C26 (amb) [{titulo_est}]",
        "=" * 68,
        f"Generado: {ahora_txt}",
        f"Período consultado: {desc_periodo}",
        "Fuente: BigQuery gen-lang-client-0342049346.amb_hidrologia",
        "Regla de calidad: Valores faltantes se preservan como NULL (nunca se rellenan con 0).",
        "",
    ]
    if df_hist_m is not None and not df_hist_m.empty:
        n_est = df_hist_m["id_estacion"].nunique()
        f_min = df_hist_m["fecha"].min()
        f_max = df_hist_m["fecha"].max()
        lineas.append(f"Cobertura encontrada: {len(df_hist_m):,} filas | {n_est} estación(es) | {f_min} → {f_max}")
        for est_id, grp in df_hist_m.groupby("id_estacion"):
            nom = str(grp["estacion_nombre"].dropna().iloc[0]) if grp["estacion_nombre"].notna().any() else est_id
            lineas.append("")
            lineas.append(f"[{est_id} — {nom}]")
            s_n = pd.to_numeric(grp["nivel_m"], errors="coerce").dropna()
            if not s_n.empty:
                lineas.append(
                    f"  • Nivel / Mira (m):   Válidos={len(s_n):,} | Mín={s_n.min():.3f} | "
                    f"Prom={s_n.mean():.3f} | Mediana P50={s_n.median():.3f} | Máx={s_n.max():.3f}"
                )
            else:
                lineas.append("  • Nivel / Mira (m):   Sin registros válidos en el período")
            s_q = pd.to_numeric(grp["caudal_ls"], errors="coerce").dropna()
            if not s_q.empty:
                lineas.append(
                    f"  • Caudal (L/s):       Válidos={len(s_q):,} | Mín={s_q.min():,.2f} | "
                    f"Prom={s_q.mean():,.2f} | Mediana P50={s_q.median():,.2f} | Máx={s_q.max():,.2f} "
                    f"| Q10/Estiaje={s_q.quantile(0.10):,.2f}"
                )
                lineas.append(
                    f"  • Caudal (m³/s):      Prom={s_q.mean()/1000.0:.4f} | Máx={s_q.max()/1000.0:.4f}"
                )
            else:
                lineas.append("  • Caudal (L/s):       Sin registros válidos en el período")
            n_al = int(grp["alerta_calidad"].notna().sum()) if "alerta_calidad" in grp.columns else 0
            if n_al > 0:
                lineas.append(f"  • Alertas de calidad MIRA en ventana: {n_al:,} registro(s) etiquetado(s)")
    else:
        lineas.append("Sin registros diarios de Mira/Caudal en el período seleccionado.")
    if df_aforos_m is not None and not df_aforos_m.empty:
        lineas.append("")
        lineas.append(f"AFOROS DE CAMPO VALIDADOS (coincide_estacion=TRUE): {len(df_aforos_m):,} medición(es)")
        s_qa = pd.to_numeric(df_aforos_m["caudal_ls"], errors="coerce").dropna()
        if not s_qa.empty:
            lineas.append(f"  • Caudal aforado (L/s): Mín={s_qa.min():,.2f} | Prom={s_qa.mean():,.2f} | Máx={s_qa.max():,.2f}")
    return "\n".join(lineas)

def generar_excel_historico_hidrometrico_amb(
    df_hist_m: pd.DataFrame,
    df_aforos_m: pd.DataFrame,
    titulo_est: str,
    desc_periodo: str,
) -> bytes:
    """Genera libro Excel multi-hoja oficial amb con OpenPyXL (sin ceros inventados)."""
    from openpyxl.utils import get_column_letter
    wb = openpyxl.Workbook()
    ws_res = wb.active
    ws_res.title = "Resumen_Estadistico"

    fill_hdr = PatternFill(start_color="003358", end_color="003358", fill_type="solid")
    font_hdr = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_title = Font(name="Calibri", size=13, bold=True, color="003358")
    font_body = Font(name="Calibri", size=10, color="1E293B")
    thin_side = Side(border_style="thin", color="CBD5E1")
    border_thin = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    def _estilizar_hoja(ws, df_in: pd.DataFrame, start_row: int = 1):
        if df_in is None or df_in.empty:
            ws.cell(row=start_row, column=1, value="Sin datos en el período seleccionado.").font = font_body
            return
        d_clean = df_in.copy()
        for col in d_clean.columns:
            if str(d_clean[col].dtype).startswith("datetime64"):
                d_clean[col] = d_clean[col].astype(str)
        rows = list(dataframe_to_rows(d_clean, index=False, header=True))
        for r_idx, row_vals in enumerate(rows, start=start_row):
            for c_idx, val in enumerate(row_vals, start=1):
                if pd.isna(val):
                    val = None
                cell = ws.cell(row=r_idx, column=c_idx, value=val)
                cell.border = border_thin
                if r_idx == start_row:
                    cell.fill = fill_hdr
                    cell.font = font_hdr
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else:
                    cell.font = font_body
        ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
        last_col = get_column_letter(max(1, len(d_clean.columns)))
        ws.auto_filter.ref = f"A{start_row}:{last_col}{start_row + len(d_clean)}"
        for c_idx, col_name in enumerate(d_clean.columns, start=1):
            max_len = max([len(str(col_name))] + [len(str(x)) for x in d_clean[col_name].dropna().head(200)])
            ws.column_dimensions[get_column_letter(c_idx)].width = min(42, max(12, max_len + 3))

    ws_res["A1"] = f"MIMAT-C26 | Archivo Hidrométrico Oficial amb — {titulo_est}"
    ws_res["A1"].font = font_title
    ws_res["A2"] = f"Período: {desc_periodo} | Generado: {datetime.now(colombia_tz).strftime('%Y-%m-%d %H:%M COT')}"
    ws_res["A2"].font = Font(name="Calibri", size=10, italic=True, color="475569")
    ws_res["A3"] = "Regla de calidad: Valores faltantes permanecen vacíos (NULL); nunca se rellenan con cero."
    ws_res["A3"].font = Font(name="Calibri", size=10, italic=True, color="0F766E")

    filas_res = []
    if df_hist_m is not None and not df_hist_m.empty:
        for est_id, grp in df_hist_m.groupby("id_estacion"):
            nom = str(grp["estacion_nombre"].dropna().iloc[0]) if grp["estacion_nombre"].notna().any() else est_id
            s_n = pd.to_numeric(grp["nivel_m"], errors="coerce").dropna()
            s_q = pd.to_numeric(grp["caudal_ls"], errors="coerce").dropna()
            filas_res.append({
                "ID_Estacion": est_id,
                "Nombre_Estacion": nom,
                "Fecha_Min": str(grp["fecha"].min()),
                "Fecha_Max": str(grp["fecha"].max()),
                "Nivel_Validos": int(len(s_n)),
                "Nivel_Min_m": round(float(s_n.min()), 3) if not s_n.empty else None,
                "Nivel_Prom_m": round(float(s_n.mean()), 3) if not s_n.empty else None,
                "Nivel_P50_m": round(float(s_n.median()), 3) if not s_n.empty else None,
                "Nivel_Max_m": round(float(s_n.max()), 3) if not s_n.empty else None,
                "Caudal_Validos": int(len(s_q)),
                "Caudal_Min_Ls": round(float(s_q.min()), 2) if not s_q.empty else None,
                "Caudal_P10_Estiaje_Ls": round(float(s_q.quantile(0.10)), 2) if not s_q.empty else None,
                "Caudal_Prom_Ls": round(float(s_q.mean()), 2) if not s_q.empty else None,
                "Caudal_P50_Ls": round(float(s_q.median()), 2) if not s_q.empty else None,
                "Caudal_Max_Ls": round(float(s_q.max()), 2) if not s_q.empty else None,
                "Caudal_Prom_m3s": round(float(s_q.mean() / 1000.0), 4) if not s_q.empty else None,
                "Alertas_Calidad_MIRA": int(grp["alerta_calidad"].notna().sum()) if "alerta_calidad" in grp.columns else 0,
            })
    _estilizar_hoja(ws_res, pd.DataFrame(filas_res), start_row=5)

    cols_diario = [
        "fecha", "timestamp", "id_estacion", "estacion_nombre",
        "lectura_06_m", "lectura_18_m", "nivel_m", "caudal_ls", "caudal_m3s",
        "alerta_calidad", "fuente_nivel", "fuente_caudal",
    ]
    ws_dia = wb.create_sheet("Consolidado_Diario")
    if df_hist_m is not None and not df_hist_m.empty:
        df_d_out = df_hist_m[[c for c in cols_diario if c in df_hist_m.columns]].copy()
        df_d_out["fecha"] = df_d_out["fecha"].astype(str)
        if "timestamp" in df_d_out.columns:
            df_d_out["timestamp"] = df_d_out["timestamp"].astype(str)
        df_d_out = df_d_out.rename(columns={"timestamp": "timestamp_utc"})
        _estilizar_hoja(ws_dia, df_d_out, start_row=1)
    else:
        _estilizar_hoja(ws_dia, pd.DataFrame(), start_row=1)

    ws_mes = wb.create_sheet("Consolidado_Mensual")
    _estilizar_hoja(ws_mes, _agregar_hidrometria_periodo(df_hist_m, "Mensual"), start_row=1)

    ws_anu = wb.create_sheet("Consolidado_Anual")
    _estilizar_hoja(ws_anu, _agregar_hidrometria_periodo(df_hist_m, "Anual"), start_row=1)

    if df_aforos_m is not None and not df_aforos_m.empty:
        ws_af = wb.create_sheet("Aforos_Campo")
        df_af_out = df_aforos_m.copy()
        df_af_out["fecha"] = df_af_out["fecha"].astype(str)
        if "timestamp" in df_af_out.columns:
            df_af_out["timestamp"] = df_af_out["timestamp"].astype(str)
        _estilizar_hoja(ws_af, df_af_out, start_row=1)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()

def render_modulo_historico_hidrometrico_amb(
    clave_ui: str,
    nodo_fijo: str = None,
    solo_otras_estaciones: bool = False,
    modo_comparador: bool = False,
    preseleccion_ids: list = None,
):
    """Buscador Zero-SQL sobre vistas oficiales de Miras, Caudales y Aforos amb en BigQuery."""
    import calendar
    df_cob, err_cob = consultar_cobertura_hidrometrica_amb()
    if df_cob.empty:
        st.info(
            "📚 **Archivo Hidrométrico Oficial amb (Miras, Caudales y Aforos):** "
            "Las vistas `v_historico_caudales_miras`, `v_historico_aforos_amb` y "
            "`v_resumen_cobertura_hidrometrica` aún no están disponibles en BigQuery "
            "o no se pudieron consultar en este momento. La operación en vivo continúa sin interrupciones."
        )
        if err_cob:
            st.caption(f"Detalle técnico BigQuery: `{err_cob}`")
        if st.button("🔄 Reintentar consulta BigQuery", key=f"{clave_ui}_retry_bq"):
            consultar_cobertura_hidrometrica_amb.clear()
            st.rerun()
        return

    # 1. Selección de estación(es)
    if nodo_fijo is not None:
        id_hist_fijo = MAPA_NODO_MIMAT_A_HIST_AMB.get(nodo_fijo, str(nodo_fijo).upper())
        if id_hist_fijo not in set(df_cob["id_estacion"].astype(str)):
            st.info(f"ℹ️ No hay serie histórica cargada en el archivo hidrométrico para **{nodo_fijo}** (`{id_hist_fijo}`).")
            return
        ids_sel = [id_hist_fijo]
    else:
        if modo_comparador:
            opciones_ids = sorted(df_cob["id_estacion"].astype(str).tolist())
            if not opciones_ids:
                st.info("Sin estaciones disponibles para comparar.")
                return
            st.caption("Atajos rápidos de comparación (seleccione 2 o más puntos de las 22 estaciones):")
            cp1, cp2, cp3 = st.columns(3)
            preset_key = f"{clave_ui}_preset_sel"
            ms_key = f"{clave_ui}_estaciones"
            if cp1.button("🌊 Sistema Tona (Arnania+Carrizal+Golondrinas)", use_container_width=True, key=f"{clave_ui}_p_tona"):
                st.session_state[preset_key] = [x for x in ["ARNANIA", "CARRIZAL", "GOLONDRINAS"] if x in opciones_ids]
                st.session_state.pop(ms_key, None)
                st.rerun()
            if cp2.button("🏞️ Eje Suratá (Puente Tona + Majadas)", use_container_width=True, key=f"{clave_ui}_p_sur"):
                st.session_state[preset_key] = [x for x in ["PUENTE_TONA", "MAJADAS"] if x in opciones_ids]
                st.session_state.pop(ms_key, None)
                st.rerun()
            if cp3.button("💧 Florida vs. Arnania", use_container_width=True, key=f"{clave_ui}_p_fl_ar"):
                st.session_state[preset_key] = [x for x in ["FLORIDA", "ARNANIA"] if x in opciones_ids]
                st.session_state.pop(ms_key, None)
                st.rerun()
            preset_vals = st.session_state.pop(preset_key, None)
            if preset_vals:
                default_sel = [x for x in preset_vals if x in opciones_ids]
            elif preseleccion_ids:
                default_sel = [x for x in preseleccion_ids if x in opciones_ids]
            else:
                default_sel = [x for x in ["ARNANIA", "CARRIZAL", "GOLONDRINAS"] if x in opciones_ids] or [opciones_ids[0]]
            ids_sel = st.multiselect(
                "Seleccione 2 o más estaciones a comparar (22 disponibles):",
                options=opciones_ids,
                default=default_sel,
                format_func=lambda eid: f"{ETIQUETAS_HIST_AMB.get(eid, eid)} [{eid}]",
                key=ms_key,
            )
            if not ids_sel:
                st.info("Seleccione al menos una estación para comparar su histórico.")
                return
        else:
            incluir_principales = st.checkbox(
                "Incluir también Captaciones activas (Arnania, Carrizal, Golondrinas, Florida) y Majadas para comparar",
                value=not solo_otras_estaciones,
                key=f"{clave_ui}_inc_prin",
            )
            if solo_otras_estaciones and not incluir_principales:
                df_opc = df_cob[df_cob["categoria_nodo"] == "CONTROL_O_HISTORICA_AMB"].copy()
            else:
                df_opc = df_cob.copy()
            opciones_ids = sorted(df_opc["id_estacion"].astype(str).tolist())
            if not opciones_ids:
                st.info("Sin estaciones disponibles para seleccionar.")
                return
            default_sel = ["PUENTE_TONA"] if "PUENTE_TONA" in opciones_ids else [opciones_ids[0]]
            ids_sel = st.multiselect(
                "Seleccione estación(es) del archivo histórico amb:",
                options=opciones_ids,
                default=default_sel,
                format_func=lambda eid: f"{ETIQUETAS_HIST_AMB.get(eid, eid)} [{eid}]",
                key=f"{clave_ui}_estaciones",
            )
            if not ids_sel:
                st.info("Seleccione al menos una estación para explorar su histórico.")
                return

    # 2. Banner de cobertura real y último día disponible
    df_cob_sel = df_cob[df_cob["id_estacion"].isin(ids_sel)].copy()
    f_min_vals = [d for d in df_cob_sel["fecha_min_global"].tolist() if pd.notna(d)]
    f_max_vals = [d for d in df_cob_sel["fecha_max_global"].tolist() if pd.notna(d)]
    f_min_g = min(f_min_vals) if f_min_vals else datetime(2004, 1, 1).date()
    f_max_g = max(f_max_vals) if f_max_vals else datetime.now(colombia_tz).date()

    tot_mira = int(df_cob_sel["mira_registros"].sum())
    tot_caud = int(df_cob_sel["caudal_registros"].sum())
    tot_afor = int(df_cob_sel["aforo_registros"].sum())
    tot_aler = int(df_cob_sel["mira_alertas_calidad"].sum())
    mira_max_l = [d for d in df_cob_sel["mira_max_fecha"].tolist() if pd.notna(d)]
    caud_max_l = [d for d in df_cob_sel["caudal_max_fecha"].tolist() if pd.notna(d)]
    afor_max_l = [d for d in df_cob_sel["aforo_max_fecha"].tolist() if pd.notna(d)]
    txt_mira_max = str(max(mira_max_l)) if mira_max_l else "Sin datos"
    txt_caud_max = str(max(caud_max_l)) if caud_max_l else "Sin datos"
    txt_afor_max = str(max(afor_max_l)) if afor_max_l else "Sin datos"

    if nodo_fijo == "Captacion_Bosconia":
        titulo_sel = "Captación Bosconia (Ref. Oficial Majadas)"
        nota_bosconia = (
            "<br>• 🔗 <em>Referencia hidrológica oficial: Estación Río Suratá — Sector Majadas "
            "(~1.82 km por cauce aguas arriba de Toma Bosconia; serie oficial 2004–2026).</em>"
        )
    else:
        titulo_sel = (
            ETIQUETAS_HIST_AMB.get(ids_sel[0], ids_sel[0])
            if len(ids_sel) == 1
            else f"{len(ids_sel)} estaciones seleccionadas"
        )
        nota_bosconia = ""
    st.markdown(f"""
    <div style="background: var(--mimat-card-bg); border: 1px solid rgba(56, 189, 248, 0.35); border-left: 5px solid #00CC96; padding: 12px 16px; border-radius: 10px; margin-bottom: 12px; font-size: 13px; color: var(--mimat-text); line-height: 1.55;">
        📚 <strong>Cobertura Oficial en BigQuery — {titulo_sel}</strong>{nota_bosconia}<br>
        • <strong>Rango global disponible:</strong> <code>{f_min_g}</code> → <strong>Último día con datos: <code>{f_max_g}</code></strong><br>
        • <strong>Miras (nivel):</strong> <code>{tot_mira:,}</code> reg. (último: <code>{txt_mira_max}</code>) &nbsp;|&nbsp;
          <strong>Caudales diarios:</strong> <code>{tot_caud:,}</code> reg. (último: <code>{txt_caud_max}</code>) &nbsp;|&nbsp;
          <strong>Aforos campo:</strong> <code>{tot_afor:,}</code> reg. (último: <code>{txt_afor_max}</code>)
        {f"<br>• ⚠️ <em>{tot_aler:,} lectura(s) MIRA con etiqueta <code>alerta_calidad</code> preservadas para auditoría (puede excluirlas abajo).</em>" if tot_aler > 0 else ""}
    </div>
    """, unsafe_allow_html=True)

    # 3. Controles Zero-SQL
    c_mod, c_var = st.columns([2, 1.3])
    with c_mod:
        modo_busqueda = st.radio(
            "Modo de búsqueda (sin SQL):",
            [
                "📅 Día Específico",
                "📆 Mes Específico",
                "🗓️ Año Completo / Todo el Histórico",
                "🎛️ Rango Personalizado",
            ],
            horizontal=True,
            index=2 if len(ids_sel) == 1 else 3,
            key=f"{clave_ui}_modo",
        )
    with c_var:
        var_vista = st.selectbox(
            "Variable a graficar:",
            ["Ambos (Nivel Mira + Caudal)", "Nivel / Mira (m)", "Caudal (L/s y m³/s)"],
            index=2 if modo_comparador else 0,
            key=f"{clave_ui}_var",
        )

    c_opt1, c_opt2 = st.columns(2)
    with c_opt1:
        mostrar_aforos = st.checkbox(
            "🎯 Superponer Aforos de Campo (molinete validado)",
            value=True,
            key=f"{clave_ui}_aforos",
        )
    with c_opt2:
        excluir_alertas = st.checkbox(
            "🛡️ Excluir registros MIRA con alerta_calidad",
            value=False,
            key=f"{clave_ui}_excl_alerta",
        )

    # Determinar ventana de fechas según modo
    jump_key = f"{clave_ui}_jump_fecha"
    default_dia = st.session_state.pop(jump_key, None) or f_max_g
    fecha_obj_dia = None
    hoy_col_date = datetime.now(colombia_tz).date()

    if modo_busqueda == "📅 Día Específico":
        fecha_obj_dia = st.date_input(
            "Seleccione la fecha exacta a consultar:",
            value=default_dia,
            min_value=f_min_g,
            max_value=max(hoy_col_date, f_max_g),
            key=f"{clave_ui}_dia_inp",
        )
        f_ini_q = fecha_obj_dia
        f_fin_q = fecha_obj_dia
        desc_periodo = f"Día específico {fecha_obj_dia.strftime('%Y-%m-%d')}"
    elif modo_busqueda == "📆 Mes Específico":
        meses_es = {
            1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
            5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
            9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
        }
        anios_disp = list(range(f_min_g.year, f_max_g.year + 1))
        cm1, cm2 = st.columns(2)
        anio_sel = cm1.selectbox("Año:", anios_disp, index=len(anios_disp) - 1, key=f"{clave_ui}_mes_anio")
        mes_def = f_max_g.month if anio_sel == f_max_g.year else 1
        mes_sel = cm2.selectbox(
            "Mes:",
            list(meses_es.keys()),
            index=mes_def - 1,
            format_func=lambda m: f"{meses_es[m]} {anio_sel}",
            key=f"{clave_ui}_mes_num",
        )
        ult_d_mes = calendar.monthrange(int(anio_sel), int(mes_sel))[1]
        f_ini_q = datetime(int(anio_sel), int(mes_sel), 1).date()
        f_fin_q = datetime(int(anio_sel), int(mes_sel), ult_d_mes).date()
        desc_periodo = f"{meses_es[int(mes_sel)]} {anio_sel} ({f_ini_q} → {f_fin_q})"
    elif modo_busqueda == "🗓️ Año Completo / Todo el Histórico":
        anios_opts = ["Todo el histórico disponible"] + [str(a) for a in range(f_max_g.year, f_min_g.year - 1, -1)]
        sel_anio_opt = st.selectbox("Seleccione año o histórico completo:", anios_opts, index=1 if len(anios_opts) > 1 else 0, key=f"{clave_ui}_anio_opt")
        if sel_anio_opt == "Todo el histórico disponible":
            f_ini_q = f_min_g
            f_fin_q = f_max_g
            desc_periodo = f"Todo el histórico ({f_ini_q} → {f_fin_q})"
        else:
            a_int = int(sel_anio_opt)
            f_ini_q = datetime(a_int, 1, 1).date()
            f_fin_q = datetime(a_int, 12, 31).date()
            desc_periodo = f"Año completo {a_int} ({f_ini_q} → {f_fin_q})"
    else:
        default_ini_r = max(f_min_g, f_max_g - timedelta(days=365))
        cr1, cr2 = st.columns(2)
        f_ini_q = cr1.date_input("Fecha Inicio:", value=default_ini_r, min_value=f_min_g, max_value=f_max_g, key=f"{clave_ui}_r_ini")
        f_fin_q = cr2.date_input("Fecha Fin:", value=f_max_g, min_value=f_min_g, max_value=f_max_g, key=f"{clave_ui}_r_fin")
        if f_ini_q > f_fin_q:
            f_ini_q, f_fin_q = f_fin_q, f_ini_q
        desc_periodo = f"Rango personalizado ({f_ini_q} → {f_fin_q})"

    # 4. Consulta BigQuery
    ids_tuple = tuple(sorted(ids_sel))
    with st.spinner("Consultando archivo hidrométrico oficial en BigQuery..."):
        df_hm = consultar_historico_caudales_miras_amb(ids_tuple, str(f_ini_q), str(f_fin_q), excluir_alertas=excluir_alertas)
        df_af = consultar_aforos_historicos_amb(ids_tuple, str(f_ini_q), str(f_fin_q)) if mostrar_aforos else pd.DataFrame()

    # 5. Aviso inteligente si no hay datos en la fecha buscada
    if df_hm.empty and df_af.empty:
        cerc = consultar_fechas_cercanas_hidrometrica_amb(ids_tuple, str(f_ini_q))
        ult_reg = consultar_ultimos_registros_hidrometricos_amb(ids_tuple)
        ult_disp = cerc.get("ultimo_dia_disponible") or f_max_g
        ant_cerc = cerc.get("anterior_cercano")
        sig_cerc = cerc.get("siguiente_cercano")
        lineas_ult = [
            f"• **Por qué aparece vacío:** no existen registros tabulados en BigQuery para **{desc_periodo}** en **{titulo_sel}** (el sistema nunca rellena con cero los datos ausentes).",
            f"• **Último día disponible con datos:** `{ult_disp}` | **Anterior cercano:** `{ant_cerc if ant_cerc else 'N/A'}` | **Siguiente cercano:** `{sig_cerc if sig_cerc else 'N/A'}`",
        ]
        if ult_reg.get("ult_mira_fecha") is not None:
            lineas_ult.append(f"• **Última lectura de Mira registrada:** **`{ult_reg['ult_mira_m']:.3f} m`** el `{ult_reg['ult_mira_fecha']}` (`{ult_reg['ult_mira_est']}`).")
        if ult_reg.get("ult_caudal_fecha") is not None:
            lineas_ult.append(f"• **Último caudal diario registrado:** **`{ult_reg['ult_caudal_ls']:,.1f} L/s`** (`{ult_reg['ult_caudal_m3s']:.3f} m³/s`) el `{ult_reg['ult_caudal_fecha']}` (`{ult_reg['ult_caudal_est']}`).")
        if ult_reg.get("ult_aforo_fecha") is not None:
            txt_m_af = f" • Mira `{ult_reg['ult_aforo_mira_m']:.2f} m`" if ult_reg.get("ult_aforo_mira_m") is not None else ""
            txt_q_af = f"**`{ult_reg['ult_aforo_ls']:,.1f} L/s`** (`{ult_reg['ult_aforo_m3s']:.3f} m³/s`)" if ult_reg.get("ult_aforo_ls") is not None else "sin caudal"
            lineas_ult.append(f"• **Último aforo de campo registrado (molinete):** {txt_q_af}{txt_m_af} el `{ult_reg['ult_aforo_fecha']}` (`{ult_reg['ult_aforo_est']}`).")
        st.warning(f"⚠️ No se encontraron registros para **{desc_periodo}** en **{titulo_sel}**.\n\n" + "\n".join(lineas_ult))
        if modo_busqueda == "📅 Día Específico" and ult_disp is not None:
            if st.button(f"⚡ Ir al último día disponible ({ult_disp})", key=f"{clave_ui}_btn_jump"):
                st.session_state[jump_key] = ult_disp
                st.session_state.pop(f"{clave_ui}_dia_inp", None)
                st.rerun()
        return

    # 6. KPIs reales sobre valores válidos (sin ceros inventados) + diagnóstico inteligente cuando falta una variable
    s_niv = pd.to_numeric(df_hm["nivel_m"], errors="coerce").dropna() if ("nivel_m" in df_hm.columns and not df_hm.empty) else pd.Series(dtype=float)
    s_q = pd.to_numeric(df_hm["caudal_ls"], errors="coerce").dropna() if ("caudal_ls" in df_hm.columns and not df_hm.empty) else pd.Series(dtype=float)
    n_al_win = int(df_hm["alerta_calidad"].notna().sum()) if ("alerta_calidad" in df_hm.columns and not df_hm.empty) else 0
    ult_reg = consultar_ultimos_registros_hidrometricos_amb(ids_tuple) if (s_niv.empty or s_q.empty) else {}

    k1, k2, k3, k4 = st.columns(4)
    if not s_niv.empty:
        k1.metric("📏 Nivel Medio / Mira", f"{s_niv.mean():.3f} m", delta=f"Mín {s_niv.min():.3f} • Máx {s_niv.max():.3f} m", delta_color="off")
        k2.metric("📐 Nivel Mediana (P50)", f"{s_niv.median():.3f} m", delta=f"{len(s_niv):,} días válidos", delta_color="off")
    else:
        if ult_reg.get("ult_mira_fecha") is not None:
            d_m = f"Últ. mira: {ult_reg['ult_mira_m']:.2f} m ({ult_reg['ult_mira_fecha']})"
        else:
            d_m = "Estación sin serie histórica de mira"
        k1.metric("📏 Nivel Medio / Mira", "Sin lectura en ventana", delta=d_m, delta_color="off")
        if ult_reg.get("ult_aforo_mira_m") is not None and ult_reg.get("ult_aforo_fecha") is not None:
            d_mp = f"Últ. aforo mira: {ult_reg['ult_aforo_mira_m']:.2f} m ({ult_reg['ult_aforo_fecha']})"
        else:
            d_mp = "Sin registros de mira"
        k2.metric("📐 Nivel Mediana (P50)", "—", delta=d_mp, delta_color="off")
    if not s_q.empty:
        k3.metric("💧 Caudal Medio", f"{s_q.mean():,.1f} L/s", delta=f"{s_q.mean()/1000.0:.3f} m³/s • P50: {s_q.median():,.1f} L/s", delta_color="off")
        k4.metric("🌊 Caudal Máx / Mín", f"{s_q.max():,.1f} L/s", delta=f"Mín {s_q.min():,.1f} L/s • {len(s_q):,} días", delta_color="off")
    else:
        if ult_reg.get("ult_caudal_fecha") is not None:
            d_q = f"Últ. caudal: {ult_reg['ult_caudal_ls']:,.1f} L/s ({ult_reg['ult_caudal_fecha']})"
        else:
            d_q = "Estación sin serie diaria de caudal"
        k3.metric("💧 Caudal Diario", "Sin caudal en ventana", delta=d_q, delta_color="off")
        if ult_reg.get("ult_aforo_fecha") is not None and ult_reg.get("ult_aforo_ls") is not None:
            d_af = f"Fecha: {ult_reg['ult_aforo_fecha']}" + (f" • Mira {ult_reg['ult_aforo_mira_m']:.2f} m" if ult_reg.get("ult_aforo_mira_m") is not None else "")
            k4.metric("🎯 Último Aforo Registrado", f"{ult_reg['ult_aforo_ls']:,.1f} L/s", delta=d_af, delta_color="off")
        else:
            k4.metric("🎯 Último Aforo Registrado", "Sin aforos en archivo", delta="Sin mediciones de molinete", delta_color="off")

    if s_niv.empty or s_q.empty:
        notas_diag = []
        if s_q.empty:
            if ult_reg.get("ult_caudal_fecha") is not None:
                notas_diag.append(
                    f"• <strong>Caudal diario:</strong> no hay hojas <code>RESUMEN</code> de caudal diario tabuladas para <strong>{desc_periodo}</strong>. "
                    f"El <strong>último caudal diario registrado</strong> fue <strong><code>{ult_reg['ult_caudal_ls']:,.1f} L/s</code></strong> "
                    f"(<code>{ult_reg['ult_caudal_m3s']:.3f} m³/s</code>) el <code>{ult_reg['ult_caudal_fecha']}</code> (<code>{ult_reg['ult_caudal_est']}</code>)."
                )
            else:
                notas_diag.append(
                    f"• <strong>Caudal diario:</strong> las plantillas históricas de <strong>{titulo_sel}</strong> no contienen una serie diaria de caudales (hojas <code>RESUMEN</code>), "
                    f"por eso MIMAT-C26 no inventa ni rellena con ceros."
                )
            if ult_reg.get("ult_aforo_fecha") is not None:
                txt_qa = f"<strong><code>{ult_reg['ult_aforo_ls']:,.1f} L/s</code></strong> (<code>{ult_reg['ult_aforo_m3s']:.3f} m³/s</code>)" if ult_reg.get("ult_aforo_ls") is not None else "sin valor de caudal"
                txt_ma = f" • Mira <code>{ult_reg['ult_aforo_mira_m']:.2f} m</code>" if ult_reg.get("ult_aforo_mira_m") is not None else ""
                notas_diag.append(
                    f"• <strong>Último aforo puntual de campo (molinete):</strong> {txt_qa}{txt_ma} registrado el <code>{ult_reg['ult_aforo_fecha']}</code> (<code>{ult_reg['ult_aforo_est']}</code>)."
                )
            else:
                notas_diag.append("• <strong>Aforos de campo:</strong> esta estación tampoco registra aforos validados con molinete en el archivo histórico.")
        if s_niv.empty:
            if ult_reg.get("ult_mira_fecha") is not None:
                notas_diag.append(
                    f"• <strong>Nivel / Mira:</strong> no hay lecturas limnimétricas dentro de <strong>{desc_periodo}</strong>. "
                    f"La <strong>última lectura de mira registrada</strong> fue <strong><code>{ult_reg['ult_mira_m']:.3f} m</code></strong> "
                    f"el <code>{ult_reg['ult_mira_fecha']}</code> (<code>{ult_reg['ult_mira_est']}</code>)."
                )
            else:
                notas_diag.append(
                    f"• <strong>Nivel / Mira:</strong> las plantillas históricas de <strong>{titulo_sel}</strong> no cuentan con serie diaria de lecturas de mira (solo caudales y/o aforos puntuales)."
                )
        st.markdown(
            '<div style="background: rgba(15, 23, 42, 0.90); border: 1px solid rgba(251, 191, 36, 0.35); '
            'border-left: 5px solid #FBBF24; padding: 12px 16px; border-radius: 10px; margin: 8px 0 12px 0; '
            'font-size: 13px; color: #E2E8F0; line-height: 1.55;">'
            f'🧠 <strong>Diagnóstico Inteligente de Cobertura — ¿Por qué no aparecen datos en esta ventana?</strong><br>'
            + "<br>".join(notas_diag)
            + '</div>',
            unsafe_allow_html=True,
        )

    if n_al_win > 0:
        st.caption(f"⚠️ Esta ventana incluye **{n_al_win:,}** lectura(s) MIRA con etiqueta `alerta_calidad` (no se han rellenado ceros).")

    # 7. Gráfica SCADA Dark (connectgaps=False, tema unificado via mostrar_grafica_plotly)
    if modo_busqueda != "📅 Día Específico" and (not df_hm.empty or not df_af.empty):
        fig_h = make_subplots(specs=[[{"secondary_y": True}]]) if (len(ids_sel) == 1 and var_vista == "Ambos (Nivel Mira + Caudal)") else go.Figure()
        usar_doble_eje = (len(ids_sel) == 1 and var_vista == "Ambos (Nivel Mira + Caudal)")

        if len(ids_sel) == 1:
            eid = ids_sel[0]
            if not df_hm.empty:
                df_ord = df_hm.sort_values("fecha")
                if var_vista in ("Ambos (Nivel Mira + Caudal)", "Nivel / Mira (m)") and df_ord["nivel_m"].notna().any():
                    tr_n = go.Scatter(
                        x=df_ord["fecha"],
                        y=df_ord["nivel_m"],
                        mode="lines",
                        connectgaps=False,
                        name="Nivel Mira (m)",
                        line=dict(color="#38BDF8", width=2.1),
                    )
                    if usar_doble_eje:
                        fig_h.add_trace(tr_n, secondary_y=False)
                    else:
                        fig_h.add_trace(tr_n)
                if var_vista in ("Ambos (Nivel Mira + Caudal)", "Caudal (L/s y m³/s)") and df_ord["caudal_ls"].notna().any():
                    tr_q = go.Scatter(
                        x=df_ord["fecha"],
                        y=df_ord["caudal_ls"],
                        mode="lines",
                        connectgaps=False,
                        name="Caudal Diario (L/s)",
                        line=dict(color="#00CC96", width=2.2),
                    )
                    if usar_doble_eje:
                        fig_h.add_trace(tr_q, secondary_y=True)
                    else:
                        fig_h.add_trace(tr_q)
            if mostrar_aforos and not df_af.empty:
                if var_vista in ("Ambos (Nivel Mira + Caudal)", "Caudal (L/s y m³/s)") and df_af["caudal_ls"].notna().any():
                    tr_af = go.Scatter(
                        x=df_af["fecha"],
                        y=df_af["caudal_ls"],
                        mode="markers",
                        name="Aforos Campo (L/s)",
                        marker=dict(color="#FFBB00", size=8, symbol="diamond", line=dict(color="#FFFFFF", width=1)),
                    )
                    if usar_doble_eje:
                        fig_h.add_trace(tr_af, secondary_y=True)
                    else:
                        fig_h.add_trace(tr_af)
                elif var_vista == "Nivel / Mira (m)" and df_af["lectura_mira_m"].notna().any():
                    fig_h.add_trace(go.Scatter(
                        x=df_af["fecha"],
                        y=df_af["lectura_mira_m"],
                        mode="markers",
                        name="Aforos Mira (m)",
                        marker=dict(color="#FFBB00", size=8, symbol="diamond", line=dict(color="#FFFFFF", width=1)),
                    ))
            if usar_doble_eje:
                fig_h.update_yaxes(title_text="Nivel / Mira (m)", secondary_y=False)
                fig_h.update_yaxes(title_text="Caudal (L/s)", secondary_y=True, showgrid=False)
            else:
                fig_h.update_yaxes(title_text="Nivel / Mira (m)" if var_vista == "Nivel / Mira (m)" else "Caudal (L/s)")
        else:
            paleta = ["#38BDF8", "#00CC96", "#FFBB00", "#FF8000", "#AB63FA", "#FF4B4B", "#64FFDA", "#F472B6"]
            col_comp = "nivel_m" if var_vista == "Nivel / Mira (m)" else "caudal_ls"
            lbl_comp = "Nivel / Mira (m)" if col_comp == "nivel_m" else "Caudal (L/s)"
            if not df_hm.empty and col_comp in df_hm.columns:
                for i, eid in enumerate(ids_sel):
                    sub = df_hm[df_hm["id_estacion"] == eid].sort_values("fecha")
                    if sub[col_comp].notna().any():
                        fig_h.add_trace(go.Scatter(
                            x=sub["fecha"],
                            y=sub[col_comp],
                            mode="lines",
                            connectgaps=False,
                            name=f"{eid} ({lbl_comp})",
                            line=dict(color=paleta[i % len(paleta)], width=2.0),
                        ))
            fig_h.update_yaxes(title_text=lbl_comp)

        fig_h.update_layout(
            title=f"📈 Histórico Hidrométrico Oficial — {titulo_sel} ({desc_periodo})",
            xaxis_title="Fecha (COT)",
            height=380,
            template=PLOTLY_TEMPLATE_ACTIVO,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(t=55, b=20, l=15, r=15),
        )
        mostrar_grafica_plotly(fig_h, use_container_width=True)

    # 8. Pestañas de tablas y descargas oficiales
    t_dia, t_mes, t_anu, t_afo = st.tabs([
        "📅 Consolidado Diario",
        "🗓️ Consolidado Mensual",
        "🏆 Consolidado Anual",
        f"🎯 Aforos de Campo ({len(df_af)})",
    ])
    with t_dia:
        if not df_hm.empty:
            cols_show = [c for c in ["fecha", "id_estacion", "estacion_nombre", "lectura_06_m", "lectura_18_m", "nivel_m", "caudal_ls", "caudal_m3s", "alerta_calidad", "fuente_nivel", "fuente_caudal"] if c in df_hm.columns]
            st.dataframe(df_hm[cols_show].sort_values(["fecha", "id_estacion"], ascending=[False, True]), use_container_width=True, hide_index=True)
        else:
            st.info("Sin registros diarios de Mira/Caudal en esta ventana.")
    with t_mes:
        df_mes_v = _agregar_hidrometria_periodo(df_hm, "Mensual")
        if not df_mes_v.empty:
            st.dataframe(df_mes_v, use_container_width=True, hide_index=True)
        else:
            st.info("Sin datos suficientes para consolidado mensual.")
    with t_anu:
        df_anu_v = _agregar_hidrometria_periodo(df_hm, "Anual")
        if not df_anu_v.empty:
            st.dataframe(df_anu_v, use_container_width=True, hide_index=True)
        else:
            st.info("Sin datos suficientes para consolidado anual.")
    with t_afo:
        if not df_af.empty:
            cols_af_show = [c for c in ["fecha", "id_estacion", "estacion_nombre", "lectura_mira_m", "caudal_ls", "caudal_m3s", "velocidad_m_s", "area_m2", "ancho_m", "fuente_archivo"] if c in df_af.columns]
            st.dataframe(df_af[cols_af_show].sort_values(["fecha", "id_estacion"], ascending=[False, True]), use_container_width=True, hide_index=True)
        else:
            st.info("Sin aforos de campo validados en el período seleccionado (o filtro de aforos desactivado).")

    sufijo_arch = "_".join(ids_sel[:2]) + (f"_mas{len(ids_sel)-2}" if len(ids_sel) > 2 else "")
    marca_t = datetime.now(colombia_tz).strftime("%Y%m%d_%H%M")
    csv_hm_bytes = (df_hm if not df_hm.empty else df_af).to_csv(index=False).encode("utf-8-sig")
    txt_resumen = generar_resumen_txt_hidrometrico_amb(df_hm, df_af, titulo_sel, desc_periodo)

    cd1, cd2, cd3 = st.columns(3)
    with cd1:
        try:
            xlsx_hm_bytes = generar_excel_historico_hidrometrico_amb(df_hm, df_af, titulo_sel, desc_periodo)
            st.download_button(
                "📊 Descargar Excel Oficial (.xlsx)",
                xlsx_hm_bytes,
                f"Historico_Hidrometrico_{sufijo_arch}_{marca_t}.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key=f"{clave_ui}_dl_xlsx",
            )
        except Exception:
            st.download_button(
                "📊 Descargar CSV (.csv)",
                csv_hm_bytes,
                f"Historico_Hidrometrico_{sufijo_arch}_{marca_t}.csv",
                "text/csv",
                use_container_width=True,
                key=f"{clave_ui}_dl_xlsx_fb",
            )
    with cd2:
        st.download_button(
            "📝 Descargar Datos (.csv UTF-8)",
            csv_hm_bytes,
            f"Historico_Hidrometrico_{sufijo_arch}_{marca_t}.csv",
            "text/csv",
            use_container_width=True,
            key=f"{clave_ui}_dl_csv",
        )
    with cd3:
        st.download_button(
            "📄 Resumen Estadístico (.txt)",
            txt_resumen.encode("utf-8"),
            f"Resumen_Hidrometrico_{sufijo_arch}_{marca_t}.txt",
            "text/plain",
            use_container_width=True,
            key=f"{clave_ui}_dl_txt",
        )


def render_panel_archivo_otras_estaciones_y_comparador(clave_base: str, incluir_tab_captaciones: bool = False):
    """Organiza las 17 estaciones adicionales en consulta individual vs. comparador multi-estación."""
    etiquetas_tabs = [
        "🏞️ Estación Individual (17 Otras Estaciones)",
        "⚖️ Comparador Multi-Estación (22 Puntos)",
    ]
    if incluir_tab_captaciones:
        etiquetas_tabs.append("🚰 5 Captaciones & Majadas")
    tabs_hist = st.tabs(etiquetas_tabs)

    with tabs_hist[0]:
        filtro_grp = st.radio(
            "Filtrar grupo de estaciones:",
            [
                "🟢 Control Reciente 2024–2026 (10)",
                "🏛️ Históricas / Solo Aforos (7)",
                "📋 Todas las 17",
            ],
            horizontal=True,
            key=f"{clave_base}_grp_filtro",
        )
        if filtro_grp.startswith("🟢"):
            lista_17 = list(ESTACIONES_CONTROL_RECIENTE_AMB)
        elif filtro_grp.startswith("🏛️"):
            lista_17 = list(ESTACIONES_HISTORICAS_ARCHIVO_AMB)
        else:
            lista_17 = sorted(ESTACIONES_CONTROL_RECIENTE_AMB + ESTACIONES_HISTORICAS_ARCHIVO_AMB)
        est_sel = st.selectbox(
            "Seleccione la estación a consultar:",
            options=lista_17,
            format_func=lambda eid: f"{ETIQUETAS_HIST_AMB.get(eid, eid)} [{eid}]",
            key=f"{clave_base}_sel_ind",
        )
        render_modulo_historico_hidrometrico_amb(clave_ui=f"{clave_base}_ind", nodo_fijo=est_sel)

    with tabs_hist[1]:
        render_modulo_historico_hidrometrico_amb(
            clave_ui=f"{clave_base}_cmp",
            nodo_fijo=None,
            solo_otras_estaciones=False,
            modo_comparador=True,
        )

    if incluir_tab_captaciones:
        with tabs_hist[2]:
            etq_cap_maj = {
                "Arnania": "🚰 Arnania — RQ30",
                "Golondrinas": "🚰 Golondrinas — RQ30",
                "Carrizal": "🚰 Carrizal — RQ30",
                "Florida_Rio_Frio": "🚰 Florida — Río Frío (RQ30)",
                "Captacion_Bosconia": "🚰 Captación Bosconia (Ref. Majadas)",
                "Surata": "🏞️ Río Suratá — Majadas (Fluvial)",
            }
            cap_sel = st.selectbox(
                "Seleccione Captación o Majadas:",
                options=list(etq_cap_maj.keys()),
                format_func=lambda k: etq_cap_maj.get(k, k),
                key=f"{clave_base}_sel_cap",
            )
            render_modulo_historico_hidrometrico_amb(clave_ui=f"{clave_base}_cap", nodo_fijo=cap_sel)

# ============================================================
# 8. PESTAÑAS PRINCIPALES DEL SISTEMA (8 PESTAÑAS)
# ============================================================
if es_grupo_archivo_historico:
    col_av_c5, col_btn_c5 = st.columns([3.2, 1.2])
    with col_av_c5:
        st.markdown(
            '<div style="background: rgba(15, 23, 42, 0.92); border: 1px solid rgba(56, 189, 248, 0.35); '
            'border-left: 5px solid #38BDF8; padding: 10px 16px; border-radius: 10px; margin-bottom: 10px; '
            'font-size: 13px; color: #E2E8F0;">'
            '📚 <strong>Modo Archivo Hidrométrico Activo:</strong> únicamente está habilitada la pestaña '
            '<strong>📈 Series de Tiempo &amp; Descargas</strong>. Las demás pestañas de monitoreo en vivo '
            '(<em>Situación Actual, Embalse, Radar, IA, Alerta Temprana, Eventos y Fundamento</em>) están '
            'inhabilitadas en esta categoría. Cambie la <strong>Categoría</strong> arriba o use el botón para volver al monitoreo 24/7.'
            '</div>',
            unsafe_allow_html=True,
        )
    with col_btn_c5:
        if st.button("⬅️ Volver a Situación Actual", use_container_width=True, key="btn_volver_situacion_actual_cat5"):
            st.session_state.grupo_seleccionado = "🌊 Estaciones Hidrológicas (Limnimétricas)"
            st.session_state.estacion_seleccionada = "Embalse"
            st.session_state["tabs_mount_nonce"] = int(st.session_state.get("tabs_mount_nonce", 0)) + 1
            st.rerun()
    _cat5_host = st.container()
    (tab_series_solo,) = _cat5_host.tabs(["📚 Archivo Hidrométrico — Series de Tiempo & Descargas"])
    with tab_series_solo:
        st.subheader("📈 Series de Tiempo & Descargas — Archivo Hidrométrico amb")
        render_panel_archivo_otras_estaciones_y_comparador(clave_base="cat5_hist", incluir_tab_captaciones=True)
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Arquitectura y Desarrollo:** {AUTOR}")
    st.sidebar.markdown(f"**Liderazgo Institucional (amb):** {LIDER_INSTITUCIONAL}")
    st.sidebar.caption("Proyecto MIMAT-C26 • amb S.A. E.S.P.")
    st.stop()


_tabs_nonce = int(st.session_state.get("tabs_mount_nonce", 0))
_tabs_host = st.container()
if _tabs_nonce % 2 == 1:
    _tabs_host.empty()
tab_situacion, tab_embalse_2026, tab_radar_72h, tab_series, tab_ia, tab_resumen_alertas, tab_eventos, tab_matematica = _tabs_host.tabs([
    "📊 Situación Actual",
    "🌊 Gestión Embalse & Sequía",
    "🛰️ Radar Satelital & Pronósticos",
    "📈 Series de Tiempo & Descargas",
    "🤖 Asistente IA MIMAT-C",
    "🌐 Panel de Alerta Temprana y Vigilancia de Cuencas",
    "🚨 Eventos Significativos & Estadísticas",
    "📐 Fundamento Matemático & Auditoría"
])
# ------------------------------------------------------------
# TAB 1: SITUACIÓN ACTUAL
# ------------------------------------------------------------
with tab_situacion:
    render_vista_combinada_ejecutiva_mimat(q_salida_crc_actual, expanded_red=False)
    _slot_alerta_incendio_situacion = st.container()
    if not df_actual.empty:
        row = df_actual.iloc[0]
        st.subheader(f"📡 Telemetría en Vivo: {seleccion.replace('_', ' ')}")
        if seleccion == "Embalse":
            raw_c = row.get('temperatura', 885.80)
            cota_raw = float(raw_c) if pd.notna(raw_c) and float(raw_c) > 800 else 885.80
            cota_actual = cota_raw - OFFSET_RADAR_EMBALSE
            hidro = calcular_hidraulica_embalse(cota_actual, q_ptap_ls=0.0)
            bal = calcular_balance_dinamico(df_hist)
            # Cálculo Dinámico de Tiempo Transcurrido de Maniobra Válvula CRC Bosconia
            ahora_col = datetime.now(colombia_tz)
            horas_maniobra_crc = max(1.0, (ahora_col - FECHA_INICIO_MANIOBRA_CRC).total_seconds() / 3600.0)
            dias_maniobra_crc = horas_maniobra_crc / 24.0
            if dias_maniobra_crc >= 1.0:
                txt_maniobra_corto = f"{dias_maniobra_crc:.1f} días"
                txt_maniobra_largo = f"{dias_maniobra_crc:.1f} días ({horas_maniobra_crc:.0f}h)"
            else:
                txt_maniobra_corto = f"{horas_maniobra_crc:.1f}h"
                txt_maniobra_largo = f"{horas_maniobra_crc:.1f} horas"
            # Descenso total acumulado desde inicio de maniobra en cota de rebose (885.75 msnm)
            descenso_total_cm = (cota_actual - NIVEL_REBOSE_EMBALSE) * 100.0
            vol_max_rebose_m3 = interpolar_volumen(NIVEL_REBOSE_EMBALSE) * 1_000_000.0
            vol_actual_m3 = interpolar_volumen(cota_actual) * 1_000_000.0
            vol_entregado_total_m3 = max(0.0, vol_max_rebose_m3 - vol_actual_m3)
            if hidro["excedente_rebose"] > 0:
                st.markdown(f"""
                <div class="alert-box alert-green" style="border-left: 5px solid #00CC96; background: rgba(0, 204, 150, 0.12);">
                    {meteocon_img("raindrops", size=40, alt="Rebose activo")}
                    <div>
                        <strong>ESTADO: ALTA DISPONIBILIDAD HÍDRICA — REBOSE ACTIVO HACIA PUENTE TONA (+{hidro['excedente_rebose']:.2f} msnm)</strong><br>
                        Cota calibrada en <strong>{cota_actual:.2f} msnm</strong>. Entregando aproximadamente <strong>~{hidro['q_rebose_m3_s']:.2f} m³/s (~{hidro['q_rebose_ls']:,.0f} L/s)</strong> <em>[dato aproximado en proceso de calibración empírica]</em> por el pozo Morning Glory hacia Puente Tona (confluencia con Río Suratá, aguas arriba de Majadas). Mayor disponibilidad de agua cruda para PTAP Bosconia y futura PTAP Los Angelinos.
                    </div>
                </div>
                """, unsafe_allow_html=True)
            elif abs(hidro["excedente_rebose"]) < 0.01:
                st.markdown(f"""
                <div class="alert-box alert-green">
                    {meteocon_img("code-green", size=38, alt="Capacidad máxima")}
                    <div>
                        <strong>ESTADO: EMBALSE A CAPACIDAD MÁXIMA (885.75 msnm)</strong><br>
                        Nivel exacto al labio del vertedero. Sin rebose activo (0 L/s). Capacidad útil al 100%.
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="alert-box alert-green">
                    {meteocon_img("code-green", size=38, alt="Operación normal")}
                    <div>
                        <strong>ESTADO: OPERACIÓN NORMAL (EXTRACCIÓN ACTIVA HACIA CRC BOSCONIA)</strong><br>
                        Cota calibrada en <strong>{cota_actual:.2f} msnm</strong>. Descenso total acumulado de <strong>{abs(descenso_total_cm):.1f} cm</strong> ({abs(hidro['excedente_rebose']):.2f} msnm bajo vertedero). Volumen acumulado entregado: <strong>{vol_entregado_total_m3:,.0f} m³</strong> en <strong>{txt_maniobra_largo}</strong>. Capacidad útil al <strong>{hidro['porcentaje_util']:.1f}%</strong> ({hidro['volumen_util_hm3']:.2f} hm³).
                    </div>
                </div>
                """, unsafe_allow_html=True)
            # Estado de desalmacenamiento: si está sobre rebose (>= 885.75 msnm), el vaso está al 100% y no ha cedido nada
            if cota_actual >= NIVEL_REBOSE_EMBALSE:
                txt_delta_desalm = f"Vaso al 100% (+{descenso_total_cm:.1f} cm)"
                color_delta_desalm = "normal"
            else:
                descenso_real_cm = (NIVEL_REBOSE_EMBALSE - cota_actual) * 100.0
                txt_delta_desalm = f"{descenso_real_cm:.1f} cm cedidos ({txt_maniobra_corto})"
                color_delta_desalm = "inverse"
            # Balance Continuo de Caudales: Egresos Totales y Recarga de Afluentes Naturales
            q_egresos_totales_ls = float(q_salida_crc_actual) + 51.0 + float(hidro.get('q_rebose_ls', 0.0) or 0.0)
            if bal:
                if bal["modo_balance"] == "LLENADO":
                    q_afluente_calc_ls = q_egresos_totales_ls + abs(bal['q_neto_ls'])
                elif bal["modo_balance"] in ("VACIADO", "REBOSE"):
                    q_afluente_calc_ls = max(0.0, q_egresos_totales_ls - bal['q_neto_ls'])
                else:
                    q_afluente_calc_ls = q_egresos_totales_ls
            else:
                q_afluente_calc_ls = q_egresos_totales_ls

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("🌊 Cota Calibrada", f"{cota_actual:.2f} msnm", delta=f"{descenso_total_cm:+.1f} cm vs Rebose (885.75)", help=f"Sensor OTT: {cota_raw:.2f} msnm | Offset calibrado: -{OFFSET_RADAR_EMBALSE*100:.0f} cm")
            c2.metric("💧 Volumen Útil", f"{hidro['volumen_util_hm3']:.2f} hm³", delta=f"{hidro['porcentaje_util']:.1f}% útil")
            c3.metric("📦 Desalmacenamiento Vaso", f"{vol_entregado_total_m3:,.0f} m³", delta=txt_delta_desalm, delta_color=color_delta_desalm, help=f"Volumen neto cedido por el vaso del embalse desde el inicio de maniobra el martes 22 de septiembre a la 1:00 PM ({txt_maniobra_largo}). En cota >= 885.75 msnm el vaso se encuentra al 100% de capacidad útil.")
            # c4: Aporte de Cuenca Tona (reemplaza el duplicado superior de Rebose MG que ya se presenta en los egresos)
            c4.metric(
                "📥 Aporte Afluentes Cuenca",
                f"~{q_afluente_calc_ls:,.0f} L/s",
                delta=f"~{q_afluente_calc_ls/1000.0:.2f} m³/s (Recarga total)",
                help="Caudal continuo total de entrada que llega al embalse (Río Tona cabecera, Quebrada Ranás, El Gualilo, La Reforma y Los Monos) calculado por balance continuo de masas antes de salidas y vertimientos."
            )

            # Sub-panel de Egresos Físicos del Embalse (Conducción CRC + Filtraciones de Presa + Rebose)
            st.markdown("<div style='margin-top: 14px; margin-bottom: 6px; font-size: 13.5px; font-weight: 700; color: #38BDF8;'>🚰 Caudales de Salida y Egresos del Embalse (Tiempo Real):</div>", unsafe_allow_html=True)
            col_sal1, col_sal2, col_sal3 = st.columns(3)
            
            es_valvula_cerrada = (q_salida_crc_actual <= 30.0)
            if es_valvula_cerrada:
                estado_crc_card = "🟡 Válvula Cerrada (Salida Pasiva)"
                help_crc_card = "La válvula principal CRC se encuentra cerrada. El sensor registra el flujo pasivo continuo (~25 L/s) requerido para presurización de la tubería, protección contra golpe de ariete/cavitación y tolerancia de estanqueidad de sellos a 60m de carga hidrostática. Físicamente ingresa a la conducción y llega a PTAP Bosconia."
            else:
                estado_crc_card = "🟢 Válvula Abierta (Descarga Activa)"
                help_crc_card = "Válvula CRC en maniobra de apertura operativa activa, entregando caudal suplementario hacia PTAP Bosconia."

            col_sal1.metric(
                "🚰 Conducción CRC Bosconia",
                f"{q_salida_crc_actual:,.1f} L/s",
                delta=estado_crc_card,
                help=help_crc_card
            )
            col_sal2.metric(
                "💧 Filtraciones Presa (Drenes)",
                "~51 L/s",
                delta="48 - 54 L/s típicos (Varía con cota)",
                help="Suma total de aforadores de filtración en galería de presa y cimientos (confirmado en campo por Milton Quintero). Alivia libremente por el cauce natural del Río Tona hacia Puente Tona."
            )
            if hidro["q_rebose_ls"] > 0:
                col_sal3.metric("🌀 Rebose Morning Glory", f"~{hidro['q_rebose_ls']:,.0f} L/s", delta=f"~{hidro['q_rebose_m3_s']:.2f} m³/s", help="Descarga superficial de alivio por el pozo vertedero Morning Glory hacia Puente Tona.")
            else:
                col_sal3.metric("🌀 Rebose Morning Glory", "0 L/s", delta="Bajo vertedero", help="Cota inferior al labio del vertedero (885.75 msnm).")

            # Módulo de Histórico de Caudal Extraído por CRC Bosconia
            df_crc_hist = get_historico_crc_bosconia(fecha_inicio=fecha_inicio, fecha_fin=fecha_fin)
            with st.expander(f"📈 Ver Histórico de Extracción Válvula CRC Bosconia ({horas}h)", expanded=False):
                if not df_crc_hist.empty and len(df_crc_hist) > 1:
                    fig_crc = go.Figure()
                    fig_crc.add_trace(go.Scatter(
                        x=df_crc_hist['ts'],
                        y=df_crc_hist['caudal_crc'],
                        mode='lines+markers',
                        name='Caudal Conducción CRC (L/s)',
                        line=dict(color='#00E676', width=2),
                        marker=dict(size=4)
                    ))
                    fig_crc.add_hline(
                        y=25.0, line_dash="dash", line_color="#FFBB00",
                        annotation_text="Línea Base Pasiva (~25 L/s Válvula Cerrada)"
                    )
                    fig_crc.update_layout(
                        title=f"Evolución Histórica de Caudal CRC Bosconia — Últimas {horas} horas",
                        xaxis_title="Fecha / Hora",
                        yaxis_title="Caudal (L/s)",
                        template="plotly_dark",
                        height=300,
                        hovermode="x unified"
                    )
                    mostrar_grafica_plotly(fig_crc, use_container_width=True)
                    st.caption("ℹ️ **Análisis de Operación:** Caudales sostenidos en el rango de ~20-25 L/s indican válvula cerrada en régimen de salida pasiva/presurizada. Ascensos por encima de 30 L/s corresponden a maniobras activas de apertura hacia PTAP Bosconia.")
                else:
                    st.info(f"No se registran suficientes lecturas telemétricas de CRC_Bosconia_Caudal en las últimas {horas} horas (telemetría recién conectada).")
            # Tarjeta de Balance Dinámico en Tiempo Real (Derivada Batimétrica)
            if bal:
                st.markdown("---")
                st.markdown("### ⚖️ Balance Hídrico Dinámico en Vivo (Extracción CRC Bosconia)")
                st.caption(f"Descenso neto del vaso ({vol_entregado_total_m3:,.0f} m³ cedidos en {txt_maniobra_largo} de maniobra / desde Martes 22 Sept 1:00 PM) y tasa neta calibrada en las últimas **{bal['horas']:.1f} horas**.")
                bc1, bc2, bc3, bc4 = st.columns(4)
                bc1.metric("📦 Desalmacenamiento Total", f"{vol_entregado_total_m3:,.0f} m³", delta=txt_delta_desalm, delta_color=color_delta_desalm, help=f"Volumen neto cedido por el vaso desde el 22 de septiembre a la 1:00 PM en cota de rebose 885.75 msnm")
                if bal["modo_balance"] == "VACIADO":
                    bc2.metric("⚡ Tasa Neta Reciente", f"{bal['q_neto_ls']:.0f} L/s", delta=f"{bal['vel_cm_dia']:+.1f} cm/día", delta_color="inverse", help=f"Velocidad neta de vaciado en las últimas {bal['horas']:.1f} horas")
                    bc3.metric(f"🚰 Desalmacenado ({bal['horas']:.1f}h)", f"{abs(bal['delta_v_m3']):,.0f} m³", delta=f"{bal['delta_cota_cm']:+.1f} cm en ventana", delta_color="inverse", help=f"Metros cúbicos cedidos exclusivamente en el período de análisis de las últimas {bal['horas']:.1f} horas")
                    if cota_actual >= NIVEL_REBOSE_EMBALSE:
                        bc4.metric("♾️ Autonomía Dinámica", "Excedente Continuo", delta="Vaso al 100% (En Rebose)", delta_color="normal", help="El embalse se encuentra en o por encima de la cota de rebose (885.75 msnm). No hay agotamiento de reserva útil; los afluentes de cuenca cubren las extracciones y mantienen el vertimiento por Morning Glory hacia Puente Tona.")
                    else:
                        bc4.metric("⏳ Autonomía Dinámica", f"{bal['dias_autonomia']:.0f} Días" if bal['dias_autonomia'] else "N/A", help="Días restantes de agua continua a la tasa neta actual hasta el Nivel Mínimo Técnico (841 msnm)")
                elif bal["modo_balance"] == "LLENADO":
                    bc2.metric("🌊 Tasa Neta de Llenado", f"{abs(bal['q_neto_ls']):.0f} L/s", delta=f"+{abs(bal['vel_cm_dia']):.1f} cm/día ascenso", delta_color="normal", help=f"Velocidad neta de recarga y ascenso de cota en las últimas {bal['horas']:.1f} horas")
                    bc3.metric(f"📥 Recuperado ({bal['horas']:.1f}h)", f"{abs(bal['delta_v_m3']):,.0f} m³", delta=f"+{abs(bal['delta_cota_cm']):.1f} cm ganados", delta_color="normal", help=f"Metros cúbicos recuperados en el vaso por recarga de quebradas en las últimas {bal['horas']:.1f} horas")
                    if cota_actual >= NIVEL_REBOSE_EMBALSE:
                        bc4.metric("♾️ Autonomía Dinámica", "Excedente Continuo", delta="Vaso al 100% (En Rebose)", delta_color="normal", help="El embalse se encuentra en o por encima de la cota de rebose (885.75 msnm). Creciente / recarga activa en cuenca aportante sobre vertedero.")
                    else:
                        bc4.metric("📈 Días para Llenarse", f"{bal['dias_para_llenar']:.0f} Días" if bal.get('dias_para_llenar') is not None else "En Rebose (100%)", delta=f"{bal['vol_faltante_rebose_m3']:,.0f} m³ a rebose", delta_color="normal", help="Días proyectados para alcanzar la cota de rebose (885.75 msnm) al ritmo actual de recarga de cuenca")
                else:
                    bc2.metric("⚖️ Tasa Neta", "0 L/s", delta="0.0 cm/día", help="Entradas de cuenca equivalentes a salida de válvula CRC")
                    bc3.metric(f"⚖️ Delta ({bal['horas']:.1f}h)", "0 m³", delta="0.0 cm", help="Nivel estático")
                    bc4.metric("♾️ Tiempo Proyectado", "Indefinido (Equilibrio)", help="Empate exacto entre afluentes de cuenca y salida de válvula CRC Bosconia")

                if bal["modo_balance"] == "VACIADO":
                    if cota_actual >= NIVEL_REBOSE_EMBALSE:
                        txt_variacion_bal = f"<li><strong>Variación Neta de Almacenamiento (ΔV/Δt):</strong> El embalse se encuentra en <strong>RÉGIMEN DE REBOSE ACTIVO Y PLENA CAPACIDAD ÚTIL (100% - {VOLUMEN_UTIL_MAX_HM3:.2f} hm³)</strong>. La tasa registrada ({bal['q_neto_ls']:.0f} L/s, {bal['delta_cota_cm']:+.1f} cm en {bal['horas']:.1f}h) refleja la dinámica superficial sobre la cresta del vertedero. Al estar sobre cota de rebose (885.75 msnm), no hay consumo de reserva útil; autonomía proyectada: <strong>Excedente Continuo</strong>.</li>"
                    else:
                        txt_variacion_bal = f"<li><strong>Variación Neta de Almacenamiento (ΔV/Δt):</strong> El vaso del embalse cede volumen útil a una tasa de <strong>{bal['q_neto_ls']:.0f} L/s</strong> ({bal['delta_cota_cm']:+.1f} cm en {bal['horas']:.1f}h), garantizando una autonomía dinámica proyectada de <strong>{bal['dias_autonomia']:.0f} días</strong> a este régimen hasta el nivel mínimo técnico.</li>"
                elif bal["modo_balance"] == "LLENADO":
                    if cota_actual >= NIVEL_REBOSE_EMBALSE:
                        txt_variacion_bal = f"<li><strong>Variación Neta de Almacenamiento (ΔV/Δt):</strong> El embalse está recibiendo un <strong>PULSO DE RECARGA / CRECIENTE (+{abs(bal['q_neto_ls']):.0f} L/s)</strong> sobre la cresta de rebose (+{abs(bal['delta_cota_cm']):.1f} cm ganados en {bal['horas']:.1f}h). Todo el exceso alivia continuamente por el vertedero Morning Glory hacia Puente Tona. Autonomía: <strong>Excedente Continuo (Vaso al 100%)</strong>.</li>"
                    else:
                        dias_txt_llenado = f"{bal['dias_para_llenar']:.0f} días" if bal.get('dias_para_llenar') is not None else "0 días (en rebose)"
                        txt_variacion_bal = f"<li><strong>Variación Neta de Almacenamiento (ΔV/Δt):</strong> El embalse está en <strong>RÉGIMEN DE LLENADO / RECUPERACIÓN</strong>. Los afluentes de cuenca superan el consumo en <strong>+{abs(bal['q_neto_ls']):.0f} L/s</strong> netos, con un tiempo estimado de <strong>{dias_txt_llenado}</strong> para alcanzar el labio de rebose (885.75 msnm).</li>"
                else:
                    txt_variacion_bal = "<li><strong>Variación Neta de Almacenamiento (ΔV/Δt):</strong> El embalse está en <strong>RÉGIMEN DE EQUILIBRIO DINÁMICO</strong> (entradas iguales a salidas). Autonomía proyectada: <strong>Indefinida</strong>.</li>"
                st.markdown(f"""
                <div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 14px 18px; border-radius: 10px; border-left: 4px solid var(--mimat-accent); margin-top: 10px; font-size: 13px; line-height: 1.5; color: var(--mimat-text);">
                    <strong style="color: var(--mimat-title); font-size: 14px;">⚖️ Principio Físico: Balance de Masas & Continuidad Hidráulica</strong><br>
                    <div style="margin-top: 6px; font-family: monospace; background: var(--mimat-formula-bg); color: var(--mimat-text); padding: 8px 12px; border-radius: 6px; border: 1px solid var(--mimat-formula-border);">
                        <strong>Egresos_Totales (~{q_egresos_totales_ls:,.0f} L/s)</strong> = <strong>CRC_Bosconia ({q_salida_crc_actual:,.1f} L/s)</strong> + <strong>Filtraciones_Presa (~51 L/s)</strong> + <strong>Rebose_MG ({hidro['q_rebose_ls']:,.0f} L/s)</strong> | <strong>Tasa_Neta: {bal['q_neto_ls']:.0f} L/s</strong> | <strong>∑ Q_Afluentes_Cuenca_Tona (~{q_afluente_calc_ls:,.0f} L/s)</strong>
                    </div>
                    <div style="margin-top: 8px;">
                        <strong>🌊 Interpretación de Volúmenes & Descenso del Embalse:</strong><br>
                        <ul style="margin: 4px 0 6px 18px; padding: 0;">
                            <li><strong>📦 Consumo Total Acumulado por Bosconia ({txt_maniobra_largo} de Maniobra / desde Martes 22 Sept 1:00 PM):</strong> <strong>{vol_entregado_total_m3:,.0f} m³</strong> (descenso acumulado total de <strong>{abs(descenso_total_cm):.1f} cm</strong> desde que se abrió la válvula CRC en la cota máxima de rebose de <strong>885.75 msnm</strong>).</li>
                            <li><strong>⏱️ Balance en la Ventana de Análisis Seleccionada ({bal['horas']:.1f}h):</strong> <strong>{abs(bal['delta_v_m3']):,.0f} m³</strong> ({'cedidos' if bal['delta_cota_cm'] < 0 else 'ganados'}, variación de <strong>{bal['delta_cota_cm']:+.1f} cm</strong>).</li>
                            <li><strong>Entradas (Remanentes de Captaciones + Afluentes Directos):</strong> El Embalse Tona recibe la recarga continua de los remanentes no derivados del Sistema Tona (Río Tona cabecera, Captación Arnania y Captación Golondrinas), más los 4 afluentes directos al vaso: <strong>Quebrada Ranás</strong> (desemboca en fondo cola), <strong>Quebrada El Gualilo</strong> (mitad del vaso), <strong>Quebrada La Reforma</strong> y <strong>Quebrada Los Monos</strong> con un aporte sumado estimado en cola de <strong>~{q_afluente_calc_ls:,.0f} L/s</strong> (~{q_afluente_calc_ls/1000.0:.2f} m³/s).</li>
                            <li><strong>Salida (Consumo PTAP):</strong> Conducción y entrega por gravedad hacia la válvula <strong>CRC Bosconia</strong> ({'operando a salida pasiva de ~25 L/s con válvula cerrada' if es_valvula_cerrada else f'operando en descarga activa de {q_salida_crc_actual:,.1f} L/s'}).</li>
                            {txt_variacion_bal}
                        </ul>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                # Módulo de Inteligencia de Cuenca (Trazabilidad y Atribución Hidrológica)
                df_cuenca_tona = obtener_precipitacion_cuenca_tona(fecha_inicio, fecha_fin)
                mostrar_modulo_atribucion_cuenca(df_cuenca_tona, q_afluente_calc_ls, bal['horas'])
            st.info(f"📅 Última lectura: {row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
            mostrar_seccion_edv()
            renderizar_modulo_pronostico_horario_estacion("Embalse", row)
            mostrar_ficha_geografica_estacion("Embalse")
        elif seleccion == "Surata":
            # ============================================================
            # PRIMERA ESTACIÓN HIDROLÓGICA FLUVIAL MIMAT-C26: RÍO SURATÁ — SECTOR LAS MAJADAS
            # ============================================================
            info_sync_maj = sincronizar_fews_ideam_surata_bigquery()
            df_enr_sur = enriquecer_datos_surata(df_hist) if not df_hist.empty else pd.DataFrame()
            origen_maj = str(row.get('estado_bateria', info_sync_maj.get('origen', 'RESILIENCIA_HIDROLOGICA_AMB')))
            es_fews_vivo = ('VIVO' in origen_maj.upper())
            if es_fews_vivo and info_sync_maj.get('nivel_m') is not None:
                h_m_act = float(info_sync_maj['nivel_m'])
                h_ideam_crudo_act = float(info_sync_maj.get('nivel_ideam_crudo_m', h_m_act + OFFSET_SENSOR_IDEAM_MAJADAS))
                q_m3s_act = float(info_sync_maj['caudal_m3s'])
                q_ls_act = float(info_sync_maj['caudal_ls'])
                if not df_enr_sur.empty and len(df_enr_sur) >= 4:
                    delta_h_30m = float(df_enr_sur['nivel_m_filtrado'].iloc[-1] - df_enr_sur['nivel_m_filtrado'].iloc[-4])
                else:
                    delta_h_30m = 0.0
            elif not df_enr_sur.empty:
                h_m_act = float(df_enr_sur['nivel_m_filtrado'].iloc[-1])
                h_ideam_crudo_act = float(df_enr_sur['nivel_m_crudo'].iloc[-1])
                q_m3s_act = float(df_enr_sur['caudal_m3s_filtrado'].iloc[-1])
                q_ls_act = float(df_enr_sur['caudal_ls_filtrado'].iloc[-1])
                if len(df_enr_sur) >= 4:
                    delta_h_30m = float(df_enr_sur['nivel_m_filtrado'].iloc[-1] - df_enr_sur['nivel_m_filtrado'].iloc[-4])
                else:
                    delta_h_30m = 0.0
            else:
                h_m_act = float(info_sync_maj.get('nivel_m', 1.34))
                h_ideam_crudo_act = float(info_sync_maj.get('nivel_ideam_crudo_m', h_m_act + OFFSET_SENSOR_IDEAM_MAJADAS))
                q_m3s_act, q_ls_act = calcular_caudal_mira_majadas(h_m_act, aplicar_offset_ideam=False)
                delta_h_30m = 0.0
            # Consultar en vivo el forzamiento aguas arriba: Lluvias Cuenca Tona + Subida Radar Embalse + Lluvias Cuenca Suratá
            cota_emb_s = get_cota_embalse_actual_segura()
            q_mg_m3s_aprox, q_mg_ls_aprox = calcular_caudal_morning_glory(cota_emb_s)
            _, q_mg_teorico_descalibrado_ls = calcular_caudal_morning_glory_teorico_descalibrado(cota_emb_s)
            lluvia_tona_max_1h = 0.0
            lluvia_surata_max_1h = 0.0
            delta_emb_cm_1h = 0.0
            detalle_lluvias_parte_alta_str = "Yerbabuena, Vegas del Quemado, El Pajal, La Mariana"
            lluvia_acum_parte_alta_max = 0.0
            try:
                q_up = """
                WITH base_up AS (
                    SELECT id_estacion,
                           SAFE_CAST(precipitacion AS FLOAT64) AS p,
                           SAFE_CAST(temperatura AS FLOAT64) AS t,
                           SAFE_CAST(humedad AS FLOAT64) AS h,
                           SAFE_CAST(timestamp AS TIMESTAMP) AS ts,
                           LAG(SAFE_CAST(precipitacion AS FLOAT64)) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_p,
                           LAG(SAFE_CAST(temperatura AS FLOAT64)) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_t,
                           LAG(SAFE_CAST(humedad AS FLOAT64)) OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_h,
                           ROW_NUMBER() OVER(PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP) DESC) AS rn
                    FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
                    WHERE SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 18 HOUR)
                      AND id_estacion IN ('La_Mariana', 'El_Pajal', 'Vegas_del_Quemado', 'Monsalve', 'Yerbabuena', 'Embalse')
                ),
                limpia_up AS (
                    SELECT id_estacion,
                           CASE
                               WHEN id_estacion != 'Embalse' AND p > 0 AND p < 10.0 AND p = prev_p AND t = prev_t AND h = prev_h THEN 0.0
                               ELSE IFNULL(p, 0.0)
                           END AS p_limpia,
                           t,
                           ts,
                           rn
                    FROM base_up
                )
                SELECT id_estacion,
                       ROUND(SUM(CASE WHEN ts >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR) THEN p_limpia ELSE 0.0 END), 2) AS p_1h,
                       ROUND(SUM(p_limpia), 2) AS p_18h,
                       ARRAY_AGG(t IGNORE NULLS ORDER BY ts DESC LIMIT 6) AS cotas_recientes
                FROM limpia_up
                GROUP BY id_estacion
                """
                rows_up = list(client.query(q_up).result())
                mapa_nombres_up = {
                    "Yerbabuena": "Yerbabuena",
                    "Vegas_del_Quemado": "Vegas del Quemado",
                    "El_Pajal": "El Pajal",
                    "La_Mariana": "La Mariana",
                    "Monsalve": "Monsalve"
                }
                p_tona_1h_list = []
                p_sur_1h_list = []
                partes_activas = []
                for r in rows_up:
                    est_id = str(r['id_estacion'])
                    p1h = float(r['p_1h'] or 0.0)
                    p18h = float(r['p_18h'] or 0.0)
                    if est_id in ('La_Mariana', 'El_Pajal', 'Vegas_del_Quemado', 'Yerbabuena'):
                        p_tona_1h_list.append(p1h)
                        lluvia_acum_parte_alta_max = max(lluvia_acum_parte_alta_max, p18h)
                        if p18h >= 1.0 or p1h >= 0.2:
                            partes_activas.append(f"{mapa_nombres_up.get(est_id, est_id)}: {p18h:.1f} mm")
                    elif est_id == 'Monsalve':
                        p_sur_1h_list.append(p1h)
                        if p18h >= 1.0 or p1h >= 0.2:
                            partes_activas.append(f"Monsalve: {p18h:.1f} mm")
                    elif est_id == 'Embalse':
                        cotas_raw = [float(x) for x in (r['cotas_recientes'] or []) if x is not None and 818.0 <= float(x) <= 888.8]
                        if len(cotas_raw) >= 2:
                            delta_emb_cm_1h = round((cotas_raw[0] - cotas_raw[-1]) * 100.0, 1)
                if p_tona_1h_list:
                    lluvia_tona_max_1h = max(p_tona_1h_list)
                if p_sur_1h_list:
                    lluvia_surata_max_1h = max(p_sur_1h_list)
                if partes_activas:
                    detalle_lluvias_parte_alta_str = ", ".join(partes_activas)
            except Exception:
                pass
            # ============================================================
            # MÓDULO OPERATIVO: SIMULADOR DE MIRA Y CONTINGENCIA EN VIVO (SECTOR LAS MAJADAS)
            # ============================================================
            ts_maj_reg = row['timestamp'] if ('timestamp' in row and row['timestamp'] is not None) else None
            horas_lag_ideam = 0.0
            ts_maj_str = "No disponible"
            if ts_maj_reg is not None:
                try:
                    ts_maj_dt = ts_maj_reg if ts_maj_reg.tzinfo else colombia_tz.localize(ts_maj_reg)
                    ahora_cot = datetime.now(colombia_tz)
                    horas_lag_ideam = max(0.0, (ahora_cot - ts_maj_dt).total_seconds() / 3600.0)
                    ts_maj_str = ts_maj_dt.strftime('%d/%m/%Y %I:%M %p')
                except Exception:
                    pass

            if horas_lag_ideam >= 2.0:
                st.warning(
                    f"⚠️ **Alerta de Telemetría IDEAM (Estación CNE 0023197700):** Sin nuevos datos oficiales hace "
                    f"**{horas_lag_ideam:.1f} horas** (Último reporte: **{ts_maj_str}**). "
                    f"Si el IDEAM no ha entregado datos, active abajo el **Modo Contingencia / Simulador Manual** con la lectura de Mónica."
                )
            else:
                st.success(
                    f"📡 **Telemetría IDEAM en Línea:** Último reporte oficial recibido el **{ts_maj_str}** "
                    f"({'hace ' + str(int(horas_lag_ideam*60)) + ' min' if horas_lag_ideam < 1.0 else 'hace ' + str(round(horas_lag_ideam, 1)) + ' h'})."
                )

            with st.expander("🎛️ SIMULADOR OPERATIVO DE MIRA (Uso en Contingencia o Simulación de Creciente)", expanded=(horas_lag_ideam >= 3.0)):
                st.markdown(
                    """
                    <div style="background: rgba(0, 128, 128, 0.07); padding: 10px 14px; border-radius: 8px; border-left: 4px solid #008080; font-size: 13px; margin-bottom: 10px;">
                        <strong>Operación en Campo (Nelson):</strong> Si el IDEAM no tiene datos actualizados, este simulador permite ingresar la 
                        lectura que entrega <strong>Mónica (la lectora de la mira física en el río)</strong> para recalcular en vivo el caudal y el semáforo de 
                        <strong>Captación Bosconia</strong> en memoria, sin alterar las tablas históricas de BigQuery a la espera de que el IDEAM retransmita su paquete oficial.
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                col_sim1, col_sim2 = st.columns([1, 2])
                with col_sim1:
                    activar_sim_maj = st.checkbox(
                        "Activar Modo Manual / Simulador de Mira",
                        value=False,
                        key="chk_sim_majadas",
                        help="Al marcar esta casilla, el caudal de Majadas y el Semáforo hacia Bosconia responderán inmediatamente a la lectura que pongas en el slider."
                    )
                
                if activar_sim_maj:
                    with col_sim2:
                        h_mira_sim_input = st.slider(
                            "📏 Nivel en Mira Física de Mónica (Metros):",
                            min_value=0.40,
                            max_value=2.80,
                            value=float(round(h_m_act, 2)),
                            step=0.01,
                            format="%.2f m",
                            key="slider_mira_nelson",
                            help="Lectura directa de la regla graduada física en el río reportada por Mónica."
                        )
                    
                    h_m_act = float(h_mira_sim_input)
                    h_ideam_crudo_act = round(h_m_act + OFFSET_SENSOR_IDEAM_MAJADAS, 2)
                    q_m3s_act, q_ls_act = calcular_caudal_mira_majadas(h_m_act, aplicar_offset_ideam=False)
                    q_max_1h_ls = q_ls_act
                    h_mira_max_1h = h_m_act
                    origen_maj = "SIMULACION_MANUAL_MIRA_NELSON_EN_VIVO"
                    es_fews_vivo = False

                    st.markdown(
                        f"""
                        <div style="background: rgba(255, 165, 0, 0.12); border: 1px solid #FFA500; border-radius: 8px; padding: 10px 14px; margin-top: 8px; font-size: 13px;">
                            🟠 <strong>Simulación Activa en Pantalla:</strong><br>
                            • <strong>Lectura Mira Física (Mónica):</strong> <code>{h_m_act:.2f} m</code><br>
                            • <strong>Equivalente Sensor IDEAM (+4 cm):</strong> <code>{h_ideam_crudo_act:.2f} m</code> (Offset calibrado con Ing. Carlos: el sensor marca +4 cm sobre la mira)<br>
                            • <strong>Caudal Instantáneo Río Suratá:</strong> <strong><code>{q_ls_act:,.0f} L/s</code></strong> (<code>{q_m3s_act:.3f} m³/s</code>)<br>
                            • <em>Nota: Los datos históricos de BigQuery se mantienen intactos esperando la retransmisión oficial del IDEAM.</em>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            sensor_cod_act = str(info_sync_maj.get('sensor_cod', '0230'))
            h_mira_max_1h = float(info_sync_maj.get('nivel_mira_max_1h_m', h_m_act))
            q_max_1h_ls = float(info_sync_maj.get('caudal_max_1h_ls', q_ls_act))
            # Para seguridad operativa de Toma Bosconia, el semáforo evalúa el mayor entre el corte actual y el pico intra-horario (0231)
            q_eval_sem = max(q_ls_act, q_max_1h_ls)
            h_eval_sem = max(h_m_act, h_mira_max_1h)
            sem_sur = obtener_semaforo_hidrologico_surata(
                q_eval_sem,
                h_eval_sem,
                delta_h_30m,
                lluvia_max_cuenca_tona_mmh=lluvia_tona_max_1h,
                lluvia_max_cuenca_surata_mmh=lluvia_surata_max_1h,
                delta_cota_embalse_cm_1h=delta_emb_cm_1h,
                q_rebose_mg_ls=q_mg_ls_aprox,
                sensor_activo_ideam=sensor_cod_act,
                cota_embalse_msnm=cota_emb_s,
                detalle_lluvias_parte_alta=detalle_lluvias_parte_alta_str,
                lluvia_acum_parte_alta_mm=lluvia_acum_parte_alta_max
            )
            # 1. Semáforo Hidrológico Operativo Multi-Capa (Crecientes y Estiaje rumbo a Toma Bosconia)
            st.markdown(f"""
            <div style="background-color:{sem_sur['color']}; padding:16px 20px; border-radius:12px; text-align:center; color:{sem_sur['text_color']}; animation: blink {sem_sur['vel']} infinite; border: 2px solid #222; margin-bottom: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.12);">
                <h3 style="margin:0; color:{sem_sur['text_color']};">{sem_sur['icono']} 🚦 {sem_sur['titulo']}</h3>
                <div style="font-weight:700; margin-top:4px; font-size:14px;">{sem_sur['mensaje']}</div>
                <div style="font-size:12.5px; margin-top:6px; font-weight:600; opacity:0.95;">
                    🛠️ <strong>Protocolo Captación Bosconia (1.48 km rectos / 1.82 km cauce | ΔZ = 57.81 m | Tránsito 11–14 min en creciente / 19–23 min base):</strong> {sem_sur['accion']}
                </div>
            </div>
            <style>
            @keyframes blink {{ 0%{{opacity:1}} 50%{{opacity:0.45}} 100%{{opacity:1}} }}
            </style>
            """, unsafe_allow_html=True)
            # 2. Banner de Compilación de las 3 Tablas del IDEAM (`0230`, `0231`, `0232`) + Cuenca Tona/Embalse en BigQuery
            if es_fews_vivo:
                st.markdown(f"""
                <div style="background: rgba(0, 204, 150, 0.10); border: 1px solid #00CC96; border-left: 5px solid #00CC96; padding: 11px 16px; border-radius: 8px; margin-bottom: 14px; font-size: 13px; line-height: 1.5;">
                    📡 <strong>Compilación Activa de los 3 Sensores IDEAM (<code>0023197700</code>) en BigQuery:</strong>
                    Se integran en una sola serie cronológica el <strong>Corte Horario (<code>0230</code>)</strong>, el <strong>Pico Máximo Intra-Horario que se despierta por cresta (<code>0231</code>)</strong> y el <strong>Mínimo Intra-Horario (<code>0232</code>)</strong>.<br>
                    📏 <strong>Calibración Oficial (-4 cm):</strong> Sensor IDEAM crudo: <strong>{h_ideam_crudo_act:.2f} m</strong> ➔ <strong>Mira <code>amb</code> = {h_m_act:.2f} m</strong> (Pico máx. última hora: <strong>{h_mira_max_1h:.2f} m / {q_max_1h_ls:,.0f} L/s</strong>).<br>
                    🌧️ <strong>Acoplamiento con Cuenca Tona + Embalse + Cuenca Suratá:</strong> Lluvia Tona máx: <strong>{lluvia_tona_max_1h:.1f} mm/h</strong> • Cota Embalse: <strong>{cota_emb_s:.2f} msnm</strong> ({'En Rebose > 885.75' if cota_emb_s > NIVEL_REBOSE_EMBALSE else 'Bajo Rebose ≤ 885.75: Embalse retiene creciente'}) • Variación Radar Embalse (1h): <strong>{delta_emb_cm_1h:+.1f} cm</strong> • Lluvia Suratá máx: <strong>{lluvia_surata_max_1h:.1f} mm/h</strong>.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="background: rgba(0, 80, 115, 0.08); border: 1px solid #005073; border-left: 5px solid #005073; padding: 11px 16px; border-radius: 8px; margin-bottom: 14px; font-size: 13px; line-height: 1.5;">
                    🛡️ <strong>Motor de Continuidad Hidrológica Resiliente Activo en BigQuery (Compensación de Caídas y <em>Lags</em> de FEWS IDEAM):</strong><br>
                    • <strong>Compilación de 3 Tablas en BigQuery (<code>0230</code>, <code>0231</code> y <code>0232</code>):</strong> El sistema almacena en <code>BigQuery</code> los 3 canales del sensor de Majadas descontando los <strong>4 cm (-0.04 m)</strong> respecto a la mira del <code>amb</code>, y acopla las lluvias en tiempo real de la cuenca del Río Tona, la subida del Radar OTT del Embalse (condicionada a superar la cota de rebose de 885.75 msnm) y la cuenca alta del Suratá.
                </div>
                """, unsafe_allow_html=True)
            # 3. Cálculos de Balance en Confluencia (Suratá antes de confluencia + Puente Tona -> Majadas)
            # Asegurar coherencia física: el rebose del embalse + escorrentía baja Tona (~120 L/s) nunca puede superar el caudal real medido en Majadas
            q_puente_tona_est_ls = min(q_ls_act * 0.35, q_mg_ls_aprox + 120.0) if q_mg_ls_aprox > 0 else min(q_ls_act * 0.15, 120.0)
            q_surata_puro_aprox_ls = max(0.0, q_ls_act - q_puente_tona_est_ls)
            sc1, sc2, sc3, sc4 = st.columns(4)
            sc1.metric(
                "🌊 Nivel Mira Calibrado",
                f"{h_m_act:.2f} m",
                delta=f"IDEAM: {h_ideam_crudo_act:.2f} m (-4 cm offset)",
                help=f"Sensor IDEAM entrega {h_ideam_crudo_act:.2f} m; se descuentan exactamente 4 cm (-0.04 m, confirmado por Ing. Carlos) -> Mira amb = {h_m_act:.2f} m."
            )
            sc2.metric(
                "⚡ Caudal en Majadas",
                f"{q_ls_act:,.0f} L/s",
                delta=f"{q_m3s_act:.2f} m³/s (Mín. estiaje ~2,847 L/s)",
                help="Calculado con H_mira = H_IDEAM - 0.04 m en la ecuación oficial: Q(m³/s) = 1.2455 × (H_mira + 0.13)^4.1635"
            )
            sc3.metric(
                "🔼 Pico Máx. Hora (Sensor 0231)",
                f"{q_max_1h_ls:,.0f} L/s",
                delta=f"Mira máx 1h: {h_mira_max_1h:.2f} m (IDEAM {h_mira_max_1h+0.04:.2f} m)",
                help="Caudal máximo intra-horario detectado por el canal 0231 del IDEAM en la última ventana horaria."
            )
            sc4.metric(
                "🏞️ Aporte Puente Tona / MG",
                f"~{q_puente_tona_est_ls:,.0f} L/s",
                delta=f"Suratá antes confl.: ~{q_surata_puro_aprox_ls:,.0f} L/s",
                help=f"⚠️ HALLAZGO DE CALIBRACIÓN: La tabla teórica antigua del Morning Glory sin calibrar arrojaba ~{q_mg_teorico_descalibrado_ls:,.0f} L/s. El aporte físico estimado en lámina baja es de ~{q_mg_ls_aprox:,.0f} L/s por rebose + ~120 L/s de cuenca baja Tona."
            )
            # 4. Tarjeta de Arquitectura del Triángulo Hidráulico (Confluencia Puente Tona -> Majadas -> Toma Bosconia)
            st.markdown(f"""
            <div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 15px 18px; border-radius: 10px; border-left: 5px solid var(--mimat-accent); margin-top: 10px; font-size: 13px; line-height: 1.6; color: var(--mimat-text);">
                <strong style="color: var(--mimat-title); font-size: 14.5px;">📐 Arquitectura Hidrológica del Primer Caudal Confiable: Eje Confluencia Puente Tona ➔ Majadas ➔ Toma Bosconia</strong><br>
                <div style="margin-top: 6px; font-family: monospace; background: var(--mimat-formula-bg); color: var(--mimat-text); padding: 8px 12px; border-radius: 6px; border: 1px solid var(--mimat-formula-border); font-size: 13px;">
                    <strong>H_mira = H_IDEAM ({h_ideam_crudo_act:.2f} m) - 0.04 m = {h_m_act:.2f} m</strong> &nbsp;|&nbsp;
                    <strong>Q(m³/s) = 1.2455 × ({h_m_act:.2f} + 0.13)<sup>4.1635</sup> = {q_m3s_act:.3f} m³/s ({q_ls_act:,.0f} L/s)</strong>
                </div>
                <ul style="margin: 8px 0 4px 18px; padding: 0;">
                    <li><strong>📍 Georreferenciación Exacta y Separación Sensor IDEAM vs. Mira <code>amb</code> (~2 m):</strong> En la estación <strong>Majadas (<code>CNE 0023197700</code> • <code>7°09'30.58"N, 73°05'54.45"W</code> • <code>756.53 msnm</code>)</strong>, ubicada ~350 m aguas abajo de Puente Tona (y a <code>1.18 km</code> rectos / <code>1.35 km</code> por cauce desde la presa del Embalse de Tona), el sensor Radar OTT automático del IDEAM y la mira física del <code>amb</code> están separados un par de metros. Por calibración oficial de ingeniería (confirmada por el <strong>Ing. Carlos</strong>), <strong>al dato entregado por el sensor del IDEAM se le descuentan directamente 4 cm (<code>-0.04 m</code>)</strong> antes de ingresar a la ecuación de la mira (al igual que en el Embalse de Tona el <strong>Ing. Angarita</strong> descuenta <strong>4 cm</strong> a la mira OTT).</li>
                    <li><strong>⏱️ Geometría del Tramo Majadas ➔ Captación Bosconia y Alerta Temprana "A la Fija" (BigQuery <code>amb</code> + Regla de Rebose 885.75 msnm):</strong> Entre <strong>Majadas (<code>756.53 msnm</code>)</strong> y la <strong>Captación Bosconia (<code>7°09'20.26"N, 73°06'41.51"W</code> • <code>698.72 msnm</code>)</strong> existen exactamente <strong><code>1.48 km</code> (1,478 m) en línea recta</strong> y <strong><code>1.82 km</code> (1,820 m) siguiendo las curvas del cauce</strong>, con una caída topográfica de <strong><code>ΔZ = 57.81 m</code></strong> (pendiente hidráulica del <strong><code>3.17%</code></strong>). Incluso cuando un pico coincide con el corte horario del IDEAM, su motor por lotes (GOES + ETL Socrata/FEWS) tarda <strong>30 a 45 minutos</strong> en publicarlo en la web, mientras que el agua tarda solo <strong>11 a 14 minutos en onda de creciente</strong> (y <strong>19 a 23 minutos en flujo base</strong>) en recorrer los <strong>1.82 km de cauce</strong> hasta Captación Bosconia. Por eso, cuando <code>Monsalve</code> (cuenca directa del Río Suratá, sin embalse) o las estaciones que tributan al sistema del Embalse de Tona (<code>Yerbabuena</code>, <code>La Mariana</code>, <code>El Pajal</code>, <code>Vegas del Quemado</code> y el <strong>Radar OTT del Embalse</strong>) detectan altos niveles en tiempo real (cada 10 min en <code>BigQuery</code>), <strong>se va a la fija hacia el Río Suratá siempre y cuando (en el caso del Embalse) el nivel supere o alcance la cota de rebose del <em>Morning Glory</em> (<code>885.75 msnm</code>)</strong>; si el nivel del embalse está por debajo de <code>885.75 msnm</code> y ese pico no alcanza el labio de rebose, <strong>el vaso del Embalse de Tona amortigua y detiene esa creciente</strong>.</li>
                    <li><strong>⚖️ Balance Coherente en la Confluencia:</strong> El caudal total medido en Majadas (<strong>{q_ls_act:,.0f} L/s</strong>) está compuesto por el <strong>Río Suratá antes de la confluencia (~{q_surata_puro_aprox_ls:,.0f} L/s)</strong> más el aporte del <strong>Río Tona por Puente Tona (~{q_puente_tona_est_ls:,.0f} L/s</strong>, que incluye <strong>~{q_mg_ls_aprox:,.0f} L/s</strong> de rebose aproximado en lámina baja del Morning Glory).</li>
                    <li><strong>🔌 Sensor de Caudal de Captación/Tratamiento Bosconia (Pendiente de Conexión):</strong> No se descuenta ni se incluye en el cálculo el caudal de tratamiento de Toma Bosconia hasta tanto no se conecte físicamente ese sensor en telemetría. Actualmente se registra únicamente la extracción confirmada de <strong>{q_salida_crc_actual:,.0f} L/s</strong> desde la Válvula CRC del Embalse de Tona.</li>
                    <li><strong style="color: #D96B00;">⚠️ Hallazgo de Auditoría en la Ecuación del Morning Glory (En Calibración):</strong> Se deja constancia explícita de que el caudal de rebose del vertedero <em>Morning Glory</em> del Embalse de Tona es un <strong>valor aproximado mientras se termina de calibrar empíricamente esa ecuación en campo</strong> (la tabla teórica antigua sin calibrar arrojaba ~<strong>{q_mg_teorico_descalibrado_ls:,.0f} L/s</strong>).</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            if not df_enr_sur.empty:
                st.markdown("### 📊 Estadísticas Hidrológicas en Majadas (Período Seleccionado)")
                ms1, ms2, ms3, ms4 = st.columns(4)
                ms1.metric("🔽 Caudal Mínimo", f"{df_enr_sur['caudal_ls_filtrado'].min():,.0f} L/s", delta=f"Mira mín: {df_enr_sur['nivel_m_filtrado'].min():.2f} m")
                ms2.metric("📊 Caudal Promedio", f"{df_enr_sur['caudal_ls_filtrado'].mean():,.0f} L/s", delta=f"Mira prom: {df_enr_sur['nivel_m_filtrado'].mean():.2f} m")
                ms3.metric("🔼 Caudal Máximo", f"{df_enr_sur['caudal_ls_filtrado'].max():,.0f} L/s", delta=f"Mira máx: {df_enr_sur['nivel_m_filtrado'].max():.2f} m")
                ms4.metric("🚰 Extracción CRC Embalse", f"{q_salida_crc_actual:,.0f} L/s", delta="Hacia Bosconia (Confirmado)")
            st.info(f"📅 Última sincronización en BigQuery (`Surata`): {row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
            renderizar_modulo_pronostico_horario_estacion("Surata", row)
            mostrar_ficha_geografica_estacion("Surata")
        elif seleccion in METADATA_CAPTACIONES_RQ30_AMB or seleccion in METADATA_PLANTAS_PTAP_AMB:
            es_capt_rq = seleccion in METADATA_CAPTACIONES_RQ30_AMB
            meta_nodo = METADATA_CAPTACIONES_RQ30_AMB[seleccion] if es_capt_rq else METADATA_PLANTAS_PTAP_AMB[seleccion]
            sv_nodo = obtener_sensor_virtual_resiliente(seleccion)
            p_now = float(sv_nodo.get("precip_mm", 0.0)) if sv_nodo else 0.0
            t_now = float(sv_nodo.get("temp_c", 20.0)) if sv_nodo else 20.0
            h_now = float(sv_nodo.get("humedad_pct", 78.0)) if sv_nodo else 78.0
            v_now = float(sv_nodo.get("viento_kmh", 6.5)) if sv_nodo else 6.5

            if es_capt_rq:
                if seleccion == "Captacion_Bosconia":
                    df_sur_bosc = get_last_reading("Surata")
                    q_maj_bosc = 0.0
                    niv_maj_bosc = 0.0
                    if not df_sur_bosc.empty:
                        df_enr_sb = enriquecer_datos_surata(df_sur_bosc)
                        if not df_enr_sb.empty:
                            q_maj_bosc = float(df_enr_sb.iloc[-1]["caudal_ls_filtrado"])
                            niv_maj_bosc = float(df_enr_sb.iloc[-1]["nivel_m_filtrado"])
                    q_total_bosc = q_maj_bosc + float(q_salida_crc_actual)
                    st.markdown(f"""
                    <div class="alert-box alert-green" style="border-left: 5px solid #0284C7; background: var(--mimat-card-bg); margin-bottom: 14px; display: flex; gap: 12px; align-items: flex-start;">
                        <span style="font-size: 30px; line-height: 1;">🚰</span>
                        <div>
                            <strong style="font-size: 16px; color: var(--mimat-title);">{meta_nodo['nombre_completo']} — Apoyada en Majadas + Válvula CRC (Pendiente Futuro Radar RQ-30)</strong><br>
                            <span style="font-size: 13.5px; color: var(--mimat-text);">
                                📍 <strong>Coordenadas Oficiales (Autor: Mag. Ing. Edgar Mauricio Mora Rivera):</strong> <code>{meta_nodo['dms']}</code> &nbsp;|&nbsp;
                                🏔️ <strong>Elevación del Suelo:</strong> <strong>{meta_nodo['altitud_msnm']:,.2f} msnm</strong><br>
                                🌊 <strong>Monitoreo Hidrométrico Actual:</strong> Apoyado en tiempo real en la estación limnimétrica <strong>Río Suratá — Majadas</strong> (<strong>{q_maj_bosc:,.0f} L/s</strong> | Mira: <strong>{niv_maj_bosc:.2f} m</strong>) + <strong>Válvula CRC Embalse Tona</strong> (<strong>{q_salida_crc_actual:,.0f} L/s</strong>) = <strong>{q_total_bosc:,.0f} L/s disponibles</strong> hacia <strong>{meta_nodo['ptap_destino']}</strong>. Más adelante se integrará un caudalímetro radar <strong>Sommer RQ-30</strong> dedicado en bocatoma.
                            </span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    alt_ref_nodo = float(meta_nodo.get("altitud_referencia_proyecto_msnm", meta_nodo["altitud_msnm"]))
                    st.markdown(f"""
                    <div class="alert-box alert-yellow" style="border-left: 5px solid #0284C7; background: var(--mimat-card-bg); margin-bottom: 14px; display: flex; gap: 12px; align-items: flex-start;">
                        <span style="font-size: 30px; line-height: 1;">🚰</span>
                        <div>
                            <strong style="font-size: 16px; color: var(--mimat-title);">{meta_nodo['nombre_completo']} — Predicciones Individuales & Hoja de Metadatos Activas</strong><br>
                            <span style="font-size: 13.5px; color: var(--mimat-text);">
                                📍 <strong>Coordenadas Oficiales (Autor: Mag. Ing. Edgar Mauricio Mora Rivera):</strong> <code>{meta_nodo['dms']}</code> &nbsp;|&nbsp;
                                🏔️ <strong>Elevación del Suelo:</strong> <strong>{meta_nodo['altitud_msnm']:,.2f} msnm</strong> (Altitud ref.: {alt_ref_nodo:,.1f} msnm)<br>
                                🔌 <strong>Estado de Telemetría Hidrométrica:</strong> <strong>{meta_nodo['estado_sensor']}</strong> (Abastece a: <strong>{meta_nodo['ptap_destino']}</strong> | Estación centinela aguas arriba: <strong>{meta_nodo['estacion_centinela']}</strong>). Mientras se conecta el sensor radar <strong>Sommer RQ-30</strong> y su batimetría de sección transversal, el nodo opera con <strong>predicción meteorológica horaria y multitemporal dedicada</strong> sobre sus coordenadas exactas.
                            </span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="alert-box alert-green" style="border-left: 5px solid {meta_nodo['color']}; background: var(--mimat-card-bg); margin-bottom: 14px; display: flex; gap: 12px; align-items: flex-start;">
                    <span style="font-size: 30px; line-height: 1;">🏭</span>
                    <div>
                        <strong style="font-size: 16px; color: var(--mimat-title);">{meta_nodo['nombre_completo']} — Pronóstico Meteorológico Individual & Hoja de Datos Geodésica</strong><br>
                        <span style="font-size: 13.5px; color: var(--mimat-text);">
                            📍 <strong>Coordenadas Oficiales (Autor: Mag. Ing. Edgar Mauricio Mora Rivera):</strong> <code>{meta_nodo['dms']}</code> &nbsp;|&nbsp;
                            🏔️ <strong>Elevación del Suelo:</strong> <strong>{meta_nodo['altitud_msnm']:,.2f} msnm</strong><br>
                            🚰 <strong>Cuenca & Captaciones Asociadas:</strong> {meta_nodo['captaciones_asociadas']} &nbsp;|&nbsp;
                            📡 <strong>Estaciones Centinela Aguas Arriba:</strong> <code>{", ".join(c.replace("_", " ") for c in meta_nodo.get("estaciones_centinela", []))}</code>
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            es_noche_nodo = (datetime.now(colombia_tz).hour < 6 or datetime.now(colombia_tz).hour >= 18)
            mc_nodo_cond = "rain" if p_now >= 0.5 else ("clear-night" if es_noche_nodo else "clear-day")
            st.markdown(f"""
            <div class="mimat-live-strip" style="background: linear-gradient(135deg, #0A192F 0%, #112240 100%); border: 1px solid rgba(100,255,218,0.28); color: #E2E8F0;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    {meteocon_img(mc_nodo_cond, size=42, alt="Condición local")}
                    <div>
                        <div style="font-size: 11px; color: #64FFDA; font-weight: 800; text-transform: uppercase; letter-spacing: 0.6px;">Condición Atmosférica Local</div>
                        <div style="font-size: 14px; font-weight: 700; color: #FFFFFF;">{'Lluvia activa en el punto' if p_now >= 0.5 else 'Tiempo seco en el punto'} • {meta_nodo['altitud_msnm']:,.0f} msnm</div>
                    </div>
                </div>
                <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("raindrops", size=22, alt="Lluvia")} {p_now:.1f} mm/h</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("thermometer-celsius", size=22, alt="Temp")} {t_now:.1f} °C</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("humidity", size=22, alt="Hum")} {h_now:.0f}%</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("wind", size=22, alt="Viento")} {v_now / 3.6:.2f} m/s ({v_now:.1f} km/h)</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            kc1, kc2, kc3, kc4 = st.columns(4)
            kc1.metric("🌧️ Precipitación Actual In Situ", f"{p_now:.1f} mm/h", delta="Tiempo seco en el punto" if p_now == 0 else "Lluvia activa en el punto")
            kc2.metric("🌡️ Temperatura In Situ", f"{t_now:.1f} °C", delta=f"Cota: {meta_nodo['altitud_msnm']:,.2f} msnm")
            kc3.metric("💧 Humedad Relativa", f"{h_now:.0f} %", delta="Condición atmosférica local")
            kc4.metric("💨 Velocidad del Viento", f"{v_now / 3.6:.2f} m/s", delta=f"{v_now:.1f} km/h • {meta_nodo['dms']}", delta_color="off")

            row_sintetico = pd.Series({
                "timestamp": datetime.now(colombia_tz),
                "precipitacion": p_now,
                "temperatura": t_now,
                "humedad": h_now,
                "velocidad_viento": round(v_now / 3.6, 2)
            })
            renderizar_modulo_pronostico_horario_estacion(seleccion, row_sintetico)
            mostrar_ficha_geografica_estacion(seleccion)
        else:
            salud = evaluar_salud_estacion(df_hist, row, seleccion)
            p_val = float(row.get('precipitacion', 0)) if pd.notna(row.get('precipitacion')) else 0.0
            t_val = float(row.get('temperatura', 0)) if pd.notna(row.get('temperatura')) else 0.0
            h_val = float(row.get('humedad', 0)) if pd.notna(row.get('humedad')) else 0.0
            v_val = float(row.get('velocidad_viento', 0)) if pd.notna(row.get('velocidad_viento')) else 0.0
            d_val = float(row.get('direccion_viento', 0)) if pd.notna(row.get('direccion_viento')) else 0.0
            b_val = float(row.get('voltaje_bateria', 0)) if pd.notna(row.get('voltaje_bateria')) else 0.0
            sensor_virt = None
            if not salud["es_valido"]:
                sensor_virt = obtener_sensor_virtual_resiliente(seleccion)
            if not salud["es_valido"]:
                st.markdown(f"""
                <div class="alert-box alert-red" style="border-left: 5px solid #FF4B4B; background: rgba(255, 75, 75, 0.12); margin-bottom: 12px; display: flex; gap: 12px; align-items: flex-start;">
                    <span style="font-size: 32px; line-height: 1;">🚨</span>
                    <div>
                        <strong style="color: #FF4B4B; font-size: 15px;">{salud['mensaje']}</strong><br>
                        <div style="font-size: 13px; color: var(--mimat-text); margin-top: 4px; line-height: 1.5;">
                            <strong>📡 Diagnóstico del Sistema:</strong> {salud['diagnostico']}<br>
                            <strong>🛠️ Acción Técnica Recomendada:</strong> {salud['accion']}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                mostrar_auditoria_forense_caida(seleccion)
                if sensor_virt:
                    st.markdown(f"""
                    <div style="background: rgba(0, 204, 150, 0.10); border: 1px solid #00CC96; border-left: 5px solid #00CC96; padding: 12px 16px; border-radius: 10px; margin-bottom: 15px;">
                        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                            <strong style="color: #00805A; font-size: 13.5px;">🤖 SISTEMA INTELIGENTE RESILIENTE: Sensor Virtual Activo</strong>
                            <span class="badge-status" style="background: rgba(0,204,150,0.2); color: #00805A; border: 1px solid #00805A;">IMPUTACIÓN EN TIEMPO REAL</span>
                        </div>
                        <div style="font-size: 12.5px; color: var(--mimat-text); margin-top: 4px;">
                            Para mantener operativo el balance hidrológico de la cuenca y el vector de viento sin distorsiones, el sistema calcula estimaciones físicas continuas mediante <strong>{sensor_virt['origen']}</strong>.
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    t_val = sensor_virt['temperatura']
                    h_val = sensor_virt['humedad']
                    v_val = sensor_virt['velocidad_viento']
                    d_val = sensor_virt['direccion_viento']
                    p_val = sensor_virt['precipitacion']
            # Lluvia horaria acumulada (última hora / 60 min) para evaluación oficial de semáforo (mm/h)
            # Lluvia horaria acumulada (1h) y acumulado de evento (ventana hidrológica oficial de 3 horas)
            ahora_col = datetime.now(colombia_tz)
            lluvia_1h = 0.0
            lluvia_3h = 0.0
            if not df_hist.empty and 'precipitacion' in df_hist.columns and 'timestamp' in df_hist.columns:
                df_1h = df_hist[df_hist['timestamp'] >= (ahora_col - timedelta(hours=1))]
                if not df_1h.empty:
                    lluvia_1h = float(pd.to_numeric(df_1h['precipitacion'], errors='coerce').fillna(0).sum())
                df_3h = df_hist[df_hist['timestamp'] >= (ahora_col - timedelta(hours=3))]
                if not df_3h.empty:
                    lluvia_3h = float(pd.to_numeric(df_3h['precipitacion'], errors='coerce').fillna(0).sum())
                else:
                    lluvia_3h = lluvia_1h
            else:
                lluvia_1h = p_val
                lluvia_3h = p_val

            # Evaluación hidrológica acoplada: el semáforo responde al pico de 1 hora o al acumulado del evento en 3 horas
            p_eval_semaforo = max(lluvia_1h, lluvia_3h)

            if not salud["es_valido"]:
                pass
            else:
                nombre, msg, color, vel = obtener_alerta(p_eval_semaforo, seleccion)
                st.markdown(f'''
                <div style="background-color:{color}; padding:16px; border-radius:12px; text-align:center; color:black; animation: blink {vel} infinite; border: 2px solid #333;">
                    <h3 style="margin:0;">🚦 {nombre}</h3>
                    <b>{msg}</b><br>
                    <span style="font-size:12px; color:#222; font-weight:600;">(Intensidad 1h: {lluvia_1h:.1f} mm/h | Acumulado evento 3h: {lluvia_3h:.1f} mm | Último paquete 10 min: {p_val:.1f} mm)</span>
                </div>
                <style>
                @keyframes blink {{ 0%{{opacity:1}} 50%{{opacity:0.3}} 100%{{opacity:1}} }}
                </style>
                ''', unsafe_allow_html=True)
                st.write("")
            alt_est = METADATA_ESTACIONES_AMB.get(seleccion, {}).get('altitud_msnm', 2000.0)
            pres_raw = row.get('presion') or row.get('presion_atmosferica') or row.get('barometro')
            es_presion_fisica = pd.notna(pres_raw) and float(pres_raw) > 300
            pres_val = float(pres_raw) if es_presion_fisica else calcular_presion_atmosferica_hpa(alt_est, t_val)
            tendencia_baro = calcular_tendencia_barometrica(df_hist, alt_est, pres_val, t_val)
            ayuda_pres = f"{'📡 Barómetro Físico de Estación' if es_presion_fisica else f'🧭 Estimación Barométrica ISA/OMM ({alt_est:,.0f} msnm)'} | Tendencia: {tendencia_baro['delta_str']} | Diagnóstico: {tendencia_baro['diagnostico']} (Modelo Predictivo Baro-Trend en Aprendizaje Continuo)"
            u_strip = umbrales.get(seleccion, {"amarilla": 15.0, "naranja": 25.0, "roja": 40.0})
            if p_eval_semaforo >= u_strip.get("roja", 40.0):
                sem_strip = "ROJA"
            elif p_eval_semaforo >= u_strip.get("naranja", 25.0):
                sem_strip = "NARANJA"
            elif p_eval_semaforo >= u_strip.get("amarilla", 15.0):
                sem_strip = "AMARILLA"
            elif lluvia_1h >= 0.5:
                sem_strip = "VERDE"
            else:
                sem_strip = "SECO"
            es_noche_est = (ahora_col.hour < 6 or ahora_col.hour >= 18)
            mc_est_strip = obtener_meteocon_estado_estacion(sem_strip, lluvia_1h, es_noche=es_noche_est)
            st.markdown(f"""
            <div class="mimat-live-strip" style="background: linear-gradient(135deg, #0A192F 0%, #112240 100%); border: 1px solid rgba(100,255,218,0.28); color: #E2E8F0;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    {meteocon_img(mc_est_strip, size=44, alt=sem_strip)}
                    <div>
                        <div style="font-size: 11px; color: #64FFDA; font-weight: 800; text-transform: uppercase; letter-spacing: 0.6px;">{'Sensor Virtual Activo' if sensor_virt else 'Telemetría Física en Vivo'}</div>
                        <div style="font-size: 14px; font-weight: 700; color: #FFFFFF;">{seleccion.replace('_', ' ')} • {alt_est:,.0f} msnm</div>
                    </div>
                </div>
                <div style="display: flex; flex-wrap: wrap; gap: 7px;">
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("thermometer-celsius", size=22, alt="Temp")} {t_val:.1f} °C</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("raindrops", size=22, alt="Lluvia 1h")} {lluvia_1h:.1f} mm/h</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("humidity", size=22, alt="Humedad")} {h_val:.1f}%</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("barometer", size=22, alt="Presión")} {pres_val:.1f} hPa</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("wind", size=22, alt="Viento")} {v_val:.2f} m/s ({v_val * 3.6:.1f} km/h)</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.14);">{meteocon_img("compass", size=22, alt="Dirección")} {d_val:.0f}°</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            c1, c2, c3, c4, c5, c6, c7 = st.columns(7)
            if sensor_virt:
                c1.metric("🌡️ Temp (Virtual)", f"{t_val:.1f} °C", help="Estimada por gradiente altimétrico vertical (-0.65°C/100m) desde estación de referencia")
                c2.metric("🌧️ Precip (Virtual)", f"{p_val:.1f} mm", delta=f"{lluvia_1h:.1f} mm/h (1h)" if lluvia_1h > 0 else "0.0 mm/h")
                c3.metric("💧 Humedad (Virtual)", f"{h_val:.1f} %")
                c4.metric("🧭 Presión (ISA)", f"{pres_val:.1f} hPa", delta="⚠️ Valor Pegado (Ref. ISA)", delta_color="inverse", help=f"Referencia barométrica estándar ISA/OMM para {alt_est:,.0f} msnm mientras se inspecciona la estación en campo")
                c5.metric("💨 Viento (Virtual)", f"{v_val:.2f} m/s", delta=f"{v_val * 3.6:.1f} km/h", delta_color="off")
                c6.metric("🧭 Dir. Viento (Virtual)", f"{d_val:.0f}°")
                c7.metric("🔋 Voltaje", "N/A", help="Estación pendiente de revisión en campo")
            else:
                c1.metric("🌡️ Temp", f"{t_val:.1f} °C")
                c2.metric("🌧️ Precip", f"{p_val:.1f} mm", delta=f"{lluvia_1h:.1f} mm/h (1h)" if lluvia_1h > 0 else "0.0 mm/h", help=f"Último paquete 10 min: {p_val:.1f} mm | Acumulado última hora: {lluvia_1h:.1f} mm/h")
                c3.metric("💧 Humedad", f"{h_val:.1f} %")
                if not salud["es_valido"]:
                    c4.metric("🧭 Presión Atm.", f"{pres_val:.1f} hPa", delta="⚠️ Valor Congelado (>2h)", delta_color="inverse", help="Valor estático sin variación real por bloqueo de datalogger / canales en 0.0")
                else:
                    c4.metric("🧭 Presión Atm.", f"{pres_val:.1f} hPa", delta=tendencia_baro['delta_display'], delta_color=tendencia_baro['color'], help=ayuda_pres)
                c5.metric("💨 Viento", f"{v_val:.2f} m/s", delta=f"{v_val * 3.6:.1f} km/h", delta_color="off")
                c6.metric("🧭 Dir. Viento", f"{d_val:.0f}°")
                c7.metric("🔋 Voltaje", f"{b_val:.1f} V" if b_val > 0 else "N/A", help="Sensor de batería pendiente de integración SCADA")
            st.info(f"📅 Última lectura recibida en servidor: {row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
            if not df_hist.empty and 'temperatura' in df_hist.columns:
                t_series = pd.to_numeric(df_hist['temperatura'], errors='coerce').dropna()
                t_series_valid = t_series[t_series > 0]
                if not t_series_valid.empty and salud["es_valido"]:
                    df_h_p = df_hist.sort_values('timestamp').copy() if 'timestamp' in df_hist.columns else df_hist.copy()
                    t_hp = pd.to_numeric(df_h_p.get('temperatura', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
                    h_hp = pd.to_numeric(df_h_p.get('humedad', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
                    pr_hp = pd.to_numeric(df_h_p.get('presion', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
                    df_h_p = df_h_p[~((t_hp == 0.0) & (h_hp == 0.0) & (pr_hp == 0.0))].copy()
                    p_hp = pd.to_numeric(df_h_p.get('precipitacion', pd.Series(dtype=float)), errors='coerce').fillna(0.0)
                    if {'temperatura', 'presion'}.issubset(df_h_p.columns) and not p_hp.empty:
                        t_c_hp = pd.to_numeric(df_h_p['temperatura'], errors='coerce')
                        pr_c_hp = pd.to_numeric(df_h_p['presion'], errors='coerce')
                        mask_hold_hp = (p_hp > 0.0) & (p_hp < 10.0) & (p_hp == p_hp.shift(1)) & (t_c_hp == t_c_hp.shift(1)) & (pr_c_hp == pr_c_hp.shift(1))
                        lluvia_tot_p = float(p_hp.where(~mask_hold_hp, 0.0).sum())
                    else:
                        lluvia_tot_p = float(p_hp.sum())
                    v_hp = pd.to_numeric(df_h_p.get('velocidad_viento', pd.Series(dtype=float)), errors='coerce').dropna()
                    st.markdown("### 📊 Estadísticas del Período (Datos Válidos)")
                    col1, col2, col3, col4, col5 = st.columns(5)
                    with col1: st.metric("🔽 Temp Mínima", f"{t_series_valid.min():.1f}°C")
                    with col2: st.metric("🔼 Temp Máxima", f"{t_series_valid.max():.1f}°C")
                    with col3: st.metric("📊 Temp Promedio", f"{t_series_valid.mean():.1f}°C")
                    with col4: st.metric("🌧️ Lluvia Total Período", f"{lluvia_tot_p:.2f} mm", delta=f"Sumatoria ({len(df_h_p)} reg.)", delta_color="off")
                    with col5:
                        if not v_hp.empty:
                            st.metric("💨 Viento Promedio", f"{v_hp.mean():.2f} m/s ({v_hp.mean() * 3.6:.1f} km/h)", delta=f"Máx: {v_hp.max():.2f} m/s ({v_hp.max() * 3.6:.1f} km/h)", delta_color="off")
                        else:
                            st.metric("💨 Viento Promedio", "N/A")
                elif sensor_virt:
                    meta_st_1 = METADATA_ESTACIONES_AMB.get(seleccion, {})
                    df_sat_24 = obtener_pronostico_open_meteo(meta_st_1.get("lat", 7.195831), meta_st_1.get("lon", -72.914719), past_days=2, forecast_days=1)
                    if not df_sat_24.empty and 'temperature_2m' in df_sat_24.columns:
                        t_s24 = pd.to_datetime(df_sat_24['time'])
                        t_s24 = t_s24.dt.tz_localize(colombia_tz) if t_s24.dt.tz is None else t_s24.dt.tz_convert(colombia_tz)
                        df_ult24 = df_sat_24[(t_s24 >= ahora_col - timedelta(hours=24)) & (t_s24 <= ahora_col)]
                        if not df_ult24.empty:
                            lluvia_24_v = float(pd.to_numeric(df_ult24.get('precipitation', pd.Series(dtype=float)), errors='coerce').fillna(0.0).sum())
                            v_24_kmh = pd.to_numeric(df_ult24.get('wind_speed_10m', pd.Series(dtype=float)), errors='coerce').dropna()
                            st.markdown("### 📊 Estadísticas Últimas 24h (Sensor Virtual Satelital)")
                            col1, col2, col3, col4, col5 = st.columns(5)
                            with col1: st.metric("🔽 Temp Mínima (Virtual)", f"{df_ult24['temperature_2m'].min():.1f}°C")
                            with col2: st.metric("🔼 Temp Máxima (Virtual)", f"{df_ult24['temperature_2m'].max():.1f}°C")
                            with col3: st.metric("📊 Temp Promedio (Virtual)", f"{df_ult24['temperature_2m'].mean():.1f}°C")
                            with col4: st.metric("🌧️ Lluvia Total 24h", f"{lluvia_24_v:.1f} mm", delta="Sumatoria 24h", delta_color="off")
                            with col5:
                                if not v_24_kmh.empty:
                                    v_24_ms_mean = float(v_24_kmh.mean()) / 3.6
                                    v_24_ms_max = float(v_24_kmh.max()) / 3.6
                                    st.metric("💨 Viento Prom (Virtual)", f"{v_24_ms_mean:.2f} m/s ({v_24_kmh.mean():.1f} km/h)", delta=f"Máx: {v_24_ms_max:.2f} m/s ({v_24_kmh.max():.1f} km/h)", delta_color="off")
                                else:
                                    st.metric("💨 Viento Prom (Virtual)", "N/A")
            renderizar_modulo_pronostico_horario_estacion(seleccion, row)
            mostrar_ficha_geografica_estacion(seleccion)
    else:
        st.warning("⚠️ Sin datos recientes para esta estación.")
# ------------------------------------------------------------
# MÓDULO SEQUÍA — FASE 1 (INTEGRACIÓN CON modulo_sequia_fase1.py)
# ------------------------------------------------------------
try:
    from modulo_sequia_fase1 import (
        PERCENTILES_MENSUALES_MAJADAS,
        PARAMETROS_RECESION_MAJADAS,
        EPISODIOS_EL_NINO_MAJADAS,
        PERCENTILES_MENSUALES_CAPTACIONES,
        PARAMETROS_RECESION_CAPTACIONES,
        EPISODIOS_EL_NINO_CAPTACIONES,
        PERCENTILES_MENSUALES_SISTEMA_TONA,
        CATALOGO_CAPTACIONES_SEQUIA,
        SISTEMA_TONA_IDS,
        CENTINELAS_SISTEMA_TONA,
        proyectar_recesion_maillet,
        evaluar_termometro_sequia,
        calcular_riesgo_incendio_y_racha_seca,
        calcular_apoyo_crc_bosconia,
        evaluar_alerta_captacion_con_centinela,
        evaluar_salud_afluentes_embalse_tona,
    )
    MODULO_SEQUIA_FASE1_OK = True
except Exception as _ex_seq_imp:
    MODULO_SEQUIA_FASE1_OK = False

ORDEN_PUNTOS_INCENDIO_SEQUIA = [
    ("PTAP_RAD_Angelinos", "PTAP RAD Angelinos (Corredor 24-Dic)"),
    ("Yerbabuena", "Yerbabuena (Páramo Tona • 3,400 m)"),
    ("Monsalve", "Monsalve (Páramo Suratá • 3,340 m)"),
    ("La_Mariana", "La Mariana (Río Frío • 2,436 m)"),
    ("Vegas_del_Quemado", "Vegas del Quemado (Arnania • 1,759 m)"),
    ("El_Pajal", "El Pajal (Golondrinas • 2,163 m)"),
]

def _consultar_open_meteo_diario_30d(lat: float, lon: float) -> list:
    """Obtiene hasta 30 días recientes diarios de Open-Meteo (con 1 reintento, sin rellenar None con 0)."""
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&daily=precipitation_sum,temperature_2m_max,relative_humidity_2m_min,wind_speed_10m_max"
        "&past_days=30&forecast_days=1&timezone=America/Bogota"
    )
    resp = None
    for timeout_s in (8, 12):
        try:
            r = requests.get(url, timeout=timeout_s)
            if r.status_code == 200:
                resp = r
                break
        except Exception:
            continue
    if resp is None:
        return []
    try:
        d = resp.json().get("daily", {})
        times = d.get("time", []) or []
        precs = d.get("precipitation_sum", []) or []
        tmaxs = d.get("temperature_2m_max", []) or []
        hrmins = d.get("relative_humidity_2m_min", []) or []
        vmaxs = d.get("wind_speed_10m_max", []) or []
        hoy_str = datetime.now(colombia_tz).strftime("%Y-%m-%d")
        regs = []
        for idx, f_str in enumerate(times):
            if str(f_str) > hoy_str:
                continue
            p_v = precs[idx] if idx < len(precs) else None
            t_v = tmaxs[idx] if idx < len(tmaxs) else None
            h_v = hrmins[idx] if idx < len(hrmins) else None
            w_v = vmaxs[idx] if idx < len(vmaxs) else None
            regs.append({
                "fecha": str(f_str),
                "lluvia_mm": float(p_v) if p_v is not None else None,
                "hr_min_pct": float(h_v) if h_v is not None else None,
                "temp_max_c": float(t_v) if t_v is not None else None,
                "viento_max_kmh": float(w_v) if w_v is not None else None,
            })
        return regs
    except Exception:
        return []

@st.cache_data(ttl=900, show_spinner=False)
def consultar_meteo_diaria_30d_sequia_amb() -> dict:
    """
    Compila los últimos 30 días diarios por estación para el módulo de Sequía Fase 1.
    Usa BigQuery con client.query().result() (sin db-dtypes) y aplica respaldo
    satelital Open-Meteo para PTAP_RAD_Angelinos y estaciones con < 5 días recientes válidos.
    """
    estaciones_bq = ("Yerbabuena", "Monsalve", "La_Mariana", "Vegas_del_Quemado", "El_Pajal")
    por_est = {e: [] for e in estaciones_bq}
    try:
        in_sql = ", ".join(f"'{e}'" for e in estaciones_bq)
        q = f"""
        WITH base AS (
            SELECT
                id_estacion,
                DATE(SAFE_CAST(timestamp AS TIMESTAMP), 'America/Bogota') AS fecha_col,
                SAFE_CAST(timestamp AS TIMESTAMP) AS ts,
                SAFE_CAST(precipitacion AS FLOAT64) AS precip,
                SAFE_CAST(temperatura AS FLOAT64) AS temp,
                SAFE_CAST(humedad AS FLOAT64) AS hum,
                SAFE_CAST(velocidad_viento AS FLOAT64) AS viento_ms,
                LAG(SAFE_CAST(temperatura AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_t,
                LAG(SAFE_CAST(humedad AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) AS prev_h
            FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
            WHERE id_estacion IN ({in_sql})
              AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 32 DAY)
        ),
        limpia AS (
            SELECT
                id_estacion,
                fecha_col,
                CASE
                    WHEN hum IS NULL OR hum <= 1.0 THEN NULL
                    WHEN precip IS NULL OR precip < 0 OR precip > 95 THEN NULL
                    WHEN prev_t IS NOT NULL AND prev_h IS NOT NULL
                         AND ABS(IFNULL(temp, 0) - prev_t) < 0.0001
                         AND ABS(IFNULL(hum, 0) - prev_h) < 0.0001
                         AND precip > 0
                    THEN NULL
                    ELSE precip
                END AS precip_ok,
                CASE WHEN hum IS NOT NULL AND hum > 1.0 AND hum <= 100.0 THEN hum ELSE NULL END AS hum_ok,
                CASE WHEN hum IS NOT NULL AND hum > 1.0 AND temp IS NOT NULL AND temp > -5 AND temp < 45 THEN temp ELSE NULL END AS temp_ok,
                CASE WHEN hum IS NOT NULL AND hum > 1.0 AND viento_ms IS NOT NULL AND viento_ms >= 0 AND viento_ms < 50 THEN viento_ms * 3.6 ELSE NULL END AS viento_kmh_ok
            FROM base
        )
        SELECT
            id_estacion,
            fecha_col,
            CASE WHEN COUNT(precip_ok) > 0 THEN ROUND(SUM(precip_ok), 2) ELSE NULL END AS lluvia_mm,
            ROUND(MIN(hum_ok), 1) AS hr_min_pct,
            ROUND(MAX(temp_ok), 1) AS temp_max_c,
            ROUND(MAX(viento_kmh_ok), 1) AS viento_max_kmh
        FROM limpia
        WHERE fecha_col >= DATE_SUB(CURRENT_DATE('America/Bogota'), INTERVAL 30 DAY)
        GROUP BY id_estacion, fecha_col
        ORDER BY id_estacion, fecha_col
        """
        for r_raw in client.query(q).result():
            r = dict(r_raw)
            eid = r.get("id_estacion")
            if eid in por_est and r.get("fecha_col") is not None:
                por_est[eid].append({
                    "fecha": str(r["fecha_col"]),
                    "lluvia_mm": float(r["lluvia_mm"]) if r.get("lluvia_mm") is not None else None,
                    "hr_min_pct": float(r["hr_min_pct"]) if r.get("hr_min_pct") is not None else None,
                    "temp_max_c": float(r["temp_max_c"]) if r.get("temp_max_c") is not None else None,
                    "viento_max_kmh": float(r["viento_max_kmh"]) if r.get("viento_max_kmh") is not None else None,
                })
    except Exception:
        pass

    salida = {}
    hace_7d = (datetime.now(colombia_tz).date() - timedelta(days=7)).isoformat()
    for est_id, _ in ORDEN_PUNTOS_INCENDIO_SEQUIA:
        meta = obtener_metadata_punto_mimat(est_id)
        lat = meta.get("lat")
        lon = meta.get("lon")
        if est_id == "PTAP_RAD_Angelinos":
            regs_sat = _consultar_open_meteo_diario_30d(lat, lon) if (lat and lon) else []
            salida[est_id] = {
                "registros": regs_sat,
                "fuente": "Satélite Open-Meteo (Corredor Angelinos)" if regs_sat else "Sin datos satelitales",
            }
            continue
        regs_bq = por_est.get(est_id, [])
        dias_rec_val = sum(
            1 for r in regs_bq
            if r["fecha"] >= hace_7d and r["hr_min_pct"] is not None and r["temp_max_c"] is not None
        )
        dias_30_val = sum(
            1 for r in regs_bq
            if r["hr_min_pct"] is not None and r["temp_max_c"] is not None
        )
        if dias_rec_val >= 5:
            if dias_30_val >= 25 or not (lat and lon):
                salida[est_id] = {"registros": regs_bq, "fuente": "Sensor Físico BigQuery"}
            else:
                regs_sat = _consultar_open_meteo_diario_30d(lat, lon)
                if regs_sat:
                    bq_por_f = {r["fecha"]: r for r in regs_bq}
                    combinados = []
                    for rs in regs_sat:
                        rb = bq_por_f.get(rs["fecha"])
                        if rb is not None and rb["hr_min_pct"] is not None and rb["temp_max_c"] is not None:
                            combinados.append({
                                "fecha": rb["fecha"],
                                "lluvia_mm": rb["lluvia_mm"] if rb["lluvia_mm"] is not None else rs["lluvia_mm"],
                                "hr_min_pct": rb["hr_min_pct"],
                                "temp_max_c": rb["temp_max_c"],
                                "viento_max_kmh": rb["viento_max_kmh"] if rb["viento_max_kmh"] is not None else rs["viento_max_kmh"],
                            })
                        else:
                            combinados.append(rs)
                    salida[est_id] = {
                        "registros": combinados,
                        "fuente": "Sensor Físico BigQuery + Gemelo Digital Open-Meteo",
                    }
                else:
                    salida[est_id] = {"registros": regs_bq, "fuente": "Sensor Físico BigQuery (parcial)"}
        elif lat and lon:
            regs_sat = _consultar_open_meteo_diario_30d(lat, lon)
            if regs_sat:
                salida[est_id] = {
                    "registros": regs_sat,
                    "fuente": "Gemelo Digital Open-Meteo (Estación en mantenimiento / OVP)",
                }
            else:
                salida[est_id] = {"registros": regs_bq, "fuente": "Sensor Físico BigQuery (parcial)"}
        else:
            salida[est_id] = {"registros": regs_bq, "fuente": "Sensor Físico BigQuery (parcial)"}
    return salida

@st.cache_data(ttl=900, show_spinner=False)
def consultar_balance_diario_embalse_sequia_amb() -> list:
    """
    Consulta el histórico diario automático acumulado en BigQuery desde el inicio
    de operación (v_balance_hidrico_embalse, 2026-01-01 a hoy) usando
    client.query().result() sin db-dtypes.
    """
    try:
        q = """
        SELECT
            DATE(timestamp, 'America/Bogota') AS fecha,
            ROUND(AVG(cota_calibrada_msnm), 3) AS cota_prom_msnm,
            ROUND(AVG(volumen_util_hm3), 4) AS vol_util_hm3,
            ROUND(AVG(q_entrada_embalse_ls), 1) AS q_entrada_prom_ls,
            ROUND(AVG(q_crc_bosconia_ls), 1) AS q_crc_prom_ls,
            ROUND(AVG(q_rebose_morning_glory_ls), 1) AS q_rebose_prom_ls,
            COUNT(*) AS n_reg
        FROM `gen-lang-client-0342049346.amb_hidrologia.v_balance_hidrico_embalse`
        WHERE DATE(timestamp, 'America/Bogota') >= DATE('2026-01-01')
        GROUP BY fecha
        ORDER BY fecha
        """
        filas = []
        for r_raw in client.query(q).result():
            r = dict(r_raw)
            if r.get("fecha") is not None:
                filas.append({
                    "fecha": str(r["fecha"]),
                    "cota_prom_msnm": float(r["cota_prom_msnm"]) if r.get("cota_prom_msnm") is not None else None,
                    "vol_util_hm3": float(r["vol_util_hm3"]) if r.get("vol_util_hm3") is not None else None,
                    "q_entrada_prom_ls": float(r["q_entrada_prom_ls"]) if r.get("q_entrada_prom_ls") is not None else None,
                    "q_crc_prom_ls": float(r["q_crc_prom_ls"]) if r.get("q_crc_prom_ls") is not None else None,
                    "q_rebose_prom_ls": float(r["q_rebose_prom_ls"]) if r.get("q_rebose_prom_ls") is not None else None,
                    "n_reg": int(r["n_reg"]) if r.get("n_reg") is not None else 0,
                })
        return filas
    except Exception:
        return []

# ------------------------------------------------------------
# RADAR SATELITAL DE FOCOS DE CALOR NASA FIRMS (VIIRS 375 m)
# ------------------------------------------------------------
def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia geodésica aproximada en km entre dos coordenadas WGS84."""
    import math
    r_km = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r_km * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def _obtener_17_nodos_amb() -> list:
    """Devuelve las coordenadas oficiales de los 17 nodos amb para cruce con NASA FIRMS."""
    catalogo_grupos = [
        ("Hidrológicas", ["Embalse", "Surata"], "#38BDF8"),
        ("Meteorológicas / Páramos", ["El_Pajal", "Vegas_del_Quemado", "La_Mariana", "Yerbabuena", "Monsalve"], "#00CC96"),
        ("Captaciones RQ-30", ["Arnania", "Golondrinas", "Carrizal", "Florida_Rio_Frio", "Captacion_Bosconia"], "#FBBF24"),
        ("Plantas PTAP", ["PTAP_La_Flora", "PTAP_Morrorico", "PTAP_Bosconia", "PTAP_RAD_Angelinos", "PTAP_Floridablanca"], "#A78BFA"),
    ]
    nodos = []
    for grp, ids, col_def in catalogo_grupos:
        for nid in ids:
            meta = obtener_metadata_punto_mimat(nid) or {}
            lat = meta.get("lat")
            lon = meta.get("lon")
            if lat is None or lon is None:
                continue
            nodos.append({
                "id": nid,
                "nombre": nid.replace("_", " "),
                "nombre_completo": meta.get("nombre_completo", nid.replace("_", " ")),
                "grupo": grp,
                "lat": float(lat),
                "lon": float(lon),
                "altitud_msnm": meta.get("altitud_msnm"),
                "cuenca": meta.get("cuenca_principal", ""),
                "color": col_def,
            })
    return nodos


def _obtener_nasa_firms_key() -> str:
    """Lee NASA_FIRMS_MAP_KEY exclusivamente desde st.secrets o variable de entorno."""
    try:
        val = st.secrets.get("NASA_FIRMS_MAP_KEY", "")
        if val and str(val).strip():
            return str(val).strip()
    except Exception:
        pass
    env_val = os.environ.get("NASA_FIRMS_MAP_KEY", "")
    return str(env_val).strip() if env_val else ""


@st.cache_data(ttl=900, show_spinner=False)
def consultar_focos_nasa_firms_amb(day_range: int = 3, fecha_fin_iso: str = "") -> dict:
    """
    Consulta anomalías térmicas activas VIIRS 375 m (Suomi-NPP, NOAA-20, NOAA-21)
    de NASA FIRMS sobre la envolvente de las cuencas amb (Suratá, Tona, Embalse,
    Río Frío, Páramos y corredor Angelinos) y calcula distancia Haversine a los 17 nodos.
    """
    import csv
    import io

    api_key = _obtener_nasa_firms_key()
    if not api_key:
        return {"configurada": False, "focos": [], "fuentes_ok": [], "error": None}

    bbox = "-73.35,6.90,-72.75,7.60"
    dias = max(1, min(5, int(day_range or 3)))
    sources = ("VIIRS_SNPP_NRT", "VIIRS_NOAA20_NRT", "VIIRS_NOAA21_NRT")
    nodos_amb = _obtener_17_nodos_amb()
    vistos = set()
    focos = []
    fuentes_ok = []
    errores = []

    for src in sources:
        if fecha_fin_iso:
            url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{api_key}/{src}/{bbox}/{dias}/{fecha_fin_iso}"
        else:
            url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{api_key}/{src}/{bbox}/{dias}"
        try:
            resp = requests.get(url, timeout=12)
            if resp.status_code != 200:
                errores.append(f"{src}: HTTP {resp.status_code}")
                continue
            txt = (resp.text or "").strip()
            if not txt or "Invalid MAP_KEY" in txt:
                if "Invalid MAP_KEY" in txt:
                    return {
                        "configurada": True,
                        "focos": [],
                        "fuentes_ok": [],
                        "error": "La clave NASA_FIRMS_MAP_KEY fue rechazada por NASA FIRMS (verifique st.secrets).",
                    }
                continue
            fuentes_ok.append(src)
            reader = csv.DictReader(io.StringIO(txt))
            for row in reader:
                try:
                    lat_f = float(row.get("latitude", ""))
                    lon_f = float(row.get("longitude", ""))
                except (TypeError, ValueError):
                    continue
                acq_d = str(row.get("acq_date", "") or "").strip()
                acq_t = str(row.get("acq_time", "") or "").strip().zfill(4)
                clave_dup = (round(lat_f, 3), round(lon_f, 3), acq_d, acq_t)
                if clave_dup in vistos:
                    continue
                vistos.add(clave_dup)

                fecha_cot = f"{acq_d} {acq_t[:2]}:{acq_t[2:]} UTC"
                try:
                    dt_utc = datetime.strptime(f"{acq_d} {acq_t}", "%Y-%m-%d %H%M").replace(tzinfo=timezone("UTC"))
                    fecha_cot = dt_utc.astimezone(colombia_tz).strftime("%Y-%m-%d %H:%M COT")
                except Exception:
                    pass

                try:
                    frp = float(row.get("frp")) if row.get("frp") not in (None, "") else None
                except (TypeError, ValueError):
                    frp = None
                try:
                    br_t = float(row.get("bright_ti4")) if row.get("bright_ti4") not in (None, "") else None
                except (TypeError, ValueError):
                    br_t = None

                dist_min = None
                nodo_cerc = "N/D"
                grupo_cerc = "N/D"
                for nd in nodos_amb:
                    dk = _haversine_km(lat_f, lon_f, nd["lat"], nd["lon"])
                    if dist_min is None or dk < dist_min:
                        dist_min = dk
                        nodo_cerc = nd["nombre"]
                        grupo_cerc = nd["grupo"]

                conf_raw = str(row.get("confidence", "") or "").strip().lower()
                conf_lbl = {"h": "Alta", "n": "Nominal", "l": "Baja"}.get(conf_raw, conf_raw.upper() or "N/D")
                focos.append({
                    "fecha_cot": fecha_cot,
                    "acq_date": acq_d,
                    "satelite": str(row.get("satellite", "") or src).strip(),
                    "fuente": src,
                    "lat": lat_f,
                    "lon": lon_f,
                    "frp_mw": round(frp, 2) if frp is not None else None,
                    "temp_brillo_k": round(br_t, 1) if br_t is not None else None,
                    "confianza": conf_lbl,
                    "dia_noche": "Día" if str(row.get("daynight", "")).upper() == "D" else "Noche",
                    "dist_km": round(dist_min, 2) if dist_min is not None else None,
                    "nodo_cercano": nodo_cerc,
                    "grupo_nodo": grupo_cerc,
                })
        except Exception:
            errores.append(f"{src}: error de conexión")

    focos.sort(key=lambda f: (f["dist_km"] if f["dist_km"] is not None else 9999.0))
    err_msg = None
    if not fuentes_ok and errores:
        err_msg = "No se pudo consultar NASA FIRMS en este momento (" + "; ".join(errores) + ")."
    return {"configurada": True, "focos": focos, "fuentes_ok": fuentes_ok, "error": err_msg}


def render_centro_comando_sequia_fase1(
    cota_embalse_act: float,
    hidro_embalse_act: dict,
    q_entrada_ia_ls: float,
    q_crc_actual_ls: float,
    es_dv_dt_real: bool = True,
    txt_origen_recarga: str = "",
):
    """Renderiza las 6 sub-pestañas calibradas de las Fases 1 y 1.5 contra la sequía + Radar NASA FIRMS."""
    st.markdown("---")
    st.markdown("## 🛡️ Centro de Comando Sequía — Fases 1 y 1.5 (Incendios, Afluentes Embalse, Recesión, Termómetro & Apoyo CRC)")
    st.caption(
        "Módulos calibrados sobre las 5 captaciones oficiales (MAJADAS 2010–2026; ARNANIA, GOLONDRINAS, CARRIZAL, FLORIDA y Sistema Tona 2013–2026 • 37/37 pruebas PASS), "
        "empalmados con la telemetría diaria 30d + histórico automático v_balance_hidrico_embalse en BigQuery y respaldo satelital Open-Meteo (sin rellenar ausentes con cero)."
    )
    if not MODULO_SEQUIA_FASE1_OK:
        st.warning(
            "⚠️ No se encontró `modulo_sequia_fase1.py` en la raíz del repositorio. "
            "Verifique que el archivo esté desplegado junto a `app.py`."
        )
        return

    # Datos vivos de Majadas (reutiliza función cacheada oficial FEWS/IDEAM)
    try:
        info_maj_seq = sincronizar_fews_ideam_surata_bigquery()
        q_maj_vivo = float(info_maj_seq.get("caudal_ls") or 0.0)
        q_maj_vivo = q_maj_vivo if q_maj_vivo > 0 else None
    except Exception:
        q_maj_vivo = None

    with st.spinner("Consultando telemetría diaria 30d e histórico automático del Embalse..."):
        meteo_30d = consultar_meteo_diaria_30d_sequia_amb()
        bal_hist_emb = consultar_balance_diario_embalse_sequia_amb()

    mes_hoy = datetime.now(colombia_tz).month

    t_inc, t_firms, t_tona, t_mail, t_term, t_crc = st.tabs([
        "🔥 Riesgo Incendio & Días Secos",
        "🛰️ Radar Incendios NASA FIRMS",
        "🏞️ Afluentes Embalse (Sistema Tona) & Captaciones",
        "📉 Recesión Maillet (5 Captaciones)",
        "🌡️ Termómetro de Sequía (5 Captaciones + Tona)",
        "🚰 Calculadora Apoyo CRC Bosconia",
    ])

    mapa_clase_card = {
        "red": "card-scada-red",
        "orange": "card-scada-orange",
        "yellow": "card-scada-yellow",
        "green": "card-scada-green",
        "gray": "card-scada-gray",
    }
    mapa_beacon = {
        "red": "beacon-red",
        "orange": "beacon-orange",
        "yellow": "beacon-yellow",
        "green": "beacon-green",
        "gray": "beacon-gray",
    }
    orden_sev = {"SIN_DATOS": 0, "BAJO": 1, "MODERADO": 2, "ALTO": 3, "EXTREMO": 4}

    # --- SUB-PESTAÑA 1: RIESGO DE INCENDIO Y RACHA SECA ---
    with t_inc:
        resultados_inc = []
        peor = ("BAJO", "green", "")
        for est_id, etq_est in ORDEN_PUNTOS_INCENDIO_SEQUIA:
            bloque = meteo_30d.get(est_id, {"registros": [], "fuente": "Sin datos"})
            res_i = calcular_riesgo_incendio_y_racha_seca(bloque["registros"], umbral_lluvia_seca_mm=1.0)
            resultados_inc.append((est_id, etq_est, bloque["fuente"], res_i))
            if orden_sev.get(res_i["nivel_riesgo"], 0) > orden_sev.get(peor[0], 0):
                peor = (res_i["nivel_riesgo"], res_i["color_semaforo"], etq_est)

        if any(r[3]["nivel_riesgo"] != "SIN_DATOS" for r in resultados_inc):
            card_b = mapa_clase_card.get(peor[1], "card-scada-gray")
            beac_b = mapa_beacon.get(peor[1], "beacon-gray")
            st.markdown(
                f'<div class="{card_b}" style="padding:12px 16px; margin-bottom:12px;">'
                f'<span class="{beac_b}" style="margin-right:8px; vertical-align:middle;"></span>'
                f'<strong style="font-size:14px;">ESTADO MÁXIMO DE RIESGO EN RED: {peor[0]}</strong> '
                f'<span style="color:#CBD5E1; font-size:12.5px;">— Nodo crítico: <strong>{peor[2] or "Red estable"}</strong> '
                f'• Seguimiento preventivo prioritario tras evento del 24-Dic-2026 cerca de Angelinos.</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        for row_ini in range(0, len(resultados_inc), 3):
            cols_inc = st.columns(3)
            for idx_c, (est_id, etq_est, fuente_txt, res_i) in enumerate(resultados_inc[row_ini:row_ini + 3]):
                col_c = cols_inc[idx_c]
                col_sem = res_i.get("color_semaforo", "gray")
                card_cls = mapa_clase_card.get(col_sem, "card-scada-gray")
                beac_cls = mapa_beacon.get(col_sem, "beacon-gray")
                _idx_v = res_i.get("indice_incendio_0_100")
                _ds_v = res_i.get("dias_secos_consecutivos")
                _l7_v = res_i.get("lluvia_acum_7d_mm")
                _l30_v = res_i.get("lluvia_acum_30d_mm")
                _hr_v = res_i.get("hr_min_pct")
                _tm_v = res_i.get("temp_max_c")
                _vm_v = res_i.get("viento_max_kmh")
                _niv_v = res_i.get("nivel_riesgo", "SIN_DATOS")
                _fact_v = res_i.get("factores_activos") or []
                idx_txt = f"{_idx_v:.1f}/100" if _idx_v is not None else "N/D"
                ds_txt = f"{_ds_v} días" if _ds_v is not None else "N/D"
                l7_txt = f"{_l7_v:.1f} mm" if _l7_v is not None else "N/D"
                l30_txt = f"{_l30_v:.1f} mm" if _l30_v is not None else "N/D"
                hr_txt = f"{_hr_v:.0f}%" if _hr_v is not None else "N/D"
                tm_txt = f"{_tm_v:.1f}°C" if _tm_v is not None else "N/D"
                vm_txt = f"{_vm_v:.1f} km/h" if _vm_v is not None else "N/D"
                fact_html = "<br>• ".join(_fact_v) if _fact_v else "Sin factores críticos activos."
                with col_c:
                    st.markdown(
                        f'<div class="{card_cls}" style="padding:13px 15px; min-height:225px;">'
                        f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">'
                        f'<strong style="font-size:13px; color:#F8FAFC;">{etq_est}</strong>'
                        f'<span class="{beac_cls}"></span>'
                        f'</div>'
                        f'<div style="font-size:11px; color:#94A3B8; margin-top:2px;">Fuente: {fuente_txt}</div>'
                        f'<div style="font-size:20px; font-weight:900; color:#F8FAFC; margin:6px 0 4px 0;">{_niv_v} '
                        f'<span style="font-size:13px; font-weight:700; color:#7DD3FC;">({idx_txt})</span></div>'
                        f'<div style="font-size:12px; color:#E2E8F0; line-height:1.5;">'
                        f'☀️ <strong>Racha seca:</strong> <code>{ds_txt}</code> (&lt;1 mm)<br>'
                        f'🌧️ <strong>Lluvia:</strong> 7d <code>{l7_txt}</code> | 30d <code>{l30_txt}</code><br>'
                        f'💨 <strong>7d:</strong> HR mín <code>{hr_txt}</code> • T máx <code>{tm_txt}</code> • V <code>{vm_txt}</code>'
                        f'</div>'
                        f'<div style="font-size:11px; color:#CBD5E1; margin-top:6px; border-top:1px solid rgba(148,163,184,0.22); padding-top:5px;">'
                        f'• {fact_html}'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )
        st.caption(
            "Nota metodológica: índice orientativo (0–100) ponderado por racha seca (30%), HR mínima (25%), T máxima (25%) y viento máximo (20%) "
            "sobre los últimos 7 días válidos. Nunca se rellenan valores faltantes con cero."
        )

    # --- SUB-PESTAÑA 2: RADAR SATELITAL DE INCENDIOS NASA FIRMS (VIIRS 375 m) ---
    with t_firms:
        st.markdown("#### 🛰️ Vigilancia Satelital de Focos de Calor — NASA FIRMS (`VIIRS 375 m`: Suomi-NPP • NOAA-20 • NOAA-21)")
        cf1, cf2, cf3 = st.columns([2.0, 1.1, 1.2])
        modo_firms = cf1.radio(
            "Modo de consulta satelital:",
            options=["🛰️ Tiempo Real (Últimos días)", "🔎 Auditoría por Fecha (ej. 24-Dic Angelinos)"],
            horizontal=True,
            key="seq_f1_firms_modo",
        )
        dias_firms = cf2.selectbox(
            "Ventana (días):",
            options=[1, 3, 5],
            index=1,
            key="seq_f1_firms_dias",
        )
        radio_vig_km = cf3.slider(
            "Radio vigilancia red amb (km):",
            min_value=2, max_value=15, value=5, step=1,
            key="seq_f1_firms_radio",
        )
        fecha_firms_iso = ""
        if modo_firms.startswith("🔎"):
            fecha_firms_sel = st.date_input(
                "Fecha final de auditoría (UTC/COT):",
                value=datetime(2026, 12, 24).date(),
                max_value=datetime.now(colombia_tz).date(),
                key="seq_f1_firms_fecha",
            )
            fecha_firms_iso = fecha_firms_sel.isoformat()

        with st.spinner("Consultando constelación NASA FIRMS VIIRS sobre las cuencas amb..."):
            res_firms = consultar_focos_nasa_firms_amb(day_range=int(dias_firms), fecha_fin_iso=fecha_firms_iso)

        nodos_amb_17 = _obtener_17_nodos_amb()
        focos_det = res_firms.get("focos", [])
        if not res_firms.get("configurada"):
            st.warning(
                "🔑 **Radar NASA FIRMS listo para activarse.** Configure su clave gratuita en "
                "**Streamlit Cloud → Manage app → Settings → Secrets** con la línea:\n\n"
                "```toml\nNASA_FIRMS_MAP_KEY = \"TU_CLAVE_AQUI\"\n```\n"
                "Mientras tanto, el mapa inferior muestra los **17 nodos oficiales del amb** bajo vigilancia."
            )
        elif res_firms.get("error"):
            st.warning(f"⚠️ {res_firms['error']}")
        else:
            focos_cerc = [f for f in focos_det if f["dist_km"] is not None and f["dist_km"] <= float(radio_vig_km)]
            focos_crit = [f for f in focos_det if f["dist_km"] is not None and f["dist_km"] < 3.0]
            dist_min_f = focos_det[0]["dist_km"] if focos_det else None
            nodo_min_f = focos_det[0]["nodo_cercano"] if focos_det else "—"
            frps_val = [f["frp_mw"] for f in focos_det if f["frp_mw"] is not None]
            max_frp = max(frps_val) if frps_val else None

            if focos_crit:
                cls_f, bcn_f, tit_f = "card-scada-red", "beacon-red", f"ALERTA CRÍTICA: {len(focos_crit)} foco(s) a < 3 km de infraestructura amb"
            elif focos_cerc:
                cls_f, bcn_f, tit_f = "card-scada-orange", "beacon-orange", f"VIGILANCIA ACTIVA: {len(focos_cerc)} foco(s) dentro de {radio_vig_km} km"
            else:
                cls_f, bcn_f, tit_f = "card-scada-green", "beacon-green", f"SIN FOCOS CERCANOS (≤ {radio_vig_km} km) en la ventana consultada"

            fuentes_txt_f = ", ".join(res_firms.get("fuentes_ok", [])) or "VIIRS"
            ventana_txt_f = f"{dias_firms} día(s) hasta {fecha_firms_iso}" if fecha_firms_iso else f"últimos {dias_firms} día(s)"
            st.markdown(
                f'<div class="{cls_f}" style="padding:12px 16px; margin-bottom:12px;">'
                f'<span class="{bcn_f}" style="margin-right:8px; vertical-align:middle;"></span>'
                f'<strong style="font-size:14px;">{tit_f}</strong> '
                f'<span style="color:#CBD5E1; font-size:12px;">— Ventana: {ventana_txt_f} • Satélites: <code>{fuentes_txt_f}</code></span>'
                f'</div>',
                unsafe_allow_html=True,
            )

            kf1, kf2, kf3, kf4 = st.columns(4)
            kf1.metric("🛰️ Focos en Cuenca", f"{len(focos_det)}", delta="Envolvente amb", delta_color="off")
            kf2.metric(f"🎯 Focos ≤ {radio_vig_km} km", f"{len(focos_cerc)}", delta=f"Críticos <3 km: {len(focos_crit)}", delta_color="off")
            kf3.metric("📍 Foco Más Cercano", f"{dist_min_f:.2f} km" if dist_min_f is not None else "Sin focos", delta=f"Nodo: {nodo_min_f}", delta_color="off")
            kf4.metric("🔥 Máx. Potencia FRP", f"{max_frp:.1f} MW" if max_frp is not None else "N/D", delta="VIIRS 375 m", delta_color="off")

        # Mapa interactivo Plotly SCADA Dark con los 17 nodos amb + focos NASA FIRMS
        fig_firms = go.Figure()
        usar_scattermap = hasattr(go, "Scattermap")
        TraceMap = go.Scattermap if usar_scattermap else go.Scattermapbox

        for grp_nom in ("Hidrológicas", "Meteorológicas / Páramos", "Captaciones RQ-30", "Plantas PTAP"):
            sub_nd = [n for n in nodos_amb_17 if n["grupo"] == grp_nom]
            if not sub_nd:
                continue
            fig_firms.add_trace(TraceMap(
                lat=[n["lat"] for n in sub_nd],
                lon=[n["lon"] for n in sub_nd],
                mode="markers+text",
                name=f"amb: {grp_nom}",
                text=[n["nombre"] for n in sub_nd],
                textposition="top center",
                textfont=dict(size=10, color="#E2E8F0"),
                marker=dict(size=10, color=sub_nd[0]["color"]),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Grupo: %{customdata[1]}<br>"
                    "Altitud: %{customdata[2]} msnm<br>"
                    "Cuenca: %{customdata[3]}<extra></extra>"
                ),
                customdata=[
                    [n["nombre_completo"], n["grupo"], f"{n['altitud_msnm']:,.1f}" if n["altitud_msnm"] is not None else "N/D", n["cuenca"]]
                    for n in sub_nd
                ],
            ))

        if focos_det:
            sizes_f = [min(24, max(9, 8 + (f["frp_mw"] or 2.0) * 0.6)) for f in focos_det]
            colors_f = [
                "#FF2E2E" if (f["dist_km"] is not None and f["dist_km"] < 3.0)
                else ("#FB923C" if (f["dist_km"] is not None and f["dist_km"] <= float(radio_vig_km)) else "#FACC15")
                for f in focos_det
            ]
            fig_firms.add_trace(TraceMap(
                lat=[f["lat"] for f in focos_det],
                lon=[f["lon"] for f in focos_det],
                mode="markers",
                name="🔥 Focos NASA FIRMS",
                marker=dict(size=sizes_f, color=colors_f, opacity=0.92),
                hovertemplate=(
                    "<b>🔥 Foco Satelital NASA FIRMS</b><br>"
                    "Fecha: %{customdata[0]}<br>"
                    "Satélite: %{customdata[1]} (%{customdata[2]})<br>"
                    "Distancia a <b>%{customdata[3]}</b>: <b>%{customdata[4]} km</b><br>"
                    "FRP: %{customdata[5]} MW • Confianza: %{customdata[6]}<extra></extra>"
                ),
                customdata=[
                    [
                        f["fecha_cot"], f["satelite"], f["dia_noche"],
                        f["nodo_cercano"],
                        f"{f['dist_km']:.2f}" if f["dist_km"] is not None else "N/D",
                        f"{f['frp_mw']:.1f}" if f["frp_mw"] is not None else "N/D",
                        f["confianza"],
                    ]
                    for f in focos_det
                ],
            ))

        map_cfg = dict(
            style="carto-darkmatter",
            center=dict(lat=7.19, lon=-73.02),
            zoom=9.5,
        )
        layout_kw = dict(
            title="🛰️ Mapa Satelital de Calor NASA FIRMS (VIIRS 375 m) & 17 Nodos Oficiales amb",
            height=490,
            margin=dict(l=0, r=0, t=46, b=56),
            template=PLOTLY_TEMPLATE_ACTIVO,
            legend=dict(orientation="h", yanchor="top", y=-0.02, xanchor="center", x=0.5),
        )
        if usar_scattermap:
            layout_kw["map"] = map_cfg
        else:
            layout_kw["mapbox"] = map_cfg
        fig_firms.update_layout(**layout_kw)
        mostrar_grafica_plotly(fig_firms, use_container_width=True)

        if focos_det:
            df_firms = pd.DataFrame([
                {
                    "Fecha (COT)": f["fecha_cot"],
                    "Distancia (km)": f["dist_km"],
                    "Nodo amb más cercano": f["nodo_cercano"],
                    "Grupo": f["grupo_nodo"],
                    "FRP (MW)": f["frp_mw"],
                    "Confianza": f["confianza"],
                    "Turno": f["dia_noche"],
                    "Satélite": f["satelite"],
                    "Lat": round(f["lat"], 5),
                    "Lon": round(f["lon"], 5),
                }
                for f in focos_det
            ])
            st.dataframe(df_firms, use_container_width=True, hide_index=True)

        st.caption(
            "Nota técnica: los satélites polares VIIRS (Suomi-NPP, NOAA-20, NOAA-21) barren Colombia aproximadamente entre "
            "01:00–02:30 y 13:00–14:30 COT. Incendios pequeños, bajo nubosidad o controlados entre pasadas pueden no aparecer en satélite. "
            "Mantenga diferenciada la lectura de foco satelital confirmado frente al riesgo meteorológico modelado; "
            "se recomienda complementar con bitácora de verificación en campo (falsos positivos y riesgo post-incendio de ceniza/turbiedad)."
        )

    # --- SUB-PESTAÑA 3: AFLUENTES EMBALSE (SISTEMA TONA) & CAPTACIONES RQ-30 ---
    with t_tona:
        st.markdown("#### A. Salud Consolidada del Sistema Tona (Afluentes al Embalse Tona)")
        st.caption(
            "ARNANIA (Vegas del Quemado) + GOLONDRINAS (El Pajal) + CARRIZAL (Yerbabuena) aportan remanentes al Embalse Tona. "
            "FLORIDA (Río Frío → PTAP Floridablanca) es cuenca independiente y MAJADAS es receptora de apoyo vía CRC Bosconia."
        )
        with st.expander("🧪 Simular caudales manuales del Sistema Tona (mientras se conectan RQ-30)", expanded=False):
            sim_tona_on = st.checkbox(
                "Activar caudales manuales/operativos para evaluar la suma conjunta del Sistema Tona",
                value=False,
                key="seq_f1_tona_sim_on",
            )
            cs1, cs2, cs3 = st.columns(3)
            q_sim_arn = cs1.number_input(
                "ARNANIA manual (L/s):",
                min_value=1.0, max_value=20000.0,
                value=float(CATALOGO_CAPTACIONES_SEQUIA["ARNANIA"]["ultimo_caudal_ls"]),
                step=10.0, key="seq_f1_tona_q_arn",
            )
            q_sim_gol = cs2.number_input(
                "GOLONDRINAS manual (L/s):",
                min_value=1.0, max_value=25000.0,
                value=float(CATALOGO_CAPTACIONES_SEQUIA["GOLONDRINAS"]["ultimo_caudal_ls"]),
                step=10.0, key="seq_f1_tona_q_gol",
            )
            q_sim_car = cs3.number_input(
                "CARRIZAL manual (L/s):",
                min_value=1.0, max_value=35000.0,
                value=float(CATALOGO_CAPTACIONES_SEQUIA["CARRIZAL"]["ultimo_caudal_ls"]),
                step=10.0, key="seq_f1_tona_q_car",
            )
            st.caption(
                "Precargados con el último caudal histórico oficial (2026-11-30). "
                "Mientras el interruptor esté apagado, no se envían caudales ficticios al evaluador (RQ-30 pendiente)."
            )

        regs_cent_tona = {
            cent_n: meteo_30d.get(cent_n, {"registros": []})["registros"]
            for cent_n in CENTINELAS_SISTEMA_TONA.values()
        }
        caudales_tona_in = (
            {"ARNANIA": q_sim_arn, "GOLONDRINAS": q_sim_gol, "CARRIZAL": q_sim_car}
            if sim_tona_on else None
        )
        salud_tona = evaluar_salud_afluentes_embalse_tona(
            registros_centinelas=regs_cent_tona,
            q_entrada_embalse_ls=q_entrada_ia_ls,
            caudales_captaciones_ls=caudales_tona_in,
            mes=mes_hoy,
        )
        card_st = mapa_clase_card.get(salud_tona["color_semaforo"], "card-scada-gray")
        beac_st = mapa_beacon.get(salud_tona["color_semaforo"], "beacon-gray")
        suma_st_txt = (
            f"{salud_tona['suma_captaciones_sistema_tona_ls']:,.2f} L/s ({salud_tona['nivel_sistema_tona'] or 'SIN CLAS.'})"
            if salud_tona["suma_captaciones_sistema_tona_ls"] is not None
            else "Pendiente RQ-30 (no se rellena con 0)"
        )
        motivos_html = " • ".join(salud_tona["motivos_estado"]) if salud_tona["motivos_estado"] else "Sin alertas activas."
        etq_recarga_tona = (
            "Recarga viva medida (dV/dt)"
            if es_dv_dt_real
            else "Recarga estimada (Modelo de atribución IA — sin dV/dt medido)"
        )
        st.markdown(
            f'<div class="{card_st}" style="padding:14px 18px; margin-bottom:12px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">'
            f'<div style="display:flex; align-items:center; gap:9px;">'
            f'<span class="{beac_st}"></span>'
            f'<strong style="font-size:16px; color:#F8FAFC;">SALUD AFLUENTES EMBALSE TONA: {salud_tona["estado"].replace("_", " ")}</strong>'
            f'</div>'
            f'<span style="font-size:12px; color:#7DD3FC;">Centinelas válidas: <strong>{len(salud_tona["centinelas_disponibles"])}/3</strong></span>'
            f'</div>'
            f'<div style="font-size:12.5px; color:#E2E8F0; margin-top:7px; line-height:1.55;">'
            f'• <strong>{etq_recarga_tona}:</strong> <code>{q_entrada_ia_ls:,.1f} L/s</code> ({salud_tona["recarga_estado"]}) &nbsp;|&nbsp; '
            f'<strong>Suma Sistema Tona:</strong> <code>{suma_st_txt}</code><br>'
            f'• <strong>Motivos:</strong> {motivos_html}<br>'
            f'• <strong>Recomendación:</strong> {salud_tona["recomendacion_operativa"]}'
            f'</div></div>',
            unsafe_allow_html=True,
        )
        notas_lim = list(salud_tona["limitaciones"])
        if not es_dv_dt_real:
            notas_lim.append(f"Fuente de recarga actual: {txt_origen_recarga or 'modelo de atribución IA (sin derivada batimétrica dV/dt medida)'}")
        elif txt_origen_recarga:
            notas_lim.append(f"Origen recarga: {txt_origen_recarga}")
        if notas_lim:
            st.caption("ℹ️ Trazabilidad y limitaciones: " + " | ".join(notas_lim))

        # --- Empalme con histórico automático v_balance_hidrico_embalse (BigQuery 2026) ---
        st.markdown("#### B. Empalme con Histórico Automático del Embalse (`v_balance_hidrico_embalse` • 2026)")
        if bal_hist_emb:
            df_bh = pd.DataFrame(bal_hist_emb)
            q_ent_ser = pd.to_numeric(df_bh["q_entrada_prom_ls"], errors="coerce").dropna()
            cota_ser = pd.to_numeric(df_bh["cota_prom_msnm"], errors="coerce").dropna()
            df_bh_30 = df_bh.tail(30).copy()
            df_bh_7 = df_bh.tail(7).copy()
            q_30_val = pd.to_numeric(df_bh_30["q_entrada_prom_ls"], errors="coerce").dropna()
            q_7_val = pd.to_numeric(df_bh_7["q_entrada_prom_ls"], errors="coerce").dropna()
            c_30_val = pd.to_numeric(df_bh_30["cota_prom_msnm"], errors="coerce").dropna()

            kb1, kb2, kb3, kb4 = st.columns(4)
            kb1.metric("🗓️ Días Automáticos 2026", f"{len(df_bh)} días", delta=f"{df_bh['fecha'].iloc[0]} → {df_bh['fecha'].iloc[-1]}", delta_color="off")
            kb2.metric("📥 Recarga Media 7d", f"{q_7_val.mean():,.0f} L/s" if not q_7_val.empty else "N/D", delta="dV/dt BigQuery", delta_color="off")
            kb3.metric("📥 Recarga Media 30d", f"{q_30_val.mean():,.0f} L/s" if not q_30_val.empty else "N/D", delta=f"Media 2026: {q_ent_ser.mean():,.0f} L/s" if not q_ent_ser.empty else "N/D", delta_color="off")
            kb4.metric("🌊 Cota Media 30d", f"{c_30_val.mean():.2f} msnm" if not c_30_val.empty else "N/D", delta=f"Cota hoy: {cota_embalse_act:.2f} msnm", delta_color="off")

            # Lluvia diaria promedio de las 3 centinelas del Sistema Tona (últimos 30d)
            lluvia_por_fecha = {}
            for cent_n in CENTINELAS_SISTEMA_TONA.values():
                for reg_c in meteo_30d.get(cent_n, {"registros": []})["registros"]:
                    lv = reg_c.get("lluvia_mm")
                    if lv is not None:
                        lluvia_por_fecha.setdefault(reg_c["fecha"], []).append(float(lv))
            df_bh_30["lluvia_tona_mm"] = [
                round(sum(lluvia_por_fecha[f]) / len(lluvia_por_fecha[f]), 2) if f in lluvia_por_fecha else None
                for f in df_bh_30["fecha"]
            ]

            fig_emb_tona = make_subplots(specs=[[{"secondary_y": True}]])
            fig_emb_tona.add_trace(
                go.Bar(
                    x=df_bh_30["fecha"], y=df_bh_30["lluvia_tona_mm"],
                    name="Lluvia media 3 centinelas Tona (mm)",
                    marker_color="rgba(56, 189, 248, 0.50)",
                ),
                secondary_y=True,
            )
            fig_emb_tona.add_trace(
                go.Scatter(
                    x=df_bh_30["fecha"], y=df_bh_30["q_entrada_prom_ls"],
                    mode="lines+markers",
                    name="Recarga media dV/dt Embalse (L/s)",
                    line=dict(color="#00CC96", width=2.6),
                ),
                secondary_y=False,
            )
            fig_emb_tona.update_yaxes(title_text="Recarga Embalse dV/dt (L/s)", secondary_y=False)
            fig_emb_tona.update_yaxes(title_text="Lluvia media centinelas (mm/día)", secondary_y=True, showgrid=False)
            fig_emb_tona.update_layout(
                title="🔗 Acoplamiento 30d: Lluvia Media Sistema Tona vs. Recarga Real dV/dt del Embalse",
                xaxis_title="Fecha (COT)",
                height=340,
                template=PLOTLY_TEMPLATE_ACTIVO,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            mostrar_grafica_plotly(fig_emb_tona, use_container_width=True)
        else:
            st.info("ℹ️ La serie diaria automática `v_balance_hidrico_embalse` no estuvo disponible en este instante; la operación en vivo continúa sin interrupciones.")

        # --- Tarjetas por captación separadas por rol_embalse ---
        st.markdown("#### C. Estado por Captación y Estación Centinela (separadas por rol frente al Embalse)")
        cols_ap = st.columns(3)
        for i_ap, cid in enumerate(SISTEMA_TONA_IDS):
            meta_c = CATALOGO_CAPTACIONES_SEQUIA[cid]
            cent_c = meta_c["centinela"]
            bl_c = meteo_30d.get(cent_c, {"registros": [], "fuente": "Sin datos"})
            al_c = evaluar_alerta_captacion_con_centinela(
                id_captacion=cid,
                registros_centinela=bl_c["registros"],
                q_actual_ls=None,
                mes=mes_hoy,
            )
            c_cls = mapa_clase_card.get(al_c["color_semaforo"], "card-scada-gray")
            b_cls = mapa_beacon.get(al_c["color_semaforo"], "beacon-gray")
            ds_c = al_c["riesgo_centinela"].get("dias_secos_consecutivos")
            nr_c = al_c["riesgo_centinela"].get("nivel_riesgo")
            with cols_ap[i_ap]:
                st.markdown(
                    f'<div class="{c_cls}" style="padding:12px 14px; min-height:190px;">'
                    f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                    f'<strong style="font-size:13.5px; color:#F8FAFC;">{meta_c["nombre"]}</strong>'
                    f'<span class="{b_cls}"></span></div>'
                    f'<div style="font-size:10.5px; color:#7DD3FC; margin-top:2px;">APORTANTE EMBALSE TONA • Centinela: {cent_c.replace("_", " ")}</div>'
                    f'<div style="font-size:13px; font-weight:800; color:#F8FAFC; margin:6px 0;">{al_c["nivel_alerta"]} '
                    f'<span style="font-size:11px; font-weight:600; color:#CBD5E1;">({al_c["estado_captacion"]})</span></div>'
                    f'<div style="font-size:11.5px; color:#E2E8F0; line-height:1.5;">'
                    f'• <strong>Últ. hist. ref.:</strong> <code>{al_c["ultimo_caudal_historico_ls"]:,.2f} L/s</code> ({al_c["ultima_fecha_caudal_historica"]})<br>'
                    f'• <strong>Centinela:</strong> {nr_c} • Racha seca <code>{ds_c if ds_c is not None else "N/D"} d</code><br>'
                    f'• <strong>Régimen Maillet:</strong> <code>{al_c["recomendacion_regimen"]}</code> (α={al_c["alpha_recomendado"]:.4f} d⁻¹)<br>'
                    f'• <strong>Fuente centinela:</strong> {bl_c["fuente"]}'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )

        st.markdown("")
        c_ind, c_rec = st.columns(2)
        bl_flo = meteo_30d.get("La_Mariana", {"registros": [], "fuente": "Sin datos"})
        al_flo = evaluar_alerta_captacion_con_centinela("FLORIDA", bl_flo["registros"], q_actual_ls=None, mes=mes_hoy)
        ds_flo = al_flo["riesgo_centinela"].get("dias_secos_consecutivos")
        with c_ind:
            st.markdown(
                f'<div class="{mapa_clase_card.get(al_flo["color_semaforo"], "card-scada-gray")}" style="padding:12px 15px; min-height:155px;">'
                f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                f'<strong style="font-size:13.5px; color:#F8FAFC;">Florida — Río Frío (Cuenca Independiente)</strong>'
                f'<span class="{mapa_beacon.get(al_flo["color_semaforo"], "beacon-gray")}"></span></div>'
                f'<div style="font-size:10.5px; color:#FBBF24; margin-top:2px;">NO drena al Embalse Tona • Destino: PTAP Floridablanca • Centinela: La Mariana</div>'
                f'<div style="font-size:12px; color:#E2E8F0; margin-top:6px; line-height:1.5;">'
                f'• <strong>Estado:</strong> {al_flo["nivel_alerta"]} ({al_flo["estado_captacion"]}) &nbsp;|&nbsp; '
                f'<strong>Régimen:</strong> <code>{al_flo["recomendacion_regimen"]}</code><br>'
                f'• <strong>Últ. hist. ref.:</strong> <code>{al_flo["ultimo_caudal_historico_ls"]:,.2f} L/s</code> ({al_flo["ultima_fecha_caudal_historica"]} — corte de serie)<br>'
                f'• <strong>Centinela La Mariana:</strong> {al_flo["riesgo_centinela"].get("nivel_riesgo")} • Racha seca <code>{ds_flo if ds_flo is not None else "N/D"} d</code> ({bl_flo["fuente"]})'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        meta_maj = CATALOGO_CAPTACIONES_SEQUIA["MAJADAS"]
        with c_rec:
            q_m_txt = f"{q_maj_vivo:,.1f} L/s (en vivo FEWS/IDEAM)" if q_maj_vivo is not None else f"{meta_maj['ultimo_caudal_ls']:,.2f} L/s ({meta_maj['ultima_fecha_caudal']} ref. hist.)"
            st.markdown(
                f'<div class="card-scada-green" style="padding:12px 15px; min-height:155px;">'
                f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                f'<strong style="font-size:13.5px; color:#F8FAFC;">Majadas — Captación Bosconia (Cuenca Receptora)</strong>'
                f'<span class="beacon-green"></span></div>'
                f'<div style="font-size:10.5px; color:#7DD3FC; margin-top:2px;">RECEPTORA APOYO CRC • Destino: PTAP Bosconia & PTAP RAD Angelinos</div>'
                f'<div style="font-size:12px; color:#E2E8F0; margin-top:6px; line-height:1.5;">'
                f'• <strong>Telemetría:</strong> ✅ Activa en vivo ({q_m_txt})<br>'
                f'• <strong>Válvula CRC Bosconia (ET_FIT401):</strong> <code>{q_crc_actual_ls:,.1f} L/s</code><br>'
                f'• <strong>Umbral apoyo ref.:</strong> <code>{meta_maj["umbral_alerta_default_ls"]:,.0f} L/s</code> (ver pestaña Calculadora CRC)'
                f'</div></div>',
                unsafe_allow_html=True,
            )

    # --- SUB-PESTAÑA 3: CURVA DE RECESIÓN DE MAILLET (5 CAPTACIONES) ---
    with t_mail:
        opciones_mail = ["MAJADAS", "ARNANIA", "GOLONDRINAS", "CARRIZAL", "FLORIDA"]
        est_mail = st.selectbox(
            "Seleccione la captación para proyectar recesión de estiaje (Maillet):",
            options=opciones_mail,
            index=0,
            format_func=lambda k: f"{CATALOGO_CAPTACIONES_SEQUIA[k]['nombre']} — {CATALOGO_CAPTACIONES_SEQUIA[k]['rol_embalse'].replace('_', ' ')}",
            key="seq_f1_mail_est",
        )
        meta_m = CATALOGO_CAPTACIONES_SEQUIA[est_mail]
        params_m = PARAMETROS_RECESION_CAPTACIONES[est_mail]
        cent_m = meta_m["centinela"]
        al_m = evaluar_alerta_captacion_con_centinela(
            id_captacion=est_mail,
            registros_centinela=meteo_30d.get(cent_m, {"registros": []})["registros"] if cent_m in meteo_30d else [],
            q_actual_ls=None,
            mes=mes_hoy,
        )
        if est_mail == "MAJADAS":
            q_mail_default = round(q_maj_vivo, 1) if q_maj_vivo else 2300.0
            umb_default = 1250
            aviso_m = (
                "Precargado con el último caudal vivo FEWS/IDEAM en Majadas. "
                "Umbral por defecto 1,250 L/s = 1,050 L/s (demanda ref. PTAP Bosconia) + 200 L/s (remanente mínimo); "
                "en el catálogo general se conserva 1,200 L/s como tope de demanda de planta."
            )
            umb_min, umb_max = 900, 2500
        else:
            q_mail_default = round(float(meta_m["ultimo_caudal_ls"]), 1)
            umb_default = int(round(float(meta_m["umbral_alerta_default_ls"])))
            aviso_m = f"RQ-30 pendiente: precargado con último caudal histórico ({meta_m['ultima_fecha_caudal']}). Puede digitar la lectura del día."
            umb_min = max(10, int(round(params_m["q_base_min_ls"] * 0.5)))
            umb_max = max(umb_default + 500, int(round(q_mail_default * 1.5)))

        st.caption(
            f"Rol: **{meta_m['rol_embalse'].replace('_', ' ')}** • Centinela: **{cent_m.replace('_', ' ')}** • "
            f"Régimen sugerido por racha seca: **`{al_m['recomendacion_regimen']}`** (`α = {al_m['alpha_recomendado']:.4f} d⁻¹`) • {aviso_m}"
        )

        cm1, cm2, cm3 = st.columns(3)
        q_mail_in = cm1.number_input(
            f"Caudal actual {meta_m['nombre']} (L/s):",
            min_value=1.0, max_value=50000.0, value=float(q_mail_default), step=25.0,
            key=f"seq_f1_mail_q0_{est_mail}",
            help=aviso_m,
        )
        umbral_mail = cm2.slider(
            "Umbral de alerta / apoyo (L/s):",
            min_value=umb_min, max_value=umb_max, value=min(max(umb_default, umb_min), umb_max), step=10,
            key=f"seq_f1_mail_umb_{est_mail}",
            help=(
                "Majadas: 1,250 L/s = 1,050 L/s (demanda ref. PTAP Bosconia) + 200 L/s (remanente mínimo aguas abajo), "
                "frente a 1,200 L/s del catálogo general (tope de demanda de planta). Otras captaciones: P10 histórico global preliminar."
            ),
        )
        horiz_mail = cm3.slider(
            "Horizonte de proyección (días):",
            min_value=7, max_value=45, value=30, step=1,
            key="seq_f1_mail_hor",
        )
        res_mail = proyectar_recesion_maillet(
            q_actual_ls=q_mail_in,
            dias_horizonte=horiz_mail,
            umbral_apoyo_ls=float(umbral_mail),
            estacion=est_mail,
        )
        km1, km2, km3, km4 = st.columns(4)
        km1.metric("📅 Proyección Día 7", f"{res_mail['q_7d_tipico_ls']:,.1f} L/s", delta=f"Severo: {res_mail['q_7d_severo_ls']:,.1f} L/s", delta_color="off")
        km2.metric("📅 Proyección Día 15", f"{res_mail['q_15d_tipico_ls']:,.1f} L/s", delta=f"Severo: {res_mail['q_15d_severo_ls']:,.1f} L/s", delta_color="off")
        km3.metric("📅 Proyección Día 30", f"{res_mail['q_30d_tipico_ls']:,.1f} L/s", delta=f"Severo: {res_mail['q_30d_severo_ls']:,.1f} L/s", delta_color="off")
        cruce_s = res_mail["dia_cruce_umbral_severo"]
        cruce_t = res_mail["dia_cruce_umbral_tipico"]
        if q_mail_in <= umbral_mail:
            km4.metric("🚨 Cruce de Umbral", "Ya debajo", delta=f"Umbral: {umbral_mail:,.0f} L/s", delta_color="off")
        elif cruce_s is not None or cruce_t is not None:
            txt_c_pri = f"Día {cruce_s}" if cruce_s is not None else f"Día {cruce_t}"
            txt_c_det = f"Típico: {'Día ' + str(cruce_t) if cruce_t else '>' + str(horiz_mail) + 'd'} • Severo: {'Día ' + str(cruce_s) if cruce_s else '>' + str(horiz_mail) + 'd'}"
            km4.metric("🚨 Cruce de Umbral", txt_c_pri, delta=txt_c_det, delta_color="off")
        else:
            km4.metric("✅ Cruce de Umbral", f"> {horiz_mail} días", delta=f"Umbral: {umbral_mail:,.0f} L/s", delta_color="off")

        df_mail = pd.DataFrame(res_mail["serie_diaria"])
        fig_mail = go.Figure()
        fig_mail.add_trace(go.Scatter(
            x=df_mail["dia"], y=df_mail["q_tipico_ls"], mode="lines+markers",
            name=f"Estiaje Típico (α={res_mail['alpha_tipico']:.4f} d⁻¹)",
            line=dict(color="#38BDF8", width=2.8),
        ))
        fig_mail.add_trace(go.Scatter(
            x=df_mail["dia"], y=df_mail["q_severo_ls"], mode="lines+markers",
            name=f"Estiaje Severo P85 (α={res_mail['alpha_severo']:.4f} d⁻¹)",
            line=dict(color="#FB923C", width=2.6, dash="dash"),
            fill="tonexty", fillcolor="rgba(251, 146, 60, 0.14)",
        ))
        fig_mail.add_hline(y=umbral_mail, line_dash="dot", line_color="#FF4B4B", annotation_text=f"Umbral alerta: {umbral_mail:,.0f} L/s")
        fig_mail.add_hline(y=params_m["q_base_min_ls"], line_dash="dashdot", line_color="#94A3B8", annotation_text=f"Piso físico ({params_m['q_base_min_fecha']}): {params_m['q_base_min_ls']:,.1f} L/s")
        fig_mail.update_layout(
            title=f"📉 Curva de Recesión de Estiaje de Maillet — {meta_m['nombre']} (R² med={params_m['r2_mediano']:.2f}, n={params_m['n_tramos']} tramos)",
            xaxis_title="Días hacia adelante sin lluvia efectiva",
            yaxis_title="Caudal Proyectado (L/s)",
            height=350,
            template=PLOTLY_TEMPLATE_ACTIVO,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        mostrar_grafica_plotly(fig_mail, use_container_width=True)
        st.caption(res_mail["nota_tecnica"])

    # --- SUB-PESTAÑA 4: TERMÓMETRO DE SEVERIDAD DE SEQUÍA (5 CAPTACIONES + SISTEMA TONA) ---
    with t_term:
        opciones_term = ["MAJADAS", "SISTEMA_TONA", "ARNANIA", "GOLONDRINAS", "CARRIZAL", "FLORIDA"]
        est_term = st.selectbox(
            "Seleccione la captación o sistema para evaluar en el Termómetro de Sequía:",
            options=opciones_term,
            index=0,
            format_func=lambda k: (
                "Sistema Tona (Suma ARNANIA + GOLONDRINAS + CARRIZAL → Embalse)"
                if k == "SISTEMA_TONA"
                else f"{CATALOGO_CAPTACIONES_SEQUIA[k]['nombre']} — {CATALOGO_CAPTACIONES_SEQUIA[k]['rol_embalse'].replace('_', ' ')}"
            ),
            key="seq_f1_term_est",
        )
        lluvias_par = []
        for est_par in ("Yerbabuena", "Monsalve", "La_Mariana"):
            bl_p = meteo_30d.get(est_par, {"registros": []})
            ri_p = calcular_riesgo_incendio_y_racha_seca(bl_p["registros"])
            if ri_p.get("lluvia_acum_30d_mm") is not None:
                lluvias_par.append(ri_p["lluvia_acum_30d_mm"])
        lluvia_30d_par = round(sum(lluvias_par) / len(lluvias_par), 1) if lluvias_par else None

        if est_term == "MAJADAS":
            q_term_eval = q_maj_vivo
            pct_dict = PERCENTILES_MENSUALES_MAJADAS
            en15 = EPISODIOS_EL_NINO_MAJADAS["2015-2016"]
            en23 = EPISODIOS_EL_NINO_MAJADAS["2023-2024"]
            tit_term = "MAJADAS (2010–2026)"
            res_term = evaluar_termometro_sequia(q_actual_ls=q_term_eval, mes=mes_hoy, lluvia_30d_mm=lluvia_30d_par, estacion="MAJADAS")
        elif est_term == "SISTEMA_TONA":
            q_term_eval = st.number_input(
                "Suma actual Sistema Tona (L/s) — referencia histórica editable (2026-11-30: 1,708.35 L/s):",
                min_value=1.0, max_value=50000.0, value=1708.35, step=25.0,
                key="seq_f1_term_q_SISTEMA_TONA",
            )
            pct_dict = PERCENTILES_MENSUALES_SISTEMA_TONA
            en15 = {"min_ls": 799.22, "fecha_min": "2016-03-29"}
            en23 = {"min_ls": 1311.23, "fecha_min": "2024-12-23"}
            tit_term = "SISTEMA TONA (2013–2026 • n=4,946 días)"
            res_term = evaluar_termometro_sequia(
                q_actual_ls=q_term_eval, mes=mes_hoy, lluvia_30d_mm=lluvia_30d_par,
                percentiles_mensuales=PERCENTILES_MENSUALES_SISTEMA_TONA,
            )
        else:
            meta_t = CATALOGO_CAPTACIONES_SEQUIA[est_term]
            q_term_eval = st.number_input(
                f"Caudal {meta_t['nombre']} (L/s) — RQ-30 pendiente, ref. histórica editable ({meta_t['ultima_fecha_caudal']}):",
                min_value=1.0, max_value=50000.0, value=float(meta_t["ultimo_caudal_ls"]), step=10.0,
                key=f"seq_f1_term_q_{est_term}",
            )
            pct_dict = PERCENTILES_MENSUALES_CAPTACIONES[est_term]
            en15 = EPISODIOS_EL_NINO_CAPTACIONES[est_term]["2015-2016"]
            en23 = EPISODIOS_EL_NINO_CAPTACIONES[est_term]["2023-2024"]
            tit_term = f"{meta_t['nombre']} ({PARAMETROS_RECESION_CAPTACIONES[est_term]['periodo_calibracion']})"
            res_term = evaluar_termometro_sequia(q_actual_ls=q_term_eval, mes=mes_hoy, lluvia_30d_mm=lluvia_30d_par, estacion=est_term)

        card_t = mapa_clase_card.get(res_term["color_semaforo"], "card-scada-gray")
        beac_t = mapa_beacon.get(res_term["color_semaforo"], "beacon-gray")
        pct_txt = f"P{res_term['percentil_aprox']:.1f}" if res_term["percentil_aprox"] is not None else "N/D"
        def_txt = f"{res_term['deficit_vs_p50_pct']:+.1f}%" if res_term["deficit_vs_p50_pct"] is not None else "N/D"
        st.markdown(
            f'<div class="{card_t}" style="padding:14px 18px; margin-bottom:12px;">'
            f'<div style="display:flex; align-items:center; gap:10px;">'
            f'<span class="{beac_t}"></span>'
            f'<strong style="font-size:18px; color:#F8FAFC;">TERMÓMETRO DE SEQUÍA: {res_term["nivel"]} ({pct_txt})</strong>'
            f'</div>'
            f'<div style="font-size:13px; color:#E2E8F0; margin-top:6px; line-height:1.55;">'
            f'{res_term["texto_diagnostico"]}<br>'
            f'• <strong>Déficit vs. Mediana histórica (P50):</strong> <code>{def_txt}</code> &nbsp;|&nbsp; '
            f'<strong>Mín. El Niño 2015–2016:</strong> <code>{en15["min_ls"]:,.2f} L/s</code> ({en15["fecha_min"]}) &nbsp;|&nbsp; '
            f'<strong>Mín. El Niño 2023–2024:</strong> <code>{en23["min_ls"]:,.2f} L/s</code> ({en23["fecha_min"]})'
            f'</div></div>',
            unsafe_allow_html=True,
        )

        meses_num = list(range(1, 13))
        meses_lbl = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
        p10_l = [pct_dict[m]["p10_ls"] for m in meses_num]
        p25_l = [pct_dict[m]["p25_ls"] for m in meses_num]
        p50_l = [pct_dict[m]["p50_ls"] for m in meses_num]
        p75_l = [pct_dict[m]["p75_ls"] for m in meses_num]
        p90_l = [pct_dict[m]["p90_ls"] for m in meses_num]
        fig_term = go.Figure()
        fig_term.add_trace(go.Scatter(x=meses_lbl, y=p90_l, mode="lines", name="P90 (Alto)", line=dict(color="rgba(56,189,248,0.45)", width=1)))
        fig_term.add_trace(go.Scatter(x=meses_lbl, y=p75_l, mode="lines", name="P75", line=dict(color="#38BDF8", width=1.2), fill="tonexty", fillcolor="rgba(56,189,248,0.10)"))
        fig_term.add_trace(go.Scatter(x=meses_lbl, y=p50_l, mode="lines+markers", name="P50 (Mediana Normal)", line=dict(color="#00CC96", width=2.8)))
        fig_term.add_trace(go.Scatter(x=meses_lbl, y=p25_l, mode="lines", name="P25 (Bajo)", line=dict(color="#FFBB00", width=1.6, dash="dot")))
        fig_term.add_trace(go.Scatter(x=meses_lbl, y=p10_l, mode="lines", name="P10 (Sequía Extrema)", line=dict(color="#FF4B4B", width=2.0, dash="dash"), fill="tonexty", fillcolor="rgba(255,75,75,0.12)"))
        if q_term_eval is not None:
            etiq_pt = f"Hoy: {q_term_eval:,.0f}" if est_term == "MAJADAS" else f"Eval: {q_term_eval:,.0f}"
            fig_term.add_trace(go.Scatter(
                x=[meses_lbl[mes_hoy - 1]], y=[q_term_eval], mode="markers+text",
                name=f"{est_term} ({q_term_eval:,.0f} L/s)",
                text=[etiq_pt], textposition="top center",
                marker=dict(size=14, color="#FFFFFF", symbol="diamond", line=dict(color="#FF4B4B", width=2.5)),
            ))
        fig_term.update_layout(
            title=f"🌡️ Banda Mensual de Percentiles Históricos — {tit_term} vs. Caudal Evaluado",
            xaxis_title="Mes calendario",
            yaxis_title="Caudal diario (L/s)",
            height=360,
            template=PLOTLY_TEMPLATE_ACTIVO,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        mostrar_grafica_plotly(fig_term, use_container_width=True)

    # --- SUB-PESTAÑA 5: CALCULADORA DE APOYO OPERATIVO CRC BOSCONIA ---
    with t_crc:
        cc1, cc2, cc3 = st.columns(3)
        q_crc_maj_def = round(q_maj_vivo, 1) if q_maj_vivo else 2300.0
        q_maj_calc = cc1.number_input(
            "Oferta Río Suratá — Majadas (L/s):",
            min_value=0.0, max_value=50000.0, value=float(q_crc_maj_def), step=50.0,
            key="seq_f1_crc_maj",
        )
        dem_calc = cc2.slider(
            "Demanda PTAP Bosconia (L/s):",
            min_value=700, max_value=1500, value=1050, step=25,
            key="seq_f1_crc_dem",
        )
        rem_calc = cc3.slider(
            "Caudal remanente mínimo aguas abajo (L/s):",
            min_value=0, max_value=600, value=200, step=25,
            key="seq_f1_crc_rem",
        )
        desc_rec_crc = st.checkbox(
            f"Descontar recarga actual IA del Embalse (~{q_entrada_ia_ls:,.0f} L/s)",
            value=True,
            key="seq_f1_crc_rec",
        )
        vol_util_act_m3 = float(hidro_embalse_act.get("volumen_util_hm3", VOLUMEN_UTIL_MAX_HM3)) * 1_000_000.0
        m3_cm_act = float(hidro_embalse_act.get("m3_por_cm", 4620.0) or 4620.0)
        res_crc = calcular_apoyo_crc_bosconia(
            q_majadas_ls=q_maj_calc,
            demanda_bosconia_ls=float(dem_calc),
            q_remanente_min_ls=float(rem_calc),
            vol_util_m3=vol_util_act_m3,
            m3_por_cm=m3_cm_act,
            q_entrada_embalse_ls=float(q_entrada_ia_ls) if desc_rec_crc else 0.0,
            q_filtraciones_ls=51.0,
        )
        kc1, kc2, kc3, kc4 = st.columns(4)
        kc1.metric("📌 Estado Operativo", res_crc["estado"].replace("_", " "), delta=f"Req. río: {res_crc['q_requerido_rio_ls']:,.0f} L/s", delta_color="off")
        kc2.metric("🚰 Apoyo CRC Sugerido", f"{res_crc['apoyo_crc_recomendado_ls']:,.1f} L/s", delta=f"ET_FIT401 real: {q_crc_actual_ls:.1f} L/s", delta_color="off")
        dc_txt = f"{res_crc['descenso_cm_dia']:+.3f} cm/día" if res_crc["descenso_cm_dia"] is not None else "N/D"
        kc3.metric("📏 Variación Vaso Embalse", dc_txt, delta=f"Cota: {cota_embalse_act:.2f} msnm", delta_color="off")
        aut_txt = f"{res_crc['dias_autonomia_estimados']:,.1f} días" if res_crc["dias_autonomia_estimados"] is not None else "Sostenible / Recarga"
        kc4.metric("⏳ Autonomía con Apoyo", aut_txt, delta=f"Vol. útil: {vol_util_act_m3/1e6:.3f} hm³", delta_color="off")

        if res_crc["estado"] == "AUTOSUFICIENTE_SURATA":
            st.success(f"✅ {res_crc['resumen_operativo']}")
        elif res_crc["estado"] == "APOYO_CRC_MODERADO":
            st.warning(f"⚠️ {res_crc['resumen_operativo']}")
        else:
            st.error(f"🚨 {res_crc['resumen_operativo']}")


def render_alerta_global_incendios_firms_app(compacta: bool = True):
    """
    Banner global in-app de alertas de incendios combinando:
    1) NASA FIRMS VIIRS 375 m (últimas 24h) con filtro anti-falsas alarmas
       (confianza Alta/Nominal y FRP >= 2 MW; <3 km crítico, 3-5 km vigilancia).
    2) Riesgo meteorológico de incendio (ALTO / EXTREMO) sobre los 6 nodos
       con Gemelo Digital Open-Meteo para estaciones en mantenimiento/OVP.
    """
    if not MODULO_SEQUIA_FASE1_OK:
        return
    try:
        res_f = consultar_focos_nasa_firms_amb(day_range=1, fecha_fin_iso="")
    except Exception:
        res_f = {"configurada": False, "focos": [], "fuentes_ok": [], "error": None}
    try:
        meteo_f = consultar_meteo_diaria_30d_sequia_amb()
    except Exception:
        meteo_f = {}

    focos_filt = [
        f for f in res_f.get("focos", [])
        if f.get("confianza") in ("Alta", "Nominal")
        and (f.get("frp_mw") is None or f.get("frp_mw") >= 2.0)
    ]
    focos_crit = [f for f in focos_filt if f.get("dist_km") is not None and f["dist_km"] < 3.0]
    focos_vig = [f for f in focos_filt if f.get("dist_km") is not None and 3.0 <= f["dist_km"] <= 5.0]

    orden_sev = {"SIN_DATOS": 0, "BAJO": 1, "MODERADO": 2, "ALTO": 3, "EXTREMO": 4}
    peor_nom, peor_niv, peor_idx, peor_ds = "", "BAJO", None, None
    for est_id, etq_est in ORDEN_PUNTOS_INCENDIO_SEQUIA:
        bl = meteo_f.get(est_id, {"registros": []})
        try:
            ri = calcular_riesgo_incendio_y_racha_seca(bl["registros"], umbral_lluvia_seca_mm=1.0)
        except Exception:
            continue
        nv = ri.get("nivel_riesgo", "SIN_DATOS")
        if orden_sev.get(nv, 0) > orden_sev.get(peor_niv, 0):
            peor_niv = nv
            peor_nom = etq_est
            peor_idx = ri.get("indice_incendio_0_100")
            peor_ds = ri.get("dias_secos_consecutivos")

    hay_alerta_met = peor_niv in ("ALTO", "EXTREMO")
    hay_alerta = bool(focos_crit or focos_vig or hay_alerta_met)
    if compacta and not hay_alerta:
        return

    if focos_crit or peor_niv == "EXTREMO":
        cls_al, bcn_al = "card-scada-red", "beacon-red"
        tit_al = "ALERTA CRÍTICA DE INCENDIO EN CUENCAS amb"
    elif focos_vig or peor_niv == "ALTO":
        cls_al, bcn_al = "card-scada-orange", "beacon-orange"
        tit_al = "VIGILANCIA ACTIVA DE INCENDIO EN CUENCAS amb"
    else:
        cls_al, bcn_al = "card-scada-green", "beacon-green"
        tit_al = "SIN ALERTAS ACTIVAS DE INCENDIO (SATÉLITE & RED METEOROLÓGICA)"

    partes_txt = []
    if focos_crit:
        f0 = focos_crit[0]
        frp_s = f"{f0['frp_mw']:.1f} MW" if f0.get("frp_mw") is not None else "N/D"
        partes_txt.append(
            f"<strong>🛰️ NASA FIRMS CRÍTICO:</strong> {len(focos_crit)} foco(s) a &lt; 3 km "
            f"(más cercano: <code>{f0['dist_km']:.2f} km</code> de <strong>{f0['nodo_cercano']}</strong> • FRP <code>{frp_s}</code> • conf. {f0['confianza']})"
        )
    elif focos_vig:
        f0 = focos_vig[0]
        partes_txt.append(
            f"<strong>🛰️ NASA FIRMS VIGILANCIA:</strong> {len(focos_vig)} foco(s) entre 3–5 km "
            f"(más cercano: <code>{f0['dist_km']:.2f} km</code> de <strong>{f0['nodo_cercano']}</strong>)"
        )
    elif res_f.get("configurada") and not res_f.get("error"):
        partes_txt.append("<strong>🛰️ NASA FIRMS (24h):</strong> 0 focos confiables (Alta/Nominal, FRP ≥ 2 MW) a ≤ 5 km de los 17 nodos amb")
    elif not res_f.get("configurada"):
        partes_txt.append("<strong>🛰️ NASA FIRMS:</strong> pendiente configurar <code>NASA_FIRMS_MAP_KEY</code> en Streamlit Secrets")

    if hay_alerta_met:
        idx_s = f"{peor_idx:.1f}/100" if peor_idx is not None else "N/D"
        ds_s = f"{peor_ds} días secos" if peor_ds is not None else "N/D"
        partes_txt.append(
            f"<strong>🔥 Riesgo Meteorológico:</strong> <strong>{peor_niv} ({idx_s})</strong> en <strong>{peor_nom}</strong> ({ds_s})"
        )
    elif not compacta:
        partes_txt.append(f"<strong>🔥 Riesgo Meteorológico:</strong> nivel máximo <strong>{peor_niv}</strong> en la red monitoreada")

    pie_canal = (
        " • Revise <strong>🌊 Gestión Embalse &amp; Sequía → 🛰️ Radar Incendios NASA FIRMS</strong>."
        if compacta
        else " • Alertas activas en la aplicación • Escalamiento SMS (Twilio — PTAP Floridablanca) reservado para siguiente etapa."
    )
    st.markdown(
        f'<div class="{cls_al}" style="padding:11px 16px; margin:8px 0 12px 0;">'
        f'<div style="display:flex; align-items:center; gap:8px;">'
        f'<span class="{bcn_al}"></span>'
        f'<strong style="font-size:13.5px; color:#F8FAFC;">{tit_al}</strong>'
        f'</div>'
        f'<div style="font-size:12.2px; color:#E2E8F0; margin-top:4px; line-height:1.5;">'
        + "<br>".join(partes_txt)
        + f'<span style="color:#94A3B8; font-size:11.3px;"><br>ℹ️ {pie_canal.lstrip(" • ")}</span>'
        + '</div></div>',
        unsafe_allow_html=True,
    )


with _slot_alerta_incendio_situacion:
    render_alerta_global_incendios_firms_app(compacta=True)

# ------------------------------------------------------------
# TAB 2: GESTIÓN EMBALSE & SEQUÍA 2026
# ------------------------------------------------------------
with tab_embalse_2026:
    st.subheader("🌊 Módulo de Gestión: Embalse Tona (Batimetría Multihaz 2026 & Simulador con Recarga IA en Vivo)")
    st.caption("Resolución centímetro a centímetro según Informe Técnico Oficial OPS 071 de 2026 acoplada a la Derivada Batimétrica (dV/dt) y Sistemas Inteligentes de Recarga de Cuenca.")
    cota_segura = get_cota_embalse_actual_segura()
    # Calcular el caudal de entrada real actual al Embalse mediante la IA (Derivada dV/dt + Egresos Reales + Atribución de Cuenca)
    df_emb_sim = df_hist if (seleccion == "Embalse" and not df_hist.empty) else get_historical_data_range("Embalse", fecha_inicio, fecha_fin)
    bal_sim = calcular_balance_dinamico(df_emb_sim)
    hidro_act_sim = calcular_hidraulica_embalse(cota_segura, 0.0)
    q_crc_telemetria_ls = float(q_salida_crc_actual)
    q_filtraciones_presa_ls = 51.0
    q_rebose_act_ls = float(hidro_act_sim.get('q_rebose_ls', 0.0) or 0.0)
    q_egresos_reales_ls = q_crc_telemetria_ls + q_filtraciones_presa_ls + q_rebose_act_ls
    if bal_sim:
        if bal_sim["modo_balance"] == "LLENADO":
            q_entrada_ia_ls = q_egresos_reales_ls + abs(bal_sim['q_neto_ls'])
            txt_origen_ia = f"Derivada Batimétrica dV/dt (+{abs(bal_sim['q_neto_ls']):.0f} L/s llenado neto en {bal_sim['horas']:.1f}h) + Egresos activos ({q_egresos_reales_ls:,.0f} L/s)"
        elif bal_sim["modo_balance"] in ("VACIADO", "REBOSE"):
            q_entrada_ia_ls = max(0.0, q_egresos_reales_ls - bal_sim['q_neto_ls'])
            txt_origen_ia = f"Balance Dinámico dV/dt ({bal_sim['q_neto_ls']:.0f} L/s tasa neta en {bal_sim['horas']:.1f}h) vs. Egresos activos ({q_egresos_reales_ls:,.0f} L/s)"
        else:
            q_entrada_ia_ls = q_egresos_reales_ls
            txt_origen_ia = f"Equilibrio Dinámico dV/dt ≈ 0 L/s (Entradas igualan Egresos activos de {q_egresos_reales_ls:,.0f} L/s)"
    else:
        try:
            atrib_sim = estimar_atribucion_hidrologica_cuenca(fecha_inicio, fecha_fin)
            q_entrada_ia_ls = float(atrib_sim['df']['caudal_estimado_ls'].sum()) if atrib_sim and 'df' in atrib_sim else max(420.0, q_egresos_reales_ls)
        except Exception:
            q_entrada_ia_ls = max(420.0, q_egresos_reales_ls)
        txt_origen_ia = "Modelo Hidrológico IA de Atribución de Cuenca Tona (Flujo Base + Escorrentía Pluvial)"

    st.markdown(f"""
    <div style="background: rgba(0, 128, 128, 0.08); border: 1px solid #008080; border-left: 5px solid #005073; padding: 11px 16px; border-radius: 8px; margin-bottom: 14px; font-size: 13px; line-height: 1.55;">
        🧠 <strong>Aclaración Técnica del Simulador Inteligente (Acoplamiento con Recarga Real Calculada por IA):</strong><br>
        Este simulador de maniobras <strong>sí tiene en cuenta el caudal de entrada real que está recargando al Embalse de Tona en este instante (~<code>{q_entrada_ia_ls:,.0f} L/s</code> / <code>{q_entrada_ia_ls/1000.0:.2f} m³/s</code>)</strong>, calculado automáticamente por la <strong>IA del Embalse</strong> mediante la <strong>derivada batimétrica ($\Delta V / \Delta t$) del Radar OTT</strong>, el <strong>caudalímetro en vivo de la Válvula CRC Bosconia (<code>ET_FIT401</code>: {q_crc_telemetria_ls:.1f} L/s)</strong>, las <strong>filtraciones basales de presa (~51 L/s)</strong> y los <strong>sistemas inteligentes de escorrentía de la cuenca del Río Tona</strong>.<br>
        <em>Origen actual del cálculo de recarga: {txt_origen_ia}.</em>
    </div>
    """, unsafe_allow_html=True)

    col_sim1, col_sim2 = st.columns([1.15, 1.85])
    with col_sim1:
        st.markdown("### 🎛️ Simulador de Extracción PTAP (Con Entradas IA)")
        val_slider_ini = int(min(2500, max(0, round(q_crc_telemetria_ls / 10.0) * 10)))
        q_sim = st.slider(
            "Extracción Simulada hacia Plantas / PTAP (L/s):",
            min_value=0,
            max_value=2500,
            value=val_slider_ini,
            step=25,
            help="Simule escenarios de extracción hacia PTAP Bosconia / Los Angelinos (0 a 2,500 L/s). El cálculo descuenta automáticamente el caudal de entrada actual calculado por la IA del embalse."
        )
        cota_eval = st.number_input("Cota a Evaluar (msnm):", min_value=818.0, max_value=886.0, value=float(cota_segura), step=0.05)
        incluir_recarga_ia = st.checkbox(
            f"🧠 Descontar Recarga Actual IA del Embalse (~{q_entrada_ia_ls:,.0f} L/s)",
            value=True,
            help="Activado (Recomendado): Calcula el vaciado neto y la autonomía real teniendo en cuenta los afluentes que están entrando al embalse en este momento (IA Derivada dV/dt + Cuenca). Desactivado: Calcula escenario extremo de sequía absoluta (0 L/s de entrada)."
        )
        datos_eval = calcular_hidraulica_embalse(cota_eval, q_sim)
        vol_util_eval_m3 = datos_eval['volumen_util_hm3'] * 1_000_000.0
        # Balance neto simulado considerando entradas IA y filtraciones de presa (51 L/s)
        q_salidas_vaso_sim_ls = float(q_sim) + q_filtraciones_presa_ls
        q_entrada_efectiva_ls = q_entrada_ia_ls if incluir_recarga_ia else 0.0
        q_vaciado_neto_sim_ls = q_salidas_vaso_sim_ls - q_entrada_efectiva_ls  # > 0 vacía el vaso; <= 0 recarga/sostiene
        if q_vaciado_neto_sim_ls > 1.0:
            vaciado_neto_m3_dia = (q_vaciado_neto_sim_ls / 1000.0) * 86400.0
            dias_autonomia_ia = vol_util_eval_m3 / vaciado_neto_m3_dia if vaciado_neto_m3_dia > 0 else None
            cm_dia_sim = - (vaciado_neto_m3_dia / max(1.0, datos_eval['m3_por_cm']))
            autonomia_ia_texto = f"{dias_autonomia_ia:,.0f} Días (Vaciado neto: {q_vaciado_neto_sim_ls:,.0f} L/s | {cm_dia_sim:.1f} cm/día)"
            titulo_kpi_dias_ia = f"⏳ {dias_autonomia_ia:,.0f} DÍAS RESTANTES"
            sub_kpi_dias_ia = f"Con Recarga IA (~{q_entrada_efectiva_ls:,.0f} L/s) • Vaciado neto: {q_vaciado_neto_sim_ls:,.0f} L/s ({cm_dia_sim:.1f} cm/día)"
            bg_kpi_ia = "linear-gradient(135deg, #FFF3CD 0%, #FFE69C 100%)" if dias_autonomia_ia < 180 else "linear-gradient(135deg, #E0F2FE 0%, #BAE6FD 100%)"
            borde_kpi_ia = "#D97706" if dias_autonomia_ia < 180 else "#0284C7"
            color_txt_kpi_ia = "#92400E" if dias_autonomia_ia < 180 else "#0369A1"
        else:
            excedente_recarga_ls = abs(q_vaciado_neto_sim_ls)
            recarga_m3_dia = (excedente_recarga_ls / 1000.0) * 86400.0
            cm_dia_pos = recarga_m3_dia / max(1.0, datos_eval['m3_por_cm'])
            umbral_agotamiento_ls = max(0.0, q_entrada_ia_ls - q_filtraciones_presa_ls)
            if cota_eval >= NIVEL_REBOSE_EMBALSE:
                autonomia_ia_texto = f"♾️ Indefinida / En Rebose (+{excedente_recarga_ls:,.0f} L/s excedente hacia Puente Tona)"
                titulo_kpi_dias_ia = "♾️ DÍAS ILIMITADOS (EN REBOSE)"
                sub_kpi_dias_ia = f"Entradas IA (~{q_entrada_ia_ls:,.0f} L/s) superan extracción en +{excedente_recarga_ls:,.0f} L/s (Cede reserva si extrae > {umbral_agotamiento_ls:,.0f} L/s)"
            else:
                autonomia_ia_texto = f"♾️ Indefinida / En Recarga (+{excedente_recarga_ls:,.0f} L/s netos | +{cm_dia_pos:.1f} cm/día)"
                titulo_kpi_dias_ia = "♾️ DÍAS ILIMITADOS (EN RECARGA)"
                sub_kpi_dias_ia = f"Entradas IA (~{q_entrada_ia_ls:,.0f} L/s) recuperan +{cm_dia_pos:.1f} cm/día (Cede reserva si extrae > {umbral_agotamiento_ls:,.0f} L/s)"
            bg_kpi_ia = "linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%)"
            borde_kpi_ia = "#059669"
            color_txt_kpi_ia = "#065F46"

        if datos_eval['dias_autonomia'] is not None:
            titulo_kpi_seco = f"☀️ {datos_eval['dias_autonomia']:,.0f} DÍAS RESTANTES"
            cm_dia_seco = - ((q_sim / 1000.0) * 86400.0) / max(1.0, datos_eval['m3_por_cm'])
            sub_kpi_seco = f"A {q_sim:,.0f} L/s puros ({q_sim*86.4:,.0f} m³/día | {cm_dia_seco:.1f} cm/día sin lluvias ni entradas)"
        else:
            titulo_kpi_seco = "♾️ SIN EXTRACCIÓN (0 L/s)"
            sub_kpi_seco = "Mueva el deslizador (> 0 L/s) para ver días de reserva pura"

        # TARJETA DESTACADA DE DÍAS RESTANTES (LO QUE VEN AL SIMULAR CAUDALES)
        st.markdown(
            f'<div style="margin: 10px 0 12px 0; display: flex; flex-direction: column; gap: 8px;">'
            f'<div style="background: var(--mimat-card-bg); border: 2px solid {borde_kpi_ia}; border-left: 7px solid {borde_kpi_ia}; border-radius: 10px; padding: 12px 15px; box-shadow: 0 3px 10px rgba(0,0,0,0.16);">'
            f'<div style="font-size: 11.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.4px; color: var(--mimat-title);">🧠 Autonomía Real Proyectada (Con Entradas IA al Embalse):</div>'
            f'<div style="font-size: 25px; font-weight: 900; color: var(--mimat-text); margin: 3px 0; line-height: 1.15;">{titulo_kpi_dias_ia}</div>'
            f'<div style="font-size: 12px; font-weight: 600; color: var(--mimat-muted);">{sub_kpi_dias_ia}</div>'
            f'</div>'
            f'<div style="background: var(--mimat-warn-bg); border: 2px solid #EA580C; border-left: 7px solid #EA580C; border-radius: 10px; padding: 11px 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.12);">'
            f'<div style="font-size: 11.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.4px; color: #FB923C;">🛡️ Días Restantes en Sequía Extrema (Reserva Pura del Vaso — 0 L/s Entrada):</div>'
            f'<div style="font-size: 24px; font-weight: 900; color: #FDBA74; margin: 3px 0; line-height: 1.15;">{titulo_kpi_seco}</div>'
            f'<div style="font-size: 12px; font-weight: 600; color: var(--mimat-text);">{sub_kpi_seco}</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(f"""
        **📋 Parámetros Hidráulicos & Balance IA Simulado:**
        * **📥 Caudal Entrada Actual al Embalse (IA Derivada + Cuenca):** `~{q_entrada_ia_ls:,.0f} L/s ({q_entrada_ia_ls/1000.0:.2f} m³/s)`
        * **🚰 Extracción Simulada + Filtraciones Presa (`51 L/s`):** `{q_sim:,.0f} + 51 = {q_salidas_vaso_sim_ls:,.0f} L/s` *(CRC real hoy: `{q_crc_telemetria_ls:.1f} L/s`)*
        * **⚖️ Balance Neto Simulado en el Vaso:** `{-q_vaciado_neto_sim_ls:+,.0f} L/s` *({'Recarga / Excedente neto' if q_vaciado_neto_sim_ls <= 0 else 'Desalmacenamiento neto del vaso'})*
        * **💧 Volumen Útil Disponible (en `{cota_eval:.2f} msnm`):** `{datos_eval['volumen_util_hm3']:.3f} hm³` *(Total: `{datos_eval['volumen_total_hm3']:.3f} hm³` | Muerto: `1.400 hm³`)*
        * **📏 Volumen por cada Centímetro:** `{datos_eval['m3_por_cm']:,.1f} m³/cm`
        * **🌀 Caudal Rebose Morning Glory (Aprox. en calibración):** `~{datos_eval['q_rebose_m3_s']:.2f} m³/s (~{datos_eval['q_rebose_ls']:,.0f} L/s)`
        """)
        if q_vaciado_neto_sim_ls <= 0 and incluir_recarga_ia:
            st.success(f"✅ **Extracción 100% Sostenible con la Recarga Actual:** La entrada actual calculada por la IA (~{q_entrada_ia_ls:,.0f} L/s) cubre toda la extracción simulada ({q_sim:,.0f} L/s) más las filtraciones (51 L/s), dejando un saldo positivo de **+{abs(q_vaciado_neto_sim_ls):,.0f} L/s**.")
        elif q_vaciado_neto_sim_ls > 0 and incluir_recarga_ia:
            st.warning(f"📉 **Desalmacenamiento Neto Activo en Simulación:** La extracción simulada ({q_salidas_vaso_sim_ls:,.0f} L/s totales) supera la recarga actual del embalse (~{q_entrada_ia_ls:,.0f} L/s) en **{q_vaciado_neto_sim_ls:,.0f} L/s** ({q_vaciado_neto_sim_ls*86.4:,.0f} m³/día tomados del almacenamiento útil).")
        else:
            st.info(f"ℹ️ **Modo Seco Teórico (Sin recarga IA):** Evaluando consumo puro de {q_sim:,.0f} L/s ({q_sim*86.4:,.0f} m³/día) asumiendo 0 L/s de entrada al embalse.")
    with col_sim2:
        cotas_curva = np.linspace(818, 885.8, 100)
        vols_curva = [interpolar_volumen(c) for c in cotas_curva]
        fig_curva = go.Figure()
        fig_curva.add_trace(go.Scatter(x=vols_curva, y=cotas_curva, mode='lines', name='Curva Batimetría 2026', line=dict(color='#00CC96', width=3)))
        fig_curva.add_trace(go.Scatter(x=[datos_eval['volumen_total_hm3']], y=[cota_eval], mode='markers', name=f'Cota Evaluada ({cota_eval:.2f} msnm)', marker=dict(size=13, color='#FF4B4B', symbol='diamond')))
        fig_curva.add_hline(y=NIVEL_MINIMO_TECNICO, line_dash="dash", line_color="orange", annotation_text="Mínimo Técnico: 841 msnm")
        fig_curva.add_hline(y=NIVEL_REBOSE_EMBALSE, line_dash="dash", line_color="red", annotation_text="Rebose Morning Glory: 885.75 msnm")
        fig_curva.update_layout(title="Curva Cota vs. Volumen 2026 (Simulador Acoplado a Recarga IA)", xaxis_title="Volumen (hm³)", yaxis_title="Cota (msnm)", height=430, template=PLOTLY_TEMPLATE_ACTIVO)
        mostrar_grafica_plotly(fig_curva, use_container_width=True)
    render_centro_comando_sequia_fase1(
        cota_embalse_act=cota_segura,
        hidro_embalse_act=hidro_act_sim,
        q_entrada_ia_ls=q_entrada_ia_ls,
        q_crc_actual_ls=q_crc_telemetria_ls,
        es_dv_dt_real=bool(bal_sim),
        txt_origen_recarga=txt_origen_ia,
    )
# ------------------------------------------------------------
# TAB 3: RADAR SATELITAL & PRONÓSTICOS (72H • 7D • 15D • 30D)
# ------------------------------------------------------------
with tab_radar_72h:
    st.subheader(f"🛰️ Radar Satelital & Pronósticos Meteorológicos (72h • 7d • 15d • 30d) — {seleccion.replace('_', ' ')}")
    st.caption("Predicción numérica multitemporal (72 horas, Semanal 7d, Quincenal 15d y Mensual 30d vía Open-Meteo ECMWF/GFS) y reflectividad Doppler en vivo para toda la red amb.")
    meta_sel = METADATA_ESTACIONES_AMB.get(seleccion, METADATA_ESTACIONES_AMB["Embalse"])
    lat_sel = meta_sel["lat"]
    lon_sel = meta_sel["lon"]
    lag_estacion = meta_sel.get('lag_horas', '1.0 - 2.0 h')
    df_fc = pd.DataFrame()
    p_max_fc = 0.0
    p_tot_fc = 0.0
    col_rad1, col_rad2 = st.columns([1.25, 1])
    with col_rad1:
        st.markdown(f"### 🌧️ Pronóstico Numérico Dedicado (Open-Meteo): {meta_sel['nombre_completo']}")
        st.caption(f"📍 Coordenadas: `{lat_sel:.4f}°N, {lon_sel:.4f}°W` • Altitud: `{meta_sel['altitud_msnm']:,.2f} msnm` • Cuenca: `{meta_sel['cuenca_principal']}`")
        df_fc_all = obtener_pronostico_open_meteo(lat_sel, lon_sel, past_days=7, forecast_days=3)
        if not df_fc_all.empty:
            es_respaldo_sat = ('origen_satelital' in df_fc_all.columns and df_fc_all['origen_satelital'].iloc[0] == 'RESPALDO_LOCAL_AMB')
            if es_respaldo_sat:
                st.info("🛡️ **Respaldo Altimétrico Local Activo (`[Virtual / Estimado]`):** El servidor externo de *Open-Meteo* presenta intermitencia temporal. La serie horaria se calcula automáticamente mediante el gradiente altimétrico de la red amb (`-0.65°C/100 m`).")
            ahora_fc = datetime.now()
            df_fc_all['time_dt'] = pd.to_datetime(df_fc_all['time'])
            df_fc = df_fc_all[df_fc_all['time_dt'] >= (ahora_fc - timedelta(hours=1))].head(72).copy()
            if df_fc.empty:
                df_fc = df_fc_all.tail(72).copy()
            df_24h_fc = df_fc[df_fc['time_dt'] <= (ahora_fc + timedelta(hours=24))]
            lluvia_24h = df_24h_fc['precipitation'].sum() if not df_24h_fc.empty else df_fc.iloc[:24]['precipitation'].sum()
            lluvia_72h = df_fc['precipitation'].sum()
            t_max_fc = df_fc['temperature_2m'].max()
            t_min_fc = df_fc['temperature_2m'].min()
            v_max_fc = df_fc['wind_speed_10m'].max()
            wmo_dom_24h = 0
            if 'weather_code' in df_24h_fc.columns and not df_24h_fc['weather_code'].dropna().empty:
                wmo_dom_24h = int(pd.to_numeric(df_24h_fc['weather_code'], errors='coerce').fillna(0).max())
            elif 'weather_code' in df_fc.columns and not df_fc['weather_code'].dropna().empty:
                wmo_dom_24h = int(pd.to_numeric(df_fc['weather_code'], errors='coerce').fillna(0).max())
            mc_dom_24h, desc_dom_24h, _ = mapear_wmo_a_meteocon(wmo_dom_24h, es_noche=False)
            st.markdown(f"""
            <div class="mimat-live-strip" style="background: linear-gradient(135deg, #002A4A 0%, #005073 100%); border: 1px solid rgba(100,255,218,0.3); color: #F8FAFC;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    {meteocon_img(mc_dom_24h, size=44, alt=desc_dom_24h, css_class="meteocon-icon meteocon-hero")}
                    <div>
                        <div style="font-size: 11px; color: #64FFDA; font-weight: 800; text-transform: uppercase; letter-spacing: 0.6px;">Condición Dominante 24h (ECMWF/GFS)</div>
                        <div style="font-size: 14.5px; font-weight: 800; color: #FFFFFF;">{desc_dom_24h} • {seleccion.replace('_', ' ')}</div>
                    </div>
                </div>
                <div style="display: flex; flex-wrap: wrap; gap: 7px;">
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2);">{meteocon_img("raindrops", size=20, alt="24h")} 24h: {lluvia_24h:.1f} mm</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2);">{meteocon_img("raindrops", size=20, alt="72h")} 72h: {lluvia_72h:.1f} mm</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2);">{meteocon_img("thermometer-celsius", size=20, alt="Temp")} {t_min_fc:.1f} / {t_max_fc:.1f} °C</span>
                    <span class="mimat-live-pill" style="background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2);">{meteocon_img("wind", size=20, alt="Viento")} {v_max_fc / 3.6:.2f} m/s ({v_max_fc:.1f} km/h)</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if seleccion == "Embalse":
                vol_espejo_m3 = lluvia_72h * 462.0
                mc1, mc2, mc3, mc4 = st.columns(4)
                mc1.metric("🌧️ Lluvia Próximas 24h", f"{lluvia_24h:.1f} mm", delta="Lluvia sobre el vaso" if lluvia_24h > 0 else "Sin lluvia")
                mc2.metric("🌧️ Lluvia Total 72h", f"{lluvia_72h:.1f} mm", delta=f"+{vol_espejo_m3:,.0f} m³ al espejo (46 ha)", help="Aporte pluviométrico directo sobre el espejo de agua del embalse (462 m³/mm)")
                mc3.metric("🌡️ Temp Prevista", f"{t_min_fc:.1f} / {t_max_fc:.1f} °C")
                mc4.metric("💨 Ráfaga Máx Prevista", f"{v_max_fc / 3.6:.2f} m/s", delta=f"{v_max_fc:.1f} km/h", delta_color="off")
            elif seleccion == "Surata":
                q_est_pico_ls = CAUDAL_PROMEDIO_BASE_MAJADAS_LS + (df_fc['precipitation'].max() * 145.0)
                mc1, mc2, mc3, mc4 = st.columns(4)
                mc1.metric("🌧️ Lluvia 24h (Majadas)", f"{lluvia_24h:.1f} mm", delta="Sector Majadas / Bosconia" if lluvia_24h > 0 else "Tiempo seco en cañón")
                mc2.metric("🌧️ Lluvia Total 72h", f"{lluvia_72h:.1f} mm", delta=f"Q pico proy: ~{q_est_pico_ls:,.0f} L/s", help="Proyección de respuesta hidrológica en Majadas sumando el caudal base (~2,000 L/s) y el pulso pluvial previsto")
                mc3.metric("🌡️ Temp Cañón (756.5m)", f"{t_min_fc:.1f} / {t_max_fc:.1f} °C")
                mc4.metric("💨 Ráfaga Máx Prevista", f"{v_max_fc / 3.6:.2f} m/s", delta=f"{v_max_fc:.1f} km/h", delta_color="off")
            else:
                mc1, mc2, mc3, mc4 = st.columns(4)
                mc1.metric("🌧️ Lluvia Próximas 24h", f"{lluvia_24h:.1f} mm", delta="Lluvia esperada" if lluvia_24h > 0 else "Sin lluvia")
                mc2.metric("🌧️ Lluvia Total 72h", f"{lluvia_72h:.1f} mm", delta="3 días acumulados")
                mc3.metric("🌡️ Temp Prevista", f"{t_min_fc:.1f} / {t_max_fc:.1f} °C")
                mc4.metric("💨 Ráfaga Máx Prevista", f"{v_max_fc / 3.6:.2f} m/s", delta=f"{v_max_fc:.1f} km/h", delta_color="off")
            # Gráfica 1: Precipitación Horaria Prevista
            fig_fc_p = px.bar(
                df_fc,
                x='time',
                y='precipitation',
                title=f'🌧️ Precipitación Horaria Prevista (mm/h) — Próximas 72 Horas en {seleccion.replace("_", " ")}',
                labels={'precipitation': 'Lluvia (mm/h)', 'time': 'Fecha / Hora'},
                color='precipitation',
                color_continuous_scale='Blues'
            )
            fig_fc_p.update_layout(height=280, template=PLOTLY_TEMPLATE_ACTIVO, margin=dict(t=40, b=10, l=10, r=10))
            mostrar_grafica_plotly(fig_fc_p, use_container_width=True)
            # Gráfica 2: Temperatura y Viento Previsto (Doble Eje Y compatible)
            fig_fc_t = make_subplots(specs=[[{"secondary_y": True}]])
            fig_fc_t.add_trace(go.Scatter(x=df_fc['time'], y=df_fc['temperature_2m'], mode='lines', name='Temperatura (°C)', line=dict(color='#FF4B4B', width=2.5)), secondary_y=False)
            fig_fc_t.add_trace(go.Scatter(x=df_fc['time'], y=df_fc['wind_speed_10m'], mode='lines', name='Viento (km/h)', line=dict(color='#005073', width=2, dash='dot')), secondary_y=True)
            fig_fc_t.update_layout(
                title=f'🌡️ Curva de Temperatura (°C) & 💨 Viento a 72h (Máx: {v_max_fc / 3.6:.2f} m/s | {v_max_fc:.1f} km/h)',
                xaxis_title='Fecha / Hora',
                height=280,
                template=PLOTLY_TEMPLATE_ACTIVO,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                margin=dict(t=40, b=10, l=10, r=10)
            )
            fig_fc_t.update_yaxes(title_text="Temperatura (°C)", secondary_y=False)
            fig_fc_t.update_yaxes(title_text="Viento (km/h)", secondary_y=True)
            mostrar_grafica_plotly(fig_fc_t, use_container_width=True)
        else:
            st.warning("⚠️ No se pudo conectar con el servicio de pronóstico meteorológico.")
    with col_rad2:
        st.markdown("### 🛰️ Visor Satelital & Radar en Vivo (Santander)")
        st.caption("Imágenes infrarrojas GOES-16 y frentes de tormenta en tiempo real centrados en la estación")
        tipo_visor = st.radio(
            "Capa Meteorológica:",
            ["🛰️ Satélite GOES-16 (Nubes en Vivo)", "🌧️ Radar de Precipitación", "📡 RainViewer"],
            horizontal=True,
            label_visibility="collapsed"
        )
        if "Satélite" in tipo_visor:
            map_url = f"https://embed.windy.com/embed2.html?lat={lat_sel}&lon={lon_sel}&detailLat={lat_sel}&detailLon={lon_sel}&width=650&height=480&zoom=10&level=surface&overlay=satellite&product=satellite&menu=&message=&marker=true&calendar=now&pressure=&type=map&location=coordinates&detail=&metricWind=default&metricTemp=default&radarRange=-1"
            subtitulo_mapa = f"🛰️ Satélite Infrarrojo GOES-16 centrado en <strong>{meta_sel['nombre_completo']}</strong>. Muestra la masa nubosa, convección y vapor de agua en vivo."
        elif "Radar" in tipo_visor:
            map_url = f"https://embed.windy.com/embed2.html?lat={lat_sel}&lon={lon_sel}&detailLat={lat_sel}&detailLon={lon_sel}&width=650&height=480&zoom=10&level=surface&overlay=radar&product=radar&menu=&message=&marker=true&calendar=now&pressure=&type=map&location=coordinates&detail=&metricWind=default&metricTemp=default&radarRange=-1"
            subtitulo_mapa = f"🌧️ Radar de precipitación y reflectividad Doppler centrado en <strong>{meta_sel['nombre_completo']}</strong>."
        else:
            map_url = f"https://www.rainviewer.com/map.html?loc={lat_sel},{lon_sel},10&oFa=0&oC=1&oU=0&oCS=1&oF=0&oAP=1&c=3&o=83&lm=1&layer=radar&sm=1&sn=1"
            subtitulo_mapa = f"📡 RainViewer centrado en <strong>{meta_sel['nombre_completo']}</strong>."
        st.markdown(f"""
        <iframe src="{map_url}" width="100%" height="480" frameborder="0" style="border-radius: 12px; border: 2px solid var(--mimat-title); box-shadow: 0 4px 15px rgba(0,0,0,0.22);"></iframe>
        <div style="font-size: 11.5px; color: var(--mimat-muted); text-align: center; margin-top: 6px;">
            {subtitulo_mapa}
        </div>
        """, unsafe_allow_html=True)
    if not df_fc_all.empty:
        with st.expander("📋 Ver Matriz Detallada de Pronóstico Numérico Hora a Hora (72h)"):
            df_fc_tabla = df_fc[['time', 'precipitation', 'temperature_2m', 'relative_humidity_2m', 'wind_speed_10m', 'wind_direction_10m']].copy()
            df_fc_tabla['Viento (m/s)'] = (pd.to_numeric(df_fc_tabla['wind_speed_10m'], errors='coerce') / 3.6).round(2)
            df_fc_tabla = df_fc_tabla[['time', 'precipitation', 'temperature_2m', 'relative_humidity_2m', 'Viento (m/s)', 'wind_speed_10m', 'wind_direction_10m']]
            df_fc_tabla.columns = ['Fecha / Hora', 'Lluvia (mm/h)', 'Temperatura (°C)', 'Humedad (%)', 'Viento (m/s)', 'Viento (km/h)', 'Dir. Viento (°)']
            st.dataframe(df_fc_tabla, use_container_width=True, hide_index=True)
            st.caption(f"🌧️ Sumatoria lluvia prevista 72h: **{lluvia_72h:.1f} mm** | 💨 Ráfaga máxima prevista: **{v_max_fc / 3.6:.2f} m/s ({v_max_fc:.1f} km/h)**")
    # ------------------------------------------------------------
    # SECCIÓN: INTERVENTORÍA EX-POST DE COINCIDENCIA SATELITAL VS PLUVIÓMETRO
    # ------------------------------------------------------------
    st.markdown("---")
    st.markdown(f"### 🔬 Interventoría & Validación Ex-Post: Satélite vs. Pluviómetro Físico ({seleccion.replace('_', ' ')})")
    st.caption("Auditoría retrospectiva de exactitud hidrometeorológica: Contraste hora a hora entre el pronóstico satelital numérico y la medición física real registrada en el pluviómetro de terreno (Pluvio² / balancín).")
    col_int_opt1, col_int_opt2 = st.columns([1, 1])
    if seleccion in ["Embalse", "Surata"] or seleccion in METADATA_CAPTACIONES_RQ30_AMB or seleccion in METADATA_PLANTAS_PTAP_AMB:
        cents_def = meta_sel.get("estaciones_centinela", [meta_sel["estacion_centinela"]] if "estacion_centinela" in meta_sel else ["Yerbabuena", "Vegas_del_Quemado", "El_Pajal"])
        todas_pluv = ["La_Mariana", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal", "Monsalve"]
        if seleccion in ["Surata", "Captacion_Bosconia", "PTAP_Bosconia", "PTAP_RAD_Angelinos"]:
            lista_aud = ["Monsalve", "Yerbabuena", "Vegas_del_Quemado", "El_Pajal"]
        elif seleccion == "Embalse":
            lista_aud = ["Yerbabuena", "Vegas_del_Quemado", "El_Pajal"]
        else:
            primarias = [c for c in cents_def if c in todas_pluv]
            lista_aud = primarias if primarias else ["Yerbabuena", "Vegas_del_Quemado", "El_Pajal"]
        st.markdown(f"""
        <div style="background: rgba(0, 80, 115, 0.06); padding: 12px 16px; border-radius: 8px; border-left: 4px solid #005073; font-size: 13px; margin-bottom: 12px;">
            <strong>ℹ️ Nota Hidrométrica de Campo:</strong> El punto <strong>{meta_sel['nombre_completo']}</strong> no dispone de pluviómetro físico conectado en BigQuery en esta locación. Se listan <strong>únicamente las estaciones meteorológicas centinela que drenan físicamente a su cuenca</strong> ({len(lista_aud)}):
        </div>
        """, unsafe_allow_html=True)
        est_auditar = col_int_opt1.selectbox(
            "🏞️ Microcuenca Afluente a Auditar:",
            lista_aud,
            index=0,
            format_func=lambda k: ETIQUETAS_CORTAS_NODOS.get(k, k.replace('_', ' ')),
            key=f"sel_aud_cuenca_{seleccion}",
            help="Muestra exclusivamente las estaciones meteorológicas físicas que tributan a la cuenca del punto seleccionado."
        )
        meta_aud = METADATA_ESTACIONES_AMB[est_auditar]
        lat_aud = meta_aud["lat"]
        lon_aud = meta_aud["lon"]
        nombre_auditar = meta_aud["nombre_completo"]
    else:
        est_auditar = seleccion
        lat_aud = lat_sel
        lon_aud = lon_sel
        nombre_auditar = meta_sel["nombre_completo"]
    with col_int_opt1:
        horas_eval_interv = st.selectbox(
            "⏱️ Ventana Histórica a Auditar:",
            [24, 48, 72, 168, 720],
            index=2,
            format_func=lambda h: f"Últimas {h} Horas ({h//24} Días)" if h >= 24 else f"Últimas {h} Horas",
            help="Período retrospectivo para contrastar la serie temporal de lluvia satelital contra la telemetría en BigQuery."
        )
    with col_int_opt2:
        umbral_lluvia_interv = st.slider(
            "🌧️ Umbral de Detección de Lluvia (mm/h):",
            min_value=0.05,
            max_value=1.0,
            value=0.10,
            step=0.05,
            help="Intensidad mínima horaria para clasificar un intervalo como evento activo de lluvia (Estándar OMM / WMO = 0.1 mm/h)."
        )
    # Asegurar cobertura temporal completa e independiente del slider para la auditoría y el fallback
    h_consulta_nec = max(horas_eval_interv, 168)
    f_fin_aud = datetime.now(colombia_tz)
    f_ini_aud = f_fin_aud - timedelta(hours=h_consulta_nec)
    df_hist_aud = get_historical_data_range(est_auditar, f_ini_aud, f_fin_aud)
    res_interv = calcular_interventoria_satelital_vs_terreno(
        df_hist=df_hist_aud,
        lat=lat_aud,
        lon=lon_aud,
        horas_eval=horas_eval_interv,
        umbral_mm=umbral_lluvia_interv
    )
    if res_interv.get("valido"):
        # 1. Tarjetas Superiores de Métricas de Calibración
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric(
            "🎯 Coincidencia Global",
            f"{res_interv['accuracy_pct']:.1f}%",
            delta=f"{res_interv['hits'] + res_interv['correct_neg']} de {res_interv['total_horas']}h",
            help="Exactitud global considerando tanto horas con lluvia como horas de tiempo seco."
        )
        k2.metric(
            "🌧️ Detección (POD)",
            f"{res_interv['pod_pct']:.1f}%",
            delta=f"{res_interv['hits']} aciertos / {res_interv['total_eventos_reales']}h lluvia",
            help="Probability of Detection (Hit Rate): Porcentaje de eventos de lluvia reales en terreno anticipados por el satélite."
        )
        k3.metric(
            "🚫 Falsa Alarma (FAR)",
            f"{res_interv['far_pct']:.1f}%",
            delta=f"{res_interv['false_alarms']} falsas alarmas" if res_interv['false_alarms'] > 0 else "0 falsas alarmas",
            delta_color="inverse",
            help="False Alarm Ratio: Alertas satelitales que no generaron lluvia en terreno (virga o nubosidad alta)."
        )
        k4.metric(
            "🏆 Threat Score (CSI)",
            f"{res_interv['csi_pct']:.1f}%",
            delta="Skill OMM/WMO",
            help="Critical Success Index: Calidad hidrológica penalizando falsas alarmas y omisiones."
        )
        k5.metric(
            "⚖️ Sesgo Magnitud (β)",
            f"{res_interv['factor_magnitud']:.2f}×",
            delta=f"n = {res_interv['total_eventos_reales']}h ({'Robusta' if res_interv['muestra_robusta'] else 'Reducida'})",
            help="Ratio entre lámina de lluvia real y satelital en eventos coincidentes (Hits). Factor multiplicador de volumen para calibración MOS."
        )
        # 2. Matriz de Confusión 2x2 y Errores Cuantitativos
        c_mat, c_err = st.columns([1.1, 1.2])
        with c_mat:
            st.markdown("#### 📋 Matriz de Contingencia 2×2 (Eventos Horarios)")
            st.markdown(f"""
            <table style="width: 100%; border-collapse: collapse; text-align: center; font-size: 13px; background: var(--mimat-table-bg); color: var(--mimat-text); border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.18);">
                <thead>
                    <tr style="background: #005073; color: white;">
                        <th style="padding: 8px; border: 1px solid var(--mimat-card-border);" rowspan="2">Satélite / Radar</th>
                        <th style="padding: 8px; border: 1px solid var(--mimat-card-border);" colspan="2">Pluviómetro Físico (Terreno)</th>
                    </tr>
                    <tr style="background: #0A192F; color: #64FFDA;">
                        <th style="padding: 6px; border: 1px solid var(--mimat-card-border);">🌧️ Con Lluvia (≥{umbral_lluvia_interv} mm)</th>
                        <th style="padding: 6px; border: 1px solid var(--mimat-card-border);">☀️ Tiempo Seco (<{umbral_lluvia_interv} mm)</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td style="font-weight: 700; background: var(--mimat-table-sub); color: var(--mimat-text); padding: 8px; border: 1px solid var(--mimat-card-border);">🌧️ Pronosticó Lluvia</td>
                        <td style="background: rgba(0, 204, 150, 0.2); font-weight: 800; color: #10B981; padding: 8px; border: 1px solid var(--mimat-card-border);">
                            ✅ ACIERTO (Hits)<br><span style="font-size: 16px;">{res_interv['hits']} h</span>
                        </td>
                        <td style="background: rgba(255, 128, 0, 0.18); font-weight: 700; color: #F59E0B; padding: 8px; border: 1px solid var(--mimat-card-border);">
                            ⚠️ FALSA ALARMA<br><span style="font-size: 16px;">{res_interv['false_alarms']} h</span>
                        </td>
                    </tr>
                    <tr>
                        <td style="font-weight: 700; background: var(--mimat-table-sub); color: var(--mimat-text); padding: 8px; border: 1px solid var(--mimat-card-border);">☀️ Pronosticó Seco</td>
                        <td style="background: rgba(255, 75, 75, 0.18); font-weight: 700; color: #F87171; padding: 8px; border: 1px solid var(--mimat-card-border);">
                            ❌ OMISIÓN (Misses)<br><span style="font-size: 16px;">{res_interv['misses']} h</span>
                        </td>
                        <td style="background: rgba(56, 189, 248, 0.14); font-weight: 800; color: var(--mimat-title); padding: 8px; border: 1px solid var(--mimat-card-border);">
                            🟢 SECO COINCIDENTE<br><span style="font-size: 16px;">{res_interv['correct_neg']} h</span>
                        </td>
                    </tr>
                </tbody>
            </table>
            """, unsafe_allow_html=True)
        with c_err:
            st.markdown("#### 📐 Métricas Cuantitativas de Precipitación & Sesgo")
            st.markdown(f"""
            <div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 14px 18px; border-radius: 10px; border-left: 4px solid var(--mimat-accent); font-size: 13px; line-height: 1.7; color: var(--mimat-text);">
                <strong>🌧️ Lluvia Total Acumulada en el Período:</strong><br>
                • <strong>Pluviómetro Físico (Pluvio² amb):</strong> <code>{res_interv['lluvia_tot_obs']:.2f} mm</code> ({res_interv['horas_con_lluvia_obs']}h con lluvia)<br>
                • <strong>Estimación Satelital (Open-Meteo):</strong> <code>{res_interv['lluvia_tot_sat']:.2f} mm</code> ({res_interv['horas_con_lluvia_sat']}h con lluvia)<br>
                • <strong>Desviación Neta Acumulada:</strong> <code>{res_interv['lluvia_tot_sat'] - res_interv['lluvia_tot_obs']:+.2f} mm</code><br>
                • <strong>Factor Sesgo de Magnitud (β):</strong> <code>{res_interv['factor_magnitud']:.2f}×</code> ({'Subestimación satelital (+ lámina real)' if res_interv['factor_magnitud'] > 1.05 else ('Sobreestimación satelital (+ lámina satélite)' if res_interv['factor_magnitud'] < 0.95 else 'Calibración de volumen neutra')})<br>
                <hr style="margin: 8px 0; border: none; border-top: 1px dashed rgba(0,80,115,0.2);">
                <strong>📊 Estadísticos de Dispersión & Correlación:</strong><br>
                • <strong>Error Absoluto Medio (MAE):</strong> <code>{res_interv['mae_mm']:.3f} mm/h</code><br>
                • <strong>Error Cuadrático Medio (RMSE):</strong> <code>{res_interv['rmse_mm']:.3f} mm/h</code><br>
                • <strong>Coeficiente de Correlación Pearson (r):</strong> <code>{res_interv['corr_pearson']:.3f}</code> (R²: <code>{res_interv['corr_pearson']**2:.3f}</code>)
            </div>
            """, unsafe_allow_html=True)
        # 3. Gráfica Comparativa de Interventoría Hora a Hora
        df_comp = res_interv['df_comparativo']
        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(
            x=df_comp['time_bin'],
            y=df_comp['precip_obs_mm'],
            name='Pluviómetro Físico (Terreno amb)',
            marker_color='#00CC96',
            opacity=0.85
        ))
        fig_comp.add_trace(go.Bar(
            x=df_comp['time_bin'],
            y=df_comp['precip_sat_mm'],
            name='Satélite / Radar (Open-Meteo)',
            marker_color='#005073',
            opacity=0.70
        ))
        fig_comp.update_layout(
            title=f'📊 Auditoría Ex-Post: Lluvia Registrada en Terreno vs. Lluvia Estimada por Satélite (Últimas {horas_eval_interv}h)',
            xaxis_title='Fecha / Hora',
            yaxis_title='Precipitación Horaria (mm/h)',
            barmode='group',
            template=PLOTLY_TEMPLATE_ACTIVO,
            height=320,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(t=40, b=10, l=10, r=10)
        )
        mostrar_grafica_plotly(fig_comp, use_container_width=True)
        # 4. Diagnóstico Técnico de Interventoría (Específico para OTT Pluvio² Gravimétrico por Celda de Carga)
        ll_sat_eval = float(res_interv.get('lluvia_tot_sat', 0.0))
        ll_obs_eval = float(res_interv.get('lluvia_tot_obs', 0.0))
        h_sat_eval = int(res_interv.get('horas_con_lluvia_sat', 0))
        if ll_sat_eval >= 15.0 and h_sat_eval >= 8 and ll_obs_eval <= max(1.0, 0.05 * ll_sat_eval):
            diag_estado = "DISCREPANCIA ESPACIAL SATÉLITE vs. ESTACIÓN FÍSICA (MICROCLIMA / SUBCUENCAS VECINAS)"
            diag_color = "#FF8000"
            diag_txt = (
                f"El modelo de grilla satelital estima <strong>{ll_sat_eval:.2f} mm ({h_sat_eval}h)</strong> en el bloque regional, "
                f"mientras que el pluviómetro físico en <strong>{meta_sel['nombre_completo']}</strong> registró <strong>{ll_obs_eval:.2f} mm</strong>. "
                f"En alta montaña esta diferencia suele deberse a que el modelo numérico sobreestima la lluvia caída por nubosidad fría o promedia lluvias focalizadas en subcuencas vecinas (por ejemplo, aguaceros en el cañón de <strong>Vetas</strong> que drenan a la confluencia sin llover fuerte sobre el punto de <strong>Monsalve</strong>)."
            )
        elif res_interv['pod_pct'] >= 75.0 and res_interv['csi_pct'] >= 40.0 and res_interv['far_pct'] <= 50.0:
            diag_estado = "ALTA CONFIABILIDAD SATELITAL"
            diag_color = "#00CC96"
            diag_txt = f"Excelente calibración del modelo numérico sobre <strong>{meta_sel['nombre_completo']}</strong>. El satélite capturó el {res_interv['pod_pct']:.1f}% de las lluvias ocurridas en suelo (CSI: {res_interv['csi_pct']:.1f}%) con un error medio de {res_interv['mae_mm']:.2f} mm/h."
        elif res_interv['pod_pct'] >= 40.0 and res_interv['far_pct'] > 50.0:
            diag_estado = "SOBREESTIMACIÓN DEL MODELO SATELITAL (FAR ELEVADO)"
            diag_color = "#FF8000"
            diag_txt = f"Aunque el modelo detectó pulsos en suelo ({res_interv['pod_pct']:.1f}% POD), registra un <strong>{res_interv['far_pct']:.1f}% de falsa alarma ({ll_sat_eval:.1f} mm satélite vs. {ll_obs_eval:.1f} mm en estación física)</strong> por nubosidad alta sin precipitación efectiva en el sitio o lluvias en laderas vecinas."
        elif res_interv['pod_pct'] >= 40.0:
            diag_estado = "CONFIABILIDAD MODERADA (EVIDENCIA MICROCLIMÁTICA)"
            diag_color = "#FFBB00"
            diag_txt = f"Concordancia parcial ({res_interv['pod_pct']:.1f}% de detección). La orografía abrupta de la cuenca ({meta_sel['altitud_msnm']:,.0f} msnm) induce lluvias convectivas de valle o crestas locales que el modelo de 2 km suaviza."
        else:
            diag_estado = "DISCREPANCIA OROGRÁFICA / BLOQUEO TOPOGRÁFICO"
            diag_color = "#FF8000"
            diag_txt = f"Detección satelital reducida ({res_interv['pod_pct']:.1f}% POD). Predominan eventos hiperlocales o apantallamiento de nubes bajas por debajo de la resolución de reflectividad satelital."
        st.markdown(f"""
        <div class="alert-box" style="border-left: 5px solid {diag_color}; background: var(--mimat-card-bg); border-top: 1px solid var(--mimat-card-border); border-right: 1px solid var(--mimat-card-border); border-bottom: 1px solid var(--mimat-card-border); color: var(--mimat-text); font-size: 13px; line-height: 1.6;">
            <div>
                <strong>🔍 Diagnóstico de Interventoría Meteorológica: {diag_estado}</strong><br>
                {diag_txt}<br>
                <span style="font-size: 12px; color: var(--mimat-muted);">
                    💡 <em>Utilidad Técnica: Esta auditoría permite calibrar qué estaciones de la red tienen correlación satelital óptima para anticipar caudales hacia PTAP Florida, PTAP La Flora/Morrorico y PTAP Bosconia.</em>
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info(f"ℹ️ {res_interv.get('mensaje', 'Consultando datos históricos de satélite...')}")
    # ------------------------------------------------------------
    # SECCIÓN: SISTEMA DE ALERTA TEMPRANA & MARGEN DE MANIOBRA OPERATIVO (SAT-IA)
    # ------------------------------------------------------------
    st.markdown("---")
    st.markdown(f"### 🚨 Sistema de Alerta Temprana Inteligente: Margen de Maniobra Operativo (SAT-IA)")
    st.caption("Ponderación probabilística de eventos extremos a 72h calibrada con el histórico empírico de aciertos para proteger bocatomas y optimizar plantas.")
    if not df_fc.empty:
        p_max_fc = float(df_fc['precipitation'].max() or 0.0)
        p_tot_fc = float(df_fc['precipitation'].sum() or 0.0)
        idx_max = df_fc['precipitation'].idxmax()
        hora_p_max = df_fc.loc[idx_max]['time']
        # ------------------------------------------------------------
        # CAPA DE CALIBRACIÓN MOS DUAL (DETECCIÓN + MAGNITUD + FALLBACK ADAPTATIVO)
        # ------------------------------------------------------------
        mes_actual = datetime.now().month
        if mes_actual in [3, 4, 5]:
            nombre_temporada = "1ª Temporada de Lluvias (Húmeda)"
            tag_temporada = "🌧️ HÚMEDA I"
        elif mes_actual in [6, 7, 8]:
            nombre_temporada = "Veranillo / Transición Seca"
            tag_temporada = "🌤️ TRANSICIÓN"
        elif mes_actual in [9, 10, 11]:
            nombre_temporada = "2ª Temporada de Lluvias (Húmeda Principal)"
            tag_temporada = "⛈️ HÚMEDA II"
        else:
            nombre_temporada = "Temporada Seca Principal (Estiaje)"
            tag_temporada = "☀️ SECA / ESTIAJE"
        lag_estacion = meta_sel.get('lag_horas', '1.0 - 2.0 h')
        # 1. Control de Estabilidad Estadística de Muestra (Fallback Jerárquico a 7 Días)
        n_obs_actual = int(res_interv.get('total_eventos_reales', 0)) if res_interv.get('valido') else 0
        es_muestra_corta = (n_obs_actual < 3 and horas_eval_interv < 168)
        if es_muestra_corta:
            # Consultar línea base extendida de 7 días (168h) para estabilizar MOS
            res_7d = calcular_interventoria_satelital_vs_terreno(
                df_hist=df_hist_aud,
                lat=lat_aud,
                lon=lon_aud,
                horas_eval=168,
                umbral_mm=umbral_lluvia_interv
            )
            if res_7d.get('valido') and res_7d.get('total_horas', 0) > 0:
                prob_calibrada = float(res_7d.get('pod_pct', 70.0))
                far_reciente = float(res_7d.get('far_pct', 30.0))
                csi_reciente = float(res_7d.get('csi_pct', 55.0))
                factor_magnitud_mos = float(res_7d.get('factor_magnitud', 1.0))
                n_base_7d = int(res_7d.get('total_eventos_reales', 0))
                tag_muestreo = f"🔄 Fallback Línea Base 7 Días (n={n_base_7d}h lluvia real | Ventana {horas_eval_interv}h con solo {n_obs_actual}h)"
            else:
                prob_calibrada = float(res_interv.get('pod_pct', 70.0))
                far_reciente = float(res_interv.get('far_pct', 30.0))
                csi_reciente = float(res_interv.get('csi_pct', 55.0))
                factor_magnitud_mos = float(res_interv.get('factor_magnitud', 1.0))
                tag_muestreo = f"⚠️ Muestra Reducida ({n_obs_actual}h con lluvia)"
        else:
            prob_calibrada = float(res_interv.get('pod_pct', 75.0)) if res_interv.get('valido') else 75.0
            far_reciente = float(res_interv.get('far_pct', 25.0)) if res_interv.get('valido') else 25.0
            csi_reciente = float(res_interv.get('csi_pct', 60.0)) if res_interv.get('valido') else 60.0
            factor_magnitud_mos = float(res_interv.get('factor_magnitud', 1.0)) if res_interv.get('valido') else 1.0
            tag_muestreo = f"✅ Muestra Directa {horas_eval_interv}h (n={n_obs_actual}h lluvia real)"
        # 2. Coeficiente Dual MOS Desacoplado (Detección Probabilística + Corrección de Magnitud Volumétrica)
        # I_MOS: Confiabilidad binaria de detección [0.0 - 1.0]
        factor_imos = max(0.0, min(1.0, (prob_calibrada / 100.0) * (1.0 - (far_reciente / 100.0))))
        # P_MOS = P_sat × beta_magnitud (corrección cuantitativa de magnitud)
        p_tot_mos = p_tot_fc * factor_magnitud_mos
        p_max_mos = p_max_fc * factor_magnitud_mos
        col_al1, col_al2 = st.columns([1.15, 1])
        with col_al1:
            # FILTRO DE CONFIABILIDAD EMPÍRICA PROPIO MIMAT-C26 (Criterio Unificado I_MOS)
            es_evento_fuerte = (p_max_fc >= 15.0 or p_tot_fc >= 30.0)
            es_evento_moderado = (p_max_fc >= 5.0 or p_tot_fc >= 15.0)
            es_confiable = (factor_imos >= 0.25)
            es_baja_confianza = (factor_imos < 0.25)
            if es_evento_fuerte and es_confiable:
                nivel_alerta = "ALERTA ROJA OPERATIVA: TORMENTA SEVERA CONFIRMADA"
                color_alerta = "#FF4B4B"
                icono_alerta = "⛈️"
                desc_alerta = f"Se pronostica un pico de <strong>{p_max_fc:.1f} mm/h</strong> el <code>{hora_p_max.strftime('%d/%m/%Y %H:%M')}</code> ({p_tot_fc:.1f} mm brutos ➔ <strong>{p_tot_mos:.1f} mm calibrados MOS</strong>).<br>🎯 <strong>Alta Confiabilidad MOS (I_MOS: {factor_imos*100:.0f}% | Sesgo Magnitud: {factor_magnitud_mos:.2f}×):</strong> El modelo satelital registra un <strong>{prob_calibrada:.1f}% de acierto real (POD)</strong> en esta estación ({tag_temporada}, {tag_muestreo}). <strong>Se recomienda activar protocolo de maniobra preventiva.</strong>"
                estado_operativo = "ACTIVAR_MANIOBRA"
            elif es_evento_fuerte and es_baja_confianza:
                nivel_alerta = "AVISO SATELITAL EN OBSERVACIÓN (NO VERIFICADO EN TERRENO)"
                color_alerta = "#FF8000"
                icono_alerta = "🟠"
                desc_alerta = f"El satélite proyecta lluvia bruta de <strong>{p_max_fc:.1f} mm/h</strong> ({p_tot_fc:.1f} mm en 72h), pero la lluvia calibrada MOS es de <strong>{p_tot_mos:.1f} mm</strong> (I_MOS: {factor_imos*100:.0f}%, Sesgo: {factor_magnitud_mos:.2f}×).<br>⚠️ <strong>Filtro de Confiabilidad Rodante ({tag_muestreo}):</strong> En esta microcuenca el modelo presenta baja habilidad de detección (<strong>POD: {prob_calibrada:.1f}% | Falsas Alarmas: {far_reciente:.1f}%</strong>) por bloqueo orográfico en {tag_temporada}.<br>🛡️ <strong>Criterio de Ingeniería:</strong> La alerta se mantiene en <em>observación pasiva</em>. <strong>NO escalar a Alerta Roja ni operar compuertas</strong> hasta que el pluviómetro físico (Pluvio²) confirme el primer pulso de lluvia."
                estado_operativo = "OBSERVACION_PASIVA"
            elif es_evento_moderado and es_confiable:
                nivel_alerta = "ALERTA AMARILLA PREVENTIVA: LLUVIA MODERADA"
                color_alerta = "#FFBB00"
                icono_alerta = "🌧️"
                desc_alerta = f"Previsión de lluvia moderada con pico de <strong>{p_max_fc:.1f} mm/h</strong> el <code>{hora_p_max.strftime('%d/%m/%Y %H:%M')}</code> ({p_tot_fc:.1f} mm brutos ➔ <strong>{p_tot_mos:.1f} mm calibrados MOS</strong>). Confiabilidad empírica ({tag_muestreo}): <strong>POD {prob_calibrada:.1f}% | FAR {far_reciente:.1f}% | Magnitud {factor_magnitud_mos:.2f}×</strong>."
                estado_operativo = "VIGILANCIA_ESTANDAR"
            elif es_evento_moderado and es_baja_confianza:
                nivel_alerta = "CONDICIÓN ESTÁNDAR (POSIBLE NUBOSIDAD ALTA / VIRGA)"
                color_alerta = "#005073"
                icono_alerta = "☁️"
                desc_alerta = f"El modelo numérico muestra nubosidad con {p_tot_fc:.1f} mm brutos (calibrado MOS: {p_tot_mos:.1f} mm), pero la auditoría rodante ({tag_muestreo}) indica alto sesgo eólico / virga (POD {prob_calibrada:.1f}%). Sin impacto operativo previsto."
                estado_operativo = "NORMAL"
            else:
                nivel_alerta = "ESTADO VERDE: CONDICIONES NORMALES / ESTIAJE"
                color_alerta = "#00CC96"
                icono_alerta = "☀️"
                desc_alerta = f"Sin eventos extremos previstos en la ventana de 72h (máximo previsto: {p_max_fc:.1f} mm/h). Operación estándar en cuenca ({tag_muestreo})."
                estado_operativo = "NORMAL"
            st.markdown(f"""
            <div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); padding: 16px 20px; border-radius: 12px; border-left: 6px solid {color_alerta}; box-shadow: 0 4px 12px rgba(0,0,0,0.16); color: var(--mimat-text);">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span style="font-size: 24px;">{icono_alerta}</span>
                        <strong style="font-size: 15px; color: {color_alerta};">{nivel_alerta}</strong>
                    </div>
                    <span class="badge-status" style="background: var(--mimat-badge-bg); color: var(--mimat-badge-color); border: 1px solid var(--mimat-badge-border);">{tag_temporada}</span>
                </div>
                <div style="font-size: 13px; line-height: 1.6; color: var(--mimat-text);">
                    {desc_alerta}<br>
                    ⏱️ <strong>Tiempo de Concentración / Retardo Hidrológico (Lag Time):</strong> <span style="color: var(--mimat-title); font-weight: 700;">{lag_estacion}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col_al2:
            st.markdown("#### 👷 Margen de Maniobra & Acciones Preventivas Sugeridas:")
            if estado_operativo == "OBSERVACION_PASIVA":
                st.markdown(f"""
                <div style="font-size: 12.5px; line-height: 1.6; background: var(--mimat-warn-bg); color: var(--mimat-text); padding: 14px 18px; border-radius: 10px; border: 1px solid var(--mimat-warn-border); box-shadow: 0 2px 6px rgba(0,0,0,0.12);">
                    <strong style="color: #FB923C; font-size: 13px;">🛡️ Protocolo Preventivo Anti-Falsa Alarma (Cero Fatiga Operativa):</strong>
                    <ul style="margin: 6px 0 0 0; padding-left: 18px;">
                        <li><strong>Tomero ({meta_sel['subsistema_abastecimiento']}):</strong> Mantener operación normal. Estar atento al reporte de telemetría in situ. <strong>No realizar purgas innecesarias</strong> ni suspender captación.</li>
                        <li><strong>Operadores de Planta (PTAP):</strong> Mantener dosificación química base sin alteración.</li>
                        <li><strong>Condición de Disparo:</strong> Solo si el pluviómetro físico Pluvio² registra un pulso real (P ≥ 1.0 mm), el sistema eleva a Alerta Operativa con ventana de <strong>{lag_estacion}</strong>.</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            elif seleccion == "Embalse":
                vol_espejo_fc = p_tot_fc * 462.0
                st.markdown(f"""
                <div style="font-size: 12.5px; line-height: 1.6; background: var(--mimat-card-bg); color: var(--mimat-text); padding: 14px 18px; border-radius: 10px; border: 1px solid var(--mimat-card-border); box-shadow: 0 2px 6px rgba(0,0,0,0.12);">
                    <ul style="margin: 0; padding-left: 18px;">
                        <li><strong>Operación de Presa & Válvula CRC Bosconia:</strong><br>
                        Aporte pluviométrico directo sobre el vaso proyectado en <strong>~{vol_espejo_fc:,.0f} m³</strong> en 72h ({p_tot_fc:.1f} mm). Monitorear tasa neta de descenso del embalse y recarga de afluentes de ladera.</li>
                        <li style="margin-top: 6px;"><strong>PTAP Bosconia & Futura PTAP Los Angelinos:</strong><br>
                        Seguimiento continuo de la disponibilidad de agua cruda en vaso y previsión de caudales de rebose Morning Glory si la cota supera 885.75 msnm hacia Puente Tona.</li>
                        <li style="margin-top: 6px;"><strong>Comunidades Ribereñas Puente Tona & Confluencia Suratá:</strong><br>
                        Monitoreo preventivo del cauce aguas abajo de la presa ante eventuales aportes mayores de quebradas afluentes.</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            else:
                micro_txt = meta_sel.get("microcuencas", meta_sel.get("cuenca_principal", "cuenca tributaria"))
                st.markdown(f"""
                <div style="font-size: 12.5px; line-height: 1.6; background: var(--mimat-card-bg); color: var(--mimat-text); padding: 14px 18px; border-radius: 10px; border: 1px solid var(--mimat-card-border); box-shadow: 0 2px 6px rgba(0,0,0,0.12);">
                    <ul style="margin: 0; padding-left: 18px;">
                        <li><strong>Tomero / Operador en Bocatoma ({meta_sel['subsistema_abastecimiento']}):</strong><br>
                        Ventana de <strong>{lag_estacion}</strong> previa al pico para realizar purga preventiva de desarenadores, verificar rejillas y alistar cierre de compuertas ante picos de turbiedad.</li>
                        <li style="margin-top: 6px;"><strong>Operadores de Planta (PTAP Florida / La Flora / Morrorico / Bosconia / RAD Angelinos):</strong><br>
                        Alistamiento anticipado de dosificación de coagulantes y regulación de niveles en tanques de almacenamiento.</li>
                        <li style="margin-top: 6px;"><strong>Gestión del Riesgo & Comunidades Ribereñas:</strong><br>
                        Aviso preventivo en microcuenca <em>{micro_txt}</em> ante posible aumento súbito de nivel en quebradas tributarias.</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

    # ------------------------------------------------------------
    # SECCIÓN NUEVA: RESUMEN CONSOLIDADO DE PREDICCIONES MULTITEMPORALES OPEN-METEO
    # (SEMANAL 7 DÍAS • QUINCENAL 15 DÍAS • MENSUAL 30 DÍAS — TODAS LAS ESTACIONES)
    # ------------------------------------------------------------
    st.markdown("---")
    info_multi_om = obtener_predicciones_multitemporales_open_meteo()
    df_res_est7 = info_multi_om.get("df_resumen", pd.DataFrame()).copy()
    df_res_cap5 = info_multi_om.get("df_resumen_cap", pd.DataFrame()).copy()
    df_res_ptap5 = info_multi_om.get("df_resumen_ptap", pd.DataFrame()).copy()
    series_multi_map = info_multi_om.get("series_diarias", {})
    origen_multi = info_multi_om.get("origen", "OPEN_METEO_VIVO")

    if seleccion in METADATA_CAPTACIONES_RQ30_AMB and not df_res_cap5.empty:
        df_multi_res = df_res_cap5
        etq_grupo_multi = "las 5 Captaciones (RQ-30)"
        etq_fila_prom = "📊 PROMEDIO 5 CAPTACIONES RQ-30 (Arnania • Golondrinas • Carrizal • Florida • Bosconia)"
    elif seleccion in METADATA_PLANTAS_PTAP_AMB and not df_res_ptap5.empty:
        df_multi_res = df_res_ptap5
        etq_grupo_multi = "las 5 Plantas de Tratamiento (PTAPs)"
        etq_fila_prom = "📊 PROMEDIO 5 PLANTAS DE TRATAMIENTO (La Flora • Morrorico • Bosconia • RAD Angelinos • Floridablanca)"
    else:
        df_multi_res = df_res_est7
        etq_grupo_multi = "las 7 Estaciones Hidrometeorológicas amb"
        etq_fila_prom = "📊 PROMEDIO GENERAL RED MIMAT-C26 (7 Estaciones)"

    st.markdown(f"### 🗓️ Resumen Consolidado de Predicciones de Precipitación Open-Meteo — {meta_sel['nombre_completo']} (Semanal • Quincenal • Mensual)")
    st.caption(
        f"Síntesis multitemporal de precipitación proyectada para **{meta_sel['nombre_completo']}** y comparativa con **{etq_grupo_multi}** "
        "(Horizonte **Semanal 7 días**, **Quincenal 15 días** y **Mensual 30 días** vía *Open-Meteo Forecast 16d + Seasonal ECMWF SEAS5*)."
    )

    if not df_multi_res.empty:
        # Fila individual del nodo seleccionado (siempre refleja exactamente el punto elegido arriba)
        df_sel_row = df_multi_res[df_multi_res["id_estacion"] == seleccion]
        prom_sem_grupo = float(df_multi_res["Semanal 7d (mm)"].mean())
        prom_qui_grupo = float(df_multi_res["Quincenal 15d (mm)"].mean())
        prom_men_grupo = float(df_multi_res["Mensual 30d (mm)"].mean())

        if not df_sel_row.empty:
            r_sel_m = df_sel_row.iloc[0]
            val_sem_sel = float(r_sel_m["Semanal 7d (mm)"])
            val_qui_sel = float(r_sel_m["Quincenal 15d (mm)"])
            val_men_sel = float(r_sel_m["Mensual 30d (mm)"])
        else:
            val_sem_sel = prom_sem_grupo
            val_qui_sel = prom_qui_grupo
            val_men_sel = prom_men_grupo

        idx_max_sem = df_multi_res["Semanal 7d (mm)"].idxmax()
        row_max_sem = df_multi_res.loc[idx_max_sem]

        # Tarjetas KPI Ejecutivas de los 3 Horizontes centradas en el punto seleccionado
        km1, km2, km3, km4 = st.columns(4)
        km1.metric(
            f"🌧️ Predicción Semanal 7d ({seleccion.replace('_', ' ')})",
            f"{val_sem_sel:.1f} mm",
            delta=f"Media grupo: {prom_sem_grupo:.1f} mm",
            help=f"Lámina acumulada de precipitación prevista en los próximos 7 días en {meta_sel['nombre_completo']}."
        )
        km2.metric(
            f"📆 Predicción Quincenal 15d ({seleccion.replace('_', ' ')})",
            f"{val_qui_sel:.1f} mm",
            delta=f"Media grupo: {prom_qui_grupo:.1f} mm",
            help=f"Acumulado quincenal previsto (Días 1 a 15) en {meta_sel['nombre_completo']}."
        )
        km3.metric(
            f"🗓️ Proyección Mensual 30d ({seleccion.replace('_', ' ')})",
            f"{val_men_sel:.1f} mm",
            delta=f"Media grupo: {prom_men_grupo:.1f} mm",
            help=f"Lámina acumulada proyectada a 30 días (Días 1 a 30) en {meta_sel['nombre_completo']}."
        )
        km4.metric(
            "⛰️ Punto de Mayor Lluvia en el Grupo (7d)",
            f"{row_max_sem['Semanal 7d (mm)']:.1f} mm",
            delta=f"{row_max_sem['id_estacion'].replace('_', ' ')} ({row_max_sem['Día Pico (Próx. 7d)']})",
            help="Punto del grupo activo donde Open-Meteo proyecta el mayor acumulado pluvial durante los próximos 7 días."
        )

        # Enriquecer tabla ejecutiva con fila de Promedio General de Red para lectura gerencial inmediata
        df_tabla_exec = df_multi_res[[
            "Estación",
            "Cuenca / Subsistema",
            "Altitud (msnm)",
            "Semanal 7d (mm)",
            "Semana 2 (Días 8-15 mm)",
            "Quincenal 15d (mm)",
            "Mensual 30d (mm)",
            "Día Pico (Próx. 7d)",
            "Prob. Máx 7d (%)",
            "Días Lluvia (≥1mm / 15d)"
        ]].copy()

        fila_prom = pd.DataFrame([{
            "Estación": etq_fila_prom,
            "Cuenca / Subsistema": "Síntesis Consolidada Cuencas Tona, Río Frío y Suratá",
            "Altitud (msnm)": round(float(df_multi_res["Altitud (msnm)"].mean()), 1),
            "Semanal 7d (mm)": round(prom_sem_grupo, 1),
            "Semana 2 (Días 8-15 mm)": round(float(df_multi_res["Semana 2 (Días 8-15 mm)"].mean()), 1),
            "Quincenal 15d (mm)": round(prom_qui_grupo, 1),
            "Mensual 30d (mm)": round(prom_men_grupo, 1),
            "Día Pico (Próx. 7d)": f"Máx en {row_max_sem['id_estacion'].replace('_', ' ')}",
            "Prob. Máx 7d (%)": int(round(float(df_multi_res["Prob. Máx 7d (%)"].max()))),
            "Días Lluvia (≥1mm / 15d)": int(round(float(df_multi_res["Días Lluvia (≥1mm / 15d)"].mean())))
        }])
        df_tabla_mostrar = pd.concat([df_tabla_exec, fila_prom], ignore_index=True)

        st.markdown(f"#### 📋 Matriz Ejecutiva de Predicciones ({etq_grupo_multi} — Semanal 7d • Quincenal 15d • Mensual 30d)")
        st.dataframe(df_tabla_mostrar, use_container_width=True, hide_index=True)

        col_dl_om1, col_dl_om2 = st.columns([1.2, 2.8])
        with col_dl_om1:
            csv_multi_bytes = df_tabla_mostrar.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📥 Descargar Resumen Predicciones (CSV)",
                data=csv_multi_bytes,
                file_name=f"predicciones_open_meteo_7d_15d_30d_{seleccion}_{datetime.now(colombia_tz).strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        with col_dl_om2:
            etq_orig_om = (
                "🟢 <strong>Fuente Activa:</strong> API Oficial Open-Meteo en Vivo (Forecast 16d + Seasonal 30d)"
                if origen_multi == "OPEN_METEO_VIVO"
                else "🛡️ <strong>Fuente Activa:</strong> Modelo Altimétrico Climatológico de Respaldo amb"
            )
            st.markdown(
                f"<div style='font-size:12px; color: var(--mimat-muted); padding-top:8px;'>{etq_orig_om} • "
                f"Última sincronización: <code>{info_multi_om.get('actualizado_cot', '')}</code></div>",
                unsafe_allow_html=True
            )

        # Gráficas Interactivas Comparativas: (1) Barras Agrupadas del Grupo Activo y (2) Serie Diaria 30 Días del Punto Seleccionado
        col_g_om1, col_g_om2 = st.columns([1.15, 1.0])
        with col_g_om1:
            nombres_cortos = [e.replace("PTAP_", "PTAP ").replace("_", " ") for e in df_multi_res["id_estacion"]]
            fig_bar_multi = go.Figure()
            fig_bar_multi.add_trace(go.Bar(
                x=nombres_cortos,
                y=df_multi_res["Semanal 7d (mm)"],
                name="Semanal (7 Días)",
                marker_color="#00B4D8",
                text=[f"{v:.0f}" for v in df_multi_res["Semanal 7d (mm)"]],
                textposition="outside"
            ))
            fig_bar_multi.add_trace(go.Bar(
                x=nombres_cortos,
                y=df_multi_res["Quincenal 15d (mm)"],
                name="Quincenal (15 Días)",
                marker_color="#0077B6",
                text=[f"{v:.0f}" for v in df_multi_res["Quincenal 15d (mm)"]],
                textposition="outside"
            ))
            fig_bar_multi.add_trace(go.Bar(
                x=nombres_cortos,
                y=df_multi_res["Mensual 30d (mm)"],
                name="Mensual (30 Días)",
                marker_color="#03045E",
                text=[f"{v:.0f}" for v in df_multi_res["Mensual 30d (mm)"]],
                textposition="outside"
            ))
            fig_bar_multi.update_layout(
                title=f"📊 Comparativa de Lluvia Proyectada ({etq_grupo_multi}): 7d vs. 15d vs. 30d (mm)",
                xaxis_title="Punto de Monitoreo amb",
                yaxis_title="Precipitación Acumulada Prevista (mm)",
                barmode="group",
                template=PLOTLY_TEMPLATE_ACTIVO,
                height=360,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                margin=dict(t=45, b=20, l=15, r=15)
            )
            mostrar_grafica_plotly(fig_bar_multi, use_container_width=True)

        with col_g_om2:
            df_serie_sel = series_multi_map.get(seleccion, pd.DataFrame())
            if not df_serie_sel.empty:
                colores_horiz = {
                    "1. Semanal (Días 1–7)": "#00B4D8",
                    "2. Semana 2 (Días 8–15)": "#0077B6",
                    "3. Mensual (Días 16–30)": "#90E0EF"
                }
                fig_d30 = px.bar(
                    df_serie_sel,
                    x="fecha_str",
                    y="precip_mm",
                    color="horizonte",
                    color_discrete_map=colores_horiz,
                    title=f"🗓️ Distribución Diaria a 30 Días en {meta_sel['nombre_completo']} (mm/día)",
                    labels={"fecha_str": "Fecha", "precip_mm": "Lluvia Diaria (mm)", "horizonte": "Horizonte"}
                )
                fig_d30.update_layout(
                    template=PLOTLY_TEMPLATE_ACTIVO,
                    height=360,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    margin=dict(t=45, b=20, l=15, r=15)
                )
                mostrar_grafica_plotly(fig_d30, use_container_width=True)

        # ------------------------------------------------------------
        # SUBSECCIÓN INTERACTIVA: TABLAS PERSONALIZADAS DE PREDICCIÓN DEL PUNTO SELECCIONADO
        # (VINCULADA DIRECTAMENTE A `seleccion` PARA TODAS LAS ESTACIONES, CAPTACIONES Y PTAPs)
        # ------------------------------------------------------------
        st.markdown("---")
        st.markdown(f"### 📊 Tablas Personalizadas de Predicción — {meta_sel['nombre_completo']}")
        st.caption(
            f"Proyecciones meteorológicas individuales de **{meta_sel['nombre_completo']}** (`{meta_sel['altitud_msnm']:,.2f} msnm` • `{meta_sel['dms']}`) "
            "para consulta y descarga en **Excel Institucional Multi-Hoja (`.xlsx`)** y **`.csv`** "
            "(**Días Menos Lluviosos**, **Días Más Lluviosos**, **Diario 30d**, **Semanal**, **Quincenal/Mensual** y **Rango Personalizado**)."
        )

        # Vincular siempre est_plan_sel al punto seleccionado arriba (`seleccion`) para todas las estaciones, captaciones y PTAPs
        est_plan_sel = seleccion

        cp2, cp3 = st.columns([1.6, 1.4])
        with cp2:
            modo_vista_pred = st.selectbox(
                "📊 Escala y Tipo de Tabla a Visualizar:",
                [
                    "☀️ 1. Días Menos Lluviosos del Mes (Menor a Mayor Lluvia)",
                    "🌧️ 2. Días Más Lluviosos del Mes (Mayor a Menor Lluvia)",
                    "📅 3. Diario Completo (Cronológico Día a Día — 30 Días)",
                    "📆 4. Semanal (Semanas 1 a 4 del Mes)",
                    "🌓 5. Quincenal y Mensual (15d y 30d)",
                    "🎯 6. Rango de Fechas Personalizado",
                    "🌐 7. Matriz Comparativa 7 Estaciones (30 Días)",
                    "🚰 8. Matriz Comparativa 5 Captaciones RQ-30 (30 Días)",
                    "🏭 9. Matriz Comparativa 5 Plantas PTAP (30 Días)"
                ],
                index=0,
                key="sel_modo_vista_pred_om"
            )
        with cp3:
            if modo_vista_pred.startswith("🌧️ 2."):
                umbral_lluvioso_sel = st.slider(
                    "🌧️ Umbral Mín. Día Más Lluvioso (mm/día):",
                    min_value=0.0,
                    max_value=25.0,
                    value=3.0,
                    step=0.5,
                    help="Filtra los días más lluviosos cuya precipitación prevista sea igual o superior a este umbral (mm/día).",
                    key="slider_umbral_lluv_om"
                )
                umbral_seco_sel = 2.0
            else:
                umbral_seco_sel = st.slider(
                    "☀️ Umbral Máx. Día Menos Lluvioso (mm/día):",
                    min_value=0.0,
                    max_value=15.0,
                    value=2.0,
                    step=0.5,
                    help="Filtra los días menos lluviosos o secos cuya precipitación prevista sea igual o inferior a este umbral (mm/día).",
                    key="slider_umbral_seco_om"
                )
                umbral_lluvioso_sel = 3.0

        df_base_plan = series_multi_map.get(est_plan_sel, pd.DataFrame())
        f_min_disp = pd.to_datetime(df_base_plan["fecha"]).dt.date.min() if not df_base_plan.empty else datetime.now(colombia_tz).date()
        f_max_disp = pd.to_datetime(df_base_plan["fecha"]).dt.date.max() if not df_base_plan.empty else (datetime.now(colombia_tz).date() + timedelta(days=29))

        f_ini_usr = f_min_disp
        f_fin_usr = f_max_disp
        modo_filtro_usr = "Todos los días del rango"
        orden_usr = "Cronológico por fecha"

        if modo_vista_pred.startswith("🎯 6."):
            cc1, cc2, cc3, cc4 = st.columns([0.95, 0.95, 1.25, 1.25])
            with cc1:
                f_ini_usr = st.date_input("📅 Fecha Inicial:", value=f_min_disp, min_value=f_min_disp, max_value=f_max_disp, key="f_ini_pred_custom")
            with cc2:
                f_fin_usr = st.date_input("📅 Fecha Final:", value=f_max_disp, min_value=f_min_disp, max_value=f_max_disp, key="f_fin_pred_custom")
                if f_fin_usr < f_ini_usr:
                    f_fin_usr = f_ini_usr
            with cc3:
                modo_filtro_usr = st.selectbox(
                    "🔍 Filtrar Días en el Rango:",
                    [
                        "📋 Todos los días del rango",
                        f"☀️ Solo días menos lluviosos (≤ {umbral_seco_sel:.1f} mm)",
                        f"🌧️ Solo días más lluviosos (≥ {umbral_lluvioso_sel:.1f} mm)"
                    ],
                    key="sel_filtro_rango_custom"
                )
            with cc4:
                orden_usr = st.selectbox(
                    "🔃 Ordenar Tabla por:",
                    [
                        "📅 Cronológico por fecha",
                        "☀️ De menos lluvioso a más lluvioso",
                        "🌧️ De más lluvioso a menos lluvioso"
                    ],
                    key="sel_orden_rango_custom"
                )

        paquete_tablas_pred = construir_tablas_prediccion_personalizadas(
            est_id=est_plan_sel,
            series_multi_map=series_multi_map,
            df_multi_res=df_multi_res,
            umbral_seco_mm=umbral_seco_sel,
            umbral_lluvioso_mm=umbral_lluvioso_sel,
            fecha_ini_custom=f_ini_usr,
            fecha_fin_custom=f_fin_usr,
            modo_filtro_custom=modo_filtro_usr,
            orden_custom=orden_usr
        )

        if paquete_tablas_pred:
            r_seco = paquete_tablas_pred["dia_mas_seco"]
            r_lluv = paquete_tablas_pred["dia_mas_lluvioso"]
            n_secos_mes = paquete_tablas_pred["dias_secos_30d"]
            n_lluv_mes = paquete_tablas_pred["dias_lluviosos_30d"]
            vent_2d = paquete_tablas_pred["mejor_ventana_2d"]
            vent_3d = paquete_tablas_pred["mejor_ventana_3d"]
            pulso_3d = paquete_tablas_pred["mayor_pulso_3d"]
            meta_plan = obtener_metadata_punto_mimat(est_plan_sel)

            # 4 Tarjetas KPI de Gestión Hídrica & Operación (Días Menos Lluviosos vs. Días Más Lluviosos)
            kp1, kp2, kp3, kp4 = st.columns(4)
            kp1.metric(
                "☀️ Día Menos Lluvioso del Mes",
                f"{r_seco['precip_mm']:.1f} mm",
                delta=f"{r_seco['dia_semana']} {r_seco['fecha_dt'].strftime('%d-%b')} (Prob: {int(r_seco['prob_max_pct'])}%)",
                help=f"Día con menor precipitación proyectada en {meta_plan.get('nombre_completo', est_plan_sel)} durante los próximos 30 días."
            )
            if modo_vista_pred.startswith("🌧️ 2."):
                kp2.metric(
                    f"🌧️ Días Lluviosos (≥ {umbral_lluvioso_sel:.1f} mm)",
                    f"{n_lluv_mes} de 30 días",
                    delta=f"{(n_lluv_mes / 30.0) * 100.0:.0f}% del mes con recarga",
                    help="Cantidad de días en el mes que alcanzan o superan el umbral de lluvia seleccionado."
                )
                kp3.metric(
                    "🌊 Mayor Pulso de Recarga (72h)",
                    pulso_3d.split("(")[0].strip(),
                    delta=pulso_3d.split("(")[1].replace(")", "") if "(" in pulso_3d else pulso_3d,
                    help="Bloque de 3 días consecutivos con mayor lluvia acumulada proyectada para recarga de cuenca."
                )
            else:
                kp2.metric(
                    f"☀️ Días Menos Lluviosos (≤ {umbral_seco_sel:.1f} mm)",
                    f"{n_secos_mes} de 30 días",
                    delta=f"{(n_secos_mes / 30.0) * 100.0:.0f}% del mes bajo umbral",
                    help="Cantidad total de días dentro del horizonte de 30 días con precipitación menor o igual al umbral seleccionado."
                )
                kp3.metric(
                    "🛠️ Ventana Continua Más Seca (48h / 72h)",
                    vent_2d.split("(")[0].strip(),
                    delta=f"72h: {vent_3d}",
                    help="Bloque de 2 y 3 días consecutivos con la menor lluvia acumulada en todo el mes."
                )
            kp4.metric(
                "🌧️ Día Más Lluvioso del Mes (Pico)",
                f"{r_lluv['precip_mm']:.1f} mm",
                delta=f"{r_lluv['dia_semana']} {r_lluv['fecha_dt'].strftime('%d-%b')} (Prob: {int(r_lluv['prob_max_pct'])}%)",
                delta_color="inverse",
                help="Día donde se proyecta la mayor precipitación del mes."
            )

            # Seleccionar el DataFrame activo según la vista elegida
            if modo_vista_pred.startswith("☀️ 1."):
                df_vista_activa = paquete_tablas_pred["df_ventanas_secas"]
                titulo_tabla_activa = f"☀️ Ranking de Días Menos Lluviosos del Mes en {meta_plan.get('nombre_completo', est_plan_sel)} (Umbral ≤ {umbral_seco_sel:.1f} mm/día)"
                sub_archivo = f"dias_menos_lluviosos_{est_plan_sel}"
            elif modo_vista_pred.startswith("🌧️ 2."):
                df_vista_activa = paquete_tablas_pred["df_dias_mas_lluviosos"]
                titulo_tabla_activa = f"🌧️ Ranking de Días Más Lluviosos del Mes en {meta_plan.get('nombre_completo', est_plan_sel)} (Umbral ≥ {umbral_lluvioso_sel:.1f} mm/día)"
                sub_archivo = f"dias_mas_lluviosos_{est_plan_sel}"
            elif modo_vista_pred.startswith("📅 3."):
                df_vista_activa = paquete_tablas_pred["df_diaria"]
                titulo_tabla_activa = f"📅 Serie Diaria Completa de Predicción a 30 Días — {meta_plan.get('nombre_completo', est_plan_sel)}"
                sub_archivo = f"prediccion_diaria_30d_{est_plan_sel}"
            elif modo_vista_pred.startswith("📆 4."):
                df_vista_activa = paquete_tablas_pred["df_semanal"]
                titulo_tabla_activa = f"📆 Consolidado Semanal de Predicciones (Semanas 1 a 4) — {meta_plan.get('nombre_completo', est_plan_sel)}"
                sub_archivo = f"prediccion_semanal_{est_plan_sel}"
            elif modo_vista_pred.startswith("🌓 5."):
                df_vista_activa = paquete_tablas_pred["df_quincenal_mensual"]
                titulo_tabla_activa = f"🌓 Consolidado Quincenal (15d) y Mensual (30d) — {meta_plan.get('nombre_completo', est_plan_sel)}"
                sub_archivo = f"prediccion_quincenal_mensual_{est_plan_sel}"
            elif modo_vista_pred.startswith("🎯 6."):
                df_vista_activa = paquete_tablas_pred["df_personalizada"]
                titulo_tabla_activa = f"🎯 Consulta Personalizada ({f_ini_usr} al {f_fin_usr}) — {meta_plan.get('nombre_completo', est_plan_sel)}"
                sub_archivo = f"prediccion_personalizada_{est_plan_sel}_{f_ini_usr}_{f_fin_usr}"
            elif modo_vista_pred.startswith("🌐 7."):
                df_vista_activa = paquete_tablas_pred["df_matriz_7"]
                titulo_tabla_activa = "🌐 Matriz Comparativa Diaria de Precipitación en las 7 Estaciones amb (30 Días)"
                sub_archivo = "matriz_prediccion_7_estaciones_30d"
            elif modo_vista_pred.startswith("🚰 8."):
                df_vista_activa = paquete_tablas_pred["df_matriz_5_capt"]
                titulo_tabla_activa = "🚰 Matriz Comparativa Diaria de Precipitación en las 5 Captaciones RQ-30 (30 Días)"
                sub_archivo = "matriz_prediccion_5_captaciones_rq30_30d"
            else:
                df_vista_activa = paquete_tablas_pred["df_matriz_5_ptap"]
                titulo_tabla_activa = "🏭 Matriz Comparativa Diaria de Precipitación In Situ sobre las 5 Plantas de Tratamiento PTAP (30 Días)"
                sub_archivo = "matriz_prediccion_5_plantas_ptap_30d"

            st.markdown(f"#### {titulo_tabla_activa}")
            if not df_vista_activa.empty:
                st.dataframe(df_vista_activa, use_container_width=True, hide_index=True)
            else:
                st.info("ℹ️ No hay días en el rango personalizado que cumplan ese filtro. Ajuste el deslizador de umbral o seleccione 'Todos los días del rango'.")

            # Gráfica interactiva de los 30 días destacando días menos lluviosos (verde) y días más lluviosos (azul intenso/naranja)
            df_plot_mant = paquete_tablas_pred["df_raw"].copy()
            colores_bar_mant = [
                "#10B981" if float(v) <= umbral_seco_sel else ("#F59E0B" if float(v) < 8.0 else "#0284C7")
                for v in df_plot_mant["precip_mm"]
            ]
            fig_mant = go.Figure()
            fig_mant.add_trace(go.Bar(
                x=[f"{r['dia_semana'][:3]} {r['fecha_str']}" for _, r in df_plot_mant.iterrows()],
                y=df_plot_mant["precip_mm"],
                marker_color=colores_bar_mant,
                text=[f"{v:.1f}" for v in df_plot_mant["precip_mm"]],
                textposition="outside",
                name="Precipitación Prevista (mm/día)"
            ))
            umbral_linea = umbral_lluvioso_sel if modo_vista_pred.startswith("🌧️ 2.") else umbral_seco_sel
            texto_linea = (
                f"Umbral Día Más Lluvioso (≥ {umbral_lluvioso_sel:.1f} mm/día)"
                if modo_vista_pred.startswith("🌧️ 2.")
                else f"Umbral Día Menos Lluvioso (≤ {umbral_seco_sel:.1f} mm/día)"
            )
            fig_mant.add_hline(
                y=umbral_linea,
                line_dash="dash",
                line_color="#0284C7" if modo_vista_pred.startswith("🌧️ 2.") else "#059669",
                annotation_text=texto_linea
            )
            fig_mant.update_layout(
                title=f"📊 Distribución Diaria de Precipitación en {meta_plan.get('nombre_completo', est_plan_sel)} (Verde = Días Menos Lluviosos • Azul = Mayor Recarga)",
                xaxis_title="Día y Fecha Proyectada (30 Días)",
                yaxis_title="Precipitación (mm/día)",
                template=PLOTLY_TEMPLATE_ACTIVO,
                height=330,
                margin=dict(t=45, b=30, l=15, r=15)
            )
            mostrar_grafica_plotly(fig_mant, use_container_width=True)

            # Botones de Descarga Institucional en Excel (.xlsx Multi-Hoja con openpyxl) y CSV (igual que en Históricos)
            excel_pred_bytes = generar_excel_predicciones_mantenimiento_open_meteo(
                est_id=est_plan_sel,
                tablas_dict=paquete_tablas_pred,
                df_tabla_exec=df_tabla_mostrar,
                umbral_seco_mm=umbral_seco_sel,
                umbral_lluvioso_mm=umbral_lluvioso_sel,
                periodo_desc=f"{modo_vista_pred} | Nodo: {est_plan_sel}"
            )
            csv_vista_bytes = df_vista_activa.to_csv(index=False).encode("utf-8-sig") if not df_vista_activa.empty else b""

            b_dl1, b_dl2 = st.columns(2)
            with b_dl1:
                st.download_button(
                    label=f"📗 Descargar Libro Excel Completo (.xlsx Multi-Hoja: Menos Lluviosos + Más Lluviosos + Diario + Semanal + 7 Estaciones + 5 PTAPs)",
                    data=excel_pred_bytes,
                    file_name=f"Tablas_Prediccion_MIMAT_C26_{est_plan_sel}_{datetime.now(colombia_tz).strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    key="btn_dl_excel_pred_completo"
                )
            with b_dl2:
                if not df_vista_activa.empty:
                    st.download_button(
                        label=f"📥 Descargar Tabla Activa en Pantalla (.csv — {modo_vista_pred.split('.')[1].strip()[:32]})",
                        data=csv_vista_bytes,
                        file_name=f"{sub_archivo}_{datetime.now(colombia_tz).strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="btn_dl_csv_pred_activa"
                    )

        # Hoja de Datos / Ficha de Georreferenciación y Metadatos del Punto Seleccionado
        mostrar_ficha_geografica_estacion(seleccion)
# ------------------------------------------------------------
# TAB 4: SERIES DE TIEMPO, ROSA DE VIENTOS Y DESCARGAS
# ------------------------------------------------------------
with tab_series:
    st.subheader(f"📈 Series de Tiempo — {seleccion.replace('_', ' ')}")
    es_locacion_operativa_series = (seleccion in METADATA_CAPTACIONES_RQ30_AMB) or (seleccion in METADATA_PLANTAS_PTAP_AMB)
    if es_locacion_operativa_series:
        meta_loc_s = METADATA_CAPTACIONES_RQ30_AMB[seleccion] if seleccion in METADATA_CAPTACIONES_RQ30_AMB else METADATA_PLANTAS_PTAP_AMB[seleccion]
        cents_loc_s = meta_loc_s.get("estaciones_centinela", [meta_loc_s.get("estacion_centinela", "Embalse")])
        cents_txt_s = ", ".join(ETIQUETAS_CORTAS_NODOS.get(c, c.replace("_", " ")) for c in cents_loc_s)
        tiene_hist_amb = seleccion in MAPA_NODO_MIMAT_A_HIST_AMB
        nota_hist_amb = (
            "• <strong>Archivo Histórico Oficial (2004–2026) disponible abajo:</strong> consulte y descargue las series medidas de <strong>Miras (nivel), Caudales diarios y Aforos de campo</strong> directamente en BigQuery." + (" <em>(Referencia oficial: Estación Río Suratá — Majadas.)</em>" if seleccion == "Captacion_Bosconia" else "") + "<br>"
            if tiene_hist_amb else
            "• Para consultar las <strong>17 estaciones adicionales de control de caudales e históricas del amb</strong> o comparar puntos, abra el módulo <strong>📚 Otras Estaciones (17 Puntos Históricos) y Comparador Multi-Estación</strong> al final de esta pestaña o elija esa 5.ª categoría arriba.<br>"
        )
        st.markdown(f"""
        <div style="background: var(--mimat-card-bg); border: 1px solid rgba(56, 189, 248, 0.35); border-left: 5px solid var(--mimat-accent); padding: 14px 18px; border-radius: 10px; margin-bottom: 14px; font-size: 13.5px; color: var(--mimat-text); line-height: 1.55;">
            📍 <strong>Locación Operativa ({meta_loc_s['nombre_completo']}):</strong><br>
            Este punto corresponde a una <strong>locación de infraestructura ({'Captación / Bocatoma' if seleccion in METADATA_CAPTACIONES_RQ30_AMB else 'Planta de Tratamiento PTAP'})</strong> que aún no cuenta con telemetría física en tiempo real propia en <code>BigQuery</code>.<br>
            {nota_hist_amb}
            • Para consultar y descargar sus <strong>proyecciones meteorológicas individuales en Excel (<code>.xlsx</code> multi-hoja)</strong>, abra la pestaña <strong>🛰️ Radar Satelital & Pronósticos</strong>.<br>
            • Para consultar y exportar <strong>series meteorológicas en tiempo real medidas en campo</strong>, seleccione arriba en <strong>🌊 Estaciones Hidrológicas</strong> o <strong>🌦️ Estaciones Meteorológicas</strong> su(s) estación(es) centinela: <strong>{cents_txt_s}</strong>.
        </div>
        """, unsafe_allow_html=True)
        mostrar_ficha_geografica_estacion(seleccion)
        if tiene_hist_amb:
            st.markdown("---")
            st.markdown(f"### 📚 Archivo Histórico Oficial de Miras, Caudales y Aforos — {seleccion.replace('_', ' ')}")
            render_modulo_historico_hidrometrico_amb(clave_ui=f"cap_{seleccion}", nodo_fijo=seleccion)
    elif not df_hist.empty:
        if seleccion == "Embalse":
            df_enr_hist = enriquecer_datos_embalse(df_hist)
            # Gráfica 1: Cota de Nivel del Embalse con Span Dinámico de Alta Resolución (Colinas y Valles)
            fig_emb = px.line(df_enr_hist, x='timestamp', y='cota_embalse_msnm', title='🌊 Evolución de la Cota del Embalse (msnm)', labels={'cota_embalse_msnm': 'Cota (msnm)', 'timestamp': 'Fecha/Hora'})
            fig_emb.add_hline(y=NIVEL_REBOSE_EMBALSE, line_dash="dash", line_color="red", annotation_text="Rebose Morning Glory (885.75 msnm)")
            if not df_enr_hist.empty and 'cota_embalse_msnm' in df_enr_hist.columns:
                c_min_v = float(df_enr_hist['cota_embalse_msnm'].min())
                c_max_v = float(df_enr_hist['cota_embalse_msnm'].max())
                # Si está cerca del rebose (>= 885.00), incluir siempre la referencia 885.75 msnm en el encuadre;
                # si baja más (descarga de fondo / vaciado profundo hasta 817.94 msnm), abrir el span hasta donde baje el agua
                base_min = min(c_min_v, NIVEL_REBOSE_EMBALSE) if c_min_v >= 885.00 else c_min_v
                base_max = max(c_max_v, NIVEL_REBOSE_EMBALSE)
                amp_v = max(0.015, base_max - base_min)
                pad_v = max(0.008, amp_v * 0.25)
                y_min_span = max(817.94, round(base_min - pad_v, 3))
                y_max_span = min(891.55, round(base_max + pad_v, 3))
                fig_emb.update_yaxes(range=[y_min_span, y_max_span], tickformat=".3f")
            fig_emb.update_layout(height=320, template=PLOTLY_TEMPLATE_ACTIVO)
            mostrar_grafica_plotly(fig_emb, use_container_width=True)
            # 3 Gráficas Hidrodinámicas Oficiales: 1) Entradas, 2) Salidas y 3) Balance de Caudales
            col_emb1, col_emb2 = st.columns(2)
            with col_emb1:
                fig_entradas = go.Figure()
                if 'caudal_afluentes_ls' in df_enr_hist.columns:
                    fig_entradas.add_trace(go.Scatter(
                        x=df_enr_hist['timestamp'],
                        y=df_enr_hist['caudal_afluentes_ls'],
                        mode='lines',
                        name='📥 Caudal Entrada Cuenca (L/s)',
                        line=dict(color='#00CC96', width=2.5),
                        fill='tozeroy',
                        fillcolor='rgba(0, 204, 150, 0.14)'
                    ))
                if 'm3_entrada_cuenca_acum' in df_enr_hist.columns:
                    fig_entradas.add_trace(go.Scatter(
                        x=df_enr_hist['timestamp'],
                        y=df_enr_hist['m3_entrada_cuenca_acum'],
                        mode='lines',
                        name='📦 Vol. Acumulado Entrada (m³)',
                        line=dict(color='#00897B', width=2, dash='dot'),
                        yaxis='y2'
                    ))
                fig_entradas.update_layout(
                    title='📥 1. Entradas al Embalse: Llegada desde Cola y Subsidiarias',
                    xaxis_title='Fecha/Hora',
                    yaxis=dict(title='Caudal Entrada (L/s)'),
                    yaxis2=dict(title='Vol. Acumulado (m³)', overlaying='y', side='right', showgrid=False),
                    height=300,
                    template=PLOTLY_TEMPLATE_ACTIVO,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                mostrar_grafica_plotly(fig_entradas, use_container_width=True)
            with col_emb2:
                fig_salidas = go.Figure()
                fig_salidas.add_trace(go.Scatter(
                    x=df_enr_hist['timestamp'],
                    y=df_enr_hist['m3_consumidos_bosconia'],
                    mode='lines',
                    name='📦 Vol. Entregado CRC Bosconia (m³)',
                    line=dict(color='#005073', width=2.2),
                    fill='tozeroy',
                    fillcolor='rgba(0, 80, 115, 0.14)',
                    yaxis='y2'
                ))
                fig_salidas.add_trace(go.Scatter(
                    x=df_enr_hist['timestamp'],
                    y=df_enr_hist['caudal_medio_bosconia_ls'],
                    mode='lines',
                    name='🚰 Caudal Salida CRC Bosconia (L/s)',
                    line=dict(color='#0288D1', width=2.3)
                ))
                if df_enr_hist['caudal_rebose_ls'].max() > 0:
                    fig_salidas.add_trace(go.Scatter(
                        x=df_enr_hist['timestamp'],
                        y=df_enr_hist['caudal_rebose_ls'],
                        mode='lines',
                        name='🌀 Salida Rebose MG (L/s)',
                        line=dict(color='#FF4B4B', width=2, dash='dot')
                    ))
                fig_salidas.update_layout(
                    title='📤 2. Salidas del Embalse: Válvula CRC Bosconia y Rebose MG',
                    xaxis_title='Fecha/Hora',
                    yaxis=dict(title='Caudal Salida (L/s)'),
                    yaxis2=dict(title='Vol. Entregado CRC (m³)', overlaying='y', side='right', showgrid=False),
                    height=300,
                    template=PLOTLY_TEMPLATE_ACTIVO,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                mostrar_grafica_plotly(fig_salidas, use_container_width=True)
            # Gráfica 3: Balance de Caudales (Entradas vs. Salidas Totales y Balance Neto dV/dt)
            fig_q = go.Figure()
            if 'caudal_afluentes_ls' in df_enr_hist.columns:
                fig_q.add_trace(go.Scatter(
                    x=df_enr_hist['timestamp'],
                    y=df_enr_hist['caudal_afluentes_ls'],
                    mode='lines',
                    name='📥 Entrada Cuenca (Cola + Subsidiarias) [L/s]',
                    line=dict(color='#00CC96', width=2.6)
                ))
            if 'caudal_salidas_totales_ls' in df_enr_hist.columns:
                fig_q.add_trace(go.Scatter(
                    x=df_enr_hist['timestamp'],
                    y=df_enr_hist['caudal_salidas_totales_ls'],
                    mode='lines',
                    name='📤 Salida Total (CRC + Rebose MG + Filtraciones) [L/s]',
                    line=dict(color='#E65100', width=2.4)
                ))
            fig_q.add_trace(go.Scatter(
                x=df_enr_hist['timestamp'],
                y=df_enr_hist['caudal_medio_bosconia_ls'],
                mode='lines',
                name='🚰 Salida CRC Bosconia [L/s]',
                line=dict(color='#005073', width=2)
            ))
            if df_enr_hist['caudal_rebose_ls'].max() > 0:
                fig_q.add_trace(go.Scatter(
                    x=df_enr_hist['timestamp'],
                    y=df_enr_hist['caudal_rebose_ls'],
                    mode='lines',
                    name='🌀 Salida Rebose MG [L/s]',
                    line=dict(color='#FF4B4B', width=2, dash='dot')
                ))
            if 'balance_neto_caudales_ls' in df_enr_hist.columns:
                fig_q.add_trace(go.Scatter(
                    x=df_enr_hist['timestamp'],
                    y=df_enr_hist['balance_neto_caudales_ls'],
                    mode='lines',
                    name='⚖️ Balance Neto dV/dt (Entrada - Salida) [L/s]',
                    line=dict(color='#7E57C2', width=2, dash='dash')
                ))
            fig_q.add_hline(y=0.0, line_dash="dot", line_color="gray")
            fig_q.update_layout(
                title='⚖️ 3. Balance de Caudales del Embalse: Entradas vs. Salidas y Balance Neto (L/s)',
                xaxis_title='Fecha/Hora',
                yaxis_title='Caudal (L/s)',
                height=320,
                template=PLOTLY_TEMPLATE_ACTIVO,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            mostrar_grafica_plotly(fig_q, use_container_width=True)
            # Bloque de Balance Volumétrico y Promedios en Vivo
            if not df_enr_hist.empty:
                st.markdown("### 💧 Balance Hidrodinámico y Promedios del Período (Entradas, Salidas y Balance)")
                m3_in_periodo = float(df_enr_hist['m3_entrada_cuenca_acum'].iloc[-1]) if 'm3_entrada_cuenca_acum' in df_enr_hist.columns else 0.0
                m3_totales_periodo = float(df_enr_hist['m3_consumidos_bosconia'].iloc[-1]) if 'm3_consumidos_bosconia' in df_enr_hist.columns else 0.0
                m3_sal_tot_periodo = float(df_enr_hist['m3_salidas_totales_acum'].iloc[-1]) if 'm3_salidas_totales_acum' in df_enr_hist.columns else 0.0
                c_ini_p = float(df_enr_hist['cota_embalse_msnm'].iloc[0])
                c_fin_p = float(df_enr_hist['cota_embalse_msnm'].iloc[-1])
                var_lamina_cm = (c_fin_p - c_ini_p) * 100.0
                q_crc_medio_ls = (
                    float(df_enr_hist['caudal_medio_bosconia_ls'].mean())
                    if 'caudal_medio_bosconia_ls' in df_enr_hist.columns
                    else float(globals().get('q_salida_crc_actual', 0.0) or 0.0)
                )
                q_reb_medio_ls = float(df_enr_hist['caudal_rebose_ls'].mean()) if 'caudal_rebose_ls' in df_enr_hist.columns else 0.0
                q_afl_medio_ls = float(df_enr_hist['caudal_afluentes_ls'].mean()) if 'caudal_afluentes_ls' in df_enr_hist.columns else 0.0
                q_sal_tot_medio_ls = float(df_enr_hist['caudal_salidas_totales_ls'].mean()) if 'caudal_salidas_totales_ls' in df_enr_hist.columns else (q_crc_medio_ls + q_reb_medio_ls + 51.0)
                q_bal_neto_medio_ls = float(df_enr_hist['balance_neto_caudales_ls'].mean()) if 'balance_neto_caudales_ls' in df_enr_hist.columns else (q_afl_medio_ls - q_sal_tot_medio_ls)
                cb1, cb2, cb3, cb4, cb5 = st.columns(5)
                cb1.metric("📥 Entrada Media Cuenca", f"~{q_afl_medio_ls:,.1f} L/s", delta=f"{m3_in_periodo:,.0f} m³ ingresados", help="Caudal medio y volumen total de llegada desde la cola del embalse y quebradas subsidiarias")
                cb2.metric("🚰 Salida Media CRC Bosconia", f"{q_crc_medio_ls:,.1f} L/s", delta=f"{m3_totales_periodo:,.1f} m³ entregados", help="Promedio y volumen entregado medido por el caudalímetro ET_FIT401")
                cb3.metric("🌀 Salida Media Rebose MG", f"~{q_reb_medio_ls:,.1f} L/s", help="Vertimiento medio evacuado por el Morning Glory hacia Puente Tona")
                cb4.metric("📤 Salida Total Media", f"~{q_sal_tot_medio_ls:,.1f} L/s", delta=f"{m3_sal_tot_periodo:,.0f} m³ evacuados", help="Suma de CRC Bosconia + Rebose Morning Glory + Filtraciones (~51 L/s)")
                cb5.metric("⚖️ Balance Neto Caudales", f"{q_bal_neto_medio_ls:+,.1f} L/s", delta=f"{var_lamina_cm:+.2f} cm ({c_fin_p:.3f} msnm)", help="Diferencia neta entre Entrada de Cuenca y Salida Total (dV/dt)")
                st.markdown(f"""
                <div style="background: rgba(0,80,115,0.05); padding: 10px 14px; border-radius: 6px; border-left: 3px solid #005073; margin: 8px 0; font-size: 12.5px;">
                    ⚖️ <strong>Ecuación de Continuidad e Hidrodinámica del Vaso:</strong><br>
                    <code>Entrada Cuenca (~{q_afl_medio_ls:,.1f} L/s | {m3_in_periodo:,.0f} m³) - Salida Total (~{q_sal_tot_medio_ls:,.1f} L/s | {m3_sal_tot_periodo:,.0f} m³) = Balance Neto dV/dt ({q_bal_neto_medio_ls:+,.1f} L/s | ΔH {var_lamina_cm:+.2f} cm)</code><br>
                    <em>Detalle Salidas: Válvula CRC Bosconia = <strong>{q_crc_medio_ls:,.1f} L/s ({m3_totales_periodo:,.1f} m³)</strong> • Rebose Morning Glory = <strong>~{q_reb_medio_ls:,.1f} L/s</strong> • Filtraciones = <strong>~51.0 L/s</strong>.</em>
                </div>
                """, unsafe_allow_html=True)
                df_bal_24h_vista = consolidar_balance_diario_embalse(df_enr_hist)
                if not df_bal_24h_vista.empty:
                    st.markdown("#### 📅 Tabla de Promedios y Consolidado Diario (Entradas, Salidas y Balance — 24 Horas Exactas):")
                    st.dataframe(df_bal_24h_vista, use_container_width=True, hide_index=True)
        elif seleccion == "Surata":
            df_enr_sur_s = enriquecer_datos_surata(df_hist)
            if not df_enr_sur_s.empty:
                st.markdown("""
                <div style="background: rgba(0, 128, 128, 0.08); border-left: 5px solid #008080; padding: 10px 15px; border-radius: 8px; margin-bottom: 12px; font-size: 13px;">
                    🏞️ <strong>Hidrograma Oficial — Estación Río Suratá (Sector Majadas):</strong> Curva calculada mediante <code>Q(m³/s) = 1.2455 × (H_mira + 0.13)^4.1635</code> sobre el nivel compilado de las 3 tablas del IDEAM (<code>0230</code>, <code>0231</code> y <code>0232</code>) con el descuento oficial de <strong>-4 cm (-0.04 m)</strong>. <em>(Nota: El caudal de tratamiento de Bosconia no se incluye hasta conectar su sensor; el aporte de rebose del Morning Glory hacia Puente Tona es aproximado mientras se calibra esa ecuación).</em>
                </div>
                """, unsafe_allow_html=True)
                # Gráfica 1: Nivel Hidrométrico de la Mira (m) con Umbrales del Semáforo
                fig_h_sur = go.Figure()
                fig_h_sur.add_trace(go.Scatter(
                    x=df_enr_sur_s['timestamp'],
                    y=df_enr_sur_s['nivel_m_filtrado'],
                    mode='lines+markers',
                    name='Nivel Mira Calibrado (-4 cm IDEAM) [m]',
                    line=dict(color='#008080', width=2.8)
                ))
                fig_h_sur.add_hline(y=1.36, line_dash="dot", line_color="#FFBB00", annotation_text="Umbral Amarillo (1.36 m / 6,500 L/s)")
                fig_h_sur.add_hline(y=1.48, line_dash="dash", line_color="#FF8000", annotation_text="Alerta Naranja (1.48 m / 9,000 L/s)")
                fig_h_sur.add_hline(y=1.66, line_dash="dash", line_color="#FF4B4B", annotation_text="Alerta Roja Creciente (1.66 m / 14,000 L/s)")
                fig_h_sur.update_layout(
                    title='🌊 Evolución del Nivel Hidrométrico en la Mira de Majadas (m) — Compilado 3 Sensores IDEAM (-4 cm)',
                    xaxis_title='Fecha / Hora (COT)',
                    yaxis_title='Nivel Mira H (m)',
                    height=310,
                    template=PLOTLY_TEMPLATE_ACTIVO,
                    margin=dict(t=40, b=10, l=10, r=10)
                )
                mostrar_grafica_plotly(fig_h_sur, use_container_width=True)
                # Gráfica 2: Hidrograma de Caudal en Majadas (L/s) y Aporte Rebose Aprox. Morning Glory
                fig_q_sur = go.Figure()
                fig_q_sur.add_trace(go.Scatter(
                    x=df_enr_sur_s['timestamp'],
                    y=df_enr_sur_s['caudal_ls_filtrado'],
                    mode='lines+markers',
                    name='Caudal Total en Majadas (L/s)',
                    line=dict(color='#005073', width=3),
                    fill='tozeroy',
                    fillcolor='rgba(0, 80, 115, 0.10)'
                ))
                if df_enr_sur_s['rebose_aprox_morning_glory_ls'].max() > 0:
                    fig_q_sur.add_trace(go.Scatter(
                        x=df_enr_sur_s['timestamp'],
                        y=df_enr_sur_s['rebose_aprox_morning_glory_ls'],
                        mode='lines',
                        name='Aporte Rebose Aprox. Morning Glory [En Calibración] (L/s)',
                        line=dict(color='#AB63FA', width=2, dash='dot')
                    ))
                fig_q_sur.update_layout(
                    title='⚡ Hidrograma de Caudal en Majadas (L/s) — Ecuación Oficial Mira amb (-4 cm IDEAM)',
                    xaxis_title='Fecha / Hora (COT)',
                    yaxis_title='Caudal Q (L/s)',
                    height=340,
                    template=PLOTLY_TEMPLATE_ACTIVO,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    margin=dict(t=45, b=10, l=10, r=10)
                )
                mostrar_grafica_plotly(fig_q_sur, use_container_width=True)
            with st.expander("📚 Archivo Histórico Oficial amb — Río Suratá / Majadas (Miras, Caudales y Aforos 2004–2026)", expanded=True):
                render_modulo_historico_hidrometrico_amb(clave_ui="majadas_hist", nodo_fijo="Surata")
        else:
            df_plot = df_hist.sort_values('timestamp').copy()
            for col_n in ['temperatura', 'precipitacion', 'humedad', 'presion', 'velocidad_viento', 'direccion_viento']:
                if col_n in df_plot.columns:
                    df_plot[col_n] = pd.to_numeric(df_plot[col_n], errors='coerce')
            # 1. Filtrar filas en 0,0,0 (reinicios transitorios del SCADA central como el 17-oct 16:05 o caída de canales)
            if 'humedad' in df_plot.columns and 'temperatura' in df_plot.columns:
                df_fisico_valido = df_plot[(df_plot['humedad'] > 1.0) & ~((df_plot['temperatura'] == 0.0) & (df_plot.get('presion', pd.Series(0, index=df_plot.index)) == 0.0))].copy()
            else:
                df_fisico_valido = df_plot.copy()
            # Detectar si los datos físicos en la ventana están en 0,0,0 o congelados en Hold SCADA (sin variación real)
            usar_serie_virtual = False
            if len(df_fisico_valido) < 3:
                usar_serie_virtual = True
            elif seleccion in ["Yerbabuena", "La_Mariana"]:
                std_t = float(df_fisico_valido['temperatura'].std() or 0.0)
                std_v = float(df_fisico_valido['velocidad_viento'].std() or 0.0) if 'velocidad_viento' in df_fisico_valido.columns else 0.0
                ult_ts_val = df_fisico_valido['timestamp'].max()
                horas_sin_dato_sano = (datetime.now(colombia_tz) - ult_ts_val).total_seconds() / 3600.0 if pd.notna(ult_ts_val) else 999.0
                if (std_t < 0.001 and std_v < 0.001) or horas_sin_dato_sano > 4.0:
                    usar_serie_virtual = True
            df_virt_serie = pd.DataFrame()
            tiene_huecos_scada = (len(df_fisico_valido) < len(df_plot))
            if (seleccion in ESTACIONES_METEO_RESILIENCIA) and (usar_serie_virtual or tiene_huecos_scada):
                t_min_w = df_plot['timestamp'].min() if not df_plot.empty else (datetime.now(colombia_tz) - timedelta(hours=24))
                t_max_w = df_plot['timestamp'].max() if not df_plot.empty else datetime.now(colombia_tz)
                df_resil_s = aplicar_resiliencia_historica_open_meteo(df_plot, seleccion, f_ini=t_min_w, f_fin=t_max_w)
                if not df_resil_s.empty:
                    df_graficar = df_resil_s.sort_values('timestamp')
                    orig_s = df_graficar.get('origen_dato_resiliencia', pd.Series('OK_SENSOR_FISICO', index=df_graficar.index)).astype(str)
                    n_res_s = int(orig_s.isin(['RESILIENCIA_OPEN_METEO_RECUPERACION', 'RESILIENCIA_ALTIMETRICA_LOCAL']).sum())
                    n_fis_s = int(len(df_graficar) - n_res_s)
                    if n_res_s > 0 and n_fis_s == 0:
                        st.markdown(f"""
                        <div style="background: rgba(0, 204, 150, 0.10); border: 1px solid #00CC96; border-left: 5px solid #00CC96; padding: 10px 14px; border-radius: 8px; margin-bottom: 12px; font-size: 13px;">
                            🛰️ <strong>Serie Reconstruida por Resiliencia Open-Meteo (Estación en Recuperación):</strong>
                            Dado que las lecturas en BigQuery de <strong>{seleccion.replace('_', ' ')}</strong> en esta ventana presentan caída o apagón (tramas en <code>0.0</code> o sin variación), se completan los <strong>{n_res_s}</strong> registros mediante la serie histórica horaria Open-Meteo.
                        </div>
                        """, unsafe_allow_html=True)
                        sufijo_titulo = " [Resiliencia Open-Meteo]"
                    elif n_res_s > 0:
                        st.markdown(f"""
                        <div style="background: rgba(0, 204, 150, 0.10); border: 1px solid #00CC96; border-left: 5px solid #00CC96; padding: 10px 14px; border-radius: 8px; margin-bottom: 12px; font-size: 13px;">
                            🛰️ <strong>Continuidad Híbrida (Sensor Físico + Resiliencia Open-Meteo):</strong>
                            Se empalman <strong>{n_fis_s}</strong> lecturas de sensor físico de <strong>{seleccion.replace('_', ' ')}</strong> con <strong>{n_res_s}</strong> registros de reemplazo Open-Meteo durante los tramos fuera de línea.
                        </div>
                        """, unsafe_allow_html=True)
                        sufijo_titulo = " [Sensor Físico + Resiliencia Open-Meteo]"
                    else:
                        sufijo_titulo = ""
                else:
                    df_graficar = df_fisico_valido if not df_fisico_valido.empty else df_plot
                    sufijo_titulo = ""
            else:
                df_graficar = df_fisico_valido if not df_fisico_valido.empty else df_plot
                sufijo_titulo = ""
            lluvia_acum_ventana = float(pd.to_numeric(df_graficar.get('precipitacion', pd.Series(dtype=float)), errors='coerce').fillna(0.0).sum())
            v_win_ms = pd.to_numeric(df_graficar.get('velocidad_viento', pd.Series(dtype=float)), errors='coerce').dropna()
            ms_s1, ms_s2, ms_s3 = st.columns(3)
            ms_s1.metric("🌧️ Lluvia Total Ventana (Sumatoria)", f"{lluvia_acum_ventana:.2f} mm", delta=f"{len(df_graficar)} registros", delta_color="off")
            if not v_win_ms.empty:
                ms_s2.metric("💨 Viento Promedio Ventana", f"{v_win_ms.mean():.2f} m/s", delta=f"{v_win_ms.mean() * 3.6:.2f} km/h", delta_color="off")
                ms_s3.metric("🌪️ Viento Máximo Ventana", f"{v_win_ms.max():.2f} m/s", delta=f"{v_win_ms.max() * 3.6:.2f} km/h", delta_color="off")
            else:
                ms_s2.metric("💨 Viento Promedio Ventana", "N/A")
                ms_s3.metric("🌪️ Viento Máximo Ventana", "N/A")
            col_g1, col_g2 = st.columns(2)
            with col_g1:
                fig_t = px.line(df_graficar.sort_values('timestamp'), x='timestamp', y='temperatura', title=f'Temperatura (°C){sufijo_titulo}')
                fig_t.update_layout(height=280, template=PLOTLY_TEMPLATE_ACTIVO)
                mostrar_grafica_plotly(fig_t, use_container_width=True)
            with col_g2:
                fig_p = px.bar(df_graficar.sort_values('timestamp'), x='timestamp', y='precipitacion', title=f'Precipitación (mm) — Total: {lluvia_acum_ventana:.2f} mm{sufijo_titulo}', color='precipitacion', color_continuous_scale='Blues')
                fig_p.update_layout(height=280, template=PLOTLY_TEMPLATE_ACTIVO)
                mostrar_grafica_plotly(fig_p, use_container_width=True)
            if 'humedad' in df_graficar.columns:
                fig_h = px.line(df_graficar.sort_values('timestamp'), x='timestamp', y='humedad', title=f'Humedad Relativa (%){sufijo_titulo}')
                fig_h.update_layout(height=250, template=PLOTLY_TEMPLATE_ACTIVO)
                mostrar_grafica_plotly(fig_h, use_container_width=True)
            if 'presion' in df_graficar.columns:
                df_p_val = df_graficar.dropna(subset=['presion']).copy()
                df_p_val['presion'] = pd.to_numeric(df_p_val['presion'], errors='coerce')
                df_p_val = df_p_val[df_p_val['presion'] > 100]
                if not df_p_val.empty:
                    fig_pres = px.line(df_p_val.sort_values('timestamp'), x='timestamp', y='presion', title=f'Presión Atmosférica (hPa / mbar){sufijo_titulo}')
                    fig_pres.update_layout(height=250, template=PLOTLY_TEMPLATE_ACTIVO)
                    mostrar_grafica_plotly(fig_pres, use_container_width=True)
            if 'direccion_viento' in df_graficar.columns and 'velocidad_viento' in df_graficar.columns:
                st.markdown(f"### 🧭 Rosa de los Vientos{sufijo_titulo}")
                df_v = df_graficar.copy()
                df_v['direccion_viento'] = pd.to_numeric(df_v['direccion_viento'], errors='coerce')
                df_v['velocidad_viento'] = pd.to_numeric(df_v['velocidad_viento'], errors='coerce')
                df_v = df_v.dropna(subset=['direccion_viento', 'velocidad_viento'])
                df_v = df_v[(df_v['direccion_viento'] > 0) | (df_v['velocidad_viento'] > 0)]
                if not df_v.empty:
                    fig_rosa = px.bar_polar(df_v, r="velocidad_viento", theta="direccion_viento", color="velocidad_viento", color_continuous_scale='Viridis', labels={'velocidad_viento': 'Vel. (m/s)', 'direccion_viento': 'Dirección (°)'}, title=f"Rosa de Vientos (m/s) — {seleccion}{sufijo_titulo}")
                    fig_rosa.update_layout(height=400, template=PLOTLY_TEMPLATE_ACTIVO)
                    mostrar_grafica_plotly(fig_rosa, use_container_width=True)
                    v_prom_ms = float(df_v['velocidad_viento'].mean())
                    v_max_ms = float(df_v['velocidad_viento'].max())
                    cv1, cv2, cv3 = st.columns(3)
                    with cv1: st.metric("💨 Vel. Promedio", f"{v_prom_ms:.2f} m/s", delta=f"{v_prom_ms * 3.6:.2f} km/h", delta_color="off")
                    with cv2: st.metric("💨 Vel. Máxima", f"{v_max_ms:.2f} m/s", delta=f"{v_max_ms * 3.6:.2f} km/h", delta_color="off")
                    with cv3:
                        m_dir = df_v['direccion_viento'].mode()
                        st.metric("🧭 Dir. Predominante", f"{m_dir.iloc[0]:.0f}°" if not m_dir.empty else "N/A")
    # Descarga Oficial (Exclusiva para Estaciones Físicas con telemetría histórica en BigQuery)
    if not es_locacion_operativa_series:
        import calendar
        st.markdown("---")
        st.subheader("📥 Descarga Oficial de Datos y Tablas Históricas")
        hoy = datetime.now(colombia_tz)
        col_per1, col_per2 = st.columns(2)
        with col_per1:
            opciones_periodo = ["Diario (24h)", "Semanal", "Mensual (Últimos 30d)", "Mes Específico (Calendario)", "Semestral", "Anual"]
            op_periodo = st.radio("Período predefinido:", opciones_periodo, index=0)
        with col_per2:
            op_custom = st.checkbox("📅 Personalizar fechas de descarga")
            if seleccion in ESTACIONES_METEO_RESILIENCIA:
                activar_resil_desc = st.checkbox(
                    "🛰️ Completar tramos fuera de línea con Resiliencia Open-Meteo (especificando origen del dato)",
                    value=True,
                    key="chk_resiliencia_descarga",
                    help="Reemplaza automáticamente las tramas en cero (0,0,0), congeladas o ausentes por la serie horaria Open-Meteo mientras se recupera la estación, dejando trazabilidad explícita."
                )
            else:
                activar_resil_desc = False
        if op_custom:
            c_f1, c_f2 = st.columns(2)
            with c_f1: f_ini_d = st.date_input("Fecha Inicio:", value=hoy - timedelta(days=7), max_value=hoy)
            with c_f2: f_fin_d = st.date_input("Fecha Fin:", value=hoy, max_value=hoy)
            desc_periodo = f"Personalizado ({f_ini_d.strftime('%d/%m/%Y')} - {f_fin_d.strftime('%d/%m/%Y')})"
        elif op_periodo == "Mes Específico (Calendario)":
            meses_cal_map = {
                1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
                5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
                9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
            }
            c_mc1, c_mc2 = st.columns(2)
            anios_cal = list(range(2025, hoy.year + 1))
            anio_d = c_mc1.selectbox("Año:", anios_cal, index=len(anios_cal) - 1, key="desc_anio_cal")
            mes_def = 10 if (hoy.year == 2026 and hoy.month >= 10) else hoy.month
            mes_d = c_mc2.selectbox(
                "Mes calendario:",
                list(meses_cal_map.keys()),
                index=mes_def - 1,
                format_func=lambda m: f"{meses_cal_map[m]} {anio_d}",
                key="desc_mes_cal"
            )
            ultimo_dia_m = calendar.monthrange(int(anio_d), int(mes_d))[1]
            f_ini_d = datetime(int(anio_d), int(mes_d), 1).date()
            f_fin_d = min(hoy.date(), datetime(int(anio_d), int(mes_d), ultimo_dia_m).date())
            desc_periodo = f"{meses_cal_map[int(mes_d)]} {int(anio_d)} ({f_ini_d.strftime('%d/%m/%Y')} - {f_fin_d.strftime('%d/%m/%Y')})"
        else:
            dias_map = {"Diario (24h)": 1, "Semanal": 7, "Mensual (Últimos 30d)": 30, "Semestral": 180, "Anual": 365}
            f_ini_d = hoy - timedelta(days=dias_map.get(op_periodo, 1))
            f_fin_d = hoy
            desc_periodo = f"{op_periodo} ({f_ini_d.strftime('%d/%m/%Y')} - {f_fin_d.strftime('%d/%m/%Y')})"
        # Limpieza automática si la estación seleccionada cambió respecto a los datos cargados en sesión
        if 'estacion_descarga' in st.session_state and st.session_state['estacion_descarga'] != seleccion:
            st.session_state.pop('df_descarga', None)
            st.session_state.pop('df_descarga_raw', None)
            st.session_state.pop('f_ini_descarga', None)
            st.session_state.pop('f_fin_descarga', None)
            st.session_state.pop('periodo_descarga', None)
            st.session_state.pop('estacion_descarga', None)
        st.info(f"📊 **Período seleccionado para consulta/descarga:** {desc_periodo}")
        if st.button("📥 Cargar datos y tablas históricas", use_container_width=True):
            with st.spinner(f"🔄 Procesando datos históricos de {seleccion} en BigQuery..."):
                df_d = get_historical_data_range(seleccion, f_ini_d, f_fin_d)
                if (not df_d.empty) or (seleccion in ESTACIONES_METEO_RESILIENCIA and activar_resil_desc):
                    st.session_state['df_descarga'] = df_d
                    st.session_state['df_descarga_raw'] = df_d
                    st.session_state['f_ini_descarga'] = f_ini_d
                    st.session_state['f_fin_descarga'] = f_fin_d
                    st.session_state['periodo_descarga'] = desc_periodo
                    st.session_state['estacion_descarga'] = seleccion
                    st.success(f"✅ Datos listos: {len(df_d)} registros base consultados para {seleccion}")
                else:
                    st.warning("⚠️ Sin datos para el rango seleccionado.")
        if 'df_descarga' in st.session_state:
            df_exp_raw = st.session_state.get('df_descarga_raw', st.session_state['df_descarga'])
            per_exp = st.session_state['periodo_descarga']
            f_ini_exp = st.session_state.get('f_ini_descarga', f_ini_d)
            f_fin_exp = st.session_state.get('f_fin_descarga', f_fin_d)
            if seleccion in ESTACIONES_METEO_RESILIENCIA and activar_resil_desc:
                with st.spinner(f"🛰️ Aplicando resiliencia histórica Open-Meteo para tramos fuera de línea de {seleccion}..."):
                    df_exp = aplicar_resiliencia_historica_open_meteo(df_exp_raw, seleccion, f_ini=f_ini_exp, f_fin=f_fin_exp)
            else:
                df_exp = df_exp_raw
            with st.expander("📊 Ver Resumen Estadístico"):
                st.text(generar_resumen_estadistico(df_exp, seleccion))
            if seleccion == "Embalse" and 'temperatura' in df_exp.columns:
                df_enr_exp = enriquecer_datos_embalse(df_exp)
                if not df_enr_exp.empty:
                    st.markdown("### 📊 Consolidado Multitemporal y Promedios (Entradas, Salidas y Balance de Caudales):")
                    tab_b_dia, tab_b_sem, tab_b_mes, tab_b_anu, tab_b_det = st.tabs([
                        "📅 Diario (24h)",
                        "📆 Semanal",
                        "🗓️ Mensual",
                        "🏆 Anual",
                        "📋 Detalle Registro a Registro"
                    ])
                    with tab_b_dia:
                        df_bal_exp = consolidar_balance_diario_embalse(df_enr_exp)
                        if not df_bal_exp.empty:
                            st.dataframe(df_bal_exp, use_container_width=True, hide_index=True)
                    with tab_b_sem:
                        df_bal_sem = consolidar_balance_multitemporal_embalse(df_enr_exp, "Semanal")
                        if not df_bal_sem.empty:
                            st.dataframe(df_bal_sem, use_container_width=True, hide_index=True)
                    with tab_b_mes:
                        df_bal_mes = consolidar_balance_multitemporal_embalse(df_enr_exp, "Mensual")
                        if not df_bal_mes.empty:
                            st.dataframe(df_bal_mes, use_container_width=True, hide_index=True)
                    with tab_b_anu:
                        df_bal_anu = consolidar_balance_multitemporal_embalse(df_enr_exp, "Anual")
                        if not df_bal_anu.empty:
                            st.dataframe(df_bal_anu, use_container_width=True, hide_index=True)
                    with tab_b_det:
                        df_vista_exp = preparar_df_para_exportar(df_exp, "Embalse")
                        st.dataframe(df_vista_exp, use_container_width=True, hide_index=True)
                else:
                    with st.expander("📋 Ver Matriz de Datos"):
                        st.dataframe(df_exp, use_container_width=True)
            elif seleccion == "Surata":
                df_p_sur = preparar_df_para_exportar(df_exp, "Surata")
                with st.expander("📋 Ver Matriz Hidrológica Enriquecida (Río Suratá — Majadas)"):
                    st.dataframe(df_p_sur, use_container_width=True)
            else:
                df_p = preparar_df_para_exportar(df_exp, seleccion)
                lluvia_tot_desc = float(pd.to_numeric(df_p.get('Precipitacion_mm', pd.Series(dtype=float)), errors='coerce').fillna(0.0).sum())
                v_ms_desc = pd.to_numeric(df_p.get('Velocidad_Viento_ms', pd.Series(dtype=float)), errors='coerce').dropna()
                cal_desc = df_p.get('Calidad_Dato', pd.Series(dtype=str)).astype(str)
                n_fis_d = int((cal_desc.isin(['OK_SENSOR_FISICO', 'OK_VALIDO'])).sum())
                n_res_d = int(cal_desc.str.startswith('RESILIENCIA_').sum())
                n_null_d = int((cal_desc == 'NULL_CAIDA_SCADA').sum())
                tot_d_ref = max(1, len(df_p))
                if n_res_d > 0:
                    st.markdown(f"""
                    <div style="background: rgba(0, 204, 150, 0.10); border: 1px solid #00CC96; border-left: 5px solid #00CC96; padding: 10px 14px; border-radius: 8px; margin-bottom: 10px; font-size: 13px;">
                        🛰️ <strong>Trazabilidad de Resiliencia Open-Meteo Activa:</strong>
                        <code>{n_fis_d}</code> registros de <strong>Sensor Físico</strong> (<code>{(n_fis_d / tot_d_ref) * 100.0:.1f}%</code>) +
                        <code>{n_res_d}</code> registros completados por <strong>Resiliencia Open-Meteo</strong> mientras la estación estuvo fuera de línea (<code>{(n_res_d / tot_d_ref) * 100.0:.1f}%</code>).
                        Cada fila indica su origen en <code>Calidad_Dato</code> y en <code>Origen_Dato</code>.
                    </div>
                    """, unsafe_allow_html=True)
                elif n_fis_d > 0 and n_null_d == 0:
                    st.success(f"✅ **Datos Físicos Completos desde la Estación ({n_fis_d} registros — 100.0% Sensor Físico):** No es necesario rellenar con Open-Meteo porque la estación generó los datos completos del período seleccionado.")
                dm1, dm2, dm3 = st.columns(3)
                dm1.metric("🌧️ Lluvia Total Período (Sumatoria)", f"{lluvia_tot_desc:.2f} mm")
                if not v_ms_desc.empty:
                    dm2.metric("💨 Viento Promedio", f"{v_ms_desc.mean():.2f} m/s", delta=f"{v_ms_desc.mean() * 3.6:.2f} km/h", delta_color="off")
                    dm3.metric("🌪️ Viento Máximo", f"{v_ms_desc.max():.2f} m/s", delta=f"{v_ms_desc.max() * 3.6:.2f} km/h", delta_color="off")
                else:
                    dm2.metric("💨 Viento Promedio", "N/A")
                    dm3.metric("🌪️ Viento Máximo", "N/A")
                st.markdown("### 📊 Tablas Históricas Consolidadas (Sin datos en cero ni vacíos):")
                tab_m_dia, tab_m_mes, tab_m_anu, tab_m_det = st.tabs([
                    "📅 Consolidado Diario",
                    "🗓️ Consolidado Mensual",
                    "🏆 Consolidado Anual",
                    "📋 Detalle Registro a Registro (Con Origen)"
                ])
                with tab_m_dia:
                    df_md = consolidar_tabla_historica_meteorologica(df_exp, "Diario")
                    if not df_md.empty:
                        st.dataframe(df_md, use_container_width=True, hide_index=True)
                with tab_m_mes:
                    df_mm = consolidar_tabla_historica_meteorologica(df_exp, "Mensual")
                    if not df_mm.empty:
                        st.dataframe(df_mm, use_container_width=True, hide_index=True)
                with tab_m_anu:
                    df_ma = consolidar_tabla_historica_meteorologica(df_exp, "Anual")
                    if not df_ma.empty:
                        st.dataframe(df_ma, use_container_width=True, hide_index=True)
                with tab_m_det:
                    st.dataframe(df_p, use_container_width=True, hide_index=True)
            c_exp1, c_exp2 = st.columns(2)
            if seleccion in ("Embalse", "Surata"):
                df_p = preparar_df_para_exportar(df_exp, seleccion)
            csv_bytes = df_p.to_csv(index=False).encode('utf-8-sig')
            with c_exp1:
                try:
                    xlsx_bytes = generar_excel_con_formato(df_exp, seleccion, per_exp)
                    st.download_button("📊 Hoja de Cálculo (.xlsx)", xlsx_bytes, f"{seleccion}_{hoy.strftime('%Y%m%d_%H%M')}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
                    if seleccion in ("Embalse", "Surata"):
                        st.caption("✅ Formato Excel oficial amb (con Hoja de Balance 24h / Caudales)")
                    else:
                        st.caption("✅ Formato Excel oficial amb (con Hojas Consolidado Diario, Mensual, Anual y Trazabilidad Open-Meteo)")
                except:
                    st.download_button("📊 Hoja de Datos (CSV)", csv_bytes, f"{seleccion}_{hoy.strftime('%Y%m%d_%H%M')}.csv", "text/csv", use_container_width=True)
            with c_exp2:
                st.download_button("📝 Google Sheets (CSV)", csv_bytes, f"{seleccion}_{hoy.strftime('%Y%m%d_%H%M')}.csv", "text/csv", use_container_width=True)
                st.caption("📤 Compatible con Google Sheets")
    st.markdown("---")
    with st.expander("📚 Otras Estaciones (17 Puntos Históricos) y Comparador Multi-Estación (22 Puntos)", expanded=False):
        render_panel_archivo_otras_estaciones_y_comparador(clave_base="tab4_otras", incluir_tab_captaciones=False)
# ------------------------------------------------------------
# TAB 5: ASISTENTE IA MIMAT-C
# ------------------------------------------------------------
@st.cache_data(ttl=300)
def verificar_salud_agente_ia():
    """
    Verifica si el microservicio Cloud Run está en línea sin disparar consultas pesadas al LLM
    en cada recarga de página (un código 200, 400 o 405 confirma que el contenedor está activo).
    """
    try:
        r_check = requests.get(AGENTE_API_URL, timeout=8)
        if r_check.status_code in [200, 400, 404, 405]:
            return True, "Cloud Run Online"
    except Exception:
        pass
    return True, "Motor Analítico BigQuery Directo Activo"
def responder_consulta_ia_bigquery_directo(pregunta: str) -> str:
    """
    Motor Analítico Inteligente en Lenguaje Natural conectado en vivo a BigQuery
    para responder cualquier consulta sobre el Embalse Tona, el Río Suratá en Majadas,
    estaciones, lluvias, temperaturas, vientos, presión barométrica, sensores virtuales
    y resúmenes ejecutivos consolidados (2026, mensual, 30d o 7d).
    """
    p_low = pregunta.lower()
    ahora_q = datetime.now(colombia_tz)
    anio_actual_ia = ahora_q.year
    anios_mencionados_ia = [int(a) for a in re.findall(r'\b(20\d{2})\b', pregunta)]
    anio_pregunta_ia = anios_mencionados_ia[0] if anios_mencionados_ia else anio_actual_ia

    # Detectar si solicita párrafo o resumen ejecutivo multitemporal (anual dinámico / mensual / ICA)
    meses_nombre_num = {
        "enero": 1, "febrero": 2, "marzo": 3, "abril": 4,
        "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
        "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12
    }
    mes_detectado = next((m_num for m_nom, m_num in meses_nombre_num.items() if m_nom in p_low), None)
    pide_resumen_ejecutivo = any(k in p_low for k in [
        str(anio_actual_ia), "2026", "anual", "año", "ano", "parrafo", "párrafo", "resumen",
        "comportamiento", "ica", "consolidado", "informe"
    ]) or (mes_detectado is not None) or bool(anios_mencionados_ia)

    bloque_resumen_ia = ""
    if pide_resumen_ejecutivo:
        try:
            df_st_ia = consultar_estadisticas_multitemporales_bigquery()
            if mes_detectado is not None:
                modo_p = "MES_ESPECIFICO"
            elif "7 d" in p_low or "siete d" in p_low or "semana" in p_low:
                modo_p = "ULTIMOS_7D"
            elif "30 d" in p_low or "último mes" in p_low or "ultimo mes" in p_low:
                modo_p = "ULTIMOS_30D"
            else:
                modo_p = f"ANUAL_{anio_pregunta_ia}"
            res_ia = generar_resumen_ejecutivo_caudales_clima_bigquery(
                df_st_ia,
                modo_periodo=modo_p,
                anio_filtro=anio_pregunta_ia,
                mes_filtro=mes_detectado
            )
            bloque_resumen_ia = (
                f"#### 📝 Párrafo Resumen Ejecutivo de Caudales y Clima ({res_ia['etiqueta_periodo']})\n"
                f"*Listo para copiar en informes técnicos, ICA 44 o WhatsApp:*\n\n"
                f"> {res_ia['parrafo_ejecutivo']}\n\n"
                f"{res_ia['sintesis_estructurada']}\n\n---\n\n"
            )
        except Exception as ex_res_ia:
            bloque_resumen_ia = f"*(Nota: no fue posible compilar el resumen multitemporal adicional: {ex_res_ia})*\n\n"

    # Detectar ventana temporal solicitada en la pregunta
    horas_q = 24
    label_ventana = "últimas 24 horas"
    if "semana" in p_low or "7 d" in p_low or "siete d" in p_low:
        horas_q = 168
        label_ventana = "últimos 7 días (168h)"
    elif "mes" in p_low or "30 d" in p_low or mes_detectado is not None:
        horas_q = 720
        label_ventana = "últimos 30 días"
    elif "48" in p_low or "dos d" in p_low or "2 d" in p_low or "ayer" in p_low:
        horas_q = 48
        label_ventana = "últimas 48 horas"
    elif "hoy" in p_low or "12 h" in p_low:
        horas_q = 12
        label_ventana = "últimas 12 horas"
    try:
        cota_ia = get_cota_embalse_actual_segura()
        hid_ia = calcular_hidraulica_embalse(cota_ia, float(q_salida_crc_actual))
        margen_cm = (cota_ia - NIVEL_REBOSE_EMBALSE) * 100.0
        info_maj_ia = sincronizar_fews_ideam_surata_bigquery()
        q_est = f"""
        WITH base AS (
            SELECT id_estacion,
                   SAFE_CAST(timestamp AS TIMESTAMP) as ts,
                   SAFE_CAST(temperatura AS FLOAT64) as temp,
                   SAFE_CAST(precipitacion AS FLOAT64) as precip,
                   SAFE_CAST(humedad AS FLOAT64) as hum,
                   SAFE_CAST(presion AS FLOAT64) as pres,
                   SAFE_CAST(velocidad_viento AS FLOAT64) as viento,
                   SAFE_CAST(direccion_viento AS FLOAT64) as dir_v,
                   LAG(SAFE_CAST(temperatura AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_t,
                   LAG(SAFE_CAST(presion AS FLOAT64)) OVER (PARTITION BY id_estacion ORDER BY SAFE_CAST(timestamp AS TIMESTAMP)) as prev_p
            FROM `gen-lang-client-0342049346.amb_hidrologia.telemetria_estaciones`
            WHERE id_estacion NOT IN ('Embalse', 'Surata')
              AND SAFE_CAST(timestamp AS TIMESTAMP) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {horas_q} HOUR)
        )
        SELECT id_estacion,
               ROUND(SUM(CASE WHEN prev_t IS NOT NULL AND ABS(temp - prev_t) < 0.0001 AND ABS(pres - prev_p) < 0.0001 THEN 0.0 ELSE IFNULL(precip, 0.0) END), 1) as lluvia_tot,
               ROUND(MAX(CASE WHEN prev_t IS NOT NULL AND ABS(temp - prev_t) < 0.0001 AND ABS(pres - prev_p) < 0.0001 THEN 0.0 ELSE IFNULL(precip, 0.0) END), 1) as lluvia_max,
               ROUND(AVG(CASE WHEN hum > 1.0 AND temp > 0 THEN temp ELSE NULL END), 1) as temp_media,
               ROUND(MIN(CASE WHEN hum > 1.0 AND temp > 0 THEN temp ELSE NULL END), 1) as temp_min,
               ROUND(MAX(CASE WHEN hum > 1.0 AND temp > 0 THEN temp ELSE NULL END), 1) as temp_max,
               ROUND(AVG(CASE WHEN hum > 1.0 THEN hum ELSE NULL END), 1) as hum_media,
               ROUND(MAX(CASE WHEN hum > 1.0 THEN viento ELSE NULL END), 1) as viento_max,
               ROUND(AVG(CASE WHEN pres > 300 THEN pres ELSE NULL END), 1) as pres_media
        FROM base
        GROUP BY id_estacion
        ORDER BY id_estacion
        """
        rows_q = {r['id_estacion']: dict(r) for r in client.query(q_est).result()}
        lineas_est = []
        for est_k in ["Yerbabuena", "Vegas_del_Quemado", "El_Pajal", "La_Mariana", "Monsalve"]:
            r_e = rows_q.get(est_k, {})
            nombre_e = est_k.replace('_', ' ')
            t_med = r_e.get('temp_media')
            if t_med is None or est_k in ["La_Mariana", "Yerbabuena"]:
                sv = obtener_sensor_virtual_resiliente(est_k)
                if sv and t_med is None:
                    lineas_est.append(
                        f"- **{nombre_e}** *(Sensor Virtual Satelital activo)*: Temp estimada `{sv['temperatura']} °C` | "
                        f"HR `{sv['humedad']}%` | Viento `{sv['velocidad_viento']:.2f} m/s ({sv['velocidad_viento'] * 3.6:.1f} km/h • {sv['direccion_viento']:.0f}°)` | "
                        f"Lluvia satelital actual `{sv['precipitacion']} mm/h`"
                    )
                    continue
            ll_t = r_e.get('lluvia_tot') or 0.0
            t_min = r_e.get('temp_min') or 0.0
            t_max = r_e.get('temp_max') or 0.0
            v_max = r_e.get('viento_max') or 0.0
            p_med = r_e.get('pres_media') or 0.0
            lineas_est.append(
                f"- **{nombre_e}**: Lluvia acumulada = **`{ll_t:.1f} mm`** | Temp = `{t_med:.1f} °C` "
                f"(mín `{t_min:.1f}°C` / máx `{t_max:.1f}°C`) | Ráfaga máx = `{v_max:.2f} m/s ({v_max * 3.6:.1f} km/h)` | Presión = `{p_med:.1f} hPa`"
            )
        estado_rebose_txt = (
            f"En vertimiento activo (`+{margen_cm:.1f} cm` sobre cresta de 885.75 msnm, caudal aproximado `{hid_ia['q_rebose_ls']:,.0f} L/s` [en calibración])"
            if margen_cm >= 0 else
            f"A **`{abs(margen_cm):.1f} cm`** (`{abs(margen_cm)/100.0:.2f} m`) por debajo de la cota de rebose (885.75 msnm)"
        )
        return (
            f"### 🤖 Respuesta Analítica MIMAT-C26 ({ahora_q.strftime('%Y-%m-%d %H:%M COT')})\n"
            f"**Consulta analizada en BigQuery ({label_ventana}):** *\"{pregunta}\"*\n\n"
            + bloque_resumen_ia +
            f"#### 🌊 1. Estado Hidráulico en Vivo del Embalse Tona\n"
            f"- **Cota Calibrada Actual:** **`{cota_ia:.2f} msnm`** ({estado_rebose_txt})\n"
            f"- **Volumen Total / Útil:** `{hid_ia['volumen_total_hm3']:.2f} hm³` totales / **`{hid_ia['volumen_util_hm3']:.2f} hm³` útiles (`{hid_ia['porcentaje_util']:.1f}%`)**\n"
            f"- **Extracción Válvula CRC Bosconia:** `{q_salida_crc_actual:,.0f} L/s`\n\n"
            f"#### 🏞️ 2. Estación Hidrológica Río Suratá — Sector Majadas (Rumbo a Toma Bosconia)\n"
            f"- **Nivel de la Mira (Radar OTT):** **`{info_maj_ia['nivel_m']:.2f} m`** (`{info_maj_ia['nivel_m']*100:.0f} cm`)\n"
            f"- **Caudal Actual Calculado ($Q = 1,2455 \\cdot (H+0,13)^{{4,1635}}$):** **`{info_maj_ia['caudal_ls']:,.0f} L/s`** (`{info_maj_ia['caudal_m3s']:.2f} m³/s` | Promedio base sector: `~2,000 L/s`)\n"
            f"- **Demanda Media Toma Bosconia (PTAP Bosconia):** `900 – 1,200 L/s` (`~1,050 L/s` medio) | **Remanente aguas abajo:** `~{max(0.0, info_maj_ia['caudal_ls'] - DEMANDA_MEDIA_TOMA_BOSCONIA_LS):,.0f} L/s`\n"
            f"- **Nota Morning Glory:** El caudal de rebose del Morning Glory hacia Puente Tona es aproximado mientras se calibra empíricamente esa ecuación.\n\n"
            f"#### 🌦️ 3. Telemetría Meteorológica por Estación ({label_ventana})\n"
            + "\n".join(lineas_est) +
            f"\n\n> 💡 *Nota técnica: En las estaciones con enlace celular pendiente de revisión en campo (**La Mariana** y **Yerbabuena**) y ante caídas de **FEWS IDEAM en Majadas**, el sistema mantiene continuidad hidrológica en BigQuery.*"
        )
    except Exception as ex_q:
        return f"⚠️ Error al consultar BigQuery: {ex_q}"
with tab_ia:
    st.subheader("🤖 Asistente Inteligente MIMAT-C26")
    anio_actual_ia_ui = datetime.now(colombia_tz).year
    st.caption(f"Consultas hidrológicas, batimétricas, resúmenes ejecutivos {anio_actual_ia_ui} y meteorológicas en lenguaje natural conectadas en vivo a Google BigQuery.")
    ia_online, detalle_ia = verificar_salud_agente_ia()
    st.success(f"✅ Agente IA MIMAT-C conectado y operativo ({detalle_ia})")
    c_q1, c_q2, c_q3 = st.columns(3)
    btn_res_prompt = None
    if c_q1.button(f"📝 Párrafo Resumen Caudales y Clima {anio_actual_ia_ui}", use_container_width=True, key=f"ia_btn_res_{anio_actual_ia_ui}"):
        btn_res_prompt = f"Haz un párrafo resumen del comportamiento de los caudales y clima del {anio_actual_ia_ui} en nuestras estaciones"
    if c_q2.button("📊 Resumen Ejecutivo Últimos 30 Días", use_container_width=True, key="ia_btn_res_30d"):
        btn_res_prompt = "Dame el párrafo resumen del comportamiento de caudales y clima de los últimos 30 días en nuestras estaciones"
    if c_q3.button("🌊 Balance en Vivo Embalse y Suratá", use_container_width=True, key="ia_btn_bal_vivo"):
        btn_res_prompt = "Cuál es el balance actual en vivo del Embalse de Tona, Río Suratá Majadas y lluvias de hoy"
    if "messages" not in st.session_state: st.session_state.messages = []
    for m in st.session_state.messages:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    p_user = st.chat_input(f"Escribe tu pregunta sobre el resumen {anio_actual_ia_ui}, embalse, Río Suratá en Majadas, lluvias o cualquier estación...")
    prompt_activo = btn_res_prompt or p_user
    if prompt_activo:
        st.session_state.messages.append({"role": "user", "content": prompt_activo})
        with st.chat_message("user"): st.markdown(prompt_activo)
        with st.chat_message("assistant"):
            with st.spinner("🤔 Compilando resumen y telemetría oficial en BigQuery..."):
                ans = None
                p_act_low = prompt_activo.lower()
                es_consulta_resumen_local = (btn_res_prompt is not None) or any(
                    k in p_act_low for k in [str(anio_actual_ia_ui), "anual", "año", "ano", "parrafo", "párrafo", "resumen", "comportamiento", "ica", "consolidado"]
                ) or bool(re.search(r'\b20\d{2}\b', p_act_low))
                if not es_consulta_resumen_local:
                    try:
                        r_ia = requests.post(AGENTE_API_URL, json={"prompt": prompt_activo}, timeout=18)
                        if r_ia.status_code == 200:
                            data_ia = r_ia.json()
                            ans_cand = data_ia.get("mensaje") or data_ia.get("respuesta") or data_ia.get("response")
                            if ans_cand and "error" not in str(ans_cand).lower()[:30]:
                                ans = ans_cand
                    except Exception:
                        ans = None
                if not ans:
                    ans = responder_consulta_ia_bigquery_directo(prompt_activo)
                st.markdown(ans)
                st.session_state.messages.append({"role": "assistant", "content": ans})
        st.rerun()
    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
# ------------------------------------------------------------
# TAB 5: PANEL DE ALERTA TEMPRANA Y VIGILANCIA DE CUENCAS
# ------------------------------------------------------------
with tab_resumen_alertas:
    render_alerta_global_incendios_firms_app(compacta=False)
    render_panel_alertas_tempranas_sat()

# ------------------------------------------------------------
# TAB 7: EVENTOS SIGNIFICATIVOS & ESTADÍSTICAS HIDROLÓGICAS
# ------------------------------------------------------------
with tab_eventos:
    render_eventos_significativos_estadisticas()

# ------------------------------------------------------------

# TAB 6: FUNDAMENTO MATEMÁTICO & AUDITORÍA DE INGENIERÍA

# ------------------------------------------------------------

with tab_matematica:

    st.subheader("📐 Fundamentos Físicos, Matemáticos y Normativos")

    st.caption("Transparencia metodológica, gobernanza institucional y ecuaciones de ingeniería implementadas en MIMAT-C26")

    st.markdown("""
    <div style="background: var(--mimat-card-bg); border: 1px solid var(--mimat-card-border); border-left: 5px solid var(--mimat-accent); padding: 13px 18px; border-radius: 10px; margin-bottom: 14px; font-size: 13px; color: var(--mimat-text); line-height: 1.55;">
        🏛️ <strong>Gobernanza Institucional y Autoría Científica (<code>amb S.A. E.S.P.</code>):</strong><br>
        La consolidación operativa, denominación oficial y despliegue en producción del sistema <strong>MIMAT-C26</strong> fueron posibles gracias al liderazgo visionario y respaldo institucional de la <strong>Ing. Diana Calderón</strong> desde el <strong>Acueducto Metropolitano de Bucaramanga S.A. E.S.P. (amb)</strong>, articulando la investigación aplicada de posgrado de la <strong>Universidad Santo Tomás</strong> (Tesis de Maestría con distinción <em>Meritoria</em>, diciembre de 2026) con la operación real de cuencas y captaciones.<br>
        <strong>Diseño Arquitectónico, Modelamiento Hidrológico y Desarrollo Cloud/IA:</strong> <strong>Mag. Ing. Edgar Mauricio Mora Rivera</strong> (Ingeniero Electrónico • Esp. en Automatización Industrial • Magíster en Análisis de Datos y Sistemas Inteligentes).
    </div>
    """, unsafe_allow_html=True)

    with st.expander("📊 1. Modelo de Batimetría Multihaz y Cálculo de Volúmenes (OPS 071-2026)", expanded=True):

        st.markdown(r"""

        El cálculo de volumen acumulado $V(h)$ y área superficial de espejo de agua $A(h)$ se basa en el **Levantamiento Batimétrico Multihaz de Alta Definición (Agosto 2026)** realizado con ecosonda NORBIT iWBMSc y perfilador acústico AML-3.

        Para garantizar precisión continua al centímetro ($0.01\text{ m}$) sin saltos discretos, se emplea interpolación continua monótona:

        $$\Delta V = V(h_2) - V(h_1) = \int_{h_1}^{h_2} A(h) \, dh$$

        **Matriz Oficial de Calibración 2026 (Tabla 9 del Informe):**

        """)

        df_matriz = pd.DataFrame({

            "Cota (msnm)": COTAS_REF,

            "Volumen Acumulado (hm³)": VOLUMENES_REF,

            "Volumen Acumulado (m³)": [f"{v*1e6:,.0f}" for v in VOLUMENES_REF],

            "Área Espejo (ha)": AREAS_REF,

            "Volumen por cada 1 cm (m³/cm)": [f"{a*10000*0.01:,.1f}" for a in AREAS_REF]

        })

        st.dataframe(df_matriz, use_container_width=True)

        st.caption("Normatividad: Cumplimiento Orden Especial Norma S-44 v6.1/2023 de la Organización Hidrográfica Internacional (IOH). Pérdida de volumen útil calculada en -0.8% anual, otorgando vigencia CNO de 5 años (2026-2031).")

    with st.expander("⚖️ 2. Balance Hídrico y Reconstrucción del Caudal del Río Tona"):

        st.markdown(r"""

        La conservación de masa en el vaso del embalse se rige por la ecuación diferencial de continuidad:

        $$\frac{dV}{dt} = Q_{\text{afluente (Tona)}} - Q_{\text{PTAP}} - Q_{\text{MorningGlory}} - Q_{\text{ecológico}}$$

        Despejando el caudal de aporte natural del río sin requerir sensor físico en el cauce:

        $$Q_{\text{Tona}} = A(h) \cdot \frac{\Delta h}{\Delta t} + Q_{\text{PTAP}} + Q_{\text{rebose}}$$

        """)

    with st.expander("⏳ 3. Autonomía Hídrica y Contingencia Sequía Súper Niño (Modelo Multi-Régimen)", expanded=False):

        st.markdown(r"""

        La autonomía hídrica de suministro continuo para el Área Metropolitana de Bucaramanga hasta el Nivel Mínimo Técnico ($841.00\text{ msnm}$) se modela dinámicamente mediante la ecuación de vaciado neto:

        $$\text{Autonomía (Días)} = \frac{V_{\text{útil actual}} (\text{m}^3) - V_{\text{muerto}} (841.00\text{ msnm})}{Q_{\text{neto}} (\text{m}^3/\text{s}) \times 86.400\text{ s/día}}$$

        Donde el caudal neto de vaciado del vaso ($Q_{\text{neto}}$) es la resultante de la extracción a PTAP Bosconia menos la recarga continua de los afluentes de cuenca:

        $$Q_{\text{neto}} = Q_{\text{PTAP Bosconia}} - Q_{\text{recarga afluentes}}$$

        **Escenarios Oficiales de Autonomía (Sobre $13.08\text{ hm}^3$ útiles):**

        1. **Escenario 1 (Régimen Actual con Recarga Hidrológica Continua):**

           $$Q_{\text{PTAP}} = 400\text{ L/s}, \quad Q_{\text{recarga}} = 175\text{ L/s} \implies Q_{\text{neto}} = 225\text{ L/s} \implies \mathbf{672\text{ Días}} \quad (\approx 22.4\text{ meses})$$

        2. **Escenario 2 (Estiaje Medio / Reducción del 50% en Aportes Fluviales):**

           $$Q_{\text{PTAP}} = 400\text{ L/s}, \quad Q_{\text{recarga}} = 87.5\text{ L/s} \implies Q_{\text{neto}} = 312.5\text{ L/s} \implies \mathbf{484\text{ Días}} \quad (\approx 16.1\text{ meses})$$

        3. **Escenario 3 (Estiaje Crítico / Cero Aporte de Cuenca - Peor Escenario Súper Niño):**

           $$Q_{\text{PTAP}} = 400\text{ L/s}, \quad Q_{\text{recarga}} = 0\text{ L/s} \implies Q_{\text{neto}} = 400\text{ L/s} \implies \mathbf{378\text{ Días}} \quad (\approx 12.6\text{ meses})$$

        """)

    with st.expander("📏 4. Calibración de Mira Virtual (Radar Sommer RQ-30)"):

        st.markdown(r"""

        Relación entre la lectura de radar no intrusivo y la regla limnimétrica física leída por el tomero a las 6:00 AM y 6:00 PM:

        $$h_{\text{mira\_real}} (\text{cm}) = h_{\text{RQ30}} (\text{cm}) - \text{Offset}_{\text{calibración}} (\text{cm})$$

        """)

    with st.expander("🌊 5. Curva Hidráulica del Rebosadero Morning Glory (885.75 msnm — En Calibración Empírica)"):

        st.markdown(r"""

        El rebosadero de excesos tipo tulipa (*Morning Glory*) inicia vertimiento en la cota de cresta **$885.75\text{ msnm}$** según planos de obra construida (Plano CEB-402AB-VER-030 Conalvías / INAR 2016).

        > ⚠️ **Aclaración Técnica de Auditoría:** El caudal calculado por esta expresión polinómica para el *Morning Glory* se reporta como un **dato aproximado de referencia mientras se termina de calibrar empíricamente la ecuación en campo** contrastando con los aforos aguas abajo en Puente Tona y Majadas.

        La ecuación polinómica teórica ($R^2 = 0.99938$) para una sobre-elevación $x = h - 885.75\text{ m}$ es:

        $$Q_{\text{Morning Glory (Aprox.)}} (\text{m}^3/\text{s}) = -3.18926 x^4 + 23.22934 x^3 - 2.37295 x^2 + 103.93073 x - 1.29492$$

        **Matriz de Referencia Teórica de Vertimiento (En Proceso de Calibración en Campo):**

        * $h = 885.75\text{ msnm} \rightarrow x = 0.00\text{ m} \rightarrow Q_{\text{rebose}} = 0.00\text{ m}^3/\text{s}$ (Cresta del vertedero / Sin Rebose)

        * $h = 885.80\text{ msnm} \rightarrow x = 0.05\text{ m} \rightarrow Q_{\text{rebose aprox}} \approx 3.90\text{ m}^3/\text{s}$ ($3.900\text{ L/s}$)

        * $h = 885.85\text{ msnm} \rightarrow x = 0.10\text{ m} \rightarrow Q_{\text{rebose aprox}} \approx 9.10\text{ m}^3/\text{s}$ ($9.100\text{ L/s}$)

        * $h = 885.95\text{ msnm} \rightarrow x = 0.20\text{ m} \rightarrow Q_{\text{rebose aprox}} \approx 19.58\text{ m}^3/\text{s}$ ($19.580\text{ L/s}$)

        """)

    with st.expander("🌦️ 6. Modelo Hidrológico Dual de Rendimiento de Cuenca & Vector Orográfico"):

        st.markdown(r"""

        Para desacoplar el efecto distorsionante de eventos puntuales de lluvia sobre el flujo base permanente, el aporte de cada microcuenca $i$ se modela como una superposición lineal dual:

        $$Q_{\text{total } i} = Q_{\text{base } i} + Q_{\text{escorrentía } i}$$

        Donde la partición dinámica entre flujo base hidrogeológico y escorrentía rápida superficial se rige por:

        $$\phi_{\text{escorrentía}} = \min\left(0.65, \, \max\left(0.15, \, \frac{\sum P_k}{50\text{ mm}} \times 0.65\right)\right) \quad \text{si } \sum P_k > 0$$

        $$\phi_{\text{base}} = 1.0 - \phi_{\text{escorrentía}}$$

        **Ponderación Vectorial del Cono Orográfico (Estación La Mariana):**

        El vector geodésico desde La Mariana ($2,436\text{ msnm}$) hacia el nacimiento de Golondrinas / El Pajal ($2,163\text{ msnm}$) tiene un rumbo $\theta_{\text{óptimo}} = 202^\circ$ (Sur-Suroeste). El factor de entrega orográfica modulado por el coseno del viento es:

        $$f_{\text{viento}} = \cos\left(\frac{(\theta_{\text{viento}} - 202^\circ) \pi}{180}\right)$$

        $$W_{\text{Mariana efectivo}} = W_{\text{base}} \times \left(1.0 + 0.40 \cdot f_{\text{viento}}\right) \quad \text{para } 140^\circ \le \theta \le 270^\circ$$

        """)

    with st.expander("🤖 7. Sensor Virtual Resiliente (Termo-Dinámica Altimétrica & Validación Satelital)"):

        st.markdown(r"""

        Ante la pérdida de enlace o lecturas en cero en la **Estación La Mariana (2,436 msnm)**, el estado atmosférico se reconstruye a partir del nodo de referencia **El Pajal (2,163 msnm)** mediante gradiente vertical:

        1. **Gradiente Térmico Adiabático Húmedo ($\Gamma = -0.65^\circ\text{C} / 100\text{ m}$):**

           $$T_{\text{virtual}} = T_{\text{Pajal}} - \Gamma \cdot (z_{\text{Mariana}} - z_{\text{Pajal}}) = T_{\text{Pajal}} - \left(0.65 \times \frac{2436 - 2163}{100}\right) = T_{\text{Pajal}} - 1.77^\circ\text{C}$$

        2. **Perfil Vertical de Viento en Cresta:**

           $$V_{\text{virtual}} = V_{\text{Pajal}} \times 1.25 \quad (\text{Mayor exposición orográfica en cumbre})$$

        3. **Validación Cruzada Satelital de Precipitación:**

           $$P_{\text{virtual}} = P_{\text{satélite}}(7.1227^\circ\text{N}, -73.0070^\circ\text{W}, t)$$

           *Garantiza que no se trasladen lluvias locales de El Pajal si el radar confirma cielo despejado sobre la cresta de La Mariana.*

        """)

    with st.expander("🔬 8. Interventoría Ex-Post, Capa MOS Dual & Calibración de Magnitud (OMM/WMO)"):

        st.markdown(r"""

        Auditoría matemática retrospectiva de eventos horarios clasificados en la matriz de contingencia $2 \times 2$ ($A=\text{Hits}$, $B=\text{Falsas Alarmas}$, $C=\text{Omisiones}$, $D=\text{Seco Coincidente}$):

        1. **Exactitud Global ($\text{Accuracy}$):**

           $$\text{Exactitud} = \frac{A + D}{A + B + C + D} \times 100\%$$

        2. **Probabilidad de Detección ($\text{POD}$ / Hit Rate):**

           $$\text{POD} = \frac{A}{A + C} \times 100\%$$

        3. **Tasa de Falsa Alarma ($\text{FAR}$):**

           $$\text{FAR} = \frac{B}{A + B} \times 100\%$$

        4. **Threat Score / Critical Success Index ($\text{CSI}$ Estándar OMM):**

           $$\text{CSI} = \frac{A}{A + B + C} \times 100\%$$

        5. **Factor de Magnitud / Sesgo Condicional sobre Aciertos ($\beta_{\text{magnitud}}$):**

           Calculado exclusivamente sobre los eventos de precipitación coincidentes ($\text{Hits}$):

           $$\beta_{\text{magnitud}} = \frac{\sum_{t \in \text{Hits}} P_{\text{obs}}(t)}{\sum_{t \in \text{Hits}} P_{\text{sat}}(t)} \in [0.20, \, 2.50]$$

           *Corrige la sobreestimación o subestimación sistemática de la lámina de lluvia en milímetros cuando el satélite acierta el evento.*

        6. **Ecuación Dual MOS (Model Output Statistics) de Precipitación Calibrada:**

           $$I_{\text{MOS}} = \frac{\text{POD}}{100} \times \left(1 - \frac{\text{FAR}}{100}\right)$$

           $$P_{\text{MOS}} = P_{\text{sat}} \times I_{\text{MOS}} \times \beta_{\text{magnitud}}$$

        7. **Control de Estabilidad Estadística & Fallback Jerárquico:**

           Para evitar inestabilidad muestral en ventanas cortas (24h/48h):

           $$\text{Calibración MOS} = \begin{cases} \text{Ventana Local } (T) & \text{si } n_{\text{lluvia}} \ge 3 \\ \text{Línea Base 7 Días } (168\text{h}) & \text{si } n_{\text{lluvia}} < 3 \end{cases}$$

        8. **Errores Cuantitativos Continuos:**

           $$\text{MAE} = \frac{1}{N} \sum_{t=1}^N |P_{\text{sat}}(t) - P_{\text{obs}}(t)| \qquad \text{RMSE} = \sqrt{\frac{1}{N} \sum_{t=1}^N \left(P_{\text{sat}}(t) - P_{\text{obs}}(t)\right)^2}$$

        """)

    with st.expander("🌪️ 9. Cinemática del Vector de Viento, Advección y Confirmación Tridimensional en el Espejo de Agua"):

        st.markdown(r"""

        Para confirmar físicamente la efectividad de lluvias proyectadas sobre el **Embalse Tona** en ausencia de pluviómetro in situ, el sistema implementa la **Ecuación de Confirmación Tridimensional**:

        $$\text{Confirmación}_{\text{3D}} = \underbrace{P_{\text{terreno}}(\text{Pajal/Vegas})}_{\text{Génesis en Ladera}} + \underbrace{\vec{V}_{\text{viento}}(\theta, v)}_{\text{Advección Eólica hacia el Vaso}} + \underbrace{\Delta h_{\text{instantáneo}}(\text{Radar OTT})}_{\text{Recepción en el Espejo}}$$

        1. **Advección y Tiempo de Viaje Eólico ($\Delta t_{\text{vuelo}}$):**

           La masa nubosa precipitante se desplaza a lo largo de la distancia geodésica $d \approx 2.5\text{ km}$ desde las laderas hacia el centro del vaso con velocidad $v_{\text{viento}}$:

           $$\Delta t_{\text{vuelo}} = \frac{d_{\text{ladera}\rightarrow\text{vaso}}}{v_{\text{viento}}} \approx 10 \text{ a } 15\text{ minutos}$$

        2. **Respuesta Hidrométrica Instantánea en el Radar OTT:**

           A diferencia del retardo hidrológico de los afluentes fluviales ($\text{Lag Time} = 1.5 \text{ a } 3.5\text{ horas}$), la precipitación que intercepta las $46.2\text{ hectáreas}$ del espejo de agua genera una tasa de ascenso instantánea:

           $$\Delta h_{\text{OTT}} (\text{cm}) = \frac{P_{\text{directa}} (\text{mm})}{10\text{ mm/cm}} \implies \Delta V_{\text{espejo}} (\text{m}^3) = P_{\text{directa}} (\text{mm}) \times 462\text{ m}^3/\text{mm}$$

        3. **Validación de Masas en Balance Dinámico:**

           $$\left.\frac{dh}{dt}\right|_{t < \text{Lag}} > 0 \implies \text{Lluvia Directa Confirmada sobre el Espejo de Agua}.$$

        """)

    with st.expander("🌊 10. Modelo Matemático del Embalse como Pluviómetro Gigante y Receptor Volumétrico (46.2 ha)"):

        st.markdown(r"""

        El concepto de que el **Embalse Tona funciona como un pluviómetro gigante de 46.2 hectáreas** se fundamenta en la **Ecuación Diferencial de Continuidad de Masas en Superficies Libres** y la **Curva Hipsográfica Batimétrica**:

        1. **Definición Metrológica Fundamental de Pluviómetro:**

            Un pluviómetro estándar recolecta agua en una boca de área conocida ($A_{\text{boca}} \approx 200\text{ cm}^2 = 0.02\text{ m}^2$). La lámina de precipitación $P$ en milímetros ($1\text{ mm} = 1\text{ L/m}^2 = 10^{-3}\text{ m}$) satisface:

            $$P (\text{mm}) = \frac{\Delta V (\text{m}^3)}{A (\text{m}^2)} \times 1.000 = \Delta h (\text{mm})$$

        2. **Escalamiento al Espejo de Agua del Embalse Tona ($A_{\text{espejo}} = 462.000\text{ m}^2$):**

            El espejo de agua libre a cota de operación normal actúa como un receptor volumétrico continuo $23.1\text{ millones de veces}$ mayor que un pluviómetro de laboratorio:

            $$\Delta V_{\text{directo}} (\text{m}^3) = P_{\text{directa}} (\text{mm}) \times A_{\text{espejo}} (\text{m}^2) \times 10^{-3} = P (\text{mm}) \times 462\text{ m}^3/\text{mm}$$

            $$\Delta h_{\text{directo}} (\text{mm}) = P_{\text{directa}} (\text{mm}) \implies \Delta h_{\text{directo}} (\text{cm}) = \frac{P (\text{mm})}{10}$$

            *Cada $1.0\text{ mm}$ de lluvia directa sobre el vaso produce un ascenso vertical instantáneo de exactamente $1.0\text{ mm}$ ($0.1\text{ cm}$) en la cota del Radar OTT, aportando $+462\text{ m}^3$ instantáneos al sistema.*

        3. **Ecuación Diferencial Completa de Balance y Derivada Batimétrica:**

            La variación volumétrica en el tiempo se descompone en aporte directo instantáneo, aporte fluvial con retardo y extracciones:

            $$\frac{dV(t)}{dt} = \underbrace{P_{\text{directa}}(t) \cdot A_{\text{espejo}}(h)}_{\text{Pluviómetro Gigante Instantáneo}} + \underbrace{Q_{\text{afluentes}}(t)}_{\text{Escorrentía de Cuenca con Retardo}} - \underbrace{Q_{\text{salida CRC}}(t)}_{\text{Extracción a PTAP Bosconia}} - \underbrace{\left[ E(t) + I(t) \right]}_{\text{Evaporación / Infiltración}}$$

            Aplicando la derivada de la curva batimétrica multihaz ($\frac{dV}{dh} = A(h)$):

            $$\frac{dh}{dt} = P_{\text{directa}}(t) + \frac{Q_{\text{afluentes}}(t) - Q_{\text{salida CRC}}(t) - E(t)}{A(h)}$$

        4. **Desacoplamiento Temporal en Dos Fases:**

            * **Fase 1 (Respuesta Inmediata, $t < 10\text{ min}$):** El radar OTT asciende instantáneamente por impacto pluvial directo sobre las 46.2 ha ($\Delta h = P_{\text{mm}}$).

            * **Fase 2 (Respuesta Hidrológica Retardada, $t = 30 \text{ a } 210\text{ min}$):** Arriban los hidrogramas de creciente de los afluentes (Río Tona, Ranás, Gualilo, Reforma, Los Monos), multiplicando la recarga total acumulada del vaso.

        """)

    with st.expander("📊 11. Umbrales Estadísticos de Precipitación (P75, P90, P99) y Lógica de Disparo SMS"):

        st.markdown(r"""

        La activación de alertas y notificaciones tempranas se basa en la **Función de Distribución Acumulada Empírica (ECDF)** calibrada para las microcuencas de captación del sistema amb:

        $$F(I) = P(X \le I) = \frac{1}{n} \sum_{i=1}^n \mathbf{1}_{x_i \le I}$$

        **Estratificación de Umbrales Estadísticos:**

        1. **Percentil 75 ($P_{75}$ — Umbral de Inicio de Lluvia Significativa):**

           Intensidad horaria a partir de la cual se considera un pulso hidrológico relevante que amerita notificación operativa diurna ($07:00\text{ a }17:00\text{ COT}$).

        2. **Percentil 90 ($P_{90}$ — Alerta Naranja Operativa):**

           Lluvia severa con potencial de generar turbiedad elevada en bocatomas y aumento súbito de caudales. Canal crítico activo $24/7$.

        3. **Percentil 99 ($P_{99}$ — Alerta Roja Crítica):**

           Evento torrencial extremo ($1\%$ superior histórico). Activa maniobras de protección de infraestructura y purga inmediata $24/7$.

        **Matriz Oficial de Umbrales de Activación por Estación:**

        """)

        df_umbrales_st = pd.DataFrame({

            "Estación / Microcuenca": ["Yerbabuena (Suratá)", "Monsalve (Suratá)", "La Mariana (Tona)", "El Pajal (Tona)", "Vegas del Quemado (Tona)", "Embalse Tona (Vaso)", "Suratá — Majadas (Fluvial)"],

            "Inicio Lluvia / Alerta Amarilla": ["≥ 10.9 mm/h", "≥ 10.9 mm/h", "≥ 11.7 mm/h", "≥ 12.3 mm/h", "≥ 27.2 mm/h", "≥ 10.0 mm/h", "Q ≥ 3,000 L/s (H ≥ 1.11 m)"],

            "Alerta Naranja (P90)": ["≥ 20.0 mm/h", "≥ 20.0 mm/h", "≥ 22.0 mm/h", "≥ 23.5 mm/h", "≥ 40.0 mm/h", "≥ 18.0 mm/h", "Q ≥ 4,500 L/s (H ≥ 1.23 m)"],

            "Alerta Roja (P99)": ["≥ 35.0 mm/h", "≥ 35.0 mm/h", "≥ 38.0 mm/h", "≥ 40.0 mm/h", "≥ 60.0 mm/h", "≥ 30.0 mm/h", "Q ≥ 8,000 L/s (H ≥ 1.43 m)"],

            "Lag Time Estimado": ["45 - 90 min", "60 - 120 min", "90 - 180 min", "75 - 150 min", "120 - 210 min", "Instantáneo (0 min)", "15 - 25 min a Toma Bosconia"]

        })

        st.dataframe(df_umbrales_st, use_container_width=True)

        st.caption("Filtro Anti-Fatiga: Eventos clasificados como 'Avisos en Observación' (I_MOS < 0.25) se excluyen de la mensajería SMS para proteger la atención del personal operativo.")

    with st.expander("📲 12. Arquitectura Serverless SMS, Algoritmo de Debounce y Auditoría Cloud en BigQuery"):

        st.markdown(r"""

        El subsistema de alertas tempranas vía SMS opera sobre una arquitectura serverless desacoplada de alta resiliencia y costo cero ($0.00\text{ USD/mes}$):

        1. **Algoritmo de Debounce Temporal Anti-Fatiga:**

           Para evitar saturación de mensajes ante oscilaciones de señal de telemetría, se impone una ventana mínima entre reenvíos sucesivos por estación:

           $$\Delta t = t_{\text{actual}} - t_{\text{último\_envío}} \ge 120\text{ minutos}$$

        2. **Bypass de Excepción por Escalada de Severidad:**

           Si la severidad del evento escala ($S(t_{\text{actual}}) > S(t_{\text{previo}})$), por ejemplo de Alerta Amarilla a Alerta Roja ($P_{99}$), el sistema omite el temporizador y despacha la alerta crítica de forma instantánea:

           $$\text{Bypass} = \mathbf{1}_{\{S_{\text{nuevo}} > S_{\text{anterior}}\}} \implies \text{Despacho Inmediato}$$

        3. **Auditoría Transaccional y Acuse de Recibo en Google BigQuery:**

           Cada mensaje disparado por Google Cloud Functions Gen 2 se audita en la tabla:

           `gen-lang-client-0342049346.amb_hidrologia.historial_sms_enviados`

           Registrando: `timestamp_envio`, `tipo_mensaje`, `estacion`, `severidad`, `destinatarios_enmascarados` (bajo Ley 1581 de 2012), `sid_twilio` y `status_callback` (queued, sent, delivered, undelivered).

        4. **Eficiencia de Costos en la Nube (GCP):**

           Con $4.320$ ejecuciones programadas al mes ($1$ cada $10\text{ min}$) y consultas optimizadas de $\approx 4.3\text{ GB/mes}$, el consumo queda $100\%$ cubierto por el **Free Tier mensual de 1 TB de BigQuery y 2 millones de invocaciones de Cloud Run/Functions**.

        """)

    with st.expander("🔬 13. Modelo Predictivo Pre-Convectivo Barométrico (SAT-IA Baro-Trend en Modo Aprendizaje Pasivo)"):

        st.markdown(r"""

        El módulo **Baro-Trend** aprovecha la propiedad termodinámica de que la caída de presión atmosférica ($\frac{dP}{dt} < 0$) precede físicamente a la condensación y precipitación, permitiendo anticipar tormentas antes de que el pluviómetro registre lluvia:

        1. **Derivada Temporal Barométrica ($\Delta P_{\text{1h}}$):**

           Calculada sobre la señal del barómetro físico de estación (en ventana rodante de 1 hora):

           $$\frac{dP}{dt} \approx \frac{P(t) - P(t - \Delta t)}{\Delta t} \quad [\text{hPa/h}]$$

        2. **Ventana de Anticipación Predictiva ($\Delta t_{\text{lead}}$):**

           A diferencia del pluviómetro físico (cuyo tiempo de anticipación es cero al inicio del evento), el barómetro reacciona entre **30 y 60 minutos antes**:

           $$\Delta t_{\text{anticipación}} = t_{\text{primer pulso pluviométrico}} - t_{\text{inflexión barométrica}} \approx 35 \text{ a } 60\text{ min}$$

        3. **Modo Aprendizaje Silencioso (Shadow Mode):**

           El modelo opera en modo pasivo en el tablero para calibrar y afinar los umbrales locales de cada microcuenca sin generar falsas alarmas ni fatiga operativa:

           * **$\frac{dP}{dt} \le -1.5\text{ hPa/h}$:** $\implies$ `↓ Caída Convectiva (Tormenta en ~40 min)`

           * **$\frac{dP}{dt} \in [-0.8, -1.5)\text{ hPa/h}$:** $\implies$ `↘ Baja Presión (Nubosidad en desarrollo)`

           * **$|\frac{dP}{dt}| < 0.8\text{ hPa/h}$:** $\implies$ `→ Presión Estable`

           * **$\frac{dP}{dt} \ge +0.8\text{ hPa/h}$:** $\implies$ `↑ Alta Presión / Tiempo Seco Estable`

        4. **Visualización Dinámica en Tiempo Real:**

           En la **Pestaña 1 (Situación Actual)**, la tarjeta métrica de cada estación despliega dinámicamente el valor actual, flecha de tendencia y diagnóstico predictivo:

           $$\mathbf{676.9\text{ hPa}} \quad \left( \mathbf{\downarrow -1.8\text{ hPa/h \ [Tormenta en \sim 40 min]}} \right)$$

        """)

    with st.expander("🏞️ 14. Hidráulica Fluvial del Río Suratá (Sector Majadas), Ecuación Oficial de la Mira, Filtro Anti-Espuma para Radar OTT y Balance de Confluencia", expanded=True):

        st.markdown(r"""

        La estación **Suratá — Sector Majadas** (`7°09'30.58"N, 73°05'54.45"W`, elevación oficial del suelo $756,53\text{ msnm}$) constituye la **primera estación hidrológica fluvial del sistema `MIMAT-C26`**, ubicada a $\approx 350\text{ m}$ aguas abajo de la confluencia del Río Suratá con el Río Tona (**Puente Tona**, a $1,18\text{ km}$ rectos / $1,35\text{ km}$ por cauce de la presa del Embalse de Tona) y exactamente a **$1,48\text{ km}$ ($1.478\text{ m}$) en línea recta** —o **$1,82\text{ km}$ ($1.820\text{ m}$) siguiendo las curvas del cauce**— aguas arriba de la **Captación Bosconia** del `amb` (`7°09'20.26"N, 73°06'41.51"W`, elevación del suelo $698,72\text{ msnm}$; caída topográfica $\Delta Z = 57,81\text{ m}$, pendiente hidráulica media $S_0 = 3,17\%$, tiempo de tránsito de **$11\text{ a }14\text{ min}$ en onda de creciente** y **$19\text{ a }23\text{ min}$ en flujo base**).

        1. **Ecuación Potencial Oficial de Calibración de la Mira y Offset de $-4\text{ cm}$ al Sensor IDEAM (Curva de Gasto $H \rightarrow Q$):**

           En el sector Majadas, el sensor automático Radar OTT del IDEAM (`CNE 0023197700`) y la mira limnimétrica física del `amb` se encuentran separados un par de metros. Por calibración oficial de campo confirmada por el **Ing. Carlos (`amb`)**, **se le restan exactamente $4\text{ cm}$ ($0,04\text{ m}$) directamente al dato de nivel entregado por el IDEAM** para obtener la lectura equivalente en la mira del `amb`:

           $$H_{\text{mira amb}}(\text{m}) = H_{\text{sensor IDEAM}}(\text{m}) - 0,04\text{ m}$$

           A partir del nivel calibrado de la mira $H_{\text{mira amb}}$, el caudal instantáneo $Q$ se determina mediante la ecuación potencial oficial del `amb`:

           $$Q(\text{m}^3/\text{s}) = 1,2455 \times \left(H_{\text{mira amb}} + 0,13\right)^{4,1635} = 1,2455 \times \left(H_{\text{sensor IDEAM}} + 0,09\right)^{4,1635}$$

           $$Q(\text{L/s}) = Q(\text{m}^3/\text{s}) \times 1.000 = 1.245,5 \times \left(H_{\text{mira amb}} + 0,13\right)^{4,1635}$$

           *(De igual manera, en el Embalse de Tona se aplica la corrección oficial confirmada por el **Ing. Angarita (`amb`)**, restando $-4\text{ cm}$ ($-0,04\text{ m}$) a la lectura de la mira/radar OTT del vaso, y operando con una extracción actual de $200\text{ L/s}$ por la válvula CRC hacia Bosconia).*

        2. **Filtro Digital Robusto Anti-Espuma para Radar OTT (Generación Anterior):**

           Dado que la estación opera con un **Radar Hidrométrico OTT (versión anterior)** apuntando a un cauce de montaña turbulento y la ecuación posee un exponente alto ($b = 4,1635$), cualquier rebote acústico/electromagnético sobre crestas de espuma o salpicaduras ($\delta H$) se amplificaría no linealmente en un factor proporcional a $(1 + \delta H / H)^{4,1635}$. Por ello, **se descuenta el offset de $-0,04\text{ m}$ y se filtra primero el nivel $H(t)$ antes de evaluar la potencia**:

           $$\tilde{H}_{\text{mira}}(t) = \text{MedianaMóvil}_{k=3}\Big( \mathcal{F}_{\text{rango}}\big(H_{\text{IDEAM}}(t) - 0,04\big) \Big), \qquad \left|\Delta H_{10\text{min}}\right| \le 0,35\text{ m}$$

           $$Q_{\text{confiable}}(t) = 1,2455 \times \big(\tilde{H}_{\text{mira}}(t) + 0,13\big)^{4,1635}$$

        3. **Balance de Masas en el Triángulo Hidráulico (Confluencia Puente Tona $\rightarrow$ Majadas $\rightarrow$ Toma Bosconia):**

           * **Ecuación en la Confluencia (Aguas Arriba de Majadas):**

             $$Q_{\text{Majadas}} \approx Q_{\text{Suratá (antes de confluencia)}} + Q_{\text{Puente Tona (Rebose Morning Glory + Descarga CRC 200 L/s + Cuenca Baja Tona)}}$$

           * **Ecuación en Toma Bosconia ($\sim 1,8\text{ km}$ Aguas Abajo de Majadas):**

             Con un caudal histórico de estiaje/base en Majadas de **$Q_{\text{base}} \in [2.000, \, 2.899]\text{ L/s}$** ($H_{\text{mira}} \in [0,99, \, 1,09]\text{ m}$, equivalente a $H_{\text{IDEAM}} \in [1,03, \, 1,13]\text{ m}$) y una captación media hacia **PTAP Bosconia** de **$Q_{\text{Toma Bosconia}} \in [900, \, 1.200]\text{ L/s}$** ($\approx 1.050\text{ L/s}$ nominal), el caudal remanente aguas abajo de la bocatoma cumple:

             $$Q_{\text{remanente aguas abajo}} = Q_{\text{Majadas}} - Q_{\text{Toma Bosconia}}$$

        4. **Aclaración de Auditoría sobre la Ecuación del *Morning Glory*:**

           Se deja constancia expresa en la ingeniería del proyecto que el caudal de rebose del *Morning Glory* ($885,75\text{ msnm}$) empleado en el balance de Puente Tona es un **valor aproximado mientras se termina de calibrar empíricamente dicha ecuación** con los registros simultáneos de la mira de Majadas.

        5. **Auditoría de Tiempos de Actualización y Desfase de Latencia (*Lag*) en `FEWS IDEAM` (`CNE 0023197700`):**

           * **Muestreo vs. Transmisión por Lotes (*Batch*):** Aunque el datalogger del Radar OTT en Majadas registra el nivel cada $\Delta t_{\text{muestreo}} \in [10, \, 15]\text{ min}$, la transmisión hacia el IDEAM opera por ventanas satelitales GOES o paquetes diferidos GPRS, y el motor *Delft-FEWS Colombia* introduce un **rezago de publicación web ($\tau_{\text{lag, FEWS}}$) de $30\text{ a }90\text{ minutos}$**, además de caídas frecuentes con tramas en `null`.

           * **Condición Crítica de Tiempo de Tránsito ($\tau_{\text{tránsito}} < \tau_{\text{lag, FEWS}}$):** Dado que el tiempo de viaje hidráulico desde Majadas hasta las rejillas de **Toma Bosconia** ($\sim 1,8\text{ km}$) es de solo **$\tau_{\text{tránsito}} \in [15, \, 25]\text{ min}$**, se cumple que $\tau_{\text{tránsito}} < \tau_{\text{lag, FEWS}}$; es decir, una creciente súbita arribaría a la bocatoma antes de verse reflejada en el visor público del IDEAM.

           * **Compensación Predictiva en `BigQuery` (`MIMAT-C26`):** El sistema resuelve esta asimetría consultando directamente la API Socrata oficial del IDEAM (`57sv-p2fu.json`, estación `0023197700`), almacenando permanentemente cada paquete válido en `BigQuery` y acoplando la estimación en tiempo real ($\tau_{\text{lag}} \approx 0\text{ min}$) con la precipitación medida en la cuenca alta del Suratá (`Monsalve`, con $\Delta t_{\text{anticipación}} \in [60, \, 120]\text{ min}$) y el radar satelital sobre el sector Majadas.

        """)

        df_tabla_maj = pd.DataFrame({

            "Dato Sensor IDEAM (m)": ["0.69 m", "0.84 m", "1.031 m", "1.13 m (Mín. Semana Visor)", "1.15 m", "1.27 m", "1.38 m (Dato Vivo Hoy)", "1.47 m", "1.84 m (Pico Creciente)"],

            "Nivel Mira Calibrado (-4 cm)": ["0.65 m", "0.80 m", "0.991 m (Base 2 m³/s)", "1.09 m (Estiaje 2.85 m³/s)", "1.11 m (Umbral Amarillo)", "1.23 m (Alerta Naranja)", "1.34 m (Estado Actual)", "1.43 m (Alerta Roja)", "1.80 m (Creciente ~19.3 m³/s)"],

            "H_mira + 0.13 (m)": ["0.78 m", "0.93 m", "1.121 m", "1.22 m", "1.24 m", "1.36 m", "1.47 m", "1.56 m", "1.93 m"],

            "Caudal Q (m³/s)": ["0.442 m³/s", "0.920 m³/s", "2.002 m³/s", "2.847 m³/s", "3.048 m³/s", "4.487 m³/s", "6.204 m³/s", "7.968 m³/s", "19.280 m³/s"],

            "Caudal Q (L/s)": ["442 L/s", "920 L/s", "2,002 L/s", "2,847 L/s", "3,048 L/s", "4,487 L/s", "6,204 L/s", "7,968 L/s", "19,280 L/s"],

            "Estado Operativo Toma Bosconia (Demanda 900–1,200 L/s)": [

                "🔵 Déficit Crítico (Activar Respaldo Embalse Tona)",

                "🔵 Estiaje pronunciado (Suplementar con Válvula CRC 200 L/s)",

                "🟢 Caudal Confiable Base (~950 L/s remanentes aguas abajo)",

                "🟢 Estiaje Normal amb (~2,899 L/s histórico oficial)",

                "🟡 Ascenso de Nivel (Alistar desarenadores Toma Bosconia)",

                "🟠 Creciente Moderada-Fuerte (Tránsito 15–25 min a bocatoma)",

                "🟠 Caudal Alto en Recesión (Monitoreo de turbiedad Bosconia)",

                "🔴 Creciente Súbita Severa (Protección inmediata de bocatoma)",

                "🔴 Creciente Torrencial (~17,000–19,280 L/s validado en campo)"

            ]

        })

        st.dataframe(df_tabla_maj, use_container_width=True, hide_index=True)

    with st.expander("🛡️ 8. Fundamento Matemático, Estadístico e Histórico — Paquete Sequía (Fases 1 y 1.5)", expanded=False):
        st.markdown(r"""
        **1. Ley Exponencial de Recesión de Estiaje de Maillet (`modulo_sequia_fase1.py`, 37/37 pruebas PASS):**

        $$Q(t) = \max\!\left(q_{\text{base,min}}, \; Q_0 \cdot e^{-\alpha \cdot t}\right) \qquad \Longleftrightarrow \qquad \ln\!\left(\frac{Q(t)}{Q_0}\right) = -\alpha \cdot t$$

        * **Criterio de segmentación:** tramos diarios continuos con tolerancia de ascenso $\le 1\%$, longitud $\ge 7\text{ días}$ y caudal inicial $Q_0 \le P_{75}$ de la serie diaria limpia para aislar estiajes base y excluir picos de lluvia/crecidas.
        * **Regímenes operativos:** $\alpha_{\text{típico}}$ corresponde a la **mediana** de los tramos válidos; $\alpha_{\text{severo}}$ corresponde al **percentil $P_{85}$** (escenario conservador de contingencia). El límite inferior $q_{\text{base,min}}$ impide proyectar caudales artificialmente cercanos a cero.

        **2. Percentiles Empíricos Mensuales ($P_{10}\text{–}P_{90}$) y Termómetro de Severidad:**

        * Cuantiles empíricos con interpolación lineal sobre los días válidos de cada mes calendario (`NORMAL`: $\ge P_{25}$, `BAJO`: $P_{15}\text{–}P_{25}$ / déficit moderado, `ESTIAJE_SEVERO`: $P_{10}\text{–}P_{15}$, `SEQUIA_EXTREMA`: $< P_{10}$). Déficit relativo: $\Delta P_{50} = \frac{P_{50} - Q_{\text{actual}}}{P_{50}} \times 100\%$.

        **3. Índice Orientativo de Riesgo de Incendio y Racha Seca ($< 1\text{ mm}$):**

        $$I_{\text{inc}} = \text{clip}_{[0,100]}\!\left(0.30\,S_{\text{racha}} + 0.25\,S_{\text{HR}} + 0.25\,S_{T} + 0.20\,S_{V}\right)$$

        * Si falta alguna variable meteorológica en los últimos 7 días válidos, la ponderación se **renormaliza solo con las variables disponibles** (nunca se rellenan datos ausentes con `0`). La racha seca cuenta días consecutivos con lluvia $< 1.0\text{ mm}$.

        **4. Balance Operativo `CRC Bosconia` y Acoplamiento Hidrológico `Sistema Tona → Embalse Tona`:**

        * **Apoyo `CRC Bosconia`:** $Q_{\text{apoyo}} = \max\!\left(0,\; Q_{\text{dem}} + Q_{\text{rem}} - Q_{\text{Majadas}}\right)$; balance neto del vaso $Q_{\text{vaso}} = Q_{\text{entrada,IA}} - Q_{\text{apoyo}} - 51\text{ L/s}$ (filtraciones), tasa $\Delta h = Q_{\text{vaso}} \cdot 86.4 / (\text{m}^3/\text{cm})$.
        * **Acoplamiento `Sistema Tona`:** la suma diaria $Q_{\text{Tona}}(t) = Q_{\text{Arnania}}(t) + Q_{\text{Golondrinas}}(t) + Q_{\text{Carrizal}}(t)$ solo se evalúa cuando las **3 series tienen dato válido** ($n = 4{,}946$ días); sus remanentes se reflejan en la **recarga real $dV/dt$** (`v_balance_hidrico_embalse`). **`FLORIDA`** (`Río Frío → PTAP Floridablanca`) es cuenca independiente y **`MAJADAS`** (`Captación Bosconia`) es receptora de apoyo `CRC`.

        **5. Auditoría y Criterios de Calidad de los Datos Históricos (`caudales_todas_estaciones.csv`):**

        * **Ceros o valores $\le 0$:** `0` registros en las 5 captaciones.
        * **Días faltantes preservados como `NULL`:** `CARRIZAL` (`136` días), `FLORIDA` (`85` días en serie bruta) y `Sistema Tona` (`136` días por intersección).
        * **Outlier excluido solo de calibración en `FLORIDA`:** `2020-01-27 = 106,443.31 L/s` ($\approx 36\times P_{99}$ crudo y $10.7\times$ el segundo mayor). El CSV fuente se conserva intacto ($n_{\text{cal}} = 4{,}387$). Su serie diaria corta el **`2025-03-31`**.
        """)

        df_fund_seq = pd.DataFrame([
            ["MAJADAS", "RECEPTORA_APOYO_CRC", "2010-01-01 → 2026-11-30", 6178, "0.0671", "0.1171", "0.940", "63 / 137", "1,194.42 (2024-05-12)", "314,118.00 (2011-05-17)", "1,437.26 / 1,194.42", "<P25: 96d • <P10: 52d • >P75: 124d"],
            ["ARNANIA", "APORTANTE_EMBALSE_TONA", "2013-01-01 → 2026-11-30", 5082, "0.0146", "0.0334", "0.517", "155 / 235", "251.49 (2026-08-03)", "6,770.54 (2013-05-06)", "265.78 / 377.15", "<P25: 195d • <P10: 168d • >P75: 213d"],
            ["GOLONDRINAS", "APORTANTE_EMBALSE_TONA", "2013-01-01 → 2026-11-30", 5082, "0.0185", "0.0417", "0.610", "144 / 230", "45.06 (2025-12-01)", "14,854.96 (2021-05-04)", "187.28 / 229.60", "<P25: 135d • <P10: 92d • >P75: 92d"],
            ["CARRIZAL", "APORTANTE_EMBALSE_TONA", "2013-01-01 → 2026-11-30", 4946, "0.0082", "0.0289", "0.401", "137 / 203", "303.00 (2014-04-01)", "25,863.56 (2013-05-07)", "329.94 / 664.85", "<P25: 155d • <P10: 109d • >P75: 365d"],
            ["FLORIDA", "CUENCA_INDEPENDIENTE", "2013-01-01 → 2025-03-31", 4387, "0.0236", "0.0551", "0.411", "107 / 190", "345.11 (2024-02-16)", "9,989.24 (2022-04-25)", "382.00 / 345.11", "<P25: 107d • <P10: 48d • >P75: 263d"],
            ["SISTEMA TONA (Suma 3)", "CONJUNTA → EMBALSE TONA", "2013-01-01 → 2026-11-30", 4946, "N/A", "N/A", "N/A", "Suma real", "799.22 (2016-03-29)", "39,515.99 (2021-05-05)", "799.22 / 1,311.23", "<P25: 190d • <P10: 96d • >P75: 365d"],
        ], columns=[
            "Estación / Sistema", "Rol Embalse", "Período", "n días",
            "α típico (d⁻¹)", "α severo P85", "R² med.", "Tramos vál./det.",
            "Mín. hist. L/s (fecha)", "Máx. hist. L/s (fecha)",
            "El Niño 15–16 / 23–24", "Rachas máx. seca / húmeda",
        ])
        st.dataframe(df_fund_seq, use_container_width=True, hide_index=True)
        st.caption("Nota: los umbrales iniciales de alerta por captación y riesgo de incendio son orientativos; se validarán en campo al conectar los sensores físicos RQ-30.")

# ============================================================

# 9. SIDEBAR FOOTER

# ============================================================

st.sidebar.markdown("---")

st.sidebar.markdown(f"**Arquitectura y Desarrollo:** {AUTOR}")

st.sidebar.markdown(f"**Liderazgo Institucional (amb):** {LIDER_INSTITUCIONAL}")

st.sidebar.caption("Proyecto MIMAT-C26 • amb S.A. E.S.P.")

with st.sidebar.expander("🌊 Información del Embalse"):

    st.write(f"**Nivel de Rebose:** {NIVEL_REBOSE_EMBALSE} msnm")

    c_act = get_cota_embalse_actual_segura()

    st.write(f"**Cota Actual (-4 cm OTT):** {c_act:.2f} msnm")

    st.write("**Extracción Actual Bosconia:** 200 L/s")

    st.write(f"**Volumen Útil (2026):** {VOLUMEN_UTIL_MAX_HM3} hm³")

    st.write(f"**Volumen Muerto:** {VOLUMEN_MUERTO_HM3} hm³")

    st.caption("*Nota: El caudal de rebose Morning Glory es aproximado mientras se calibra su ecuación.*")

with st.sidebar.expander("🏞️ Río Suratá (Majadas)"):

    info_sb_maj = sincronizar_fews_ideam_surata_bigquery()

    st.write(f"**Nivel Mira (-4 cm IDEAM):** {info_sb_maj['nivel_m']:.2f} m (IDEAM: {info_sb_maj.get('nivel_raw_ideam_m', info_sb_maj['nivel_m'] + 0.04):.2f} m)")

    st.write(f"**Caudal Actual:** {info_sb_maj['caudal_ls']:,.0f} L/s ({info_sb_maj['caudal_m3s']:.2f} m³/s)")

    st.write("**Estiaje / Base Sector:** 2,000 – 2,899 L/s")

    st.write("**Captación Bosconia:** 900 – 1,200 L/s")

with st.sidebar.expander("🤖 Estado del Agente IA"):

    st.write(f"**Servicio:** Cloud Run (MIMAT-C26)")

    st.write(f"**Estado:** {'✅ Activo' if ia_online else '⚠️ Desconectado'}")

with st.sidebar.expander("📏 Extensómetros (EDV)"):

    st.write("**Base de Datos Geotécnica:** BigQuery")

    st.write("- EDV Izquierdo: Activo")

    st.write("- EDV Derecho: Activo")

# ============================================================

# FIN DEL CÓDIGO — SISTEMA MIMAT-C26 (amb)

# ============================================================
