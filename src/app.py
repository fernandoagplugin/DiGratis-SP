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


def render_tela_abertura():
    html_code = """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
      <meta charset="UTF-8" />
      <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;800&display=swap" rel="stylesheet">
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        html, body {
          width: 100%;
          height: 100%;
          background-color: #FFFFFF;
          font-family: 'Plus Jakarta Sans', sans-serif;
          color: #14532D;
          display: flex;
          align-items: center;
          justify-content: center;
          overflow: hidden;
        }
        .splash-screen {
          width: 100vw;
          height: 100vh;
          background: #FFFFFF;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          gap: 10px;
          padding: 24px;
        }
        svg {
          width: min(320px, 78vw);
          height: auto;
          overflow: visible;
        }
        .stroke-hand {
          fill: none;
          stroke: #16A34A;
          stroke-width: 3.4;
          stroke-linecap: round;
          stroke-linejoin: round;
        }
        .stroke-icon {
          fill: none;
          stroke: #15803D;
          stroke-width: 2.6;
          stroke-linecap: round;
          stroke-linejoin: round;
        }
        .hand-draw {
          stroke-dasharray: 1100;
          stroke-dashoffset: 1100;
          animation: drawHand 1.6s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        }
        @keyframes drawHand {
          to { stroke-dashoffset: 0; }
        }
        .icon-pop {
          opacity: 0;
          animation: popIn 0.55s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
        }
        .ic-1 { animation-delay: 1.15s; }
        .ic-2 { animation-delay: 1.35s; }
        .ic-3 { animation-delay: 1.55s; }
        .ic-4 { animation-delay: 1.75s; }
        .ic-5 { animation-delay: 1.95s; }
        @keyframes popIn {
          0% {
            opacity: 0;
            transform: translateY(10px) scale(0.65);
          }
          100% {
            opacity: 1;
            transform: translateY(0px) scale(1);
          }
        }
        .brand-title {
          font-size: clamp(2rem, 6vw, 2.5rem);
          font-weight: 800;
          letter-spacing: -0.03em;
          color: #15803D;
          opacity: 0;
          animation: fadeTitle 0.7s ease-out 2.1s forwards;
        }
        .brand-title span {
          background-color: #DCFCE7;
          color: #15803D;
          padding: 3px 12px;
          border-radius: 999px;
          font-size: 0.72em;
          margin-left: 6px;
        }
        .brand-sub {
          font-size: clamp(0.95rem, 3vw, 1.1rem);
          font-weight: 600;
          color: #4B5563;
          text-align: center;
          opacity: 0;
          animation: fadeTitle 0.7s ease-out 2.4s forwards;
        }
        @keyframes fadeTitle {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
      </style>
    </head>
    <body>
      <div class="splash-screen">
        <svg viewBox="0 0 360 350" xmlns="http://www.w3.org/2000/svg">
          <!-- 1. POLEGAR: Garfo e Faca (Alimentação) -->
          <g class="icon-pop ic-1" transform="translate(52, 148)">
            <circle cx="0" cy="0" r="21" fill="#F0FDF4" stroke="#BBF7D0" stroke-width="1.5"/>
            <path class="stroke-icon" d="M -8 -9 V -2 C -8 1 -4 1 -4 -2 V -9 M -6 -9 V 10" />
            <path class="stroke-icon" d="M 6 10 V -9 C 10 -9 10 0 6 1" />
          </g>

          <!-- 2. INDICADOR: Árvore (Parques) -->
          <g class="icon-pop ic-2" transform="translate(115, 58)">
            <circle cx="0" cy="0" r="21" fill="#F0FDF4" stroke="#BBF7D0" stroke-width="1.5"/>
            <path class="stroke-icon" d="M 0 -11 C -7 -11 -10 -6 -8 -1 C -12 2 -10 7 -4 7 H 4 C 10 7 12 2 8 -1 C 10 -6 7 -11 0 -11 Z" />
            <path class="stroke-icon" d="M 0 7 V 12 M -4 12 H 4" />
          </g>

          <!-- 3. MÉDIO: Máscara de Teatro -->
          <g class="icon-pop ic-3" transform="translate(180, 38)">
            <circle cx="0" cy="0" r="21" fill="#F0FDF4" stroke="#BBF7D0" stroke-width="1.5"/>
            <path class="stroke-icon" d="M -9 -9 C -3 -11 3 -11 9 -9 V 1 C 9 8 0 12 0 12 C 0 12 -9 8 -9 1 Z" />
            <path class="stroke-icon" d="M -4.5 -3 Q -3 -5.5 -1.5 -3 M 1.5 -3 Q 3 -5.5 4.5 -3" />
            <path class="stroke-icon" d="M -4 3 Q 0 7 4 3" />
          </g>

          <!-- 4. ANELAR: Filme (Cinema) -->
          <g class="icon-pop ic-4" transform="translate(245, 58)">
            <circle cx="0" cy="0" r="21" fill="#F0FDF4" stroke="#BBF7D0" stroke-width="1.5"/>
            <rect class="stroke-icon" x="-10" y="-8" width="20" height="16" rx="2.5" />
            <line class="stroke-icon" x1="-6" y1="-8" x2="-6" y2="8" />
            <line class="stroke-icon" x1="6" y1="-8" x2="6" y2="8" />
            <line class="stroke-icon" x1="-10" y1="-2.5" x2="-6" y2="-2.5" />
            <line class="stroke-icon" x1="-10" y1="3" x2="-6" y2="3" />
            <line class="stroke-icon" x1="6" y1="-2.5" x2="10" y2="-2.5" />
            <line class="stroke-icon" x1="6" y1="3" x2="10" y2="3" />
          </g>

          <!-- 5. MÍNIMO: Halter (Exercício) -->
          <g class="icon-pop ic-5" transform="translate(306, 114)">
            <circle cx="0" cy="0" r="21" fill="#F0FDF4" stroke="#BBF7D0" stroke-width="1.5"/>
            <line class="stroke-icon" x1="-7" y1="0" x2="7" y2="0" />
            <rect class="stroke-icon" x="-10" y="-6" width="3.5" height="12" rx="1" />
            <line class="stroke-icon" x1="-13" y1="-3.5" x2="-13" y2="3.5" />
            <rect class="stroke-icon" x="6.5" y="-6" width="3.5" height="12" rx="1" />
            <line class="stroke-icon" x1="13" y1="-3.5" x2="13" y2="3.5" />
          </g>

          <!-- MÃO ABERTA PROPORCIONAL -->
          <path class="stroke-hand hand-draw" d="
            M 136 322
            C 134 294, 120 272, 92 246
            C 76 231, 62 215, 64 202
            C 66 191, 79 190, 89 199
            L 114 220
            L 111 112
            C 111 98, 129 98, 129 112
            L 133 196
            L 168 92
            C 170 78, 189 78, 189 92
            L 184 196
            L 228 112
            C 231 99, 249 101, 246 115
            L 218 206
            L 276 164
            C 286 156, 300 166, 292 178
            L 234 248
            C 220 268, 214 292, 214 322
          " />
          <path class="stroke-icon hand-draw" d="M 142 248 C 164 236, 192 238, 210 254" />
        </svg>
        <div class="brand-title">DiGratis <span>SP</span></div>
        <div class="brand-sub">Cultura, lazer e esporte ao seu alcance</div>
      </div>
    </body>
    </html>
    """
    components.html(html_code, height=620)


