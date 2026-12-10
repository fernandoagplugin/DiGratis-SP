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

BASE_INICIAL = [
    {
        "id": 101,
        "nome": "Parque Ceret",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Canuto de Abreu, s/n",
        "bairro": "Jardim Anália Franco / Tatuapé",
        "zona": "Leste",
        "latitude": -23.5611,
        "longitude": -46.5586,
        "transporte_proximo": "Metrô Carrão / Tatuapé + ônibus",
        "horario_funcionamento": "Diariamente (verifique horários vigentes)",
        "tipos_eventos": "Caminhada, corrida, áreas verdes, quadras e lazer ao ar livre",
        "detalhes_gratuidade": "Entrada gratuita nas áreas abertas e pistas.",
        "link_mapa": "https://maps.google.com/?q=-23.5611,-46.5586",
        "ancora": True,
    },
    {
        "id": 104,
        "nome": "Fábrica de Cultura Parque Belém",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Celso Garcia, 2231",
        "bairro": "Belenzinho / Tatuapé",
        "zona": "Leste",
        "latitude": -23.5389,
        "longitude": -46.5972,
        "transporte_proximo": "Metrô Belém / Tatuapé",
        "horario_funcionamento": "Conforme grade de cursos e eventos oficiais",
        "tipos_eventos": "Teatro, música, dança, mostras e oficinas culturais",
        "detalhes_gratuidade": "Oficinas e apresentações gratuitas conforme agenda.",
        "link_mapa": "https://maps.google.com/?q=-23.5389,-46.5972",
        "ancora": True,
    },
    {
        "id": 108,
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
    {
        "id": 201,
        "nome": "Horto Florestal (Parque Estadual Alberto Löfgren)",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua do Horto, 931",
        "bairro": "Horto Florestal / Tremembé",
        "zona": "Norte",
        "latitude": -23.4578,
        "longitude": -46.6332,
        "transporte_proximo": "Metrô Tucuruvi + ônibus",
        "horario_funcionamento": "Diariamente (consulte horários vigentes)",
        "tipos_eventos": "Caminhada, trilhas, áreas verdes e lazer ao ar livre",
        "detalhes_gratuidade": "Entrada gratuita no parque; Núcleo Pedra Grande cobrado à parte.",
        "link_mapa": "https://maps.google.com/?q=-23.4578,-46.6332",
        "ancora": True,
    },
    {
        "id": 205,
        "nome": "Fábrica de Cultura Vila Nova Cachoeirinha",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Franklin do Amaral, 1575",
        "bairro": "Vila Nova Cachoeirinha",
        "zona": "Norte",
        "latitude": -23.4658,
        "longitude": -46.6664,
        "transporte_proximo": "Terminal Cachoeirinha / Metrô Santana + ônibus",
        "horario_funcionamento": "Ter/Qua 9h–21h; Qui/Sex 9h–19h; Sáb 10h–17h; Dom 12h–17h",
        "tipos_eventos": "Teatro, dança, música, shows, ateliês e biblioteca",
        "detalhes_gratuidade": "Acesso e programação culturais gratuitos; consulte vagas e agenda.",
        "link_mapa": "https://maps.google.com/?q=-23.4658,-46.6664",
        "ancora": True,
    },
    {
        "id": 212,
        "nome": "Bom Prato — Unidade Santana",
        "tema": "Alimentação",
        "faixa_preco": "Preço Popular",
        "endereco": "Rua Dr. César, 1280",
        "bairro": "Santana",
        "zona": "Norte",
        "latitude": -23.4979,
        "longitude": -46.6264,
        "transporte_proximo": "Metrô Santana",
        "horario_funcionamento": "Segunda a sexta (confira horários por refeição)",
        "tipos_eventos": "Refeições completas (café da manhã e almoço)",
        "detalhes_gratuidade": "Refeições a custo popular (R$ 1 no almoço).",
        "link_mapa": "https://maps.google.com/?q=-23.4979,-46.6264",
        "ancora": True,
    },
    {
        "id": 302,
        "nome": "Centro Cultural Banco do Brasil (CCBB SP)",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Álvares Penteado, 112",
        "bairro": "Centro Histórico",
        "zona": "Centro",
        "latitude": -23.5475,
        "longitude": -46.6347,
        "transporte_proximo": "Metrô São Bento / Sé",
        "horario_funcionamento": "Seg e Qua a Dom, 9h às 20h (fecha terça)",
        "tipos_eventos": "Peças teatrais, exposições de arte, música e cinema",
        "detalhes_gratuidade": "Programação geralmente gratuita (sujeita a retirada de ingresso).",
        "link_mapa": "https://maps.google.com/?q=-23.5475,-46.6347",
        "ancora": True,
    },
    {
        "id": 304,
        "nome": "Centro Cultural Banco do Brasil (CCBB SP) — Cinema",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Álvares Penteado, 112",
        "bairro": "Centro Histórico",
        "zona": "Centro",
        "latitude": -23.5475,
        "longitude": -46.6347,
        "transporte_proximo": "Metrô São Bento / Sé",
        "horario_funcionamento": "Seg e Qua a Dom, 9h às 20h (fecha terça)",
        "tipos_eventos": "Mostras de cinema, retrospectivas e debates",
        "detalhes_gratuidade": "Programação de cinema geralmente gratuita (retirada de ingresso).",
        "link_mapa": "https://maps.google.com/?q=-23.5475,-46.6347",
        "ancora": True,
    },
    {
        "id": 311,
        "nome": "Bom Prato — Unidade 25 de Março",
        "tema": "Alimentação",
        "faixa_preco": "Preço Popular",
        "endereco": "Rua 25 de Março, 166",
        "bairro": "Centro",
        "zona": "Centro",
        "latitude": -23.5435,
        "longitude": -46.6315,
        "transporte_proximo": "Metrô São Bento / Luz",
        "horario_funcionamento": "Horários por refeição conforme operação",
        "tipos_eventos": "Refeições a preço popular na região central",
        "detalhes_gratuidade": "Refeições a custo popular (R$ 1 no almoço).",
        "link_mapa": "https://maps.google.com/?q=-23.5435,-46.6315",
        "ancora": True,
    },
    {
        "id": 401,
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
        "id": 407,
        "nome": "Spcine — Sala Paulo Emílio (CCSP)",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Vergueiro, 1000",
        "bairro": "Paraíso / Vila Mariana",
        "zona": "Sul",
        "latitude": -23.5714,
        "longitude": -46.6392,
        "transporte_proximo": "Metrô Vergueiro",
        "horario_funcionamento": "Terça a domingo (sessões CCSP/Spcine)",
        "tipos_eventos": "Sessões de cinema, retrospectivas e documentários",
        "detalhes_gratuidade": "Sessões gratuitas mediante retirada de ingresso.",
        "link_mapa": "https://maps.google.com/?q=-23.5714,-46.6392",
        "ancora": True,
    },
    {
        "id": 501,
        "nome": "Parque Villa-Lobos",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Prof. Fonseca Rodrigues, 2001",
        "bairro": "Alto de Pinheiros",
        "zona": "Oeste",
        "latitude": -23.5466,
        "longitude": -46.7219,
        "transporte_proximo": "Estação Villa-Lobos–Jaguaré (CPTM)",
        "horario_funcionamento": "Diariamente (consulte horários vigentes)",
        "tipos_eventos": "Caminhada, corrida, bicicleta, gramados e lazer",
        "detalhes_gratuidade": "Entrada gratuita todos os dias.",
        "link_mapa": "https://maps.google.com/?q=-23.5466,-46.7219",
        "ancora": True,
    },
    {
        "id": 503,
        "nome": "Sesc Pompeia",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Clélia, 93",
        "bairro": "Água Branca / Pompeia",
        "zona": "Oeste",
        "latitude": -23.5264,
        "longitude": -46.6789,
        "transporte_proximo": "Estação Água Branca (CPTM) / Barra Funda",
        "horario_funcionamento": "Terça a domingo (conforme programação)",
        "tipos_eventos": "Teatro, shows, dança, exposições, esportes e convivência",
        "detalhes_gratuidade": "Espaços de convivência e programação gratuita ou popular conforme agenda.",
        "link_mapa": "https://maps.google.com/?q=-23.5264,-46.6789",
        "ancora": True,
    },
    {
        "id": 504,
        "nome": "CineSesc",
        "tema": "Cinema",
        "faixa_preco": "Preço Popular",
        "endereco": "Rua Augusta, 2075",
        "bairro": "Cerqueira César / Pinheiros",
        "zona": "Oeste",
        "latitude": -23.5625,
        "longitude": -46.6667,
        "transporte_proximo": "Metrô Paulista / Consolação",
        "horario_funcionamento": "Terça a domingo (consulte grade de sessões)",
        "tipos_eventos": "Cinema autoral, festivais e mostras internacionais",
        "detalhes_gratuidade": "Ingressos a preço popular para credenciados e público geral.",
        "link_mapa": "https://maps.google.com/?q=-23.5625,-46.6667",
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
            if (
                pd.notna(lat)
                and pd.notna(lon)
                and pd.notna(base_item.get("latitude"))
                and pd.notna(base_item.get("longitude"))
            ):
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
                if (
                    (pd.isna(existente.get(k)) or str(existente.get(k)).strip() == "")
                    and pd.notna(v)
                    and str(v).strip() != ""
                ):
                    existente[k] = v
            existente["ancora"] = bool(existente.get("ancora", False)) or bool(item.get("ancora", False))
    return pd.DataFrame(unicos)


@st.cache_data
def carregar_atracoes() -> pd.DataFrame:
    df = pd.DataFrame(BASE_INICIAL)
    for caminho in [
        Path("data/seed_atracoes.csv"),
        Path(__file__).resolve().parent.parent / "data/seed_atracoes.csv",
    ]:
        if caminho.exists():
            try:
                df_csv = pd.read_csv(caminho)
                colunas_minimas = {"latitude", "longitude", "tema", "faixa_preco", "nome"}
                if not df_csv.empty and colunas_minimas.issubset(df_csv.columns):
                    df = pd.concat([df, df_csv], ignore_index=True)
            except Exception:
                pass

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
<line class='icon-line' x1='2' y1='-7' x2='5' y2='-2' />
</g></g>
<g transform='translate(342, 144)'><g class='icon-anim b5'>
<circle class='bubble-circle' cx='0' cy='0' r='23' />
<line class='icon-line' x1='-7' y1='0' x2='7' y2='0' />
<rect class='icon-line' x='-10' y='-6' width='3.5' height='12' rx='1' />
<line class='icon-line' x1='-13' y1='-3.5' x2='-13' y2='3.5' />
<rect class='icon-line' x='6.5' y='-6' width='3.5' height='12' rx='1' />
<line class='icon-line' x1='13' y1='-3.5' x2='13' y2='3.5' />
</g></g>
<path class='hand-outline' d='M 142 386 C 142 356, 136 330, 120 310 C 102 288, 76 266, 54 242 C 43 230, 46 212, 59 208 C 71 204, 83 212, 96 225 L 124 252 L 106 132 C 104 116, 124 112, 128 128 L 154 232 L 176 96 C 179 80, 200 80, 202 96 L 204 232 L 246 124 C 251 109, 270 114, 266 130 L 234 244 L 296 184 C 308 173, 323 185, 313 199 L 256 276 C 242 298, 236 336, 238 386 C 206 392, 174 392, 142 386 Z' />
</svg>
<div class='brand-title'>DiGratis <span>SP</span></div>
<div class='brand-sub'>Cultura, lazer e esporte ao seu alcance</div>
</div>
</body>
</html>"""
    components.html(html_abertura, height=620)


st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

      :root, html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main {
        color-scheme: light only !important;
        forced-color-adjust: none !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #FFFFFF !important;
        color: #14532D !important;
      }

      .block-container {
        max-width: 430px !important;
        min-height: 100vh;
        margin: 0 auto !important;
        padding: 1.1rem 1rem 2rem 1rem !important;
        background-color: #FFFFFF !important;
        color: #14532D !important;
        box-shadow: 0 10px 30px rgba(20, 83, 45, 0.08);
      }

      @media (max-width: 480px) {
        .block-container {
          max-width: 100% !important;
          box-shadow: none !important;
          padding: 0.9rem 0.85rem 1.75rem 0.85rem !important;
        }
      }

      .topo-marca {
        font-size: 1.4rem;
        font-weight: 800;
        color: #15803D !important;
        margin-bottom: 0.4rem;
        padding-bottom: 0.4rem;
      }
      .topo-marca span {
        background-color: #DCFCE7 !important;
        color: #15803D !important;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 0.92rem;
        margin-left: 4px;
      }

      .tema-cabecalho {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-top: 14px;
        margin-bottom: 10px;
      }
      .tema-icone-svg {
        width: 34px;
        height: 34px;
        flex-shrink: 0;
        overflow: visible;
      }
      .t-bubble {
        fill: #F0FDF4 !important;
        stroke: #16A34A !important;
        stroke-width: 2.4 !important;
      }
      .t-line {
        fill: none !important;
        stroke: #15803D !important;
        stroke-width: 2.2 !important;
        stroke-linecap: round !important;
        stroke-linejoin: round !important;
      }
      .tema-titulo {
        font-size: 1.15rem;
        font-weight: 800;
        color: #14532D !important;
        line-height: 1.2;
      }

      .stButton > button,
      .stButton > button:link,
      .stButton > button:visited {
        background-color: #FFFFFF !important;
        color: #14532D !important;
        border: 1.5px solid #16A34A !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        padding: 0.72rem 1rem !important;
        min-height: 46px !important;
        opacity: 1 !important;
        forced-color-adjust: none !important;
      }
      .stButton > button:hover,
      .stButton > button:focus,
      .stButton > button:active {
        background-color: #DCFCE7 !important;
        color: #14532D !important;
        border-color: #15803D !important;
      }
      .stButton > button p,
      .stButton > button span,
      .stButton > button div {
        color: #14532D !important;
      }

      .stButton > button[kind="primary"] {
        background-color: #15803D !important;
        color: #FFFFFF !important;
        border: 1.5px solid #15803D !important;
      }
      .stButton > button[kind="primary"]:hover,
      .stButton > button[kind="primary"]:focus,
      .stButton > button[kind="primary"]:active {
        background-color: #166534 !important;
        color: #FFFFFF !important;
        border-color: #166534 !important;
      }
      .stButton > button[kind="primary"] p,
      .stButton > button[kind="primary"] span,
      .stButton > button[kind="primary"] div {
        color: #FFFFFF !important;
      }

      .card-atracao {
        background: #F8FAF9 !important;
        border: 1px solid #BBF7D0 !important;
        border-left: 5px solid #16A34A !important;
        border-radius: 16px;
        padding: 14px 15px;
        margin-bottom: 8px;
        color: #14532D !important;
      }
      .painel-detalhe {
        background: #F8FAF9 !important;
        border: 1px solid #BBF7D0 !important;
        border-radius: 16px;
        padding: 16px;
        margin-bottom: 14px;
        color: #14532D !important;
      }
      .badge-gratis {
        display: inline-block;
        background: #DCFCE7 !important;
        color: #15803D !important;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
      }
      .badge-pago {
        display: inline-block;
        background: #ECFDF5 !important;
        color: #065F46 !important;
        border: 1px solid #A7F3D0 !important;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
      }
      .badge-ancora {
        display: inline-block;
        background: #FEF9C3 !important;
        color: #854D0E !important;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        margin-left: 6px;
      }
      .btn-mapa-externo {
        display: block;
        text-align: center;
        background: #15803D !important;
        color: #FFFFFF !important;
        font-weight: 700;
        text-decoration: none;
        padding: 12px 14px;
        border-radius: 14px;
        margin-top: 8px;
        margin-bottom: 10px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

for k, v in {
    "tela": "abertura",
    "abertura_iniciada_em": time.monotonic(),
    "precos_selecionados": ["Evento Gratuito"],
    "temas_selecionados": ["Parques", "Teatro"],
    "local_selecionado": None,
    "termo_busca": "",
    "raio_max_km": None,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.tela == "abertura":
    st.markdown(
        """
        <style>
          header, [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {
            display: none !important;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
    render_tela_abertura()
    if st.button("Pular apresentação ➡️", use_container_width=True):
        st.session_state.tela = "precos"
        st.rerun()
    restante = 8.0 - (time.monotonic() - st.session_state.abertura_iniciada_em)
    if restante > 0:
        time.sleep(restante)
    st.session_state.tela = "precos"
    st.rerun()

st.markdown('<div class="topo-marca">DiGratis <span>SP</span></div>', unsafe_allow_html=True)
df_atracoes = carregar_atracoes()

if st.session_state.tela == "precos":
    st.markdown("### 1. Escolha uma ou mais opções de valor")
    st.caption("Você pode marcar 1, 2 ou todas as opções abaixo.")
    for faixa in FAIXAS_PRECO:
        ativa = faixa in st.session_state.precos_selecionados
        label = f"✅ {faixa}" if ativa else f"○  {faixa}"
        if st.button(label, key=f"btn_preco_{faixa}", use_container_width=True):
            if ativa and len(st.session_state.precos_selecionados) > 1:
                st.session_state.precos_selecionados.remove(faixa)
            elif not ativa:
                st.session_state.precos_selecionados.append(faixa)
            st.rerun()
    st.write("")
    if st.button("Continuar para Temas e Localização ➡️", type="primary", use_container_width=True):
        st.session_state.tela = "temas"
        st.rerun()

elif st.session_state.tela == "temas":
    st.markdown("### 2. Selecione os temas e sua localização")
    st.caption("Ordenamos por proximidade à referência escolhida (sem bloquear opções de outras áreas).")
    ref_escolhida = st.selectbox("Onde você está (ou região em SP)?", list(REFERENCIAS_SP.keys()))
    lat_user, lon_user, zona_alvo = REFERENCIAS_SP[ref_escolhida]
    termo = st.text_input(
        "Buscar por nome, bairro, Sesc, CEU, Fábrica ou atividade (opcional)",
        value=st.session_state.termo_busca,
        placeholder="Ex.: Sesc, Pompeia, Pinheiros, Itaquera, Casa Verde...",
    )
    raio_opcao = st.selectbox(
        "Limite opcional de distância a partir da referência",
        ["Sem limite de distância", "Até 5 km", "Até 10 km", "Até 15 km", "Até 25 km"],
    )
    mapa_raio = {
        "Sem limite de distância": None,
        "Até 5 km": 5.0,
        "Até 10 km": 10.0,
        "Até 15 km": 15.0,
        "Até 25 km": 25.0,
    }

    st.markdown("**Temas (na ordem de exibição):**")
    selecionados = []
    for tema in TEMAS_PADRAO:
        if st.checkbox(tema, value=tema in st.session_state.temas_selecionados, key=f"chk_tema_{tema}"):
            selecionados.append(tema)

    st.session_state.temas_selecionados = selecionados
    st.session_state.coords_usuario = (lat_user, lon_user)
    st.session_state.zona_alvo = zona_alvo
    st.session_state.ref_nome = ref_escolhida
    st.session_state.termo_busca = termo.strip()
    st.session_state.raio_max_km = mapa_raio[raio_opcao]

    c1, c2 = st.columns(2)
    if c1.button("⬅️ Voltar", use_container_width=True):
        st.session_state.tela = "precos"
        st.rerun()
    if c2.button("Buscar 🔍", type="primary", use_container_width=True):
        if not selecionados:
            st.warning("Selecione pelo menos um tema para buscar.")
        else:
            st.session_state.tela = "resultados"
            st.rerun()

elif st.session_state.tela == "detalhes":
    loc = st.session_state.local_selecionado
    if not loc:
        st.session_state.tela = "resultados"
        st.rerun()
    badge_cls = "badge-gratis" if loc.get("faixa_preco") == "Evento Gratuito" else "badge-pago"
    ancora_html = '<span class="badge-ancora">Ponto de referência</span>' if loc.get("ancora") else ""
    endereco_txt = f" — {loc['endereco']}" if str(loc.get("endereco", "")).strip() else ""
    horario_txt = str(loc.get("horario_funcionamento", "")).strip() or "Consulte horários vigentes da unidade"
    eventos_txt = str(loc.get("tipos_eventos", "")).strip() or "Atividades culturais, lazer e convivência"
    gratuidade_txt = str(loc.get("detalhes_gratuidade", "")).strip() or "Consulte condições de acesso"
    transporte_txt = str(loc.get("transporte_proximo", "")).strip() or "Consulte linhas de transporte próximas"
    dist_txt = f"{float(loc.get('distancia_km', 0.0)):.1f} km"

    st.markdown(
        f"""
        <div class="painel-detalhe">
          <span class="{badge_cls}">{loc.get('faixa_preco', '')}</span>{ancora_html}
          <div style="font-size:1.25rem;font-weight:800;margin-top:8px;">{loc.get('nome', '')}</div>
          <div style="font-size:0.88rem;color:#374151;margin-top:4px;">
            📍 <b>{loc.get('bairro', '')}</b> ({loc.get('zona', '')}){endereco_txt} • <b>{dist_txt}</b>
          </div>
          <hr style="border:none;border-top:1px solid #DCFCE7;margin:12px 0;">
          <div style="font-size:0.88rem;margin-bottom:8px;">
            <b>🕒 Horário de abertura e fechamento:</b><br>{horario_txt}
          </div>
          <div style="font-size:0.88rem;margin-bottom:8px;">
            <b>🎭 Tipo de eventos e atividades disponíveis:</b><br>{eventos_txt}
          </div>
          <div style="font-size:0.88rem;margin-bottom:8px;">
            <b>🎟️ Regras de acesso / gratuidade:</b><br>{gratuidade_txt}
          </div>
          <div style="font-size:0.88rem;">
            <b>🚇 Transporte próximo:</b><br>{transporte_txt}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    link_mapa = str(loc.get("link_mapa", "")).strip()
    if link_mapa.startswith("http"):
        st.markdown(
            f'<a href="{link_mapa}" target="_blank" class="btn-mapa-externo">🗺️ Abrir no Google Maps →</a>',
            unsafe_allow_html=True,
        )
    if st.button("⬅️ Voltar para os resultados", use_container_width=True):
        st.session_state.tela = "resultados"
        st.rerun()

else:
    lat_user, lon_user = st.session_state.get("coords_usuario", (-23.5505, -46.6333))
    zona_alvo = st.session_state.get("zona_alvo", None)
    ref_nome = st.session_state.get("ref_nome", "Todas as regiões")
    termo_busca = st.session_state.get("termo_busca", "")
    raio_max_km = st.session_state.get("raio_max_km", None)

    titulo_regiao = "Todas as regiões de SP" if ref_nome == "Todas as regiões" else f"Perto de {ref_nome}"
    st.markdown(f"### 3. {titulo_regiao}")
    st.caption(f"Faixas: {', '.join(st.session_state.precos_selecionados)}")
    if termo_busca:
        st.caption(f"Filtro por termo: **{termo_busca}**")

    filtrado = df_atracoes[df_atracoes["faixa_preco"].isin(st.session_state.precos_selecionados)].copy()

    if termo_busca:
        termo_norm = normalizar_texto(termo_busca).strip()
        if termo_norm:
            campos_busca = (
                filtrado["nome"].apply(normalizar_texto)
                + " "
                + filtrado["bairro"].apply(normalizar_texto)
                + " "
                + filtrado["endereco"].apply(normalizar_texto)
                + " "
                + filtrado["zona"].apply(normalizar_texto)
                + " "
                + filtrado["tipos_eventos"].apply(normalizar_texto)
                + " "
                + filtrado["transporte_proximo"].apply(normalizar_texto)
            )
            filtrado = filtrado[campos_busca.str.contains(re.escape(termo_norm), na=False)].copy()

    filtrado["distancia_km"] = filtrado.apply(
        lambda r: haversine_km(lat_user, lon_user, r["latitude"], r["longitude"]),
        axis=1,
    )

    if raio_max_km is not None:
        filtrado = filtrado[filtrado["distancia_km"] <= float(raio_max_km)].copy()

    for tema in st.session_state.temas_selecionados:
        render_cabecalho_tema(tema)
        df_tema = filtrado[filtrado["tema"] == tema].copy()
        df_tema["_prioridade"] = df_tema["ancora"].apply(lambda x: 0 if bool(x) else 1)
        df_tema = df_tema.sort_values(["_prioridade", "distancia_km", "nome"], ascending=[True, True, True])

        if df_tema.empty:
            st.info(f"Nenhuma opção de **{tema}** encontrada para esse filtro.")
            continue

        if zona_alvo and not (df_tema["zona"] == zona_alvo).any():
            st.caption(f"Mostrando opções mais próximas fora da Zona {zona_alvo} para {tema}.")

        for idx, (_, row) in enumerate(df_tema.iterrows()):
            badge_cls = "badge-gratis" if row["faixa_preco"] == "Evento Gratuito" else "badge-pago"
            ancora_html = '<span class="badge-ancora">Referência</span>' if row.get("ancora") else ""
            endereco_txt = f" • {row['endereco']}" if str(row.get("endereco", "")).strip() else ""

            st.markdown(
                f"""
                <div class="card-atracao">
                  <span class="{badge_cls}">{row['faixa_preco']}</span>{ancora_html}
                  <div style="font-size:1.05rem;font-weight:800;margin-top:6px;">{row['nome']}</div>
                  <div style="font-size:0.86rem;color:#374151;margin-top:2px;">
                    📍 {row['bairro']} ({row['zona']}){endereco_txt} • <b>{row['distancia_km']:.1f} km</b>
                  </div>
                  <div style="font-size:0.84rem;color:#4B5563;margin-top:4px;">
                    🚇 {row['transporte_proximo']}
                  </div>
                  <div style="font-size:0.84rem;color:#14532D;margin-top:6px;">
                    ℹ️ {row['detalhes_gratuidade']}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                "📋 Ver horários, eventos e mapa →",
                key=f"btn_detalhe_{tema}_{row.get('id', idx)}_{idx}",
                use_container_width=True,
            ):
                st.session_state.local_selecionado = row.to_dict()
                st.session_state.tela = "detalhes"
                st.rerun()
            st.write("")

    if st.button("🔄 Nova Busca", use_container_width=True):
        st.session_state.tela = "precos"
        st.rerun()
