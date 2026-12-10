import math
from pathlib import Path
import re
import time
import unicodedata
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="DiGratis SP",
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="collapsed",
)

TEMAS_PADRAO = ["Parques", "Teatro", "Cinema", "Exercício", "Alimentação"]
FAIXAS_PRECO = ["Evento Gratuito", "Preço Popular", "Preço Normal"]

ICONES_TEMA_SVG = {
    "Alimentação": """
        <svg class="tema-icone-svg" viewBox="0 0 48 48" aria-hidden="true">
          <circle class="t-bubble" cx="24" cy="24" r="21" />
          <path class="t-line" d="M 16 15 V 22 C 16 25 20 25 20 22 V 15 M 18 15 V 34" />
          <path class="t-line" d="M 30 34 V 15 C 34 15 34 24 30 25" />
        </svg>
    """,
    "Parques": """
        <svg class="tema-icone-svg" viewBox="0 0 48 48" aria-hidden="true">
          <circle class="t-bubble" cx="24" cy="24" r="21" />
          <path class="t-line" d="M 24 13 C 17 13 14 18 16 23 C 12 26 14 31 20 31 H 28 C 34 31 36 26 32 23 C 34 18 31 13 24 13 Z" />
          <path class="t-line" d="M 24 31 V 36 M 20 36 H 28" />
        </svg>
    """,
    "Teatro": """
        <svg class="tema-icone-svg" viewBox="0 0 48 48" aria-hidden="true">
          <circle class="t-bubble" cx="24" cy="24" r="21" />
          <path class="t-line" d="M 15 15 C 21 13 27 13 33 15 V 25 C 33 32 24 36 24 36 C 24 36 15 32 15 25 Z" />
          <path class="t-line" d="M 19.5 21 Q 21 18.5 22.5 21 M 25.5 21 Q 27 18.5 28.5 21" />
          <path class="t-line" d="M 20 27 Q 24 31 28 27" />
        </svg>
    """,
    "Cinema": """
        <svg class="tema-icone-svg" viewBox="0 0 48 48" aria-hidden="true">
          <circle class="t-bubble" cx="24" cy="24" r="21" />
          <rect class="t-line" x="14" y="17" width="20" height="16" rx="2" />
          <line class="t-line" x1="14" y1="22" x2="34" y2="22" />
          <line class="t-line" x1="19" y1="17" x2="22" y2="22" />
          <line class="t-line" x1="26" y1="17" x2="29" y2="22" />
        </svg>
    """,
    "Exercício": """
        <svg class="tema-icone-svg" viewBox="0 0 48 48" aria-hidden="true">
          <circle class="t-bubble" cx="24" cy="24" r="21" />
          <line class="t-line" x1="17" y1="24" x2="31" y2="24" />
          <rect class="t-line" x="14" y="18" width="3.5" height="12" rx="1" />
          <line class="t-line" x1="11" y1="20.5" x2="11" y2="27.5" />
          <rect class="t-line" x="30.5" y="18" width="3.5" height="12" rx="1" />
          <line class="t-line" x1="37" y1="20.5" x2="37" y2="27.5" />
        </svg>
    """,
}

REFERENCIAS_SP = {
    "Todas as regiões": (-23.5505, -46.6333, None),
    "Centro / Sé": (-23.5505, -46.6333, "Centro"),
    "Paulista / Consolação": (-23.5614, -46.6559, None),
    "Vila Mariana / Ibirapuera": (-23.5874, -46.6576, "Sul"),
    "Santana / Tremembé / Cachoeirinha (Zona Norte)": (-23.4850, -46.6450, "Norte"),
    "Tatuapé / Penha / Belém (Zona Leste)": (-23.5403, -46.5762, "Leste"),
    "Pinheiros / Butantã / Lapa (Zona Oeste)": (-23.5666, -46.6914, "Oeste"),
    "Santo Amaro / Interlagos (Zona Sul)": (-23.6549, -46.7096, "Sul"),
}

