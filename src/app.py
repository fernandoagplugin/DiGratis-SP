import math
from pathlib import Path
import time
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="DiGratis SP",
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="collapsed",
)

TEMAS_PADRAO = [
    "Parques",
    "Teatro",
    "Cinema",
    "Exercício",
    "Alimentação",
]

FAIXAS_PRECO = [
    "Evento Gratuito",
    "Preço Popular",
    "Preço Normal",
]

# "Todas as regiões" permite cobertura geral em SP sem restringir a um ponto específico
REFERENCIAS_SP = {
    "Todas as regiões": (-23.5505, -46.6333),
    "Centro / Sé": (-23.5505, -46.6333),
    "Paulista / Consolação": (-23.5614, -46.6559),
    "Vila Mariana / Ibirapuera": (-23.5874, -46.6576),
    "Santana / Zona Norte": (-23.5056, -46.6283),
    "Tatuapé / Zona Leste": (-23.5403, -46.5762),
    "Pinheiros / Zona Oeste": (-23.5666, -46.6914),
    "Santo Amaro / Zona Sul": (-23.6549, -46.7096),
}

DADOS_INICIAIS = [
    {
        "id": 1,
        "nome": "Parque Ibirapuera",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Vila Mariana",
        "zona": "Sul",
        "latitude": -23.5874,
        "longitude": -46.6576,
        "transporte_proximo": "Metrô Paraíso / AACD-Servidor",
        "detalhes_gratuidade": "Acesso livre todos os dias.",
        "link_mapa": "https://maps.google.com/?q=-23.5874,-46.6576",
    },
    {
        "id": 2,
        "nome": "Horto Florestal (Parque Estadual Alberto Löfgren)",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Horto Florestal",
        "zona": "Norte",
        "latitude": -23.4578,
        "longitude": -46.6332,
        "transporte_proximo": "Metrô Tucuruvi + ônibus",
        "detalhes_gratuidade": "Entrada gratuita no parque; o acesso ao Núcleo Pedra Grande é pago à parte.",
        "link_mapa": "https://maps.google.com/?q=-23.4578,-46.6332",
    },
    {
        "id": 12,
        "nome": "Núcleo Pedra Grande — Parque Estadual da Cantareira",
        "tema": "Parques",
        "faixa_preco": "Preço Normal",
        "bairro": "Horto Florestal",
        "zona": "Norte",
        "latitude": -23.4486,
        "longitude": -46.6339,
        "transporte_proximo": "Metrô Tucuruvi + ônibus até o Horto",
        "detalhes_gratuidade": "Acesso pago (última referência ~R$ 50; verifique preço atual e isenções).",
        "link_mapa": "https://maps.google.com/?q=-23.4486,-46.6339",
    },
    {
        "id": 11,
        "nome": "Parque da Juventude",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Santana / Carandiru",
        "zona": "Norte",
        "latitude": -23.5050,
        "longitude": -46.6258,
        "transporte_proximo": "Metrô Carandiru",
        "detalhes_gratuidade": "Acesso livre às áreas verdes, trilhas e quadras abertas.",
        "link_mapa": "https://maps.google.com/?q=-23.5050,-46.6258",
    },
    {
        "id": 3,
        "nome": "Centro Cultural São Paulo (CCSP)",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Paraíso",
        "zona": "Sul",
        "latitude": -23.5714,
        "longitude": -46.6392,
        "transporte_proximo": "Metrô Vergueiro",
        "detalhes_gratuidade": "Espaços culturais e atrações gratuitas conforme programação.",
        "link_mapa": "https://maps.google.com/?q=-23.5714,-46.6392",
    },
    {
        "id": 4,
        "nome": "Theatro Municipal de São Paulo",
        "tema": "Teatro",
        "faixa_preco": "Preço Popular",
        "bairro": "Centro",
        "zona": "Centro",
        "latitude": -23.5453,
        "longitude": -46.6386,
        "transporte_proximo": "Metrô Anhangabaú / República",
        "detalhes_gratuidade": "Apresentações abertas e ingressos acessíveis em datas específicas.",
        "link_mapa": "https://maps.google.com/?q=-23.5453,-46.6386",
    },
    {
        "id": 5,
        "nome": "CineSesc",
        "tema": "Cinema",
        "faixa_preco": "Preço Popular",
        "bairro": "Cerqueira César",
        "zona": "Oeste",
        "latitude": -23.5625,
        "longitude": -46.6667,
        "transporte_proximo": "Metrô Paulista / Consolação",
        "detalhes_gratuidade": "Valores populares para credenciados e público geral.",
        "link_mapa": "https://maps.google.com/?q=-23.5625,-46.6667",
    },
    {
        "id": 6,
        "nome": "Circuito Spcine / Pontos de Exibição",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Vários bairros",
        "zona": "Centro",
        "latitude": -23.5432,
        "longitude": -46.6358,
        "transporte_proximo": "Terminais e centros culturais municipais",
        "detalhes_gratuidade": "Sessões gratuitas de cinema em espaços parceiros e CEUs.",
        "link_mapa": "https://maps.google.com/?q=-23.5432,-46.6358",
    },
    {
        "id": 7,
        "nome": "Sesc Santana",
        "tema": "Exercício",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Santana",
        "zona": "Norte",
        "latitude": -23.5056,
        "longitude": -46.6283,
        "transporte_proximo": "Metrô Santana",
        "detalhes_gratuidade": "Áreas de convivência e práticas esportivas livres.",
        "link_mapa": "https://maps.google.com/?q=-23.5056,-46.6283",
    },
    {
        "id": 8,
        "nome": "Parque Villa-Lobos (Pista / Esportes)",
        "tema": "Exercício",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Alto de Pinheiros",
        "zona": "Oeste",
        "latitude": -23.5466,
        "longitude": -46.7219,
        "transporte_proximo": "Estação Villa-Lobos–Jaguaré (CPTM)",
        "detalhes_gratuidade": "Caminhada, corrida e equipamentos ao ar livre gratuitos.",
        "link_mapa": "https://maps.google.com/?q=-23.5466,-46.7219",
    },
    {
        "id": 9,
        "nome": "Mercado Municipal de São Paulo",
        "tema": "Alimentação",
        "faixa_preco": "Preço Normal",
        "bairro": "Centro",
        "zona": "Centro",
        "latitude": -23.5419,
        "longitude": -46.6292,
        "transporte_proximo": "Metrô São Bento / Luz",
        "detalhes_gratuidade": "Circulação livre; alimentação paga no local.",
        "link_mapa": "https://maps.google.com/?q=-23.5419,-46.6292",
    },
    {
        "id": 10,
        "nome": "Feiras Livres de Bairro (Fim de Semana)",
        "tema": "Alimentação",
        "faixa_preco": "Preço Popular",
        "bairro": "Vários bairros",
        "zona": "Norte",
        "latitude": -23.5200,
        "longitude": -46.6300,
        "transporte_proximo": "Pontos de ônibus e metrô locais",
        "detalhes_gratuidade": "Acesso livre; opções acessíveis de frutas e lanches.",
        "link_mapa": "https://maps.google.com/?q=-23.5200,-46.6300",
    },
]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    raio_terra_km = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * raio_terra_km * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@st.cache_data
def carregar_atracoes() -> pd.DataFrame:
    csv_path = Path("data/seed_atracoes.csv")
    if csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        df = pd.DataFrame(DADOS_INICIAIS)
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    return df.dropna(subset=["latitude", "longitude"])


