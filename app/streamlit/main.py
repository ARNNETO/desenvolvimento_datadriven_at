import streamlit as st
from pathlib import Path
import pandas as pd

from app.dados.coleta_dados import (
    competition_principais_campos,
    carrega_partida,
    agrupar_dados,
    mostrar_formacao
)
from app.llm.llm_model import(
    resumir_jogador,
    resumir_partida,
    narrar_partida,
    NARRACAO_FORMAL,
    NARRACAO_HUMORADA,
    NARRACAO_TECNICA
 )

# Configura o layout de exibição
st.set_page_config(layout="wide")


# Parte superior do painel

# Exibe o log da copa 2002
col1, col2 = st.columns([1, 4], vertical_alignment="center")
with col1:
    imagem = Path(__file__).parent / "World_Cup_FIFA_2022_logo.jpeg"
    st.image(imagem, width=150)

with col2:
    st.title("FIFA World Cup Qatar 2022")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("🏆 Campeão", "Argentina")
    c2.metric("⚽ Gols", 172)
    c3.metric("🏟️ Partidas", 64)
    c4.metric("🌎 Seleções", 32)
    c5.metric("📊 Média de gols", "2,69")

st.divider()

#======================================================================

# Lista com as identificações da partida
lista_id_partida = (
    competition_principais_campos["match_id"]
    .dropna()
    .unique()
    .tolist()
)

# Exibe lista 
st.markdown("#### Seleção de Partida")
id_partida_selecionado = st.selectbox(
    "Escolha um ID da partida",
    lista_id_partida
)
st.space()
# Seleciona partida conforme seleção
confronto = competition_principais_campos.loc[
    competition_principais_campos["match_id"] == id_partida_selecionado,
    "match_name"
]

st.write(confronto.iloc[0])

#======================================================================
# Função para formação das seleções
def exibir_formacao(match_id: int):
    df = mostrar_formacao(match_id)
    if df.empty:
        st.warning("Formações não disponíveis para esta partida.")
        return

    # Identifica as seleções
    times = df["time"].unique()

    # Cria as colunas
    colunas = st.columns(len(times))

    # Percorre as seleções
    for coluna, time in zip(colunas, times):
        # Filtra os jogadores da seleção
        jogadores = df[df["time"] == time]
        # Obtém e formata o esquema tático
        formacao = jogadores["formação"].iloc[0]
        formacao = "-".join(str(formacao))

        with coluna:
            with st.container(border=True):
                # Nome da seleção
                st.subheader(f"⚽ {time}")
                # Formação tática
                st.metric(
                    label="📋 Formação tática",
                    value=formacao
                )
                st.divider()

                st.write("👕 **Escalação titular**")
                # Seleciona as colunas
                tabela = jogadores[["número", "nome", "posição"]]

                # Renomeia as colunas
                tabela = tabela.rename(columns={
                    "número": "Nº",
                    "nome": "Jogador",
                    "posição": "Posição"
                })
                # Exibe os jogadores
                st.dataframe(
                    tabela,
                    hide_index=True,
                    use_container_width=True,
                    height=425
                )

# --------------------------------------------------------------------
# Carrega partida
partida = carrega_partida(id_partida_selecionado)

aba1, aba2, aba3, aba4, aba5, aba6 = st.tabs([
    "📋 Escalações",
    "⚽ Eventos da partida",
    "👤 Perfil do jogador",
    "🎙️ Narração",
    "🤖 Consulte a IA",
    "⚖️ Compare jogadores"
])

with aba1:
    # Exibe formação
    exibir_formacao(id_partida_selecionado)
    #======================================================================

with aba2:
    #--------------------------------------------------------------------
    # PRINCIPAIS EVENTOS DA PARTIDA

    st.divider()
    st.subheader("⚽ Principais eventos da partida")
    gols = (partida["shot_outcome"] == "Goal").sum()
    finalizacoes = (partida["type"] == "Shot").sum()
    faltas = (partida["type"] == "Foul Committed").sum()
    substituicoes = (partida["type"] == "Substitution").sum()

    # Organiza os indicadores em quatro colunas
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("⚽ Gols em finalizações", gols, border=True)
    col2.metric("🎯 Finalizações", finalizacoes, border=True)
    col3.metric("🚩 Faltas", faltas, border=True)
    col4.metric("🔄 Substituições", substituicoes, border=True)
    st.divider()

    # ============================================================
    # Exibe os eventos da Partida
    # ============================================================

    st.markdown("#### Eventos da partida:")
    # Dicionário de eventos
    tipos_eventos = {
        "Shot": "🎯 Finalização",
        "Foul Committed": "🚩 Falta",
        "Substitution": "🔄 Substituição",
        "Own Goal For": "⚽ Gol contra a favor"
    }

    # Filtra os principais eventos
    eventos = partida.loc[
        partida["type"].isin(tipos_eventos.keys()),
        ["period", "minute", "second", "team",
         "player", "type", "shot_outcome"]
    ].copy()

    # Traduz os eventos
    eventos["type"] = eventos["type"].replace(tipos_eventos)

    # Identifica os gols
    eventos.loc[
        eventos["shot_outcome"] == "Goal",
        "type"
    ] = "⚽ Gol"

    # Ordena os eventos
    eventos = eventos.sort_values(
        ["period", "minute", "second"]
    )

    # Seleciona as colunas de exibição
    eventos = eventos[["minute", "team", "player", "type"]]

    # Renomeia as colunas
    eventos.columns = ["Minuto", "Seleção", "Jogador", "Evento"]

    # Seleciona os eventos
    evento_escolhido = st.multiselect(
        "Selecione os eventos que deseja visualizar:",
        eventos["Evento"].unique()
    )

    # Filtra os eventos selecionados
    if evento_escolhido:
        eventos = eventos[
            eventos["Evento"].isin(evento_escolhido)
        ]

    # Exibe os eventos
    st.dataframe(
        eventos,
        hide_index=True,
        width="stretch"
    )


    # ============================================================
    # Resumo da partida
    # ============================================================
    st.markdown("#### Resumo da partida:")
    with st.chat_message("assistant"):
        st.write(resumir_partida(id_partida_selecionado))
    st.divider()

