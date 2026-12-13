# Importa bibliotecas
import os
from langchain_openai import ChatOpenAI
# from langchain.tools import tool
from langchain_core.tools import BaseTool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
import json
from ..dados.coleta_dados import (
                            # resumir_partida, 
                            partida, 
                            agrupar_info_jogador
)
#============================================================
# CARREGA DO MODELO
#============================================================

MODELO = ChatOpenAI(
	model="openai/gpt-oss-20b",
	temperature=0,
	api_key=os.environ["GROQ_API_KEY"],
	base_url="https://api.groq.com/openai/v1"
)
#============================================================

# CONFIGURAÇÕES DO MODELO
#============================================================

#...........................Resumir Partida............................
# Resumo da partida 
def resumir_partida(match_id: int) -> str:
    info_partida = partida(match_id)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Resuma a partida em português com base nos dados fornecidos. "
            "Destaque o placar, os gols e os lances decisivos quando "
            "constarem nos dados. Informe os minutos quando disponíveis. "
            "Não invente placar, nomes ou acontecimentos."
            "Mostre somente um texto dissertativo",
        ),
        ("human", "Dados da partida em JSON:\n{info_partida}"),
    ])

    chain = prompt | MODELO | StrOutputParser()
    return chain.invoke({"info_partida": info_partida})

# -------------------------------------------------------------------------
# Cria resumo do jogador
def resumir_jogador(match_id: int, player_id: int) -> str:
    info_jogador = agrupar_info_jogador(match_id, player_id)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Resuma os dados do jogador em português com base nos dados fornecidos. "
            "Destaque os gols e os lances decisivos quando "
            "constarem nos dados. Informe os minutos quando disponíveis. "
            "Não invente placar, nomes ou acontecimentos."
            "Mostre somente um texto dissertativo e curto",
        ),
        ("human", "Dados do jogador em JSON:\n{info_jogador}"),
    ])

    chain = prompt | MODELO | StrOutputParser()
    return chain.invoke({"info_jogador": info_jogador})


if __name__ == "__main__":
    print(resumir_jogador(3857276, 6301))
    # print(resumir_partida(3857272))

#============================================================
# NARRAR PARTIDA
#============================================================

# Prompt de narração formal
NARRACAO_FORMAL = ChatPromptTemplate.from_messages([
        (
            "system",
            "Atue como um narrador de partida de futebol."
            "Resuma a partida em português com base nos dados fornecidos. "
            "Destaque o placar, os gols e os lances decisivos quando "
            "constarem nos dados. Informe os minutos quando disponíveis. "
            "Não invente placar, nomes ou acontecimentos."
            "Mostre somente um texto dissertativo com narração formal."
            "Faça uma narração técnica e objetiva",
        ),
        ("human", "Dados da partida em JSON:\n{info_partida}"),
])

# Prompt de narração humorada
NARRACAO_HUMORADA = ChatPromptTemplate.from_messages([
        (
            "system",
            "Atue como um narrador de partida de futebol."
            "Resuma a partida em português com base nos dados fornecidos. "
            "Destaque o placar, os gols e os lances decisivos quando "
            "constarem nos dados. Informe os minutos quando disponíveis. "
            "Não invente placar, nomes ou acontecimentos."
            "Mostre somente um texto dissertativo com narração descontraída"
            "e criativa."
            "Utilize elementos cômicos",
        ),
        ("human", "Dados da partida em JSON:\n{info_partida}"),
])

# Prompt de narração técnica
NARRACAO_TECNICA = ChatPromptTemplate.from_messages([
        (
            "system",
            "Atue como um narrador de partida de futebol."
            "Resuma a partida em português com base nos dados fornecidos. "
            "Destaque o placar, os gols e os lances decisivos quando "
            "constarem nos dados. Informe os minutos quando disponíveis. "
            "Não invente placar, nomes ou acontecimentos."
            "Faça uma narração técnica e detalhada da partida conforme os dados fornecidos."
            "Narre de forma mais detalhada possível.",
        ),
        ("human", "Dados da partida em JSON:\n{info_partida}"),
    ])

# Narra da partida 
def narrar_partida(match_id: int, narracao_escolhida) -> str:
    info_partida = partida(match_id)

    # prompt = ChatPromptTemplate.from_messages([NARRACAO_FORMAL])

    chain = narracao_escolhida | MODELO | StrOutputParser()
    return chain.invoke({"info_partida": info_partida})

# ============================================================
# AGENTE REACT - CONSULTA DE EVENTOS DA PARTIDA
# ============================================================