FALLBACK_MINIMO = [
    {
        "id": 1,
        "nome": "Parque Ibirapuera",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Pedro Álvares Cabral, s/n",
        "bairro": "Vila Mariana",
        "zona": "Sul",
        "latitude": -23.5874,
        "longitude": -46.6576,
        "transporte_proximo": "Metrô Paraíso / AACD-Servidor",
        "horario_funcionamento": "Diariamente (verifique horários por portão)",
        "tipos_eventos": "Caminhada, corrida, bicicleta e eventos abertos",
        "detalhes_gratuidade": "Entrada gratuita todos os dias nas áreas abertas.",
        "link_mapa": "https://maps.google.com/?q=-23.5874,-46.6576",
        "ancora": True,
    },
    {
        "id": 2,
        "nome": "Sesc Belenzinho",
        "tema": "Exercício",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Padre Adelino, 1000",
        "bairro": "Belenzinho / Tatuapé",
        "zona": "Leste",
        "latitude": -23.5436,
        "longitude": -46.5964,
        "transporte_proximo": "Metrô Belém",
        "horario_funcionamento": "Terça a domingo (confira horários das atividades)",
        "tipos_eventos": "Práticas corporais, esportes, recreação e convivência",
        "detalhes_gratuidade": "Áreas de convivência e atividades livres conforme agenda.",
        "link_mapa": "https://maps.google.com/?q=-23.5436,-46.5964",
        "ancora": True,
    },
]


def normalizar_texto(texto: str) -> str:
    limpo = unicodedata.normalize("NFKD", str(texto or "").lower())
    sem_acentos = "".join(ch for ch in limpo if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9\s]", " ", sem_acentos)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def mesclar_duplicatas(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    unicos = []
    for item in df.to_dict(orient="records"):
        nome_norm = normalizar_texto(item.get("nome", ""))
        end_norm = normalizar_texto(item.get("endereco", ""))
        tema_norm = normalizar_texto(item.get("tema", ""))
        lat, lon = item.get("latitude"), item.get("longitude")
        match_idx = None
        for idx, base_item in enumerate(unicos):
            if tema_norm != normalizar_texto(base_item.get("tema", "")):
                continue
            mesmo_nome = nome_norm and nome_norm == normalizar_texto(base_item.get("nome", ""))
            mesmo_end = end_norm and end_norm == normalizar_texto(base_item.get("endereco", ""))
            prox_km = None
            if pd.notna(lat) and pd.notna(lon) and pd.notna(base_item.get("latitude")) and pd.notna(base_item.get("longitude")):
                prox_km = haversine_km(
                    float(lat),
                    float(lon),
                    float(base_item["latitude"]),
                    float(base_item["longitude"]),
                )
            if mesmo_nome or (mesmo_end and prox_km is not None and prox_km <= 0.15):
                match_idx = idx
                break
        if match_idx is None:
            unicos.append(item)
        else:
            existente = unicos[match_idx]
            for k, v in item.items():
                if (pd.isna(existente.get(k)) or str(existente.get(k)).strip() == "") and pd.notna(v) and str(v).strip() != "":
                    existente[k] = v
            existente["ancora"] = bool(existente.get("ancora", False)) or bool(item.get("ancora", False))
    return pd.DataFrame(unicos)


@st.cache_data
def carregar_atracoes() -> pd.DataFrame:
    csv_path = Path("data/seed_atracoes.csv")
    df = pd.read_csv(csv_path) if csv_path.exists() else pd.DataFrame(FALLBACK_MINIMO)
    for col in [
        "endereco",
        "bairro",
        "zona",
        "transporte_proximo",
        "horario_funcionamento",
        "tipos_eventos",
        "detalhes_gratuidade",
        "link_mapa",
    ]:
        df[col] = df[col].fillna("") if col in df.columns else ""
    df["ancora"] = df["ancora"].fillna(False).astype(bool) if "ancora" in df.columns else False
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude"]).reset_index(drop=True)
    return mesclar_duplicatas(df).reset_index(drop=True)