with aba3:
    # ============================================================
    # PERFIL DO JOGADOR
    # ============================================================

    # Lista de nome dos jogadores
    lista_nome_jogador = (
        partida["player"]
        .dropna()
        .unique()
        .tolist()
    )

    # Seleciona lista de jogadores
    nome_jogador_selecionado = st.selectbox(
        "Escolha o nome de um jogador",
        lista_nome_jogador
    )

    st.divider()
    # ------------------------------------------------------------
    st.subheader("👤 Perfil do jogador")

    # Filtra os dados do jogador escolhido
    jogador = partida.loc[
        partida["player"] == nome_jogador_selecionado
    ].copy()

    # Coleta as informações
    nome = nome_jogador_selecionado
    selecao = jogador["team"].iloc[0]
    posicao = jogador["position"].dropna().mode().iloc[0]
    id_jogador = int(jogador["player_id"].iloc[0])

    # Exibe as informações
    with st.container(border=True):

        st.markdown(f"### 👤 {nome}")

        col1, col2, col3 = st.columns(3)

        col1.write("**🌎 Seleção**")
        col1.write(selecao)

        col2.write("**📍 Posição mais frequente**")
        col2.write(posicao)

        col3.write("**🆔 ID do jogador**")
        col3.write(id_jogador)

    st.markdown("#### Atuação do jogador:")

    ids_jogador = partida.loc[
        partida["player"] == nome_jogador_selecionado,
        "player_id"
    ].dropna().unique()

    id_jogador = ids_jogador[0]

    with st.chat_message("assistant"):
        st.write(resumir_jogador(id_partida_selecionado, id_jogador))

    # ============================================================
    # DESEMPENHO DO JOGADOR
    # ============================================================
    st.markdown("#### 📊 Desempenho na partida")

    # Calcula os indicadores
    passes = (jogador["type"] == "Pass").sum()
    finalizacoes = (jogador["type"] == "Shot").sum()
    gols = (jogador["shot_outcome"] == "Goal").sum()
    dribles = (jogador["type"] == "Dribble").sum()
    faltas = (jogador["type"] == "Foul Committed").sum()
    recuperacoes = (jogador["type"] == "Ball Recovery").sum()

    # Primeira linha de indicadores
    col1, col2, col3 = st.columns(3)
    col1.metric("👟 Passes", passes, border=True)
    col2.metric("🎯 Finalizações", finalizacoes, border=True)
    col3.metric("⚽ Gols", gols, border=True)

    # Segunda linha de indicadores
    col4, col5, col6 = st.columns(3)
    col4.metric("🏃 Dribles", dribles, border=True)
    col5.metric("🚩 Faltas cometidas", faltas, border=True)
    col6.metric("🛡️ Recuperações", recuperacoes, border=True)

    # Cria um dataframe com os indicadores
    desempenho = pd.DataFrame({
        "Indicador": [
            "Passes",
            "Finalizações",
            "Gols",
            "Dribles",
            "Faltas",
            "Recuperações"
        ],

        "Quantidade": [
            passes,
            finalizacoes,
            gols,
            dribles,
            faltas,
            recuperacoes
        ]
    })

    # Exibe o gráfico
    st.markdown("#### 📈 Estatísticas do jogador")

    st.bar_chart(
        desempenho,
        x="Indicador",
        y="Quantidade",
        color="#009966",
        horizontal=True
    )

    st.divider()

