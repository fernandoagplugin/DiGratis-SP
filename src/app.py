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
        "<g transform='translate(42, 168)'>",
        "<g class='icon-anim b1'>",
        "<circle class='bubble-circle' cx='0' cy='0' r='23' />",
        "<path class='icon-line' d='M -8 -9 V -2 C -8 1 -4 1 -4 -2 V -9 M -6 -9 V 10' />",
        "<path class='icon-line' d='M 6 10 V -9 C 10 -9 10 0 6 1' />",
        "</g>",
        "</g>",
        "<g transform='translate(106, 68)'>",
        "<g class='icon-anim b2'>",
        "<circle class='bubble-circle' cx='0' cy='0' r='23' />",
        "<path class='icon-line' d='M 0 -11 C -7 -11 -10 -6 -8 -1 C -12 2 -10 7 -4 7 H 4 C 10 7 12 2 8 -1 C 10 -6 7 -11 0 -11 Z' />",
        "<path class='icon-line' d='M 0 7 V 12 M -4 12 H 4' />",
        "</g>",
        "</g>",
        "<g transform='translate(189, 32)'>",
        "<g class='icon-anim b3'>",
        "<circle class='bubble-circle' cx='0' cy='0' r='23' />",
        "<path class='icon-line' d='M -9 -9 C -3 -11 3 -11 9 -9 V 1 C 9 8 0 12 0 12 C 0 12 -9 8 -9 1 Z' />",
        "<path class='icon-line' d='M -4.5 -3 Q -3 -5.5 -1.5 -3 M 1.5 -3 Q 3 -5.5 4.5 -3' />",
        "<path class='icon-line' d='M -4 3 Q 0 7 4 3' />",
        "</g>",
        "</g>",
        "<g transform='translate(274, 68)'>",
        "<g class='icon-anim b4'>",
        "<circle class='bubble-circle' cx='0' cy='0' r='23' />",
        "<rect class='icon-line' x='-10' y='-7' width='20' height='16' rx='2' />",
        "<line class='icon-line' x1='-10' y1='-2' x2='10' y2='-2' />",
        "<line class='icon-line' x1='-5' y1='-7' x2='-2' y2='-2' />",
        "<line class='icon-line' x1='2' y1='-7' x2='5' y2='-2' />",
        "</g>",
        "</g>",
        "<g transform='translate(342, 144)'>",
        "<g class='icon-anim b5'>",
        "<circle class='bubble-circle' cx='0' cy='0' r='23' />",
        "<line class='icon-line' x1='-7' y1='0' x2='7' y2='0' />",
        "<rect class='icon-line' x='-10' y='-6' width='3.5' height='12' rx='1' />",
        "<line class='icon-line' x1='-13' y1='-3.5' x2='-13' y2='3.5' />",
        "<rect class='icon-line' x='6.5' y='-6' width='3.5' height='12' rx='1' />",
        "<line class='icon-line' x1='13' y1='-3.5' x2='13' y2='3.5' />",
        "</g>",
        "</g>",
        "<path class='hand-outline' d='",
        "M 142 386 ",
        "C 142 356, 136 330, 120 310 ",
        "C 102 288, 76 266, 54 242 ",
        "C 43 230, 46 212, 59 208 ",
        "C 71 204, 83 212, 96 225 ",
        "L 124 252 ",
        "L 106 132 ",
        "C 104 116, 124 112, 128 128 ",
        "L 154 232 ",
        "L 176 96 ",
        "C 179 80, 200 80, 202 96 ",
        "L 204 232 ",
        "L 246 124 ",
        "C 251 109, 270 114, 266 130 ",
        "L 234 244 ",
        "L 296 184 ",
        "C 308 173, 323 185, 313 199 ",
        "L 256 276 ",
        "C 242 298, 236 336, 238 386 ",
        "C 206 392, 174 392, 142 386 Z",
        "' />",
        "</svg>",
        "<div class='brand-title'>DiGratis <span>SP</span></div>",
        "<div class='brand-sub'>Cultura, lazer e esporte ao seu alcance</div>",
        "</div>",
        "</body>",
        "</html>",
    ]
    components.html("\n".join(linhas_html), height=560)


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
        margin-bottom: 12px;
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
    lat_user, lon_user = REFERENCIAS_SP[ref_escolhida]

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
    st.session_state.ref_nome = ref_escolhida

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

