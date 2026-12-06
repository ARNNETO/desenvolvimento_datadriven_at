# Importa bibliotecas
from statsbombpy import sb
import pandas as pd
import json

# Coleta competção
competition = sb.matches(
        competition_id=43,
        season_id=106
   )

# Dataframe com os prrincipais campos
competition_principais_campos = competition[["match_id","match_date", "home_score", "away_score", "competition_name",
                                     "season", "home_team", "away_team", "stadium", "referee", 
                                     "referee_country_name"
                        ]]

# Acrescenta coluna com o nome da partida
competition_principais_campos["match_name"] = competition_principais_campos["home_team"] + " x " + competition_principais_campos["away_team"]

# Carrega competição
def resumo_partida(match_id):
    return competition_principais_campos.loc[
        competition_principais_campos["match_id"] == match_id
        ]

# Carrega os dados da partida
def carrega_partida(match_id):
    return sb.events(match_id=match_id)

#Coleta partida
def partida(match_id: int) -> str:
    """
    Recebe id da partida e retorna um json
    """
    dados = resumo_partida(match_id)
    if dados is None:
        raise ValueError(
            f"Nenhum dado foi retornado para a partida {match_id}."
        )
    return json.loads(
        dados.to_json(
            orient="records", 
            date_format="iso"
        )
    )


teste = carrega_partida(3857272)
teste = pd.DataFrame(teste)

#======================================================================
#---------------Agrupa informações sobre jogador na partida escolhida
# Coleta somente as colunas necessárias
jogador = teste[['match_id', 'duration','pass_body_part', 'pass_height', 
                 'play_pattern', 'player', 'player_id', 'position', 'possession_team'
        ]]

# Agrupa os dados
jogador = pd.DataFrame(jogador)
agg_jogador = (
    jogador.groupby([
        'pass_body_part','pass_height',
        'play_pattern', 'player', 'player_id',
        'position', 'possession_team'
        ])
        .size()
        .reset_index(name="total")
)

# Função para transformar os dados em json
def resumo_jogador(match_id: int, player_id: float) -> str:
    """
    Recebe id da partita e do jogador e retorna um json
    """
    dados = jogador.loc[
        (jogador["match_id"] == match_id) &
        (jogador["player_id"] == player_id)
    ]
    if dados is None:
        raise ValueError(
            f"Nenhum dado foi retornado para a partida {match_id}."
        )
    return json.loads(
        dados.to_json(
            orient="records", 
            date_format="iso"
        )
    )