with aba4:
    # Narração da partida
    # Dicionário de prompts
    narracoes = {
        "Formal": NARRACAO_FORMAL,
        "Humorada": NARRACAO_HUMORADA,
        "Técnica": NARRACAO_TECNICA
    }

    # Seleciona o tipo de narração
    tipo_narracao = st.selectbox(
        "Qual tipo de narração você gostaria?",
        list(narracoes.keys())
    )

    # Recupera o prompt escolhido
    narracao_escolhida = narracoes[tipo_narracao]

    # Exibe a narração
    st.markdown("#### 🎙️ Narração da partida")

    if st.button("Gerar narração"):
        with st.chat_message("assistant"):
            with st.spinner("Gerando narração..."):
                resposta = narrar_partida(
                    id_partida_selecionado,
                    narracao_escolhida
                )
                st.write(resposta)

    st.divider()

with aba5:
    # --------------------------------------------------------------------
    # AGENTE REACT

    st.divider()

    st.subheader("🤖 Assistente de análise da partida")
    st.write(
        "Faça perguntas sobre os eventos da partida "
        "ou compare o desempenho dos jogadores."
    )

    # Exemplos de perguntas
    with st.expander("💡 Exemplos de perguntas"):
        st.markdown("""
        - Quem deu mais passes na partida?
        - Qual jogador teve mais finalizações no primeiro tempo?
        - Quem cometeu mais faltas?
        - Quem realizou mais dribles?
        - Quais foram os cinco jogadores com mais passes?
        - Quem recuperou mais bolas no segundo tempo?
        """)

    # Recebe a pergunta do usuário
    pergunta = st.chat_input(
        "Digite sua pergunta sobre a partida..."
    )

    if pergunta:
        # Exibe a pergunta
        with st.chat_message("user"):
            st.write(pergunta)
        # Exibe a resposta
        with st.chat_message("assistant"):
            with st.spinner("Analisando os dados da partida..."):

                # Chama o agente
                from app.llm.llm_model import criar_agente
                agente = criar_agente(partida)

                # Envia a pergunta
                resposta = agente.invoke({
                    "messages": [
                        {
                            "role": "user",
                            "content": pergunta
                        }
                    ]
                })

                # Exibe a resposta final
                st.markdown(resposta["messages"][-1].content)

# ============================================================
# COMPARAÇÃO ENTRE JOGADORES
# ============================================================
with aba6:
    st.subheader("⚖️ Comparação entre jogadores")
    # Cria duas colunas
    col1, col2 = st.columns(2)

    # Seleciona o primeiro jogador
    with col1:
        jogador1 = st.selectbox(
            "Selecione o primeiro jogador",
            lista_nome_jogador,
            key="jogador1"
        )

    # Seleciona o segundo jogador
    with col2:
        jogador2 = st.selectbox(
            "Selecione o segundo jogador",
            [nome for nome in lista_nome_jogador if nome != jogador1],
            key="jogador2"
        )
    st.divider()

        # Filtra os jogadores selecionados
    perfil1 = partida.loc[partida["player"] == jogador1]
    perfil2 = partida.loc[partida["player"] == jogador2]

    # Exibe o perfil dos jogadores
    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown(f"### 🟢 {jogador1}")
            st.write("🌎 **Seleção:**", perfil1["team"].iloc[0])
            st.write(
                "📍 **Posição:**",
                perfil1["position"].dropna().mode().iloc[0]
            )

    with col2:
        with st.container(border=True):
            st.markdown(f"### 🔵 {jogador2}")
            st.write("🌎 **Seleção:**", perfil2["team"].iloc[0])
            st.write(
                "📍 **Posição:**",
                perfil2["position"].dropna().mode().iloc[0]
            )

    # Função para calcular os indicadores
    def calcular_indicadores(nome_jogador):

        # Filtra os dados do jogador
        dados = partida.loc[
            partida["player"] == nome_jogador
        ]
        # Calcula os indicadores
        indicadores = {
            "Passes": (dados["type"] == "Pass").sum(),
            "Finalizações": (dados["type"] == "Shot").sum(),
            "Gols": (dados["shot_outcome"] == "Goal").sum(),
            "Dribles": (dados["type"] == "Dribble").sum(),
            "Faltas cometidas": (dados["type"] == "Foul Committed").sum(),
            "Recuperações": (dados["type"] == "Ball Recovery").sum(),
            "Interceptações": (dados["type"] == "Interception").sum()
        }

        return indicadores

    # Calcula os indicadores dos jogadores
    dados_jogador1 = calcular_indicadores(jogador1)
    dados_jogador2 = calcular_indicadores(jogador2)

    # Cria o dataframe de comparação
    comparacao = pd.DataFrame({
        jogador1: dados_jogador1,
        jogador2: dados_jogador2
    })

    # Exibe a tabela comparativa
    st.markdown("#### 📋 Estatísticas comparativas")

    st.dataframe(
        comparacao,
        width="stretch"
    )

    st.divider()

    # Exibe o gráfico comparativo
    st.markdown("#### 📊 Comparação de desempenho")

    st.bar_chart(
        comparacao,
        color=["#009966", "#3366CC"],
        horizontal=True,
        stack=False
    )