def render_cabecalho_tema(tema: str):
    icone_html = ICONES_TEMA_SVG.get(tema, ICONES_TEMA_SVG["Parques"])
    st.markdown(
        f"""
        <div class="tema-cabecalho">
          {icone_html}
          <span class="tema-titulo">{tema}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_tela_abertura():
    html_abertura = """<!DOCTYPE html>
<html lang='pt-BR'>
<head>
<meta charset='UTF-8' />
<meta name='color-scheme' content='light only' />
<link href='https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;800&display=swap' rel='stylesheet'>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; color-scheme: light only; }
html, body {
  width: 100%; height: 100%; background-color: #FFFFFF;
  font-family: 'Plus Jakarta Sans', sans-serif; color: #14532D;
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}
.splash-screen {
  width: 100%; height: 100%; background: #FFFFFF;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; padding: 14px;
}
svg { width: min(270px, 76vw); height: auto; overflow: visible; }
.hand-outline {
  fill: none; stroke: #16A34A; stroke-width: 3.6;
  stroke-linecap: round; stroke-linejoin: round;
  stroke-dasharray: 1350; stroke-dashoffset: 1350;
  animation: drawOutline 2.8s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}
@keyframes drawOutline { to { stroke-dashoffset: 0; } }
.bubble-circle { fill: #FFFFFF; stroke: #16A34A; stroke-width: 2.6; }
.icon-line {
  fill: none; stroke: #15803D; stroke-width: 2.3;
  stroke-linecap: round; stroke-linejoin: round;
}
.icon-anim { opacity: 0; animation: popBubble 0.65s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }
.b1 { animation-delay: 2.3s; }
.b2 { animation-delay: 2.7s; }
.b3 { animation-delay: 3.1s; }
.b4 { animation-delay: 3.5s; }
.b5 { animation-delay: 3.9s; }
@keyframes popBubble {
  0% { opacity: 0; transform: scale(0.5); }
  100% { opacity: 1; transform: scale(1); }
}
.brand-title {
  font-size: clamp(1.85rem, 5.8vw, 2.2rem); font-weight: 800;
  letter-spacing: -0.03em; color: #15803D; opacity: 0;
  animation: fadeTitle 0.9s ease-out 4.4s forwards;
}
.brand-title span {
  background-color: #DCFCE7; color: #15803D;
  padding: 3px 11px; border-radius: 999px; font-size: 0.72em; margin-left: 6px;
}
.brand-sub {
  font-size: clamp(0.9rem, 3vw, 1.02rem); font-weight: 600;
  color: #4B5563; text-align: center; opacity: 0;
  animation: fadeTitle 0.9s ease-out 4.9s forwards;
}
@keyframes fadeTitle {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
</head>
<body>
<div class='splash-screen'>
<svg viewBox='0 0 380 410' xmlns='http://www.w3.org/2000/svg'>
<g transform='translate(42, 168)'><g class='icon-anim b1'>
<circle class='bubble-circle' cx='0' cy='0' r='23' />
<path class='icon-line' d='M -8 -9 V -2 C -8 1 -4 1 -4 -2 V -9 M -6 -9 V 10' />
<path class='icon-line' d='M 6 10 V -9 C 10 -9 10 0 6 1' />
</g></g>
<g transform='translate(106, 68)'><g class='icon-anim b2'>
<circle class='bubble-circle' cx='0' cy='0' r='23' />
<path class='icon-line' d='M 0 -11 C -7 -11 -10 -6 -8 -1 C -12 2 -10 7 -4 7 H 4 C 10 7 12 2 8 -1 C 10 -6 7 -11 0 -11 Z' />
<path class='icon-line' d='M 0 7 V 12 M -4 12 H 4' />
</g></g>
<g transform='translate(189, 32)'><g class='icon-anim b3'>
<circle class='bubble-circle' cx='0' cy='0' r='23' />
<path class='icon-line' d='M -9 -9 C -3 -11 3 -11 9 -9 V 1 C 9 8 0 12 0 12 C 0 12 -9 8 -9 1 Z' />
<path class='icon-line' d='M -4.5 -3 Q -3 -5.5 -1.5 -3 M 1.5 -3 Q 3 -5.5 4.5 -3' />
<path class='icon-line' d='M -4 3 Q 0 7 4 3' />
</g></g>
<g transform='translate(274, 68)'><g class='icon-anim b4'>
<circle class='bubble-circle' cx='0' cy='0' r='23' />
<rect class='icon-line' x='-10' y='-7' width='20' height='16' rx='2' />
<line class='icon-line' x1='-10' y1='-2' x2='10' y2='-2' />
<line class='icon-line' x1='-5' y1='-7' x2='-2' y2='-2' />
<line class='icon-line' x1='2' y1='-7' x2='
