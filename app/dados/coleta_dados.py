# Importa bibliotecas
from statsbombpy import sb
import pandas as pd
import json

import warnings

warnings.filterwarnings("ignore", message="credentials were not supplied")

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
# def escolher_partida(match_id):
#     return competition_principais_campos.loc[
#         competition_principais_campos["match_id"] == match_id
#         ]


# Carrega os dados da partida
def carrega_partida(match_id):
    return sb.events(match_id=match_id)

#Coleta partida
def partida(match_id: int) -> str:
    """
    Recebe id da partida e retorna um json
    """
    dados = competition_principais_campos.loc[
        competition_principais_campos["match_id"] == match_id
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


#======================================================================
#---------------Agrupa informações sobre jogador na partida escolhida
# Coleta somente as colunas necessárias
# partida = carrega_partida()

# Escolhe as colunas necessárias
def agrupar_dados(match_id: int, player_id: int) -> pd.DataFrame:
    partida = carrega_partida(match_id)
    colunas = [
        "match_id", "player_id", "pass_body_part", "pass_height",
        "play_pattern", "player", "position", "possession_team",
    ]

    jogador = partida.loc[partida["player_id"] == player_id, colunas].copy()
    jogador["player_id"] = jogador["player_id"].astype(int)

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
    return agg_jogador

# Transformar os dados em json
def agrupar_info_jogador(match_id: int, player_id: int) -> list[dict]:
    dados = agrupar_dados(match_id, player_id)
    return json.loads(dados.to_json(orient="records", date_format="iso"))

# teste = resumir_jogador(3857272, 12352)
# print(print(len(teste)))

#======================================================================
# Agrupa dados da partida selecionada
def agrupar_partida(match_id: int) -> pd.DataFrame:
    partida = carrega_partida(match_id)
    colunas = [
        "match_id", "pass_body_part", "pass_height",
        "play_pattern", "player", "position", "possession_team",
    ]
    partida_resumida = partida[colunas].copy()

    # Agrupa os dados
    df_partida_resumida = pd.DataFrame(partida_resumida)
    agg_partida= (
        df_partida_resumida.groupby([
            'pass_body_part','pass_height',
            'play_pattern', 'player',
            'position', 'possession_team'
            ])
            .size()
            .reset_index(name="total")
    )
    return json.loads(agg_partida.to_json(orient="records", date_format="iso"))

#======================================================================
# Formação dos times

# partida_teste = sb.events(3857276)
# Seleciona a primeira formação não vazia
# 


def mostrar_formacao(match_id: int) -> pd.DataFrame:
    partida = sb.events(match_id)

    formacoes = partida["tactics"].dropna().head(2)
    tabelas = []

    for indice, formacao in formacoes.items():
        time = partida.loc[indice, "team"]

        tabela = pd.DataFrame([
            {
                "time": time,
                "formação": formacao.get("formation"),
                "nome": jogador["player"]["name"],
                "posição": jogador["position"]["name"],
                "número": jogador["jersey_number"],
            }
            for jogador in formacao["lineup"]
        ])

        tabelas.append(tabela)

    if not tabelas:
        return pd.DataFrame()

    return pd.concat(tabelas, ignore_index=True)

# dados = mostrar_formacao



# ///////////////////////////////////////////////////////////////////////////////


# print(agrupar_partida(3857276))
# print(competition.head())