def render_tela_abertura():
    linhas_html = [
        "<!DOCTYPE html>",
        "<html lang='pt-BR'>",
        "<head>",
        "<meta charset='UTF-8' />",
        "<link href='https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;800&display=swap' rel='stylesheet'>",
        "<style>",
        "* { box-sizing: border-box; margin: 0; padding: 0; }",
        "html, body { width: 100%; height: 100%; background-color: #FFFFFF; font-family: 'Plus Jakarta Sans', sans-serif; color: #14532D; display: flex; align-items: center; justify-content: center; overflow: hidden; }",
        ".splash-screen { width: 100%; height: 100%; background: #FFFFFF; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; padding: 16px; }",
        "svg { width: min(320px, 84vw); height: auto; overflow: visible; }",
        ".hand-outline { fill: none; stroke: #16A34A; stroke-width: 3.6; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1350; stroke-dashoffset: 1350; animation: drawOutline 2.8s cubic-bezier(0.22, 1, 0.36, 1) forwards; }",
        "@keyframes drawOutline { to { stroke-dashoffset: 0; } }",
        ".bubble-circle { fill: #FFFFFF; stroke: #16A34A; stroke-width: 2.6; }",
        ".icon-line { fill: none; stroke: #15803D; stroke-width: 2.3; stroke-linecap: round; stroke-linejoin: round; }",
        ".icon-anim { opacity: 0; animation: popBubble 0.65s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }",
        ".b1 { animation-delay: 2.3s; }",
        ".b2 { animation-delay: 2.7s; }",
        ".b3 { animation-delay: 3.1s; }",
        ".b4 { animation-delay: 3.5s; }",
        ".b5 { animation-delay: 3.9s; }",
        "@keyframes popBubble { 0% { opacity: 0; transform: scale(0.5); } 100% { opacity: 1; transform: scale(1); } }",
        ".brand-title { font-size: clamp(1.9rem, 6vw, 2.3rem); font-weight: 800; letter-spacing: -0.03em; color: #15803D; opacity: 0; animation: fadeTitle 0.9s ease-out 4.4s forwards; }",
        ".brand-title span { background-color: #DCFCE7; color: #15803D; padding: 3px 11px; border-radius: 999px; font-size: 0.72em; margin-left: 6px; }",
        ".brand-sub { font-size: clamp(0.92rem, 3.2vw, 1.05rem); font-weight: 600; color: #4B5563; text-align: center; opacity: 0; animation: fadeTitle 0.9s ease-out 4.9s forwards; }",
        "@keyframes fadeTitle { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }",
        "</style>",
        "</head>",
        "<body>",
        "<div class='splash-screen'>",
        "<svg viewBox='0 0 380 410' xmlns='http://www.w3.org/2000/svg'>",
        "<g transform='translate(42, 168)'><g class='icon-anim b1'><circle class='bubble-circle' cx='0' cy='0' r='23' /><path class='icon-line' d='M -8 -9 V -2 C -8 1 -4 1 -4 -2 V -9 M -6 -9 V 10' /><path class='icon-line' d='M 6 10 V -9 C 1
