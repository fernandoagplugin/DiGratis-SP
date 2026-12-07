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

# Pontos de referência rápidos em SP (caso o usuário não informe coordenadas manuais)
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
    altura = 250 if compacta else 370
    escala = "0.72" if compacta else "1"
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
          display: flex;
          flex-direction: column;
          align-items: center;
          transform: scale({escala});
          transform-origin: center top;
          gap: 6px;
        }}
        svg {{
          width: 250px;
          height: auto;
          overflow: visible;
        }}
        .stroke-green {{
          fill: none;
          stroke: #16A34A;
          stroke-width: 3.2;
          stroke-linecap: round;
          stroke-linejoin: round;
        }}
        .stroke-thin {{
          fill: none;
          stroke: #16A34A;
          stroke-width: 2.5;
          stroke-linecap: round;
          stroke-linejoin: round;
        }}
        .hand-path {{
          stroke-dasharray: 950;
          stroke-dashoffset: 950;
          animation: drawHand 1.4s cubic-bezier(0.25, 1, 0.5, 1) forwards;
        }}
        @keyframes drawHand {{
          to {{ stroke-dashoffset: 0; }}
        }}
        .finger-icon {{
          opacity: 0;
          transform-box: fill-box;
          transform-origin: center;
          animation: popIcon 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
        }}
        .icon-1 {{ animation-delay: 1.0s; }}
        .icon-2 {{ animation-delay: 1.15s; }}
        .icon-3 {{ animation-delay: 1.3s; }}
        .icon-4 {{ animation-delay: 1.45s; }}
        .icon-5 {{ animation-delay: 1.6s; }}
        @keyframes popIcon {{
          0% {{ opacity: 0; transform: translateY(10px) scale(0.6); }}
          100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}
        .float-loop {{
          animation: gentleFloat 3s ease-in-out infinite;
        }}
        .delay-a {{ animation-delay: 1.7s; }}
        .delay-b {{ animation-delay: 1.9s; }}
        .delay-c {{ animation-delay: 2.1s; }}
        .delay-d {{ animation-delay: 2.3s; }}
        .delay-e {{ animation-delay: 2.5s; }}
        @keyframes gentleFloat {{
          0%, 100% {{ transform: translateY(0px); }}
          50% {{ transform: translateY(-3px); }}
        }}
        .brand-title {{
          font-size: 1.85rem;
          font-weight: 800;
          letter-spacing: -0.03em;
          color: #15803D;
          opacity: 0;
          animation: fadeUp 0.6s ease-out 1.65s forwards;
        }}
        .brand-title span {{
          background-color: #DCFCE7;
          color: #15803D;
          padding: 2px 9px;
          border-radius: 999px;
          font-size: 1.35rem;
          margin-left: 4px;
        }}
        .brand-sub {{
          font-size: 0.88rem;
          font-weight: 600;
          color: #4B5563;
          opacity: 0;
          animation: fadeUp 0.6s ease-out 1.8s forwards;
        }}
        @keyframes fadeUp {{
          from {{ opacity: 0; transform: translateY(6px); }}
          to {{ opacity: 1; transform: translateY(0); }}
        }}
      </style>
    </head>
    <body>
      <div class="logo-wrap">
        <svg viewBox="0 0 320 300" xmlns="http://www.w3.org/2000/svg">
          <g class="float-loop delay-a">
            <g class="finger-icon icon-1" transform="translate(36, 138)">
              <path class="stroke-thin" d="M -8 -12 V -4 C -8 -1 -4 -1 -4 -4 V -12 M -6 -12 V 12" />
              <path class="stroke-thin" d="M 6 12 V -12 C 9 -12 9 -2 6 0" />
            </g>
          </g>
          <g class="float-loop delay-b">
            <g class="finger-icon icon-2" transform="translate(103, 52)">
              <path class="stroke-thin" d="M 0 -14 C -8 -14 -12 -8 -10 -2 C -14 1 -12 8 -5 8 H 5 C 12 8 14 1 10 -2 C 12 -8 8 -14 0 -14 Z" />
              <path class="stroke-thin" d="M 0 8 V 16 M -4 16 H 4" />
            </g>
          </g>
          <g class="float-loop delay-c">
            <g class="finger-icon icon-3" transform="translate(158, 32)">
              <path class="stroke-thin" d="M -11 -11 C -4 -13 4 -13 11 -11 V 1 C 11 9 0 14 0 14 C 0 14 -11 9 -11 1 Z" />
              <path class="stroke-thin" d="M -6 -4 Q -4 -7 -2 -4 M 2 -4 Q 4 -7 6 -4" />
              <path class="stroke-thin" d="M -5 3 Q 0 8 5 3" />
            </g>
          </g>
          <g class="float-loop delay-d">
            <g class="finger-icon icon-4" transform="translate(212, 48)">
              <rect class="stroke-thin" x="-12" y="-10" width="24" height="20" rx="3" />
              <path class="stroke-thin" d="M -7 -10 V 10 M 7 -10 V 10 M -12 -3 H -7 M -12 3 H -7 M 7 -3 H 12 M 7 3 H 12" />
            </g>
          </g>
          <g class="float-loop delay-e">
            <g class="finger-icon icon-5" transform="translate(263, 94)">
              <line class="stroke-thin" x1="-8" y1="0" x2="8" y2="0" />
              <rect class="stroke-thin" x="-12" y="-7" width="4" height="14" rx="1.5" />
              <line class="stroke-thin" x1="-15" y1="-4" x2="-15" y2="4" />
              <rect class="stroke-thin" x="8" y="-7" width="4" height="14" rx="1.5" />
              <line class="stroke-thin" x1="15" y1="-4" x2="15" y2="4" />
            </g>
          </g>
          <path class="stroke-green hand-path" d="
            M 118 282
            C 116 254, 102 236, 78 214
            C 64 201, 48 189, 44 179
            C 40 169, 49 161, 59 167
            C 72 175, 86 188, 96 196
            L 94 102
            C 94 89, 112 89, 112 102
            L 116 168
            L 148 82
            C 150 69, 168 69, 168 82
            L 164 166
            L 201 96
            C 204 84, 221 86, 219 99
            L 202 175
            L 251 134
            C 259 125, 272 134, 265 145
            L 216 212
            C 204 232, 196 254, 194 282
          " />
          <path class="stroke-thin hand-path" d="M 114 218 C 134 208, 162 212, 178 226" />
        </svg>
        <div class="brand-title">DiGratis <span>SP</span></div>
        {subtitulo_html}
      </div>
    </body>
    </html>
    """
    components.html(html_code, height=altura)


# Estilo verde e branco
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
      html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #FFFFFF;
        color: #14532D;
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
    """,
    unsafe_allow_html=True,
)

