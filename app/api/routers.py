# Importa bibliotecas
from fastapi import APIRouter, HTTPException
from .models import EscolhePartida
from ..dados import coleta_dados as cd
from ..llm.llm_model import resumir_partida
import json


# Instancia o roteador
router = APIRouter()

# Define a rota da partida
@router.get("/partida/{id_partida}", response_model=list[dict])
def consultar_partida(id_partida: int):
    partida = cd.competition.loc[
        cd.competition["match_id"] == id_partida
    ]

    if partida.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Partida '{id_partida}' não encontrada",
        )

    return json.loads(partida.to_json(orient="records", date_format="iso"))

# Resume partida com LLM
coleta_dados = cd
@router.get("/match_summary/{id_partida}")
def resumir_partida_router(id_partida: int):
    partida = cd.competition.loc[
        cd.competition["match_id"] == id_partida
    ]
    if partida.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Partida '{id_partida}' não encontrada",
        )
    return resumir_partida(id_partida)

# Perfil do jogador
@router.get("/player_profile/{id_partida}/{id_jogador}")
def resumir_jogador_router(id_partida: int, id_jogador: int):
    if not cd.competition["match_id"].eq(id_partida).any():
        raise HTTPException(
            status_code=404,
            detail=f"Partida {id_partida} não encontrada.",
        )
    resumo = cd.resumir_jogador(id_partida, id_jogador)
    if not resumo:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Nenhum registro agrupado para o jogador {id_jogador} "
                f"na partida {id_partida}."
            ),
        )
    return resumo
