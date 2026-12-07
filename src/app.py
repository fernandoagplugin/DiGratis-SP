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
        "detalhes_gratuidade": "Unidade da Cantareira; confira ingresso, agendamento e regras de visitação.",
        "link_mapa": "https://maps.google.com/?q=-23.3842,-46.5978",
        "ancora": False,
    },
    {
        "id": 18,
        "nome": "Núcleo Engordador — Parque Estadual da Cantareira",
        "tema": "Parques",
        "faixa_preco": "Preço Popular",
        "endereco": "Rua Coronel Gustavo Santiago, 385",
        "bairro": "Jaçanã / Engordador",
        "zona": "Norte",
        "latitude": -23.4508,
        "longitude": -46.5847,
        "transporte_proximo": "Terminal Tucuruvi / Metrô Parada Inglesa + ônibus",
        "horario_funcionamento": "Dias e horários específicos do núcleo (confira funcionamento vigente)",
        "tipos_eventos": "Trilhas monitoradas/guiadas, áreas verdes e caminhada na serra",
        "detalhes_gratuidade": "Unidade da Cantareira; confira ingresso, agendamento e regras de visitação.",
        "link_mapa": "https://maps.google.com/?q=-23.4508,-46.5847",
        "ancora": False,
    },
    {
        "id": 19,
        "nome": "Núcleo Cabuçu — Parque Estadual da Cantareira",
        "tema": "Parques",
        "faixa_preco": "Preço Popular",
        "endereco": "Av. Pedro de Souza Lopes, 7903",
        "bairro": "Jardim Cabuçu",
        "zona": "Norte",
        "latitude": -23.4125,
        "longitude": -46.5889,
        "transporte_proximo": "Metrô Tucuruvi + ônibus linha Cabuçu",
        "horario_funcionamento": "Dias e horários específicos do núcleo (confira funcionamento vigente)",
        "tipos_eventos": "Trilhas, áreas arborizadas e passeios ao ar livre na região norte",
        "detalhes_gratuidade": "Unidade da Cantareira; confira ingresso, agendamento e regras de visitação.",
        "link_mapa": "https://maps.google.com/?q=-23.4125,-46.5889",
        "ancora": False,
    },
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
        "horario_funcionamento": "Diariamente (verifique horários por portão e equipamentos internos)",
        "tipos_eventos": "Caminhada, corrida, bicicleta, gramados, convivência e eventos abertos",
        "detalhes_gratuidade": "Entrada gratuita todos os dias nas áreas abertas e trilhas.",
        "link_mapa": "https://maps.google.com/?q=-23.5874,-46.6576",
        "ancora": True,
    },
    {
        "id": 13,
        "nome": "Parque Ecológico do Tietê — Núcleo Engenho Goulart",
        "tema": "Parques",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rod. Parque, 8055",
        "bairro": "Engenho Goulart",
        "zona": "Leste",
        "latitude": -23.4958,
        "longitude": -46.5178,
        "transporte_proximo": "Estação Engenho Goulart (CPTM)",
        "horario_funcionamento": "Diariamente (consulte horários vigentes de abertura e fechamento)",
        "tipos_eventos": "Áreas de lazer, gramados, trilhas, piquenique e passeios ao ar livre",
        "detalhes_gratuidade": "Acesso gratuito às áreas de lazer, gramados e trilhas.",
        "link_mapa": "https://maps.google.com/?q=-23.4958,-46.5178",
        "ancora": False,
    },
    # --- TEATRO (FÁBRICAS DE CULTURA + CEUS + CENTROS CULTURAIS) ---
    {
        "id": 34,
        "nome": "Fábrica de Cultura Vila Nova Cachoeirinha",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Franklin do Amaral, 1575",
        "bairro": "Vila Nova Cachoeirinha",
        "zona": "Norte",
        "latitude": -23.4658,
        "longitude": -46.6664,
        "transporte_proximo": "Terminal Cachoeirinha / Metrô Santana + ônibus",
        "horario_funcionamento": "Terça e quarta 9h–21h; quinta e sexta 9h–19h; sábado 10h–17h; domingo 12h–17h (fecha segunda)",
        "tipos_eventos": "Teatro, dança, música, shows, ateliês, biblioteca e atividades comunitárias",
        "detalhes_gratuidade": "Acesso e programação culturais gratuitos; consulte vagas em oficinas e agenda.",
        "link_mapa": "https://maps.google.com/?q=-23.4658,-46.6664",
        "ancora": True,
    },
    {
        "id": 35,
        "nome": "Fábrica de Cultura Brasilândia",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. General Penha Brasil, 2508",
        "bairro": "Brasilândia",
        "zona": "Norte",
        "latitude": -23.4572,
        "longitude": -46.6939,
        "transporte_proximo": "Metrô Santana / Lapa + ônibus linhas Brasilândia",
        "horario_funcionamento": "Terça a sexta 9h–19h; sábado 9h–17h (fecha domingo e segunda)",
        "tipos_eventos": "Apresentações culturais, teatro, dança, música, cursos livres e biblioteca",
        "detalhes_gratuidade": "Programação cultural e cursos gratuitos conforme inscrições e agenda da unidade.",
        "link_mapa": "https://maps.google.com/?q=-23.4572,-46.6939",
        "ancora": True,
    },
    {
        "id": 36,
        "nome": "Fábrica de Cultura Brasilândia — Núcleo Taipas",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Joaquim Pimentel, 200",
        "bairro": "Brasilândia / Taipas",
        "zona": "Norte",
        "latitude": -23.4425,
        "longitude": -46.7186,
        "transporte_proximo": "Ônibus linhas Taipas / Brasilândia",
        "horario_funcionamento": "Terça a sexta 9h–19h; sábado 9h–17h (fecha domingo e segunda)",
        "tipos_eventos": "Oficinas culturais, vivências artísticas, teatro e programação comunitária",
        "detalhes_gratuidade": "Atividades gratuitas abertas à comunidade conforme programação vigente.",
        "link_mapa": "https://maps.google.com/?q=-23.4425,-46.7186",
        "ancora": True,
    },
    {
        "id": 21,
        "nome": "Centro Cultural da Juventude (CCJ) — Teatro",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Deputado Emílio Carlos, 3641",
        "bairro": "Vila Nova Cachoeirinha",
        "zona": "Norte",
        "latitude": -23.4792,
        "longitude": -46.6667,
        "transporte_proximo": "Metrô Jardim São Paulo + ônibus",
        "horario_funcionamento": "Terça a domingo (consulte horários de abertura e sessões)",
        "tipos_eventos": "Peças teatrais, saraus, apresentações cênicas e encontros culturais",
        "detalhes_gratuidade": "Programação cultural e apresentações teatrais gratuitas.",
        "link_mapa": "https://maps.google.com/?q=-23.4792,-46.6667",
        "ancora": False,
    },
    {
        "id": 24,
        "nome": "CEU Jaçanã — Teatro e Atividades Culturais",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Francisca Espósito Tonetti, 105",
        "bairro": "Jaçanã",
        "zona": "Norte",
        "latitude": -23.4656,
        "longitude": -46.5889,
        "transporte_proximo": "Terminal Tucuruvi + ônibus linha Jaçanã",
        "horario_funcionamento": "Segunda a segunda (horários conforme atividade e programação da SME)",
        "tipos_eventos": "Teatro, dança, música, oficinas culturais e apresentações comunitárias",
        "detalhes_gratuidade": "Atividades culturais e apresentações abertas à comunidade conforme programação da SME.",
        "link_mapa": "https://maps.google.com/?q=-23.4656,-46.5889",
        "ancora": True,
    },
    {
        "id": 25,
        "nome": "CEU Tremembé — Teatro e Cultura",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Mário de Souza, 117",
        "bairro": "Tremembé",
        "zona": "Norte",
        "latitude": -23.4461,
        "longitude": -46.6056,
        "transporte_proximo": "Metrô Tucuruvi + ônibus linha Tremembé",
        "horario_funcionamento": "Segunda a segunda (horários conforme atividade e programação da SME)",
        "tipos_eventos": "Teatro, shows, contação de histórias e programação do Núcleo de Ação Cultural",
        "detalhes_gratuidade": "Programação cultural gratuita conforme agenda da unidade na rede CEU.",
        "link_mapa": "https://maps.google.com/?q=-23.4461,-46.6056",
        "ancora": False,
    },
    {
        "id": 37,
        "nome": "Centro Cultural Banco do Brasil (CCBB SP) — Teatro e Exposições",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Álvares Penteado, 112",
        "bairro": "Centro Histórico",
        "zona": "Centro",
        "latitude": -23.5475,
        "longitude": -46.6347,
        "transporte_proximo": "Metrô São Bento / Sé",
        "horario_funcionamento": "Segunda e quarta a domingo, 9h às 20h (fecha às terças)",
        "tipos_eventos": "Peças teatrais, exposições de arte, música ao vivo, cinema e programação educativa",
        "detalhes_gratuidade": "Acesso e programação geralmente gratuitos (sujeitos a reserva/retirada de ingresso antecipada).",
        "link_mapa": "https://maps.google.com/?q=-23.5475,-46.6347",
        "ancora": True,
    },
    {
        "id": 26,
        "nome": "Fábrica de Cultura Parque Belém",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Celso Garcia, 2231",
        "bairro": "Belenzinho",
        "zona": "Leste",
        "latitude": -23.5389,
        "longitude": -46.5972,
        "transporte_proximo": "Metrô Belém",
        "horario_funcionamento": "Conforme grade de cursos, oficinas e eventos (verifique site oficial)",
        "tipos_eventos": "Teatro, música, dança, mostras artísticas e oficinas culturais",
        "detalhes_gratuidade": "Oficinas, apresentações e programação gratuita; consulte vagas e agenda no site oficial.",
        "link_mapa": "https://maps.google.com/?q=-23.5389,-46.5972",
        "ancora": True,
    },
    {
        "id": 27,
        "nome": "Fábrica de Cultura Vila Curuçá",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Pedra Dourada, 65",
        "bairro": "Jardim Robru",
        "zona": "Leste",
        "latitude": -23.5047,
        "longitude": -46.4253,
        "transporte_proximo": "Estação Jardim Romano / Itaim Paulista (CPTM) + ônibus",
        "horario_funcionamento": "Conforme programação cultural e atividades da unidade",
        "tipos_eventos": "Teatro, dança, apresentações artísticas, biblioteca e oficinas",
        "detalhes_gratuidade": "Apresentações e atividades culturais gratuitas conforme programação da unidade.",
        "link_mapa": "https://maps.google.com/?q=-23.5047,-46.4253",
        "ancora": False,
    },
    {
        "id": 28,
        "nome": "Fábrica de Cultura Sapopemba",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Augustin Luberti, 300",
        "bairro": "Fazenda da Juta",
        "zona": "Leste",
        "latitude": -23.6119,
        "longitude": -46.5044,
        "transporte_proximo": "Monotrilho Vila União / Sapopemba + ônibus",
        "horario_funcionamento": "Conforme agenda de eventos e oficinas da unidade",
        "tipos_eventos": "Teatro, dança, mostras culturais, exposições e atividades formativas",
        "detalhes_gratuidade": "Programação cultural e mostras gratuitas; confira agenda e inscrições.",
        "link_mapa": "https://maps.google.com/?q=-23.6119,-46.5044",
        "ancora": False,
    },
    {
        "id": 29,
        "nome": "Fábrica de Cultura Itaim Paulista",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Estudantes da China, 500",
        "bairro": "Itaim Paulista",
        "zona": "Leste",
        "latitude": -23.5011,
        "longitude": -46.3986,
        "transporte_proximo": "Estação Itaim Paulista (CPTM) + ônibus",
        "horario_funcionamento": "Conforme grade de eventos e oficinas da unidade",
        "tipos_eventos": "Teatro, dança, mostras artísticas, música e formação cultural",
        "detalhes_gratuidade": "Atividades culturais e apresentações gratuitas conforme agenda da Fábrica.",
        "link_mapa": "https://maps.google.com/?q=-23.5011,-46.3986",
        "ancora": False,
    },
    {
        "id": 30,
        "nome": "Fábrica de Cultura Cidade Tiradentes",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Henriqueta Noguez Brieba, 281",
        "bairro": "Conj. Hab. Fazenda do Carmo",
        "zona": "Leste",
        "latitude": -23.5958,
        "longitude": -46.4053,
        "transporte_proximo": "Terminal Cidade Tiradentes / Metrô Corinthians-Itaquera + ônibus",
        "horario_funcionamento": "Conforme programação cultural e apresentações da unidade",
        "tipos_eventos": "Teatro, dança, apresentações cênicas, oficinas e atividades comunitárias",
        "detalhes_gratuidade": "Apresentações e atividades gratuitas; verifique programação vigente.",
        "link_mapa": "https://maps.google.com/?q=-23.5958,-46.4053",
        "ancora": False,
    },
    {
        "id": 3,
        "nome": "Centro Cultural São Paulo (CCSP) — Salas de Teatro",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Vergueiro, 1000",
        "bairro": "Paraíso",
        "zona": "Sul",
        "latitude": -23.5714,
        "longitude": -46.6392,
        "transporte_proximo": "Metrô Vergueiro",
        "horario_funcionamento": "Terça a domingo (horários variam conforme sala e espetáculo)",
        "tipos_eventos": "Espetáculos teatrais, montagens independentes, dança e música",
        "detalhes_gratuidade": "Peças e apresentações com retirada gratuita de ingressos.",
        "link_mapa": "https://maps.google.com/?q=-23.5714,-46.6392",
        "ancora": True,
    },
    {
        "id": 4,
        "nome": "Theatro Municipal de São Paulo",
        "tema": "Teatro",
        "faixa_preco": "Preço Popular",
        "endereco": "Praça Ramos de Azevedo, s/n",
        "bairro": "República",
        "zona": "Centro",
        "latitude": -23.5453,
        "longitude": -46.6386,
        "transporte_proximo": "Metrô Anhangabaú / República",
        "horario_funcionamento": "Conforme programação de espetáculos e visitas guiadas",
        "tipos_eventos": "Ópera, concertos, dança, apresentações especiais e visitas",
        "detalhes_gratuidade": "Apresentações abertas e ingressos populares em datas da programação.",
        "link_mapa": "https://maps.google.com/?q=-23.5453,-46.6386",
        "ancora": True,
    },
    {
        "id": 14,
        "nome": "Teatro Flávio Império",
        "tema": "Teatro",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Prof. Alves Pedroso, 600",
        "bairro": "Cangaíba",
        "zona": "Leste",
        "latitude": -23.5042,
        "longitude": -46.5356,
        "transporte_proximo": "Estação USP Leste / Ônibus da região",
        "horario_funcionamento": "Conforme agenda de apresentações e ensaios/atividades",
        "tipos_eventos": "Teatro, música, cultura popular, dança e eventos abertos",
        "detalhes_gratuidade": "Programação teatral gratuita ou a preços acessíveis conforme agenda.",
        "link_mapa": "https://maps.google.com/?q=-23.5042,-46.5356",
        "ancora": False,
    },
    # --- CINEMA ---
    {
        "id": 38,
        "nome": "Centro Cultural Banco do Brasil (CCBB SP) — Cinema",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Álvares Penteado, 112",
        "bairro": "Centro Histórico",
        "zona": "Centro",
        "latitude": -23.5475,
        "longitude": -46.6347,
        "transporte_proximo": "Metrô São Bento / Sé",
        "horario_funcionamento": "Segunda e quarta a domingo, 9h às 20h (fecha às terças; sessões conforme agenda)",
        "tipos_eventos": "Mostras de cinema, retrospectivas, sessões especiais e debates audiovisuais",
        "detalhes_gratuidade": "Programação de cinema geralmente gratuita (consulte retirada de ingresso no site/bilheteria).",
        "link_mapa": "https://maps.google.com/?q=-23.5475,-46.6347",
        "ancora": True,
    },
    {
        "id": 22,
        "nome": "Spcine — CEU Jaçanã",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Francisca Espósito Tonetti, 105",
        "bairro": "Jaçanã",
        "zona": "Norte",
        "latitude": -23.4656,
        "longitude": -46.5889,
        "transporte_proximo": "Terminal Tucuruvi + ônibus linha Jaçanã",
        "horario_funcionamento": "Sessões conforme programação semanal do Circuito Spcine e do CEU",
        "tipos_eventos": "Exibições de cinema nacional, animações, mostras e sessões comunitárias",
        "detalhes_gratuidade": "Exibições gratuitas de cinema no CEU conforme programação.",
        "link_mapa": "https://maps.google.com/?q=-23.4656,-46.5889",
        "ancora": True,
    },
    {
        "id": 31,
        "nome": "CEU Parque Novo Mundo — Cinema e Audiovisual",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Félix Guisard, 550",
        "bairro": "Parque Novo Mundo",
        "zona": "Norte",
        "latitude": -23.5047,
        "longitude": -46.5728,
        "transporte_proximo": "Metrô Tucuruvi / Portuguesa-Tietê + ônibus",
        "horario_funcionamento": "Segunda a segunda (consulte horários de sessões e abertura da unidade)",
        "tipos_eventos": "Exibições audiovisuais, cinema, cineclubes e atividades culturais",
        "detalhes_gratuidade": "Sessões e atividades culturais gratuitas conforme agenda da unidade.",
        "link_mapa": "https://maps.google.com/?q=-23.5047,-46.5728",
        "ancora": False,
    },
    {
        "id": 15,
        "nome": "Spcine — CEU Butantã",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Eng. Heitor Antônio Eiras Garcia, 1870",
        "bairro": "Jardim Esmeralda",
        "zona": "Oeste",
        "latitude": -23.5742,
        "longitude": -46.7361,
        "transporte_proximo": "Metrô Butantã + ônibus",
        "horario_funcionamento": "Sessões conforme programação do Circuito Spcine e do CEU",
        "tipos_eventos": "Mostras de cinema, longas, curtas e sessões abertas ao público",
        "detalhes_gratuidade": "Exibições gratuitas de cinema no CEU conforme programação.",
        "link_mapa": "https://maps.google.com/?q=-23.5742,-46.7361",
        "ancora": False,
    },
    {
        "id": 5,
        "nome": "CineSesc",
        "tema": "Cinema",
        "faixa_preco": "Preço Popular",
        "endereco": "Rua Augusta, 2075",
        "bairro": "Cerqueira César",
        "zona": "Oeste",
        "latitude": -23.5625,
        "longitude": -46.6667,
        "transporte_proximo": "Metrô Paulista / Consolação",
        "horario_funcionamento": "Terça a domingo (consulte grade de sessões e bilheteria)",
        "tipos_eventos": "Cinema autoral, festivais, mostras internacionais e debates",
        "detalhes_gratuidade": "Ingressos a preço popular para credenciados Sesc e público geral.",
        "link_mapa": "https://maps.google.com/?q=-23.5625,-46.6667",
        "ancora": True,
    },
    {
        "id": 6,
        "nome": "Spcine — Sala Paulo Emílio (CCSP)",
        "tema": "Cinema",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Vergueiro, 1000",
        "bairro": "Paraíso",
        "zona": "Sul",
        "latitude": -23.5714,
        "longitude": -46.6392,
        "transporte_proximo": "Metrô Vergueiro",
        "horario_funcionamento": "Terça a domingo (consulte horários das sessões no CCSP/Spcine)",
        "tipos_eventos": "Sessões de cinema, retrospectivas, documentários e mostras temáticas",
        "detalhes_gratuidade": "Sessões gratuitas do Circuito Spcine mediante retirada de ingresso.",
        "link_mapa": "https://maps.google.com/?q=-23.5714,-46.6392",
        "ancora": False,
    },
    # --- EXERCÍCIO ---
    {
        "id": 7,
        "nome": "Sesc Santana",
        "tema": "Exercício",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Luiz Dumont Villares, 579",
        "bairro": "Santana",
        "zona": "Norte",
        "latitude": -23.5056,
        "longitude": -46.6283,
        "transporte_proximo": "Metrô Santana",
        "horario_funcionamento": "Terça a domingo (confira horários de abertura e atividades)",
        "tipos_eventos": "Práticas corporais, alongamento, recreação, esportes e convivência",
        "detalhes_gratuidade": "Áreas de convivência e atividades físicas livres conforme agenda.",
        "link_mapa": "https://maps.google.com/?q=-23.5056,-46.6283",
        "ancora": True,
    },
    {
        "id": 32,
        "nome": "CEU Jaçanã — Esportes e Pista/Quadras",
        "tema": "Exercício",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Francisca Espósito Tonetti, 105",
        "bairro": "Jaçanã",
        "zona": "Norte",
        "latitude": -23.4656,
        "longitude": -46.5889,
        "transporte_proximo": "Terminal Tucuruvi + ônibus linha Jaçanã",
        "horario_funcionamento": "Segunda a segunda (horários por modalidade e uso livre)",
        "tipos_eventos": "Quadras, caminhada/corrida, condicionamento físico, artes marciais e piscina",
        "detalhes_gratuidade": "Práticas esportivas e lazer; verifique regras de uso livre, inscrições e piscina.",
        "link_mapa": "https://maps.google.com/?q=-23.4656,-46.5889",
        "ancora": True,
    },
    {
        "id": 33,
        "nome": "CEU Tremembé — Esportes e Lazer",
        "tema": "Exercício",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Rua Mário de Souza, 117",
        "bairro": "Tremembé",
        "zona": "Norte",
        "latitude": -23.4461,
        "longitude": -46.6056,
        "transporte_proximo": "Metrô Tucuruvi + ônibus linha Tremembé",
        "horario_funcionamento": "Segunda a segunda (horários por modalidade e agenda da unidade)",
        "tipos_eventos": "Modalidades coletivas, ginástica, caminhada, esportes e lazer comunitário",
        "detalhes_gratuidade": "Modalidades esportivas e espaços comunitários; consulte horários e inscrições.",
        "link_mapa": "https://maps.google.com/?q=-23.4461,-46.6056",
        "ancora": False,
    },
    {
        "id": 8,
        "nome": "Parque Villa-Lobos (Pista de Caminhada e Corrida)",
        "tema": "Exercício",
        "faixa_preco": "Evento Gratuito",
        "endereco": "Av. Prof. Fonseca Rodrigues, 2001",
        "bairro": "Alto de Pinheiros",
        "zona": "Oeste",
        "latitude": -23.5466,
        "longitude": -46.7219,
        "transporte_proximo": "Estação Villa-Lobos–Jaguaré (CPTM)",
        "horario_funcionamento": "Diariamente (consulte horários vigentes de abertura e fechamento)",
        "tipos_eventos": "Caminhada, corrida, alongamento, aparelhos ao ar livre e lazer",
        "detalhes_gratuidade": "Pistas, áreas ao ar livre e aparelhos de ginástica gratuitos.",
        "link_mapa": "https://maps.google.com/?q=-23.5466,-46.7219",
        "ancora": True,
    },
    # --- ALIMENTAÇÃO ---
    {
        "id": 10,
        "nome": "Bom Prato — Unidade Santana",
        "tema": "Alimentação",
        "faixa_preco": "Preço Popular",
        "endereco": "Rua Dr. César, 1280",
        "bairro": "Santana",
        "zona": "Norte",
        "latitude": -23.4979,
        "longitude": -46.6264,
        "transporte_proximo": "Metrô Santana",
        "horario_funcionamento": "Segunda a sexta (e fins de semana conforme unidade; confira horários)",
        "tipos_eventos": "Refeições completas (café da manhã, almoço e jantar conforme operação)",
        "detalhes_gratuidade": "Refeições a custo popular (R$ 1 no almoço; gratuidade para pessoas em situação de rua).",
        "link_mapa": "https://maps.google.com/?q=-23.4979,-46.6264",
        "ancora": True,
    },
    {
        "id": 23,
        "nome": "Bom Prato — Unidade Tucuruvi",
        "tema": "Alimentação",
        "faixa_preco": "Preço Popular",
        "endereco": "Av. Antônio Maria Laet, 100",
        "bairro": "Tucuruvi",
        "zona": "Norte",
        "latitude": -23.4797,
        "longitude": -46.6033,
        "transporte_proximo": "Metrô Tucuruvi",
        "horario_funcionamento": "Horários por refeição conforme operação da unidade (verifique antes de ir)",
        "tipos_eventos": "Refeições a preço popular para o público geral",
        "detalhes_gratuidade": "Refeições a custo popular (R$ 1 no almoço; gratuidade para pessoas em situação de rua).",
        "link_mapa": "https://maps.google.com/?q=-23.4797,-46.6033",
        "ancora": False,
    },
    {
        "id": 16,
        "nome": "Bom Prato — Unidade 25 de Março",
        "tema": "Alimentação",
        "faixa_preco": "Preço Popular",
        "endereco": "Rua 25 de Março, 166",
        "bairro": "Centro",
        "zona": "Centro",
        "latitude": -23.5435,
        "longitude": -46.6315,
        "transporte_proximo": "Metrô São Bento / Luz",
        "horario_funcionamento": "Horários por refeição conforme operação da unidade (verifique antes de ir)",
        "tipos_eventos": "Refeições a preço popular na região central",
        "detalhes_gratuidade": "Refeições a custo popular (R$ 1 no almoço; gratuidade para pessoas em situação de rua).",
        "link_mapa": "https://maps.google.com/?q=-23.5435,-46.6315",
        "ancora": True,
    },
    {
        "id": 9,
        "nome": "Mercado Municipal de São Paulo (Mercadão)",
        "tema": "Alimentação",
        "faixa_preco": "Preço Normal",
        "endereco": "Rua da Cantareira, 306",
        "bairro": "Centro Histórico",
        "zona": "Centro",
        "latitude": -23.5419,
        "longitude": -46.6292,
        "transporte_proximo": "Metrô São Bento / Luz",
        "horario_funcionamento": "Segunda a sábado e domingos/feriados (consulte horários vigentes)",
        "tipos_eventos": "Lanches, restaurantes, boxes de gastronomia e passeio gastronômico",
        "detalhes_gratuidade": "Entrada gratuita para passeio; lanches e refeições pagos no local.",
        "link_mapa": "https://maps.google.com/?q=-23.5419,-46.6292",
        "ancora": True,
    },
]