# Estado inicial
if "tela" not in st.session_state:
    st.session_state.tela = "abertura"
if "abertura_iniciada_em" not in st.session_state:
    st.session_state.abertura_iniciada_em = time.monotonic()
if "precos_selecionados" not in st.session_state:
    st.session_state.precos_selecionados = ["Evento Gratuito"]
if "temas_selecionados" not in st.session_state:
    st.session_state.temas_selecionados = ["Parques", "Teatro"]

# TELA 1: Animação dedicada por 5 segundos antes de exibir os campos
if st.session_state.tela == "abertura":
    st.markdown(
        """
        <style>
          header, [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {
            display: none !important;
          }
          .block-container {
            padding-top: 1rem !important;
            padding-bottom: 1rem !important;
            max-width: 100% !important;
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
    restante = 5.0 - decorrido
    if restante > 0:
        time.sleep(restante)
    st.session_state.tela = "precos"
    st.rerun()

# Estilo verde e branco para as telas interativas
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
      html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #FFFFFF;
        color: #14532D;
      }
      .topo-marca {
        font-size: 1.5rem;
        font-weight: 800;
        color: #15803D;
        margin-bottom: 0.25rem;
      }
      .topo-marca span {
        background-color: #DCFCE7;
        color: #15803D;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 1rem;
        margin-left: 4px;
      }
      .stButton > button {
        border-radius: 12px;
        border: 1.5px solid #16A34A;
        font-weight: 700;
        padding: 0.65rem 1rem;
      }
      .card-atracao {
        background: #F8FAF9;
        border: 1px solid #BBF7D0;
        border-left: 5px solid #16A34A;
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 12px;
      }
      .badge-gratis {
        display: inline-block;
        background: #DCFCE7;
        color: #15803D;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
      }
      .badge-pago {
        display: inline-block;
        background: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
      }
    </style>
    <div class="topo-marca">DiGratis <span>SP</span></div>
    """,
    unsafe_allow_html=True,
)

