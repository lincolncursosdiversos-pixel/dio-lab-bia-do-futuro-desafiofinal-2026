# 🪶 Seriema — Guia Inteligente de Aves de Goiás com IA Generativa - DIO + Accenture 2026

## Contexto

Os assistentes digitais na área ambiental e de ecoturismo estão evoluindo de simples catálogos estáticos para **agentes inteligentes e proativos**. Neste projeto, foi idealizado e prototipado o **Seriema**, um guia de campo conversacional especializado na avifauna da região de Goiás (bioma Cerrado) que utiliza IA Generativa para:

- **Antecipar dúvidas de identificação** por meio de perguntas de desambiguação entre espécies semelhantes
- **Personalizar roteiros de observação** com base na região de Goiás, fitofisionomia e melhores horários
- **Promover o ecoturismo ético** desencorajando o uso de playback e orientando sobre resgate de fauna
- **Garantir segurança ecológica e anti-alucinação**, bloqueando coordenadas exatas de ninhos de espécies ameaçadas ou visadas pelo tráfico

---

## Entregáveis do Projeto

### 1. Documentação do Agente

Define **o que** o agente faz e **como** ele funciona:

- **Caso de Uso:** Dificuldade de identificar aves do Cerrado goiano em campo e acessar roteiros éticos de observação
- **Persona e Tom de Voz:** Educativo, acolhedor, observador e respeitoso com a biodiversidade, equilibrando linguagem acessível e rigor científico
- **Arquitetura:** Fluxo de busca determinística sobre a base local (`data/`) + geração via OpenRouter no Streamlit
- **Segurança:** Fidelidade estrita ao catálogo curado e travas de proteção contra tráfico (`SEG-01`)

📄 **Documentação:** [`docs/01-documentacao-agente.md`](./docs/01-documentacao-agente.md)

---

### 2. Base de Conhecimento

Arquivos estruturados na pasta [`data/`](./data/) que alimentam o repertório taxonômico, geográfico e ambiental do agente:

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| `aves_goias_catalogo.csv` | CSV | Catálogo principal de espécies de Goiás (taxonomia, biometria visual, canto, habitat e status IUCN/ICMBio) |
| `hotspots_observacao_go.json` | JSON | Unidades de conservação, parques urbanos e áreas de endemismo em Goiás com horários e regras |
| `guias_identificacao_campo.json` | JSON | Regras de desambiguação visual e comportamental para diferenciar espécies semelhantes |
| `protocolos_conservacao_etica.json` | JSON | Diretrizes de observação ética, restrições de geolocalização de ninhos e contatos de resgate (CETAS/IBAMA-GO) |

📄 **Documentação:** [`docs/02-base-conhecimento.md`](./docs/02-base-conhecimento.md)

---

### 3. Prompts do Agente

Documentação completa das instruções e comportamentos do **Seriema**:

- **System Prompt:** Regras de identidade, fidelidade à base, desambiguação proativa e bloqueio de coordenadas sensíveis
- **Exemplos de Interação:** Cenários reais de identificação em campo (ex: *Soldadinho*) e roteiros urbanos (ex: *Parques de Goiânia*)
- **Tratamento de Edge Cases:** Perguntas fora do escopo, descrições ambíguas e tentativas de obter localização de ninhos ameaçados

📄 **Documentação:** [`docs/03-prompts.md`](./docs/03-prompts.md)

---

### 4. Aplicação Funcional

Protótipo funcional desenvolvido em Python:

- **Interface Web:** Chat interativo em [Streamlit](https://streamlit.io/) com streaming de respostas e inspetor opcional do contexto recuperado
- **Integração com LLM:** Conexão via [OpenRouter](https://openrouter.ai) utilizando rotas gratuitas (`openrouter/free`, `google/gemma-4-31b-it:free`, entre outras)
- **Conexão com a Base:** Leitura dinâmica e filtragem por relevância dos arquivos da pasta `data/`

📁 **Código:** [`src/main.py`](./src/main.py) | 📄 **Guia:** [`src/README.md`](./src/README.md)

---

### 5. Avaliação e Métricas

Critérios e cenários aplicados para validar a confiabilidade do agente:

- **Assertividade:** Precisão na identificação de espécies e sugestão de hotspots de Goiás
- **Segurança:** Bloqueio efetivo de coordenadas de espécies Criticamente em Perigo (ex: *Pato-mergulhão*) e recusa de dados fora da base
- **Coerência:** Adequação dos roteiros ao ambiente, horário e nível do observador

📄 **Documentação:** [`docs/04-metricas.md`](./docs/04-metricas.md)


---

## Ferramentas Utilizadas

Todas as ferramentas abaixo possuem tiers gratuitos utilizados na construção deste projeto:

| Categoria | Ferramentas |
|-----------|-------------|
| **LLMs / Gateway** | [OpenRouter](https://openrouter.ai) (rotas `:free`), [ChatGPT](https://chatgpt.com), [Copilot](https://copilot.microsoft.com/), [Ollama](https://ollama.com) |
| **Desenvolvimento** | [Streamlit](https://streamlit.io/)|

---

## Estrutura do Repositório

```text
📁 pastamae/
│
├── 📄 README.md                              # Apresentação e visão geral do repositório
├── 📄 requirements.txt                       # Dependências Python (streamlit, openai, pandas, python-dotenv)
├── 📄 .env.example                           # Modelo de configuração da chave OpenRouter
│
├── 📁 data/                                  # Base de conhecimento sobre aves de Goiás
│   ├── aves_goias_catalogo.csv               # Catálogo taxonômico e visual (CSV)
│   ├── hotspots_observacao_go.json           # Pontos de observação em GO (JSON)
│   ├── guias_identificacao_campo.json        # Regras de desambiguação (JSON)
│   └── protocolos_conservacao_etica.json     # Protocolos ambientais e de resgate (JSON)
│
├── 📁 docs/                                  # Documentação completa do projeto
│   ├── 01-documentacao-agente.md             # Caso de uso, persona, arquitetura e segurança
│   ├── 02-base-conhecimento.md               # Estratégia de dados e contexto
│   ├── 03-prompts.md                         # System prompt, few-shot e edge cases
│   ├── 04-metricas.md                        # Avaliação, cenários de teste e métricas
│
└── 📁 src/                                   # Código-fonte da aplicação
    ├── main.py                               # Chat Streamlit + OpenRouter + consulta à pasta data/
    └── README.md                             # Instruções técnicas de execução da aplicação
```

---

## Como Executar Localmente

```bash
# 1. Acesse a pasta raiz do projeto
cd pastamae

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure sua chave gratuita do OpenRouter
cp .env.example .env
# Adicione OPENROUTER_API_KEY=sua-chave-aqui no arquivo .env

# 4. Inicie a aplicação
streamlit run src/main.py
```

## Demonstrativo Final 

https://github.com/user-attachments/assets/a4744235-0eb3-4c68-847a-bafcbab1f5e0
