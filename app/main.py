# importa biblitecas
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import time
from statsbombpy import sb

# Carrega as partidas da competição
df = sb.matches(
        competition_id=43,
        season_id=106
   )

