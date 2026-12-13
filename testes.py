# Importa bibliotecas
from statsbombpy import sb

# Coleta competção
competition = sb.matches(
        competition_id=43,
        season_id=106
   )

# Dataframe com os prrincipais campos
df_principais_campos = competition[["match_id","match_date", "home_score", "away_score", "competition_name",
                                     "season", "home_team", "away_team", "stadium", "referee", 
                                     "referee_country_name"
                        ]]

# Acrescenta coluna com o nome da partida
df_principais_campos["match_name"] = df_principais_campos["home_team"] + " x " + df_principais_campos["away_team"]


# Carrega os dados da partida
def carrega_partida(match_id):
    return sb.events(match_id=match_id)

# print(df_principais_campos.head())
partida = carrega_partida(3857276)
# print(partida.head())


# partida.to_csv("partida.csv", index=False)

teste = resumir_jogador(3857272, 12352)
print(print(len(teste)))