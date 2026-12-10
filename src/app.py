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
    "Santana / Cachoeirinha / Zona Norte": (-23.4850, -46.6450, "Norte"),
    "Tatuapé / Zona Leste": (-23.5403, -46.5762, "Leste"),
    "Pinheiros / Zona Oeste": (-23.5666, -46.6914, "Oeste"),
    "Santo Amaro / Zona Sul": (-23.6549, -46.7096, "Sul"),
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
    # PARQUES
    (2, "Horto Florestal (Parque Estadual Alberto Löfgren)", "Parques", "Evento Gratuito", "Rua do Horto, 931", "Horto Florestal", "Norte", -23.4578, -46.6332, "Metrô Tucuruvi + ônibus", "Diariamente (consulte horários vigentes)", "Caminhada, trilhas, áreas verdes e lazer ao ar livre", "Entrada gratuita no parque; Núcleo Pedra Grande cobrado à parte.", "https://maps.google.com/?q=-23.4578,-46.6332", True),
    (11, "Parque da Juventude", "Parques", "Evento Gratuito", "Av. Cruzeiro do Sul, 2630", "Santana / Carandiru", "Norte", -23.5050, -46.6258, "Metrô Carandiru", "Diariamente (sujeito a horários por setor)", "Áreas verdes, trilhas, quadras esportivas e convivência", "Acesso livre às áreas verdes, trilhas e quadras abertas.", "https://maps.google.com/?q=-23.5050,-46.6258", True),
    (20, "Parque Rodrigo de Gásperi (Vila Guilherme)", "Parques", "Evento Gratuito", "Av. Guilherme Cotching, 1320", "Vila Guilherme", "Norte", -23.5169, -46.6056, "Metrô Carandiru / Portuguesa-Tietê + ônibus", "Diariamente (verifique horários vigentes)", "Caminhada, áreas de convivência e gramados", "Entrada gratuita com áreas de convivência e lazer.", "https://maps.google.com/?q=-23.5169,-46.6056", False),
    (12, "Núcleo Pedra Grande — Parque Estadual da Cantareira", "Parques", "Preço Normal", "Rua do Horto, 1799", "Horto Florestal", "Norte", -23.4486, -46.6339, "Metrô Tucuruvi + ônibus até o Horto", "Dias e horários definidos pelo parque", "Trilhas na mata atlântica e mirante Pedra Grande", "Acesso pago (consulte tarifa vigente e regras de isenção).", "https://maps.google.com/?q=-23.4486,-46.6339", True),
    (17, "Núcleo Águas Claras — Parque Estadual da Cantareira", "Parques", "Preço Popular", "Av. Coronel Sezefredo Fagundes, 19100", "Tremembé / Águas Claras", "Norte", -23.3842, -46.5978, "Terminal Tucuruvi + ônibus Águas Claras", "Dias e horários específicos do núcleo", "Trilhas em área de preservação e caminhada", "Unidade da Cantareira; confira ingresso e agendamento.", "https://maps.google.com/?q=-23.3842,-46.5978", False),
    (18, "Núcleo Engordador — Parque Estadual da Cantareira", "Parques", "Preço Popular", "Rua Coronel Gustavo Santiago, 385", "Jaçanã / Engordador", "Norte", -23.4508, -46.5847, "Terminal Tucuruvi / Parada Inglesa + ônibus", "Dias e horários específicos do núcleo", "Trilhas monitoradas e caminhada na serra", "Unidade da Cantareira; confira ingresso e agendamento.", "https://maps.google.com/?q=-23.4508,-46.5847", False),
    (19, "Núcleo Cabuçu — Parque Estadual da Cantareira", "Parques", "Preço Popular", "Av. Pedro de Souza Lopes, 7903", "Jardim Cabuçu", "Norte", -23.4125, -46.5889, "Metrô Tucuruvi + ônibus linha Cabuçu", "Dias e horários específicos do núcleo", "Trilhas, áreas arborizadas e passeios ao ar livre", "Unidade da Cantareira; confira ingresso e agendamento.", "https://maps.google.com/?q=-23.4125,-46.5889", False),
    (1, "Parque Ibirapuera", "Parques", "Evento Gratuito", "Av. Pedro Álvares Cabral, s/n", "Vila Mariana", "Sul", -23.5874, -46.6576, "Metrô Paraíso / AACD-Servidor", "Diariamente (verifique horários por portão)", "Caminhada, corrida, bicicleta e eventos abertos", "Entrada gratuita todos os dias nas áreas abertas.", "https://maps.google.com/?q=-23.5874,-46.6576", True),
    (13, "Parque Ecológico do Tietê — Engenho Goulart", "Parques", "Evento Gratuito", "Rod. Parque, 8055", "Engenho Goulart", "Leste", -23.4958, -46.5178, "Estação Engenho Goulart (CPTM)", "Diariamente (consulte horários vigentes)", "Áreas de lazer, gramados, trilhas e piquenique", "Acesso gratuito às áreas de lazer e trilhas.", "https://maps.google.com/?q=-23.4958,-46.5178", False),
    # TEATRO (FÁBRICAS DE CULTURA + CEUS + CENTROS CULTURAIS)
    (34, "Fábrica de Cultura Vila Nova Cachoeirinha", "Teatro", "Evento Gratuito", "Rua Franklin do Amaral, 1575", "Vila Nova Cachoeirinha", "Norte", -23.4658, -46.6664, "Terminal Cachoeirinha / Metrô Santana + ônibus", "Ter/Qua 9h–21h; Qui/Sex 9h–19h; Sáb 10h–17h; Dom 12h–17h (fecha seg)", "Teatro, dança, música, shows, ateliês e biblioteca", "Acesso e programação culturais gratuitos; consulte vagas e agenda.", "https://maps.google.com/?q=-23.4658,-46.6664", True),
    (35, "Fábrica de Cultura Brasilândia", "Teatro", "Evento Gratuito", "Av. General Penha Brasil, 2508", "Brasilândia", "Norte", -23.4572, -46.6939, "Metrô Santana / Lapa + ônibus Brasilândia", "Ter a Sex 9h–19h; Sáb 9h–17h (fecha dom e seg)", "Apresentações culturais, teatro, dança, música e biblioteca", "Programação cultural e cursos gratuitos conforme agenda.", "https://maps.google.com/?q=-23.4572,-46.6939", True),
    (36, "Fábrica de Cultura Brasilândia — Núcleo Taipas", "Teatro", "Evento Gratuito", "Rua Joaquim Pimentel, 200", "Brasilândia / Taipas", "Norte", -23.4425, -46.7186, "Ônibus linhas Taipas / Brasilândia", "Ter a Sex 9h–19h; Sáb 9h–17h (fecha dom e seg)", "Oficinas culturais, vivências artísticas e teatro", "Atividades gratuitas abertas à comunidade conforme programação.", "https://maps.google.com/?q=-23.4425,-46.7186", True),
    (21, "Centro Cultural da Juventude (CCJ) — Teatro", "Teatro", "Evento Gratuito", "Av. Deputado Emílio Carlos, 3641", "Vila Nova Cachoeirinha", "Norte", -23.4792, -46.6667, "Metrô Jardim São Paulo + ônibus", "Terça a domingo (consulte horários das sessões)", "Peças teatrais, saraus e apresentações cênicas", "Programação cultural e apresentações teatrais gratuitas.", "https://maps.google.com/?q=-23.4792,-46.6667", False),
    (24, "CEU Jaçanã — Teatro e Atividades Culturais", "Teatro", "Evento Gratuito", "Rua Francisca Espósito Tonetti, 105", "Jaçanã", "Norte", -23.4656, -46.5889, "Terminal Tucuruvi + ônibus linha Jaçanã", "Segunda a segunda (conforme programação SME)", "Teatro, dança, música e oficinas culturais", "Atividades culturais abertas conforme programação da SME.", "https://maps.google.com/?q=-23.4656,-46.5889", True),
    (25, "CEU Tremembé — Teatro e Cultura", "Teatro", "Evento Gratuito", "Rua Mário de Souza, 117", "Tremembé", "Norte", -23.4461, -46.6056, "Metrô Tucuruvi + ônibus linha Tremembé", "Segunda a segunda (conforme programação SME)", "Teatro, shows, contação de histórias e cultura", "Programação cultural gratuita conforme agenda da unidade.", "https://maps.google.com/?q=-23.4461,-46.6056", False),
    (37, "Centro Cultural Banco do Brasil (CCBB SP) — Teatro e Exposições", "Teatro", "Evento Gratuito", "Rua Álvares Penteado, 112", "Centro Histórico", "Centro", -23.5475, -46.6347, "Metrô São Bento / Sé", "Seg e Qua a Dom, 9h às 20h (fecha terça)", "Peças teatrais, exposições de arte, música e cinema", "Programação geralmente gratuita (sujeita a retirada de ingresso).", "https://maps.google.com/?q=-23.5475,-46.6347", True),
    (26, "Fábrica de Cultura Parque Belém", "Teatro", "Evento Gratuito", "Av. Celso Garcia, 2231", "Belenzinho", "Leste", -23.5389, -46.5972, "Metrô Belém", "Conforme grade de cursos e eventos oficiais", "Teatro, música, dança, mostras e oficinas", "Oficinas e apresentações gratuitas conforme agenda.", "https://maps.google.com/?q=-23.5389,-46.5972", True),
    (27, "Fábrica de Cultura Vila Curuçá", "Teatro", "Evento Gratuito", "Rua Pedra Dourada, 65", "Jardim Robru", "Leste", -23.5047, -46.4253, "Estação Jardim Romano / Itaim Paulista + ônibus", "Conforme programação cultural da unidade", "Teatro, dança, apresentações e biblioteca", "Apresentações e atividades culturais gratuitas.", "https://maps.google.com/?q=-23.5047,-46.4253", False),
    (28, "Fábrica de Cultura Sapopemba", "Teatro", "Evento Gratuito", "Rua Augustin Luberti, 300", "Fazenda da Juta", "Leste", -23.6119, -46.5044, "Monotrilho Vila União / Sapopemba + ônibus", "Conforme agenda de eventos da unidade", "Teatro, dança, mostras culturais e exposições", "Programação cultural e mostras gratuitas.", "https://maps.google.com/?q=-23.6119,-46.5044", False),
    (29, "Fábrica de Cultura Itaim Paulista", "Teatro", "Evento Gratuito", "Rua Estudantes da China, 500", "Itaim Paulista", "Leste", -23.5011, -46.3986, "Estação Itaim Paulista (CPTM) + ônibus", "Conforme grade de eventos da unidade", "Teatro, dança, mostras artísticas e música", "Atividades culturais e apresentações gratuitas.", "https://maps.google.com/?q=-23.5011,-46.3986", False),
    (30, "Fábrica de Cultura Cidade Tiradentes", "Teatro", "Evento Gratuito", "Rua Henriqueta Noguez Brieba, 281", "Conj. Hab. Fazenda do Carmo", "Leste", -23.5958, -46.4053, "Terminal Cidade Tiradentes / Itaquera + ônibus", "Conforme programação cultural da unidade", "Teatro, dança, apresentações cênicas e oficinas", "Apresentações e atividades gratuitas conforme agenda.", "https://maps.google.com/?q=-23.5958,-46.4053", False),
    (3, "Centro Cultural São Paulo (CCSP) — Salas de Teatro", "Teatro", "Evento Gratuito", "Rua Vergueiro, 1000", "Paraíso", "Sul", -23.5714, -46.6392, "Metrô Vergueiro", "Terça a domingo (conforme sala e espetáculo)", "Espetáculos teatrais, dança e música", "Peças com retirada gratuita de ingressos.", "https://maps.google.com/?q=-23.5714,-46.6392", True),
    (4, "Theatro Municipal de São Paulo", "Teatro", "Preço Popular", "Praça Ramos de Azevedo, s/n", "República", "Centro", -23.5453, -46.6386, "Metrô Anhangabaú / República", "Conforme programação de espetáculos e visitas", "Ópera, concertos, dança e visitas guiadas", "Apresentações abertas e ingressos populares.", "https://maps.google.com/?q=-23.5453,-46.6386", True),
    (14, "Teatro Flávio Império", "Teatro", "Evento Gratuito", "Rua Prof. Alves Pedroso, 600", "Cangaíba", "Leste", -23.5042, -46.5356, "Estação USP Leste / Ônibus da região", "Conforme agenda de apresentações", "Teatro, música, cultura popular e dança", "Programação teatral gratuita ou acessível.", "https://maps.google.com/?q=-23.5042,-46.5356", False),
    # CINEMA
    (38, "Centro Cultural Banco do Brasil (CCBB SP) — Cinema", "Cinema", "Evento Gratuito", "Rua Álvares Penteado, 112", "Centro Histórico", "Centro", -23.5475, -46.6347, "Metrô São Bento / Sé", "Seg e Qua a Dom, 9h às 20h (fecha terça)", "Mostras de cinema, retrospectivas e debates", "Programação de cinema geralmente gratuita (retirada de ingresso).", "https://maps.google.com/?q=-23.5475,-46.6347", True),
    (22, "Spcine — CEU Jaçanã", "Cinema", "Evento Gratuito", "Rua Francisca Espósito Tonetti, 105", "Jaçanã", "Norte", -23.4656, -46.5889, "Terminal Tucuruvi + ônibus linha Jaçanã", "Sessões conforme programação Circuito Spcine", "Exibições de cinema nacional, animações e mostras", "Exibições gratuitas de cinema no CEU.", "https://maps.google.com/?q=-23.4656,-46.5889", True),
    (31, "CEU Parque Novo Mundo — Cinema e Audiovisual", "Cinema", "Evento Gratuito", "Av. Félix Guisard, 550", "Parque Novo Mundo", "Norte", -23.5047, -46.5728, "Metrô Tucuruvi / Portuguesa-Tietê + ônibus", "Segunda a segunda (consulte horários de sessões)", "Exibições audiovisuais, cinema e cineclubes", "Sessões e atividades culturais gratuitas.", "https://maps.google.com/?q=-23.5047,-46.5728", False),
    (15, "Spcine — CEU Butantã", "Cinema", "Evento Gratuito", "Av. Eng. Heitor Antônio Eiras Garcia, 1870", "Jardim Esmeralda", "Oeste", -23.5742, -46.7361, "Metrô Butantã + ônibus", "Sessões conforme programação Circuito Spcine", "Mostras de cinema, longas e curtas", "Exibições gratuitas de cinema no CEU.", "https://maps.google.com/?q=-23.5742,-46.7361", False),
    (5, "CineSesc", "Cinema", "Preço Popular", "Rua Augusta, 2075", "Cerqueira César", "Oeste", -23.5625, -46.6667, "Metrô Paulista / Consolação", "Terça a domingo (consulte grade de sessões)", "Cinema autoral, festivais e mostras internacionais", "Ingressos a preço popular para credenciados e público geral.", "https://maps.google.com/?q=-23.5625,-46.6667", True),
    (6, "Spcine — Sala Paulo Emílio (CCSP)", "Cinema", "Evento Gratuito", "Rua Vergueiro, 1000", "Paraíso", "Sul", -23.5714, -46.6392, "Metrô Vergueiro", "Terça a domingo (sessões CCSP/Spcine)", "Sessões de cinema, retrospectivas e documentários", "Sessões gratuitas mediante retirada de ingresso.", "https://maps.google.com/?q=-23.5714,-46.6392", False),
    # EXERCÍCIO
    (7, "Sesc Santana", "Exercício", "Evento Gratuito", "Av. Luiz Dumont Villares, 579", "Santana", "Norte", -23.5056, -46.6283, "Metrô Santana", "Terça a domingo (confira horários de abertura)", "Práticas corporais, alongamento, recreação e esportes", "Áreas de convivência e atividades físicas livres.", "https://maps.google.com/?q=-23.5056,-46.6283", True),
    (32, "CEU Jaçanã — Esportes e Pista/Quadras", "Exercício", "Evento Gratuito", "Rua Francisca Espósito Tonetti, 105", "Jaçanã", "Norte", -23.4656, -46.5889, "Terminal Tucuruvi + ônibus linha Jaçanã", "Segunda a segunda (horários por modalidade)", "Quadras, caminhada, condicionamento físico e piscina", "Práticas esportivas gratuitas; verifique inscrições e piscina.", "https://maps.google.com/?q=-23.4656,-46.5889", True),
    (33, "CEU Tremembé — Esportes e Lazer", "Exercício", "Evento Gratuito", "Rua Mário de Souza, 117", "Tremembé", "Norte", -23.4461, -46.6056, "Metrô Tucuruvi + ônibus linha Tremembé", "Segunda a segunda (horários por modalidade)", "Modalidades coletivas, ginástica e caminhada", "Modalidades esportivas e espaços comunitários gratuitos.", "https://maps.google.com/?q=-23.4461,-46.6056", False),
    (8, "Parque Villa-Lobos (Caminhada e Corrida)", "Exercício", "Evento Gratuito", "Av. Prof. Fonseca Rodrigues, 2001", "Alto de Pinheiros", "Oeste", -23.5466, -46.7219, "Estação Villa-Lobos–Jaguaré (CPTM)", "Diariamente (consulte horários vigentes)", "Caminhada, corrida, alongamento e aparelhos ao ar livre", "Pistas e aparelhos de ginástica gratuitos.", "https://maps.google.com/?q=-23.5466,-46.7219", True),
    # ALIMENTAÇÃO
    (10, "Bom Prato — Unidade Santana", "Alimentação", "Preço Popular", "Rua Dr. César, 1280", "Santana", "Norte", -23.4979, -46.6264, "Metrô Santana", "Segunda a sexta (confira horários por refeição)", "Refeições completas (café da manhã e almoço)", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.4979,-46.6264", True),
    (23, "Bom Prato — Unidade Tucuruvi", "Alimentação", "Preço Popular", "Av. Antônio Maria Laet, 100", "Tucuruvi", "Norte", -23.4797, -46.6033, "Metrô Tucuruvi", "Horários por refeição conforme operação", "Refeições a preço popular para o público geral", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.4797,-46.6033", False),
    (16, "Bom Prato — Unidade 25 de Março", "Alimentação", "Preço Popular", "Rua 25 de Março, 166", "Centro", "Centro", -23.5435, -46.6315, "Metrô São Bento / Luz", "Horários por refeição conforme operação", "Refeições a preço popular na região central", "Refeições a custo popular (R$ 1 no almoço).", "https://maps.google.com/?q=-23.5435,-46.6315", True),
    (9, "Mercado Municipal de São Paulo (Mercadão)", "Alimentação", "Preço Normal", "Rua da Cantareira, 306", "Centro Histórico", "Centro", -23.5419, -46.6292, "Metrô São Bento / Luz", "Seg a Sáb e Dom/feriados (consulte horários)", "Lanches, restaurantes e boxes de gastronomia", "Entrada gratuita para passeio; consumo pago no local.", "https://maps.google.com/?q=-23.5419,-46.6292", True),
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
                prox_km = haversine_km(
                    float(lat),
                    float(lon),
                    float(base_item["latitude"]),
                    float(base_item["longitude"]),
                )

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
        "transporte_proximo