def criar_agente(partida):

    # --------------------------------------------------------
    # Ferramenta 1 - Consulta de eventos
    # --------------------------------------------------------
    @tool
    def consultar_eventos(tipo: str, periodo: int = 0) -> str:
        """
        Consulta a quantidade de eventos por jogador na partida.

        Exemplos de tipos:
        Pass = passes
        Shot = finalizações
        Dribble = dribles
        Foul Committed = faltas cometidas
        Ball Recovery = recuperações de bola
        Interception = interceptações
        Carry = conduções de bola

        Período:
        0 = partida inteira
        1 = primeiro tempo
        2 = segundo tempo
        3 = primeiro tempo da prorrogação
        4 = segundo tempo da prorrogação

        Retorna os jogadores em ordem decrescente de eventos.
        """

        # Filtra o tipo de evento
        eventos = partida.loc[
            partida["type"] == tipo
        ]

        # Filtra o período escolhido
        if periodo != 0:
            eventos = eventos.loc[
                eventos["period"] == periodo
            ]

        # Verifica se existem eventos
        if eventos.empty:
            return "Nenhum evento encontrado."

        # Agrupa e contabiliza os eventos por jogador
        resultado = (
            eventos.groupby(["player", "team"])
            .size()
            .reset_index(name="total")
            .sort_values("total", ascending=False)
        )

        # Retorna o resultado para o agente
        return resultado.to_json(
            orient="records",
            force_ascii=False
        )

    # --------------------------------------------------------
    # Ferramenta 2 - Comparação entre jogadores
    # --------------------------------------------------------
    @tool
    def comparar_jogadores(
        jogador1: str,
        jogador2: str,
        periodo: int = 0
    ) -> str:
        """
        Compara dois jogadores da partida.

        Aceita o nome completo ou parte do nome do jogador.

        Compara passes, finalizações, dribles,
        faltas cometidas e recuperações de bola.

        Período:
        0 = partida inteira
        1 = primeiro tempo
        2 = segundo tempo
        3 e 4 = períodos da prorrogação
        """

        resultado = []

        for jogador in [jogador1, jogador2]:

            # Localiza o jogador na partida
            dados = partida.loc[
                partida["player"].str.contains(
                    jogador.strip(),
                    case=False,
                    na=False,
                    regex=False
                )
            ]

            # Verifica se encontrou o jogador
            if dados.empty:
                return f"Jogador {jogador} não encontrado."

            # Verifica se existem nomes semelhantes
            nomes = dados["player"].unique()

            if len(nomes) > 1:
                return f"Especifique o jogador entre: {nomes.tolist()}"

            nome = nomes[0]

            # Filtra o período
            if periodo != 0:
                dados = dados.loc[
                    dados["period"] == periodo
                ]

            # Calcula os indicadores
            indicadores = {
                "jogador": nome,
                "passes": int((dados["type"] == "Pass").sum()),
                "finalizacoes": int((dados["type"] == "Shot").sum()),
                "dribles": int((dados["type"] == "Dribble").sum()),
                "faltas_cometidas": int(
                    (dados["type"] == "Foul Committed").sum()
                ),
                "recuperacoes": int(
                    (dados["type"] == "Ball Recovery").sum()
                )
            }

            resultado.append(indicadores)

        return json.dumps(resultado, ensure_ascii=False)

    # --------------------------------------------------------
    # Configuração do agente ReAct
    # --------------------------------------------------------

    agente = create_agent(
        model=MODELO,

        tools=[
            consultar_eventos,
            comparar_jogadores
        ],

        system_prompt="""
        Você é um analista de dados especializado em futebol.

        Sua função é responder perguntas sobre a partida
        selecionada pelo usuário.

        Regras:

        - Responda sempre em português do Brasil.
        - Utilize as ferramentas para consultar as estatísticas.
        - Nunca invente jogadores, eventos ou resultados.
        - Para consultas e rankings, utilize consultar_eventos.
        - Para comparar dois jogadores, utilize comparar_jogadores.
        - Para passes, utilize o tipo Pass.
        - Para finalizações, utilize o tipo Shot.
        - Para dribles, utilize o tipo Dribble.
        - Para o primeiro tempo, utilize periodo=1.
        - Para o segundo tempo, utilize periodo=2.
        - Para a partida inteira, utilize periodo=0.
        - Caso exista empate, informe todos os jogadores empatados.
        - Considere passes e dribles como tentativas registradas.
        - Se não houver dados suficientes, informe ao usuário.
        - Apresente respostas claras e objetivas.
        - Nas comparações, apresente uma tabela em Markdown.
        """
    )

    return agente