else:
    lat_user, lon_user = st.session_state.get("coords_usuario", (-23.5505, -46.6333))
    ref_nome = st.session_state.get("ref_nome", "Todas as regiões")

    titulo_regiao = "Todas as regiões de SP" if ref_nome == "Todas as regiões" else f"Perto de {ref_nome}"
    st.markdown(f"### 3. {titulo_regiao}")
    st.caption(f"Faixas: {', '.join(st.session_state.precos_selecionados)}")

    filtrado = df_atracoes[df_atracoes["faixa_preco"].isin(st.session_state.precos_selecionados)].copy()

    if "Zona Norte" in ref_nome:
        filtrado_zona = filtrado[filtrado["zona"] == "Norte"]
        if not filtrado_zona.empty:
            filtrado = filtrado_zona.copy()
    elif "Zona Leste" in ref_nome:
        filtrado_zona = filtrado[filtrado["zona"] == "Leste"]
        if not filtrado_zona.empty:
            filtrado = filtrado_zona.copy()
    elif "Zona Oeste" in ref_nome:
        filtrado_zona = filtrado[filtrado["zona"] == "Oeste"]
        if not filtrado_zona.empty:
            filtrado = filtrado_zona.copy()
    elif "Zona Sul" in ref_nome or "Ibirapuera" in ref_nome:
        filtrado_zona = filtrado[filtrado["zona"] == "Sul"]
        if not filtrado_zona.empty:
            filtrado = filtrado_zona.copy()
    elif "Centro" in ref_nome:
        filtrado_zona = filtrado[filtrado["zona"] == "Centro"]
        if not filtrado_zona.empty:
            filtrado = filtrado_zona.copy()

    filtrado["distancia_km"] = filtrado.apply(
        lambda r: haversine_km(lat_user, lon_user, r["latitude"], r["longitude"]),
        axis=1,
    )

    for tema in st.session_state.temas_selecionados:
        st.markdown(f"#### 📌 {tema}")
        df_tema = filtrado[filtrado["tema"] == tema].sort_values("distancia_km", ascending=True)

        if df_tema.empty:
            st.info(f"Nenhuma opção de **{tema}** encontrada para esse filtro.")
            continue

        for _, row in df_tema.iterrows():
            badge_cls = "badge-gratis" if row["faixa_preco"] == "Evento Gratuito" else "badge-pago"
            st.markdown(
                f"""
                <div class="card-atracao">
                  <span class="{badge_cls}">{row['faixa_preco']}</span>
                  <div style="font-size:1.05rem;font-weight:800;margin-top:6px;">{row['nome']}</div>
                  <div style="font-size:0.86rem;color:#374151;margin-top:2px;">
                    📍 {row['bairro']} ({row['zona']}) • <b>{row['distancia_km']:.1f} km</b> de distância
                  </div>
                  <div style="font-size:0.84rem;color:#4B5563;margin-top:4px;">
                    🚇 {row['transporte_proximo']}
                  </div>
                  <div style="font-size:0.84rem;color:#14532D;margin-top:6px;">
                    ℹ️ {row['detalhes_gratuidade']}
                  </div>
                  <div style="margin-top:8px;">
                    <a href="{row['link_mapa']}" target="_blank" style="color:#15803D;font-weight:700;text-decoration:none;">
                      Abrir no Google Maps →
                    </a>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if st.button("🔄 Nova Busca", use_container_width=True):
        st.session_state.tela = "precos"
        st.rerun()
