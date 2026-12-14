# ⚽ Painel da Copa do Mundo de 2022

Painel em Python e Streamlit para explorar partidas da Copa do Mundo do Catar. Os dados vêm da StatsBomb e são consultados com a biblioteca `statsbombpy`.

## Funcionalidades

- Consultar escalações e formações táticas.
- Filtrar gols, finalizações, faltas e substituições em ordem cronológica.
- Ver o perfil e as estatísticas de cada jogador.
- Gerar uma narração formal, humorada ou técnica com a API da Groq.
- Fazer perguntas sobre a partida e comparar jogadores com o agente ReAct do LangChain.

## Como executar no macOS

Na raiz do projeto, crie o ambiente virtual e instale as dependências.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install streamlit pandas statsbombpy langchain langchain-openai langgraph
```

Configure a chave da Groq no terminal e inicie o painel. Mantenha a chave fora do repositório.

```bash
export GROQ_API_KEY="sua_chave_aqui"
python -m streamlit run main.py
```

Caso apresentar o erro "ModuleNotFoundError: No module named 'app'" ao executar o streamlit, inicie da forma abaixo.

```bash
PYTHONPATH=. streamlit run app/streamlit/main.py
```

O comando considera que o arquivo do painel está na raiz do projeto. Se estiver em outra pasta, ajuste o caminho de `main.py`.

## Como usar

Selecione o ID da partida e confira o confronto exibido. Use as abas para explorar os dados ou faça uma pergunta ao agente.

- Quem deu mais passes na partida?
- Qual jogador teve mais finalizações no primeiro tempo?

## Fonte dos dados

[StatsBomb Open Data](https://github.com/statsbomb/open-data)
