# Importa bibliotecas
from statsbombpy import sb

competition = sb.matches(
        competition_id=43,
        season_id=106
   )

lista_partida = competition["match_id"].unique().tolist()
