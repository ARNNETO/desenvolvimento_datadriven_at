# Importa bibliotecas
import os
from langchain_openai import ChatOpenAI
# from langchain.tools import tool
from langchain_core.tools import BaseTool
from langchain_core.prompts import ChatPromptTemplate
import unicodedata
from langchain_core.output_parsers import StrOutputParser
from langgraph.checkpoint.memory import InMemorySaver
import json
from ..dados.coleta_dados import resumo_partida, partida, resumo_jogador
#----------------------------------------------------------------------
# CARREGA DO MODELO
#----------------------------------------------------------------------
MODELO = ChatOpenAI(
	model="openai/gpt-oss-20b",
	temperature=0.5,
	api_key=os.environ["GROQ_API_KEY"],
	base_url="https://api.groq.com/openai/v1"
)

#----------------------------------------------------------------------
# CONFIGURAÇÕES DO MODELO
#----------------------------------------------------------------------
# Cria resumo da partida 
def gerar_resumo_partida(match_id: int) -> str:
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
def gerar_resumo_jogador(match_id: int, player_id: float) -> str:
    info_jogador = resumo_jogador(match_id, player_id)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Resuma os dados do jogador em português com base nos dados fornecidos. "
            "Destaque os gols e os lances decisivos quando "
            "constarem nos dados. Informe os minutos quando disponíveis. "
            "Não invente placar, nomes ou acontecimentos."
            "Mostre somente um texto dissertativo",
        ),
        ("human", "Dados do jogador em JSON:\n{info_jogador}"),
    ])

    chain = prompt | MODELO | StrOutputParser()
    return chain.invoke({"info_jogador": info_jogador})


if __name__ == "__main__":
    print(gerar_resumo_jogador(3857272, 30714.0))
