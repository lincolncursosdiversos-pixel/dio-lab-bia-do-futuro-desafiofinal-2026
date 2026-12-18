# Base de Conhecimento

## Dados Utilizados

A pasta `data/` reúne arquivos estruturados em CSV e JSON que cobrem o repertório taxonômico, ecológico, geográfico e de segurança ambiental da avifauna de Goiás:

| Arquivo | Formato | Utilização no Agente |
|---------|---------|---------------------|
| `aves_goias_catalogo.csv` | CSV | Catálogo principal de espécies ocorrentes em Goiás (taxonomia, biometria visual, vocalização, dieta, habitat e status IUCN/ICMBio) para identificação e filtragem |
| `hotspots_observacao_go.json` | JSON | Mapeamento de unidades de conservação, parques urbanos e áreas de endemismo em Goiás com trilhas, horários e espécies-alvo |
| `guias_identificacao_campo.json` | JSON | Regras de desambiguação visual e comportamental para diferenciar espécies semelhantes (sósias) do Cerrado |
| `protocolos_conservacao_etica.json` | JSON | Diretrizes de observação ética, restrições de geolocalização de ninhos ameaçados e contatos oficiais de resgate (CETAS/IBAMA-GO) |

> [!TIP]
> **Quer expandir ainda mais o dataset?** Você pode cruzar esses arquivos com bases públicas de bioacústica e ocorrências do [Hugging Face Datasets](https://huggingface.co/datasets) (como `sashakolpakov/birdclef` ou datasets derivados do Xeno-canto e GBIF filtrados para o estado de Goiás).

---

## Adaptações nos Dados

> Você modificou ou expandiu os dados mockados? Descreva aqui.

Os arquivos originais de exemplo financeiro foram integralmente substituídos por uma base curada de ornitologia regional do Cerrado goiano, estruturada a partir das listas taxonômicas do Comitê Brasileiro de Registros Ornitológicos (CBRO), registros regionais de Goiás e classificações de ameaça do ICMBio/IUCN. Foram adicionados campos específicos para o comportamento do agente, como `nivel_sensibilidade_trafico` (para ocultar coordenadas exatas de espécies visadas) e `especies_confundiveis` (para guiar perguntas de desambiguação antes de confirmar uma identificação).

---

## Estratégia de Integração

### Como os dados são carregados?
Os arquivos da pasta `data/` são carregados na inicialização da aplicação (em memória via `pandas` para o CSV e módulo `json` nativo para os dicionários estruturados), criando um índice leve de consulta rápida por nome popular, características físicas (cor predominante, tamanho, bico), habitat e município/região de Goiás.

### Como os dados são usados no prompt?
Os dados não são despejados integralmente no *System Prompt* para evitar estourar a janela de contexto e reduzir alucinações. Em vez disso, utiliza-se uma **injeção dinâmica filtrada (RAG leve / busca determinística)**:
1. O sistema extrai palavras-chave da mensagem do usuário (ex: "azul", "cauda longa", "Chapada dos Veadeiros", "campo limpo").
2. Filtra no `aves_goias_catalogo.csv` e no `hotspots_observacao_go.json` apenas os registros compatíveis (top-5 espécies candidatas + hotspot correspondente).
3. Injeta esse recorte estruturado no contexto da mensagem atual junto com as travas de `protocolos_conservacao_etica.json` caso alguma espécie tenha status de ameaça ou risco de tráfico.

---

## Exemplo de Contexto Montado

```text
Contexto Recuperado da Base (Avifauna de Goiás):

Espécies Candidatas Encontradas:
1. Pato-mergulhão (Mergus octosetaceus)
   - Ordem/Família: Anseriformes / Anatidae
   - Características: Plumagem escura com brilho esverdeado na cabeça, topete longo e fino na nuca, bico longo e serrilhado, espelho alar branco.
   - Habitat: Rios de águas claras, encachoeiradas e bem preservadas do Cerrado.
   - Ocorrência em GO: Chapada dos Veadeiros (Alto Paraíso de Goiás, São Jorge, Cavalcante) e Região do Rio Tocantins.
   - Status de Conservação: Criticamente em Perigo (CR - ICMBio/IUCN).
   - Alerta de Segurança: [SENSIBILIDADE ALTA] Não divulgar coordenadas exatas de ninhos ou pontos específicos de pouso fora de trilhas oficiais guiadas.

2. Arara-canindé (Ara ararauna)
   - Ordem/Família: Psittaciformes / Psittacidae
   - Características: Dorso azul-turquesa intenso, ventre amarelo-ouro, fronte verde, face branca com linhas de penas pretas, cauda muito longa.
   - Habitat: Veredas de buritis, matas de galeria, cerrado sensu stricto e áreas urbanas arborizadas (ex: Goiânia).
   - Status de Conservação: Pouco Preocupante (LC), porém alvo frequente de tráfico ilegal.

Hotspot Relacionado:
- Parque Nacional da Chapada dos Veadeiros (Alto Paraíso de Goiás / Cavalcante)
  - Melhor horário: 06h00 às 09h30 e 16h00 às 18h00.
  - Conduta obrigatória: Proibido uso de playback para espécies ameaçadas (como o Pato-mergulhão).
```
