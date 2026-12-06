# Importa bibliotecas
import os
from langchain_openai import ChatOpenAI
# from langchain.tools import tool
from langchain_core.tools import BaseTool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.checkpoint.memory import InMemorySaver
import json
from ..dados.coleta_dados import (
                            # resumir_partida, 
                            partida, 
                            agrupar_partida
)
#----------------------------------------------------------------------
# CARREGA DO MODELO
#----------------------------------------------------------------------
MODELO = ChatOpenAI(
	model="openai/gpt-oss-20b",
	temperature=0,
	api_key=os.environ["GROQ_API_KEY"],
	base_url="https://api.groq.com/openai/v1"
)
#----------------------------------------------------------------------
# CONFIGURAÇÕES DO MODELO
#----------------------------------------------------------------------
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
# def resumir_jogador(match_id: int, player_id: float) -> str:
#     info_jogador = resumo_jogador(match_id, player_id)

#     prompt = ChatPromptTemplate.from_messages([
#         (
#             "system",
#             "Resuma os dados do jogador em português com base nos dados fornecidos. "
#             "Destaque os gols e os lances decisivos quando "
#             "constarem nos dados. Informe os minutos quando disponíveis. "
#             "Não invente placar, nomes ou acontecimentos."
#             "Mostre somente um texto dissertativo e curto",
#         ),
#         ("human", "Dados do jogador em JSON:\n{info_jogador}"),
#     ])

#     chain = prompt | MODELO | StrOutputParser()
#     return chain.invoke({"info_jogador": info_jogador})


# if __name__ == "__main__":
    # print(gerar_resumo_jogador(3857272, 30714.0))
    # print(resumir_partida(3857272))

#.............................Narrar Partida..............................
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
def narrar_partida(match_id: int) -> str:
    info_partida = partida(match_id)

    # prompt = ChatPromptTemplate.from_messages([NARRACAO_FORMAL])

    chain = NARRACAO_TECNICA | MODELO | StrOutputParser()
    return chain.invoke({"info_partida": info_partida})
