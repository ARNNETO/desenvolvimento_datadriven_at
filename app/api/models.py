from pydantic import BaseModel

class EscolhePartida(BaseModel):
    id_partida: int

class EscolheJogador(BaseModel):
    id_partida: int
    id_jogador: float