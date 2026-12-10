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

COLUNAS_ATRACOES = [
    "id",
    "nome",
    "tema",
    "faixa_preco",
    "endereco",
    "bairro",
    "zona",
    "latitude",
    "longitude",
    "transporte_proximo",
    "horario_funcionamento",
    "tipos_eventos",
    "detalhes_gratuidade",
    "link_mapa",
    "ancora",
]

REGISTROS_INICIAIS = [
    # --- ZONA LESTE (TATUAPÉ / PENHA / BELÉM / ITAQUERA) ---
    (101, "Parque Ceret", "Parques", "Evento Gratuito", "Rua Canuto de Abreu, s/n", "Jardim Anália Franco / Tatuapé", "Leste", -23.5611, -46.5586, "Metrô Carrão / Tatuapé + ônibus", "Diariamente (verifique horários vigentes)", "Caminhada, corrida, áreas verdes, quadras e lazer ao ar livre", "Entrada gratuita nas áreas abertas e pistas.", "https://maps.google.com/?q=-23.5611,-46.5586", True),
    (102, "Parque do Carmo — Olavo Egydio Setúbal", "Parques", "Evento Gratuito", "Av. Afonso de Sampaio e Sousa, 951", "Itaquera", "Leste", -23.5744, -46.4636, "Metrô Corinthians-Itaquera + ônibus", "Diariamente (verifique horários vigentes)", "Trilhas, áreas arborizadas, caminhada, piquenique e lazer", "Entrada gratuita todos os dias.", "https://maps.google.com/?q=-23.5744,-46.4636", False),
    (103, "Parque Ecológico do Tietê — Engenho Goulart", "Parques", "Evento Gratuito", "Rod. Parque, 8055", "Engenho Goulart / Penha", "Leste", -23.4958, -46.5178, "Estação Engenho Goulart (CPTM) / Metrô Penha", "Diariamente (verifique horários vigentes)", "Áreas de lazer, gramados, trilhas e piquenique", "Acesso gratuito às áreas de lazer e trilhas.", "https://maps.google.com/?q=-23.4958,-46.5178", False),
    (104, "Fábrica de Cultura Parque Belém", "Teatro", "Evento Gratuito", "Av. Celso Garcia, 2231", "Belenzinho / Tatuapé", "Leste", -23.5389, -46.5972, "Metrô Belém / Tatuapé", "Conforme grade de cursos e eventos oficiais", "Teatro, música, dança, mostras e oficinas culturais", "Oficinas e apresentações gratuitas conforme agenda.", "https://maps.google.com/?q=-23.5389,-46.5972", True),
    (105, "Teatro Flávio Império", "Teatro", "Evento Gratuito", "Rua Prof. Alves Pedroso, 600", "Cangaíba / Penha", "Leste", -23.5042, -46.5356, "Metrô Penha + ônibus / Estação USP Leste", "Conforme agenda de apresentações", "Teatro, música, cultura popular e dança", "Programação teatral gratuita ou acessível conforme agenda.", "https://maps.google.com/?q=-23.5042,-46.5356", False),
    (106, "CEU Tatuapé / Casa de Cultura do Tatuapé", "Teatro", "Evento Gratuito", "Rua Iraguçu, 272", "Tatuapé", "Leste", -23.5415, -46.5665, "Metrô Tatuapé / Carrão", "Conforme programação cultural da unidade", "Teatro, oficinas culturais, saraus e atividades comunitárias", "Atividades culturais gratuitas conforme programação.", "https://maps.google.com/?q=-23.5415,-46.5665", True),
    (107, "Spcine — CEU Carrão / Penha", "Cinema", "Evento Gratuito", "Rua Dr. Luiz Ayres, 446", "Vila Nhocuné / Penha", "Leste", -23.5425, -46.5136, "Metrô Penha / Carrão + ônibus", "Sessões conforme programação Circuito Spcine", "Exibições de cinema nacional, animações e mostras", "Exibições gratuitas de cinema conforme programação.", "https://maps.google.com/?q=-23.5425,-46.5136", False),
    (108, "Sesc Belenzinho", "Exercício", "Evento Gratuito", "Rua Padre Adelino, 1000", "Belenzinho / Tatuapé", "Leste", -23.5436, -46.5964, "Metrô Belém", "Terça a domingo (confira horários das atividades)", "Práticas corporais, esportes, recreação e convivência", "Áreas de convivência e atividades livres conforme agenda.", "https://maps.google.com/?q=-23.5436,-46.5964", True),
    (109, "Sesc Belenzinho — Teatro e Shows", "Teatro", "Evento Gratuito", "Rua Padre Adelino, 1000", "Belenzinho / Tatuapé", "Leste", -23.5436, -46.5964, "Metrô Belém", "Terça a domingo (conforme programação)", "Teatro, música, circo, dança e oficinas culturais", "Programação gratuita e ingressos populares conforme espetáculo.", "https://maps.google.com/?q=-23.5436,-46.5964", False),
    (110, "Sesc Itaquera", "Parques", "Evento Gratuito", "Av. Fernando do Espírito Santo Alves de Araújo, s/n", "Itaquera", "Leste", -23.5419, -46.4631, "Metrô Corinthians-Itaquera + ônibus", "Quarta a domingo e feriados (consulte horários vigentes)", "Áreas verdes, trilhas, lazer ao ar livre, esportes e convivência", "Entrada gratuita nas áreas verdes e espaços abertos do parque.", "https://maps.google.com/?q=-23.5419,-46.4631", True),
    (111, "Bom Prato — Unidade Penha", "Alimentação", "Preço Popular", "Praça Nossa Senhora da Penha, 59", "Penha", "Leste", -23.5339, -46.5442, "Metrô Penha", "Segunda a sexta (confira horários por refeição)", "Refeições completas a preço popular", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.5339,-46.5442", False),
    (112, "Bom Prato — Unidade Brás / Tatuapé", "Alimentação", "Preço Popular", "Rua Miller, 353", "Brás", "Leste", -23.5469, -46.6097, "Metrô Brás / Bresser-Mooca", "Segunda a sexta (confira horários por refeição)", "Refeições completas a preço popular", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.5469,-46.6097", False),

    # --- ZONA NORTE (SANTANA / TREMEMBÉ / CACHOEIRINHA / CASA VERDE / JAÇANÃ / BRASILÂNDIA) ---
    (201, "Horto Florestal (Parque Estadual Alberto Löfgren)", "Parques", "Evento Gratuito", "Rua do Horto, 931", "Horto Florestal / Tremembé", "Norte", -23.4578, -46.6332, "Metrô Tucuruvi + ônibus", "Diariamente (consulte horários vigentes)", "Caminhada, trilhas, áreas verdes e lazer ao ar livre", "Entrada gratuita no parque; Núcleo Pedra Grande cobrado à parte.", "https://maps.google.com/?q=-23.4578,-46.6332", True),
    (202, "Parque da Juventude", "Parques", "Evento Gratuito", "Av. Cruzeiro do Sul, 2630", "Santana / Carandiru", "Norte", -23.5050, -46.6258, "Metrô Carandiru", "Diariamente (sujeito a horários por setor)", "Áreas verdes, trilhas, quadras esportivas e convivência", "Acesso livre às áreas verdes, trilhas e quadras abertas.", "https://maps.google.com/?q=-23.5050,-46.6258", True),
    (203, "Núcleo Pedra Grande — Parque Estadual da Cantareira", "Parques", "Preço Normal", "Rua do Horto, 1799", "Horto Florestal", "Norte", -23.4486, -46.6339, "Metrô Tucuruvi + ônibus até o Horto", "Dias e horários definidos pelo parque", "Trilhas na mata atlântica e mirante Pedra Grande", "Acesso pago (consulte tarifa vigente e regras de isenção).", "https://maps.google.com/?q=-23.4486,-46.6339", True),
    (204, "Núcleo Águas Claras — Parque Estadual da Cantareira", "Parques", "Preço Popular", "Av. Coronel Sezefredo Fagundes, 19100", "Tremembé / Águas Claras", "Norte", -23.3842, -46.5978, "Terminal Tucuruvi + ônibus Águas Claras", "Dias e horários específicos do núcleo", "Trilhas em área de preservação e caminhada", "Unidade da Cantareira; confira ingresso e agendamento.", "https://maps.google.com/?q=-23.3842,-46.5978", False),
    (205, "Fábrica de Cultura Vila Nova Cachoeirinha", "Teatro", "Evento Gratuito", "Rua Franklin do Amaral, 1575", "Vila Nova Cachoeirinha", "Norte", -23.4658, -46.6664, "Terminal Cachoeirinha / Metrô Santana + ônibus", "Ter/Qua 9h–21h; Qui/Sex 9h–19h; Sáb 10h–17h; Dom 12h–17h (fecha seg)", "Teatro, dança, música, shows, ateliês e biblioteca", "Acesso e programação culturais gratuitos; consulte vagas e agenda.", "https://maps.google.com/?q=-23.4658,-46.6664", True),
    (206, "Fábrica de Cultura Brasilândia", "Teatro", "Evento Gratuito", "Av. General Penha Brasil, 2508", "Brasilândia", "Norte", -23.4572, -46.6939, "Metrô Santana / Lapa + ônibus Brasilândia", "Ter a Sex 9h–19h; Sáb 9h–17h (fecha dom e seg)", "Apresentações culturais, teatro, dança, música e biblioteca", "Programação cultural e cursos gratuitos conforme agenda.", "https://maps.google.com/?q=-23.4572,-46.6939", True),
    (207, "CEU Jaçanã — Teatro e Cultura", "Teatro", "Evento Gratuito", "Rua Francisca Espósito Tonetti, 105", "Jaçanã", "Norte", -23.4656, -46.5889, "Terminal Tucuruvi + ônibus linha Jaçanã", "Segunda a segunda (conforme programação SME)", "Teatro, dança, música e oficinas culturais", "Atividades culturais abertas conforme programação da SME.", "https://maps.google.com/?q=-23.4656,-46.5889", True),
    (208, "Spcine — CEU Jaçanã", "Cinema", "Evento Gratuito", "Rua Francisca Espósito Tonetti, 105", "Jaçanã", "Norte", -23.4656, -46.5889, "Terminal Tucuruvi + ônibus linha Jaçanã", "Sessões conforme programação Circuito Spcine", "Exibições de cinema nacional, animações e mostras", "Exibições gratuitas de cinema no CEU.", "https://maps.google.com/?q=-23.4656,-46.5889", True),
    (209, "Sesc Santana", "Exercício", "Evento Gratuito", "Av. Luiz Dumont Villares, 579", "Santana", "Norte", -23.5056, -46.6283, "Metrô Santana", "Terça a domingo (confira horários de abertura)", "Práticas corporais, alongamento, recreação e esportes", "Áreas de convivência e atividades físicas livres.", "https://maps.google.com/?q=-23.5056,-46.6283", True),
    (210, "Sesc Casa Verde", "Exercício", "Evento Gratuito", "Rua Castilho, 405", "Casa Verde", "Norte", -23.5042, -46.6542, "Metrô Santana / Barra Funda + ônibus", "Terça a domingo (confira horários das atividades)", "Práticas corporais, esportes, lazer e convivência", "Atividades livres e espaços de convivência gratuitos conforme agenda.", "https://maps.google.com/?q=-23.5042,-46.6542", True),
    (211, "Sesc Casa Verde — Teatro e Cultura", "Teatro", "Evento Gratuito", "Rua Castilho, 405", "Casa Verde", "Norte", -23.5042, -46.6542, "Metrô Santana / Barra Funda + ônibus", "Terça a domingo (conforme programação)", "Teatro, música, dança, oficinas e cultura", "Atividades e apresentações gratuitas ou populares conforme agenda.", "https://maps.google.com/?q=-23.5042,-46.6542", False),
    (212, "Bom Prato — Unidade Santana", "Alimentação", "Preço Popular", "Rua Dr. César, 1280", "Santana", "Norte", -23.4979, -46.6264, "Metrô Santana", "Segunda a sexta (confira horários por refeição)", "Refeições completas (café da manhã e almoço)", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.4979,-46.6264", True),
    (213, "Bom Prato — Unidade Tucuruvi", "Alimentação", "Preço Popular", "Av. Antônio Maria Laet, 100", "Tucuruvi", "Norte", -23.4797, -46.6033, "Metrô Tucuruvi", "Horários por refeição conforme operação", "Refeições a preço popular para o público geral", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.4797,-46.6033", False),

    # --- CENTRO (SÉ / REPÚBLICA / BOM RETIRO / BELA VISTA / CONSOLAÇÃO) ---
    (301, "Parque da Luz", "Parques", "Evento Gratuito", "Praça da Luz, s/n", "Bom Retiro / Luz", "Centro", -23.5331, -46.6358, "Metrô Luz / Tiradentes", "Diariamente (consulte horários vigentes)", "Caminhada, áreas arborizadas, convivência e lazer", "Entrada gratuita nas áreas abertas.", "https://maps.google.com/?q=-23.5331,-46.6358", False),
    (302, "Centro Cultural Banco do Brasil (CCBB SP) — Teatro e Exposições", "Teatro", "Evento Gratuito", "Rua Álvares Penteado, 112", "Centro Histórico", "Centro", -23.5475, -46.6347, "Metrô São Bento / Sé", "Seg e Qua a Dom, 9h às 20h (fecha terça)", "Peças teatrais, exposições de arte, música e cinema", "Programação geralmente gratuita (sujeita a retirada de ingresso).", "https://maps.google.com/?q=-23.5475,-46.6347", True),
    (303, "Theatro Municipal de São Paulo", "Teatro", "Preço Popular", "Praça Ramos de Azevedo, s/n", "República", "Centro", -23.5453, -46.6386, "Metrô Anhangabaú / República", "Conforme programação de espetáculos e visitas", "Ópera, concertos, dança e visitas guiadas", "Apresentações abertas e ingressos populares.", "https://maps.google.com/?q=-23.5453,-46.6386", True),
    (304, "Centro Cultural Banco do Brasil (CCBB SP) — Cinema", "Cinema", "Evento Gratuito", "Rua Álvares Penteado, 112", "Centro Histórico", "Centro", -23.5475, -46.6347, "Metrô São Bento / Sé", "Seg e Qua a Dom, 9h às 20h (fecha terça)", "Mostras de cinema, retrospectivas e debates", "Programação de cinema geralmente gratuita (retirada de ingresso).", "https://maps.google.com/?q=-23.5475,-46.6347", True),
    (305, "Sesc 24 de Maio", "Teatro", "Evento Gratuito", "Rua 24 de Maio, 109", "República", "Centro", -23.5414, -46.6389, "Metrô República / São Bento", "Terça a domingo (conforme programação)", "Teatro, dança, música, exposições e convivência", "Espaços abertos e programação gratuita conforme agenda.", "https://maps.google.com/?q=-23.5414,-46.6389", True),
    (306, "Sesc Carmo", "Teatro", "Evento Gratuito", "Rua do Carmo, 147", "Sé", "Centro", -23.5508, -46.6322, "Metrô Sé / Liberdade", "Conforme programação da unidade", "Teatro, música, debates, oficinas e cultura", "Programação cultural gratuita ou popular conforme agenda.", "https://maps.google.com/?q=-23.5508,-46.6322", False),
    (307, "Sesc Bom Retiro", "Teatro", "Evento Gratuito", "Alameda Nothmann, 556", "Bom Retiro", "Centro", -23.5289, -46.6475, "Metrô Luz / Marechal Deodoro", "Terça a domingo (conforme programação)", "Teatro, música, dança, oficinas e cultura", "Atividades e apresentações culturais conforme agenda.", "https://maps.google.com/?q=-23.5289,-46.6475", False),
    (308, "Sesc Avenida Paulista", "Teatro", "Evento Gratuito", "Av. Paulista, 119", "Bela Vista", "Centro", -23.5686, -46.6461, "Metrô Brigadeiro / Paraíso", "Terça a domingo (conforme programação)", "Teatro, música, artes cênicas, exposições e mirante", "Acesso e programação gratuitas ou populares conforme agenda.", "https://maps.google.com/?q=-23.5686,-46.6461", True),
    (309, "Sesc 14 Bis", "Teatro", "Evento Gratuito", "Rua Dr. Luís Barreto, 46", "Bela Vista", "Centro", -23.5558, -46.6431, "Metrô Anhangabaú / Higienópolis-Mackenzie", "Conforme programação da unidade", "Teatro, artes cênicas e atividades culturais", "Programação cultural conforme agenda e retirada de ingressos.", "https://maps.google.com/?q=-23.5558,-46.6431", False),
    (310, "Sesc Consolação", "Exercício", "Evento Gratuito", "Rua Dr. Vila Nova, 245", "Vila Buarque", "Centro", -23.5469, -46.6486, "Metrô Higienópolis-Mackenzie / República", "Terça a domingo (confira horários das atividades)", "Práticas corporais, esportes, cultura e convivência", "Atividades livres e espaços de convivência conforme agenda.", "https://maps.google.com/?q=-23.5469,-46.6486", False),
    (311, "Bom Prato — Unidade 25 de Março", "Alimentação", "Preço Popular", "Rua 25 de Março, 166", "Centro", "Centro", -23.5435, -46.6315, "Metrô São Bento / Luz", "Horários por refeição conforme operação", "Refeições a preço popular na região central", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.5435,-46.6315", True),
    (312, "Mercado Municipal de São Paulo (Mercadão)", "Alimentação", "Preço Normal", "Rua da Cantareira, 306", "Centro Histórico", "Centro", -23.5419, -46.6292, "Metrô São Bento / Luz", "Seg a Sáb e Dom/feriados (consulte horários)", "Lanches, restaurantes e boxes de gastronomia", "Entrada gratuita para passeio; consumo pago no local.", "https://maps.google.com/?q=-23.5419,-46.6292", True),

    # --- ZONA SUL (VILA MARIANA / IBIRAPUERA / IPIRANGA / SANTO AMARO / INTERLAGOS / CAMPO LIMPO) ---
    (401, "Parque Ibirapuera", "Parques", "Evento Gratuito", "Av. Pedro Álvares Cabral, s/n", "Vila Mariana", "Sul", -23.5874, -46.6576, "Metrô Paraíso / AACD-Servidor", "Diariamente (verifique horários por portão)", "Caminhada, corrida, bicicleta e eventos abertos", "Entrada gratuita todos os dias nas áreas abertas.", "https://maps.google.com/?q=-23.5874,-46.6576", True),
    (402, "Parque Severo Gomes", "Parques", "Evento Gratuito", "Rua Pires de Oliveira, 356", "Granja Julieta / Santo Amaro", "Sul", -23.6353, -46.7069, "Estação Granja Julieta (CPTM)", "Diariamente (consulte horários vigentes)", "Caminhada, áreas verdes, convivência e lazer", "Entrada gratuita nas áreas abertas.", "https://maps.google.com/?q=-23.6353,-46.7069", False),
    (403, "Sesc Interlagos", "Parques", "Evento Gratuito", "Av. Manuel Alves Soares, 1100", "Parque Colonial / Interlagos", "Sul", -23.7042, -46.6978, "Estação Jurubatuba / Grajaú + ônibus", "Quarta a domingo e feriados (consulte horários vigentes)", "Áreas verdes, trilhas, lazer ao ar livre, esportes e convivência", "Entrada gratuita nas áreas verdes e espaços abertos da unidade.", "https://maps.google.com/?q=-23.7042,-46.6978", True),
    (404, "Centro Cultural São Paulo (CCSP) — Salas de Teatro", "Teatro", "Evento Gratuito", "Rua Vergueiro, 1000", "Paraíso / Vila Mariana", "Sul", -23.5714, -46.6392, "Metrô Vergueiro", "Terça a domingo (conforme sala e espetáculo)", "Espetáculos teatrais, dança e música", "Peças com retirada gratuita de ingressos.", "https://maps.google.com/?q=-23.5714,-46.6392", True),
    (405, "Sesc Ipiranga", "Teatro", "Evento Gratuito", "Rua Bom Pastor, 822", "Ipiranga", "Sul", -23.5919, -46.6064, "Metrô Sacomã / Alto do Ipiranga", "Terça a domingo (conforme programação)", "Teatro, música, dança, oficinas e convivência", "Programação cultural gratuita ou popular conforme agenda.", "https://maps.google.com/?q=-23.5919,-46.6064", True),
    (406, "Sesc Santo Amaro", "Teatro", "Evento Gratuito", "Rua Amador Bueno, 505", "Santo Amaro", "Sul", -23.6531, -46.7058, "Estação Santo Amaro (Metrô/CPTM)", "Terça a domingo (conforme programação)", "Teatro, música, dança, oficinas e cultura", "Programação cultural gratuita ou popular conforme agenda.", "https://maps.google.com/?q=-23.6531,-46.7058", False),
    (407, "Spcine — Sala Paulo Emílio (CCSP)", "Cinema", "Evento Gratuito", "Rua Vergueiro, 1000", "Paraíso / Vila Mariana", "Sul", -23.5714, -46.6392, "Metrô Vergueiro", "Terça a domingo (sessões CCSP/Spcine)", "Sessões de cinema, retrospectivas e documentários", "Sessões gratuitas mediante retirada de ingresso.", "https://maps.google.com/?q=-23.5714,-46.6392", False),
    (408, "Sesc Vila Mariana", "Exercício", "Evento Gratuito", "Rua Pelotas, 141", "Vila Mariana", "Sul", -23.5822, -46.6406, "Metrô Ana Rosa / Vila Mariana", "Terça a domingo (confira horários das atividades)", "Práticas corporais, esportes, recreação e lazer", "Atividades livres e áreas de convivência conforme agenda.", "https://maps.google.com/?q=-23.5822,-46.6406", True),
    (409, "Sesc Campo Limpo", "Exercício", "Evento Gratuito", "Rua Nossa Senhora do Bom Conselho, 120", "Campo Limpo", "Sul", -23.6278, -46.7647, "Metrô Campo Limpo", "Terça a domingo (confira horários das atividades)", "Práticas corporais, esportes, cultura e lazer comunitário", "Atividades livres e espaços de convivência conforme agenda.", "https://maps.google.com/?q=-23.6278,-46.7647", False),
    (410, "Bom Prato — Unidade Santo Amaro", "Alimentação", "Preço Popular", "Rua Padre José de Anchieta, 211", "Santo Amaro", "Sul", -23.6533, -46.7075, "Estação Santo Amaro (Metrô/CPTM)", "Segunda a sexta (confira horários por refeição)", "Refeições completas a preço popular", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.6533,-46.7075", False),

    # --- ZONA OESTE (PINHEIROS / POMPEIA / CERQUEIRA CÉSAR / BUTANTÃ / LAPA) ---
    (501, "Parque Villa-Lobos", "Parques", "Evento Gratuito", "Av. Prof. Fonseca Rodrigues, 2001", "Alto de Pinheiros", "Oeste", -23.5466, -46.7219, "Estação Villa-Lobos–Jaguaré (CPTM)", "Diariamente (consulte horários vigentes)", "Caminhada, corrida, bicicleta, gramados e lazer", "Entrada gratuita todos os dias.", "https://maps.google.com/?q=-23.5466,-46.7219", True),
    (502, "Sesc Pinheiros", "Teatro", "Evento Gratuito", "Rua Paes Leme, 195", "Pinheiros", "Oeste", -23.5672, -46.7014, "Metrô / CPTM Pinheiros", "Terça a domingo (conforme programação)", "Teatro, shows, dança, exposições e práticas corporais", "Espaços abertos e programação gratuita ou popular conforme agenda.", "https://maps.google.com/?q=-23.5672,-46.7014", True),
    (503, "Sesc Pompeia", "Teatro", "Evento Gratuito", "Rua Clélia, 93", "Água Branca / Pompeia", "Oeste", -23.5264, -46.6789, "Estação Água Branca (CPTM) / Barra Funda", "Terça a domingo (conforme programação)", "Teatro, shows, dança, exposições, esportes e convivência", "Espaços de convivência e programação gratuita ou popular conforme agenda.", "https://maps.google.com/?q=-23.5264,-46.6789", True),
    (504, "CineSesc", "Cinema", "Preço Popular", "Rua Augusta, 2075", "Cerqueira César / Pinheiros", "Oeste", -23.5625, -46.6667, "Metrô Paulista / Consolação", "Terça a domingo (consulte grade de sessões)", "Cinema autoral, festivais e mostras internacionais", "Ingressos a preço popular para credenciados e público geral.", "https://maps.google.com/?q=-23.5625,-46.6667", True),
    (505, "Spcine — CEU Butantã", "Cinema", "Evento Gratuito", "Av. Eng. Heitor Antônio Eiras Garcia, 1870", "Jardim Esmeralda / Butantã", "Oeste", -23.5742, -46.7361, "Metrô Butantã + ônibus", "Sessões conforme programação Circuito Spcine", "Mostras de cinema, longas e curtas", "Exibições gratuitas de cinema no CEU.", "https://maps.google.com/?q=-23.5742,-46.7361", False),
    (506, "Parque Villa-Lobos (Pista de Caminhada e Corrida)", "Exercício", "Evento Gratuito", "Av. Prof. Fonseca Rodrigues, 2001", "Alto de Pinheiros", "Oeste", -23.5466, -46.7219, "Estação Villa-Lobos–Jaguaré (CPTM)", "Diariamente (consulte horários vigentes)", "Caminhada, corrida, alongamento e aparelhos ao ar livre", "Pistas e aparelhos de ginástica gratuitos.", "https://maps.google.com/?q=-23.5466,-46.7219", True),
    (507, "Bom Prato — Unidade Lapa", "Alimentação", "Preço Popular", "Rua Guaicurus, 1241", "Lapa", "Oeste", -23.5247, -46.7019, "Estação Lapa (CPTM)", "Segunda a sexta (confira horários por refeição)", "Refeições completas a preço popular", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.5247,-46.7019", False),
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
    df_base = pd.DataFrame(REGISTROS_INICIAIS, columns=COLUNAS_ATRACOES)
    csv_path = Path("data/seed_atracoes.csv")
    if csv_path.exists():
        df_csv = pd.read_csv(csv_path)
        df = pd.concat([df_base, df_csv], ignore_index=True)
    else:
        df = df_base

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
      html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #FFFFFF !important;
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
        st.markdown(f"#### 📌 {tema}")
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
