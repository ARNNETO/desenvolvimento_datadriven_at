# Importa bibliotecas
from fastapi import APIRouter, HTTPException
from .models import EscolhePartida
from ..dados import coleta_dados as cd
import json


# Instancia o roteador
router = APIRouter()

# Define a rota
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
