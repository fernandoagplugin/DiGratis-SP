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

REFERENCIAS_SP = {
    "Todas as regiões": (-23.5505, -46.6333, None),
    "Centro / Sé": (-23.5505, -46.6333, "Centro"),
    "Paulista / Consolação": (-23.5614, -46.6559, None),
    "Vila Mariana / Ibirapuera": (-23.5874, -46.6576, "Sul"),
    "Santana / Cachoeirinha / Zona Norte": (-23.4850, -46.6450, "Norte"),
    "Tatuapé / Zona Leste": (-23.5403, -46.5762, "Leste"),
    "Pinheiros / Zona Oeste": (-23.5666, -46.6914, "Oeste"),
    "Santo Amaro / Zona Sul": (-23.6549, -46.7096, "Sul"),
}

DADOS_INICIAIS = [
    # --- PARQUES ---
    {
        "id": 2,
        "nome": "Horto Florestal (Parque Estadual Alberto Löfgren)",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua do Horto, 931",
        "bairro": "Horto Florestal",
        "zona": "Norte",
        "latitude": -23.4578,
        "longitude": -46.6332,
        "transporte_proximo": "Metrô Tucuruvi + ônibus",
        "horario_funcionamento": "Diariamente (consulte horários vigentes de abertura e fechamento)",
        "tipos_eventos": "Caminhada, trilhas, áreas verdes, convivência e lazer ao ar livre",
        "detalhes_gratuidade": "Entrada gratuita no parque; o acesso ao Núcleo Pedra Grande é cobrado à parte.",
        "link_mapa": "https://maps.google.com/?q=-23.4578,-46.6332",
        "ancora": True,
    },
    {
        "id": 11,
        "nome": "Parque da Juventude",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Cruzeiro do Sul, 2630",
        "bairro": "Santana / Carandiru",
        "zona": "Norte",
        "latitude": -23.5050,
        "longitude": -46.6258,
        "transporte_proximo": "Metrô Carandiru",
        "horario_funcionamento": "Diariamente (sujeito a horários específicos por área/setor)",
        "tipos_eventos": "Áreas verdes, trilhas, quadras esportivas, convivência e atividades livres",
        "detalhes_gratuidade": "Acesso livre às áreas verdes, trilhas e quadras abertas.",
        "link_mapa": "https://maps.google.com/?q=-23.5050,-46.6258",
        "ancora": True,
    },
    {
        "id": 20,
        "nome": "Parque Rodrigo de Gásperi (Parque da Vila Guilherme)",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Guilherme Cotching, 1320",
        "bairro": "Vila Guilherme",
        "zona": "Norte",
        "latitude": -23.5169,
        "longitude": -46.6056,
        "transporte_proximo": "Metrô Carandiru / Portuguesa-Tietê + ônibus",
        "horario_funcionamento": "Diariamente (verifique horários de abertura e encerramento)",
        "tipos_eventos": "Caminhada, áreas de convivência, gramados e lazer ao ar livre",
        "detalhes_gratuidade": "Entrada gratuita com áreas de convivência, caminhada e lazer.",
        "link_mapa": "https://maps.google.com/?q=-23.5169,-46.6056",
        "ancora": False,
    },
    {
        "id": 12,
        "nome": "Núcleo Pedra Grande — Parque Estadual da Cantareira",
        "tema": "Parques",
        "faixa_preco": "Preço Normal",
        "endereco": "Rua do Horto, 1799",
        "bairro": "Horto Florestal",
        "zona": "Norte",
        "latitude": -23.4486,
        "longitude": -46.6339,
        "transporte_proximo": "Metrô Tucuruvi + ônibus até o Horto",
        "horario_funcionamento": "Dias e horários definidos pela concessão/parque (verifique antes de ir)",
        "tipos_eventos": "Trilhas na mata atlântica, mirante Pedra Grande e caminhada ecológica",
        "detalhes_gratuidade": "Acesso pago (consulte tarifa vigente, agendamento e regras de isenção).",
        "link_mapa": "https://maps.google.com/?q=-23.4486,-46.6339",
        "ancora": True,
    },
    {
        "id": 17,
        "nome": "Núcleo Águas Claras — Parque Estadual da Cantareira",
        "tema": "Parques",
        "faixa_preco": "Preço Popular",
        "endereco": "Av. Coronel Sezefredo Fagundes, 19100",
        "bairro": "Tremembé / Águas Claras",
        "zona": "Norte",
        "latitude": -23.3842,
        "longitude": -46.5978,
        "transporte_proximo": "Terminal Tucuruvi + ônibus linha Águas Claras",
        "horario_funcionamento": "Dias e horários específicos do núcleo (confira funcionamento vigente)",
        "tipos_eventos": "Trilhas em área de preservação, contato com a natureza e caminhada",
