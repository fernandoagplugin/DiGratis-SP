import math
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# Configuração da página (mobile-first)
st.set_page_config(
    page_title="DiGratis SP",
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Temas na ordem exata solicitada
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

# Pontos de referência rápidos em SP
REFERENCIAS_SP = {
    "Centro / Sé": (-23.5505, -46.6333),
    "Paulista / Consolação": (-23.5614, -46.6559),
    "Vila Mariana / Ibirapuera": (-23.5874, -46.6576),
    "Santana / Zona Norte": (-23.5056, -46.6283),
    "Tatuapé / Zona Leste": (-23.5403, -46.5762),
    "Pinheiros / Zona Oeste": (-23.5666, -46.6914),
    "Santo Amaro / Zona Sul": (-23.6549, -46.7096),
}

# Dados iniciais embutidos (usados automaticamente se data/seed_atracoes.csv ainda não existir)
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
        "nome": "Parque Estadual da Cantareira - Pedra Grande",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "bairro": "Horto Florestal",
        "zona": "Norte",
        "latitude": -23.4486,
        "longitude": -46.6339,
        "transporte_proximo": "Metrô Tucuruvi + ônibus",
        "detalhes_gratuidade": "Consulte agendamento e regras na Fundação Florestal.",
        "link_mapa": "https://maps.google.com/?q=-23.4486,-46.6339",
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


def render_animacao_logo(compacta: bool = False):
    altura = 270 if compacta else 410
    escala = "0.74" if compacta else "1"
    subtitulo_html = (
        ""
        if compacta
        else '<div class="brand-sub">Cultura, lazer e esporte ao seu alcance</div>'
    )
    html_code = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
      <meta charset="UTF-8" />
      <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;800&display=swap" rel="stylesheet">
      <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
          background-color: #FFFFFF;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          min-height: 100%;
          font-family: 'Plus Jakarta Sans', sans-serif;
          color: #14532D;
          overflow: hidden;
        }}
        .logo-wrap {{