def normalizar_texto(texto: str) -> str:
    limpo = unicodedata.normalize("NFKD", str(texto or "").lower())
    sem_acentos = "".join(ch for ch in limpo if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9\s]", " ", sem_acentos)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    raio_terra_km = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * raio_terra_km * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def mesclar_duplicatas(df: pd.DataFrame) -> pd.DataFrame:
    """Identifica e mescla registros duplicados por nome/endereço normalizados e proximidade."""
    if df.empty:
        return df

    registros = df.to_dict(orient="records")
    unicos = []

    for item in registros:
        nome_norm = normalizar_texto(item.get("nome", ""))
        end_norm = normalizar_texto(item.get("endereco", ""))
        tema_norm = normalizar_texto(item.get("tema", ""))
        lat = item.get("latitude")
        lon = item.get("longitude")

        match_idx = None
        for idx, base_item in enumerate(unicos):
            base_nome = normalizar_texto(base_item.get("nome", ""))
            base_end = normalizar_texto(base_item.get("endereco", ""))
            base_tema = normalizar_texto(base_item.get("tema", ""))

            mesmo_tema = tema_norm == base_tema
            mesmo_nome = nome_norm and nome_norm == base_nome
            mesmo_end = end_norm and end_norm == base_end

            prox_km = None
            if (
                pd.notna(lat)
                and pd.notna(lon)
                and pd.notna(base_item.get("latitude"))
                and pd.notna(base_item.get("longitude"))
            ):
                prox_km = haversine_km(float(lat), float(lon), float(base_item["latitude"]), float(base_item["longitude"]))

            if mesmo_tema and (mesmo_nome or (mesmo_end and prox_km is not None and prox_km <= 0.15)):
                match_idx = idx
                break

        if match_idx is None:
            unicos.append(item)
        else:
            existente = unicos[match_idx]
            for campo, valor in item.items():
                atual = existente.get(campo)
                if pd.isna(atual) or str(atual).strip() == "":
                    if pd.notna(valor) and str(valor).strip() != "":
                        existente[campo] = valor
            existente["ancora"] = bool(existente.get("ancora", False)) or bool(item.get("ancora", False))

    return pd.DataFrame(unicos)


