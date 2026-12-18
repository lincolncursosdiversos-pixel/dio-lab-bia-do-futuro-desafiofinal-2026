# Código da Aplicação

Esta pasta contém o código do agente **Seriema**, assistente especializado na identificação, observação ética e conservação das aves da região de Goiás (Cerrado).

## Estrutura Atual

```text
pastamae/
├── src/
│   ├── main.py             # Aplicação principal (Streamlit + OpenRouter + RAG determinístico)
│   └── README.md           # Documentação do código da aplicação
├── data/
│   ├── aves_goias_catalogo.csv         # Catálogo taxonômico e visual das espécies de GO
│   ├── hotspots_observacao_go.json     # Pontos de observação, horários e regras em GO
│   ├── guias_identificacao_campo.json  # Regras de desambiguação de espécies semelhantes
│   └── protocolos_conservacao_etica.json # Travas de segurança ambiental e resgate
├── requirements.txt        # Dependências do projeto
└── .env.example            # Modelo de variáveis de ambiente (API Key)
```

## Funcionamento do `src/main.py`

- **Carregamento da Base (`carregar_base_conhecimento`):** Lê os arquivos CSV e JSON da pasta `../data` com cache em memória (`@st.cache_data`) usando caminhos absolutos resolvidos a partir da raiz do projeto (`pastamae/`).
- **Recuperação de Contexto (`recuperar_contexto_relevante`):** Normaliza o texto da pergunta do usuário, pontua as espécies mais compatíveis no catálogo de Goiás e injeta no prompt apenas o recorte relevante (top-5 espécies, hotspots associados, guias de desambiguação e protocolos obrigatórios de conservação).
- **Integração com OpenRouter:** Conecta via SDK `openai` apontando para `https://openrouter.ai`, permitindo alternar modelos diretamente pela barra lateral do Streamlit com resposta em streaming.

## Exemplo de `requirements.txt`

```text
streamlit>=1.35.0
openai>=1.30.0
pandas>=2.2.0
python-dotenv>=1.0.1
```

## Como Rodar

A partir da pasta raiz (`pastamae/`):

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar a chave da API do OpenRouter
cp .env.example .env
# Edite o arquivo .env e insira sua OPENROUTER_API_KEY

# 3. Rodar a aplicação
streamlit run src/main.py
```