df_atracoes = carregar_atracoes()

# TELA 2: Seleção de faixa de preço (1, 2 ou todos)
if st.session_state.tela == "precos":
    st.markdown("### 1. Escolha uma ou mais opções de valor")
    st.caption("Você pode marcar 1, 2 ou todas as opções abaixo.")

    cols = st.columns(3)
    for idx, faixa in enumerate(FAIXAS_PRECO):
        ativa = faixa in st.session_state.precos_selecionados
        label = f"✅ {faixa}" if ativa else faixa
        if cols[idx].button(label, key=f"btn_preco_{faixa}", use_container_width=True):
            if ativa and len(st.session_state.precos_selecionados) > 1:
                st.session_state.precos_selecionados.remove(faixa)
            elif not ativa:
                st.session_state.precos_selecionados.append(faixa)
            st.rerun()

    st.write("")
    if st.button("Continuar para Temas e Localização ➡️", type="primary", use_container_width=True):
        st.session_state.tela = "temas"
        st.rerun()

# TELA 3: Escolha dos temas na ordem da lista + localização
elif st.session_state.tela == "temas":
    st.markdown("### 2. Selecione os temas e sua localização")
    st.caption("Os resultados serão exibidos na ordem em que os temas aparecem abaixo.")

    ref_escolhida = st.selectbox("Onde você está (ou ponto de referência em SP)?", list(REFERENCIAS_SP.keys()))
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

    if c2.button("Buscar Atrações 🔍", type="primary", use_container_width=True):
        if not selecionados:
            st.warning("Selecione pelo menos um tema para buscar.")
        else:
            st.session_state.tela = "resultados"
            st.rerun()

# TELA 4: Resultados agrupados pela ordem dos temas e ordenados por proximidade
else:
    lat_user, lon_user = st.session_state.get("coords_usuario", (-23.5505, -46.6333))
    ref_nome = st.session_state.get("ref_nome", "Centro / Sé")

    st.markdown(f"### 3. Atrações próximas a **{ref_nome}**")
    st.caption(f"Faixas: {', '.join(st.session_state.precos_selecionados)}")

    filtrado = df_atracoes[df_atracoes["faixa_preco"].isin(st.session_state.precos_selecionados)].copy()
    filtrado["distancia_km"] = filtrado.apply(
        lambda r: haversine_km(lat_user, lon_user, r["latitude"], r["longitude"]),
        axis=1,
    )

    for tema in st.session_state.temas_selecionados:
        st.markdown(f"#### 📌 {tema}")
        df_tema = filtrado[filtrado["tema"] == tema].sort_values("distancia_km", ascending=True)

        if df_tema.empty:
            st.info(f"Nenhuma opção de **{tema}** encontrada para as faixas de preço selecionadas.")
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