# Estado da aplicação
if "pagina" not in st.session_state:
    st.session_state.pagina = 1
if "precos_selecionados" not in st.session_state:
    st.session_state.precos_selecionados = ["Evento Gratuito"]
if "temas_selecionados" not in st.session_state:
    st.session_state.temas_selecionados = ["Parques", "Teatro"]

df_atracoes = carregar_atracoes()

# PÁGINA 1: Faixa de preço (múltipla escolha)
if st.session_state.pagina == 1:
    render_animacao_logo(compacta=False)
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
        st.session_state.pagina = 2
        st.rerun()

# PÁGINA 2: Temas na ordem definida + Localização
elif st.session_state.pagina == 2:
    render_animacao_logo(compacta=True)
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
        st.session_state.pagina = 1
        st.rerun()

    if c2.button("Buscar Atrações 🔍", type="primary", use_container_width=True):
        if not selecionados:
            st.warning("Selecione pelo menos um tema para buscar.")
        else:
            st.session_state.pagina = 3
            st.rerun()

# PÁGINA 3: Resultados agrupados pela ordem dos temas e ordenados por distância
else:
    render_animacao_logo(compacta=True)
    lat_user, lon_user = st.session_state.get("coords_usuario", (-23.5505, -46.6333))
    ref_nome = st.session_state.get("ref_nome", "Centro / Sé")

    st.markdown(f"### 3. Atrações próximas a **{ref_nome}**")
    st.caption(f"Faixas: {', '.join(st.session_state.precos_selecionados)}")

    filtrado = df_atracoes[df_atracoes["faixa_preco"].isin(st.session_state.precos_selecionados)].copy()
    filtrado["distancia_km"] = filtrado.apply(
        lambda r: haversine_km(lat_user, lon_user, r["latitude"], r["longitude"]),
        axis=1,
    )

    # Mantém exatamente a ordem dos temas escolhidos na Página 2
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
        st.session_state.pagina = 1
        st.rerun()