@st.cache_data
def carregar_atracoes() -> pd.DataFrame:
    df_base = pd.DataFrame(DADOS_INICIAIS)
    csv_path = Path("data/seed_atracoes.csv")
    if csv_path.exists():
        df_csv = pd.read_csv(csv_path)
        df = pd.concat([df_base, df_csv], ignore_index=True)
    else:
        df = df_base

    campos_texto = [
        "endereco",
        "bairro",
        "zona",
        "transporte_proximo",
        "horario_funcionamento",
        "tipos_eventos",
        "detalhes_gratuidade",
        "link_mapa",
    ]
    for col in campos_texto:
        if col not in df.columns:
            df[col] = ""
        else:
            df[col] = df[col].fillna("")

    if "ancora" not in df.columns:
        df["ancora"] = False
    else:
        df["ancora"] = df["ancora"].fillna(False).astype(bool)

    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude"]).reset_index(drop=True)
    return mesclar_duplicatas(df).reset_index(drop=True)


def render_tela_abertura():
    html_abertura = """<!DOCTYPE html>
<html lang='pt-BR'>
<head>
<meta charset='UTF-8' />
<link href='https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;800&display=swap' rel='stylesheet'>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 100%; height: 100%; background-color: #FFFFFF;
  font-family: 'Plus Jakarta Sans', sans-serif; color: #14532D;
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}
.splash-screen {
  width: 100%; height: 100%; background: #FFFFFF;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; padding: 16px;
}
svg { width: min(320px, 84vw); height: auto; overflow: visible; }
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
  font-size: clamp(1.9rem, 6vw, 2.3rem); font-weight: 800;
  letter-spacing: -0.03em; color: #15803D; opacity: 0;
  animation: fadeTitle 0.9s ease-out 4.4s forwards;
}
.brand-title span {
  background-color: #DCFCE7; color: #15803D;
  padding: 3px 11px; border-radius: 999px; font-size: 0.72em; margin-left: 6px;
}
.brand-sub {
  font-size: clamp(0.92rem, 3.2vw, 1.05rem); font-weight: 600;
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
    components.html(html_abertura, height=560)


st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
      html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #F0FDF4;
        color: #14532D;
      }
      .block-container {
        max-width: 430px !important;
        min-height: 100vh;
        margin: 0 auto !important;
        padding: 1.1rem 1rem 2rem 1rem !important;
        background-color: #FFFFFF;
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
        color: #15803D;
        margin-bottom: 0.4rem;
        padding-bottom: 0.4rem;
        border-bottom: 1px solid #DCFCE7;
      }
      .topo-marca span {
        background-color: #DCFCE7;
        color: #15803D;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 0.92rem;
        margin-left: 4px;
      }
      .stButton > button {
        border-radius: 14px;
        border: 1.5px solid #16A34A;
        font-weight: 700;
        padding: 0.72rem 1rem;
        min-height: 46px;
      }
      .card-atracao {
        background: #F8FAF9;
        border: 1px solid #BBF7D0;
        border-left: 5px solid #16A34A;
        border-radius: 16px;
        padding: 14px 15px;
        margin-bottom: 8px;
      }
      .painel-detalhe {
        background: #F8FAF9;
        border: 1px solid #BBF7D0;
        border-radius: 16px;
        padding: 16px;
        margin-bottom: 14px;
      }
      .badge-gratis {
        display: inline-block;
        background: #DCFCE7;
        color: #15803D;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
      }
      .badge-pago {
        display: inline-block;
        background: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
      }
      .badge-ancora {
        display: inline-block;
        background: #FEF9C3;
        color: #854D0E;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        margin-left: 6px;
      }
      .btn-mapa-externo {
        display: block;
        text-align: center;
        background: #15803D;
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

if "tela" not in st.session_state:
    st.session_state.tela = "abertura"
if "abertura_iniciada_em" not in st.session_state:
    st.session_state.abertura_iniciada_em = time.monotonic()
if "precos_selecionados" not in st.session_state:
    st.session_state.precos_selecionados = ["Evento Gratuito"]
if "temas_selecionados" not in st.session_state:
    st.session_state.temas_selecionados = ["Parques", "Teatro"]
if "local_selecionado" not in st.session_state:
    st.session_state.local_selecionado = None
if "termo_busca" not in st.session_state:
    st.session_state.termo_busca = ""
if "raio_max_km" not in st.session_state:
    st.session_state.raio_max_km = None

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

    decorrido = time.monotonic() - st.session_state.abertura_iniciada_em
    restante = 8.0 - decorrido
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
    st.caption("Os resultados serão exibidos na ordem em que os temas aparecem abaixo.")

    ref_escolhida = st.selectbox("Onde você está (ou região em SP)?", list(REFERENCIAS_SP.keys()))
    lat_user, lon_user, zona_alvo = REFERENCIAS_SP[ref_escolhida]

    termo = st.text_input(
        "Buscar por nome, bairro, rua, CEU, Fábrica ou atividade (opcional)",
        value=st.session_state.termo_busca,
        placeholder="Ex.: Cachoeirinha, CCBB, Jaçanã, trilha...",
    )

    raio_opcao = st.selectbox(
        "Distância máxima a partir da referência",
        ["Sem limite de distância", "Até 5 km", "Até 10 km", "Até 15 km"],
    )
    mapa_raio = {
        "Sem limite de distância": None,
        "Até 5 km": 5.0,
        "Até 10 km": 10.0,
        "Até 15 km": 15.0,
    }

    st.markdown("**Temas (na ordem de exibição):**")
    selecionados = []
    for tema in TEMAS_PADRAO:
        marcado = st.checkbox(
            tema,
            value=tema in st.session_state.temas_selecionados,
            key=f"chk_tema_{tema}",
        )
        if marcado:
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

    if zona_alvo:
        filtrado_zona = filtrado[filtrado["zona"] == zona_alvo]
        if not filtrado_zona.empty:
            filtrado = filtrado_zona.copy()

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
        st.markdown(f"#### 📌 {tema}")
        df_tema = filtrado[filtrado["tema"] == tema].copy()
        df_tema["_prioridade"] = df_tema["ancora"].apply(lambda x: 0 if bool(x) else 1)
        df_tema = df_tema.sort_values(["_prioridade", "distancia_km", "nome"], ascending=[True, True, True])

        if df_tema.empty:
            st.info(f"Nenhuma opção de **{tema}** encontrada para esse filtro.")
            continue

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
