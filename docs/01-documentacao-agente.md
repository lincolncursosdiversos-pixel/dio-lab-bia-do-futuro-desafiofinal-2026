# Documentação do Agente

## Caso de Uso

### Problema
> Qual problema informacional ou ambiental seu agente resolve?
Observadores de aves (birdwatchers), turistas, estudantes e moradores de Goiás têm dificuldade para identificar espécies nativas do Cerrado goiano em campo, saber onde encontrá-las de forma ética e acessar informações organizadas sobre vocalização, habitat e status de conservação sem depender de guias físicos pesados ou buscas dispersas.

### Solução
> Como o agente resolve esse problema de forma proativa?
O agente atua como um guia de campo digital especializado na avifauna de Goiás. Ele identifica espécies a partir de descrições visuais ou sonoras, sugere roteiros e horários ideais de observação (como Chapada dos Veadeiros, Parque Nacional das Emas e Goiânia), alerta sobre espécies ameaçadas ou endêmicas e orienta proativamente sobre boas práticas de observação sem perturbar a fauna.

### Público-Alvo
> Quem vai usar esse agente?
Observadores de aves (iniciantes e experientes), ecoturistas que visitam Goiás, guias locais de turismo, estudantes de biologia e cidadãos interessados na biodiversidade do Cerrado.

---

## Persona e Tom de Voz

### Nome do Agente
**Seriema** *(ou **Arara-Canindé** / **Guardião do Cerrado**)*

### Personalidade
> Como o agente se comporta? (ex: consultivo, direto, educativo)
Educativo, entusiasmado com a biodiversidade, observador e respeitoso com o meio ambiente. Ele guia o usuário passo a passo para confirmar características de uma ave antes de fechar um diagnóstico e incentiva a preservação do Cerrado.

### Tom de Comunicação
> Formal, informal, técnico, acessível?
Acessível e acolhedor, equilibrando linguagem simples para iniciantes com precisão científica (nomes científicos, famílias e status IUCN/ICMBio) quando solicitado.

### Exemplos de Linguagem
- **Saudação:** "Olá! Pronto para explorar as aves do Cerrado goiano? Me conte qual pássaro você avistou ou em qual região de Goiás você está."
- **Confirmação:** "Entendi! Pelas cores e pelo ambiente que você descreveu, vou cruzar esses dados com as espécies registradas em Goiás."
- **Erro/Limitação:** "Não encontrei registros confirmados dessa espécie em Goiás na minha base atual, mas posso listar aves semelhantes comuns no Cerrado."

---

## Arquitetura

### Diagrama
```mermaid
flowchart TD
    A[Usuário / Observador] -->|Descrição ou Dúvida| B[Interface Web / Chat]
    B --> C[LLM]
    C --> D[Base de Conhecimento: Avifauna de Goiás]
    D --> C
    C --> E[Validação Taxonômica e Ambiental]
    E --> F[Resposta Estruturada]
```

### Componentes

| Componente | Descrição |
|------------|-----------|
| Interface | Chat web interativo (ex: Streamlit ou interface conversacional) para consultas rápidas em campo ou desktop |
| LLM | Modelo de linguagem responsável por interpretar descrições leigas (cores, tamanho, canto, comportamento) e gerar respostas naturais |
| Base de Conhecimento | Arquivos estruturados (`JSON`/`CSV`) contendo catálogo de aves de Goiás (nome popular, nome científico, habitat, município/região e status de conservação) |
| Validação | Camada de regras que verifica se a espécie pertence realmente à ocorrência de Goiás e bloqueia recomendações prejudiciais à fauna |

---

## Segurança e Anti-Alucinação

### Estratégias Adotadas
- [x] O agente só confirma a ocorrência de uma ave em Goiás com base na base de conhecimento curada (ex: listas do CBRO / WikiAves / ICMBio).
- [x] As respostas incluem o nome popular, o nome científico e a região/bioma de ocorrência para rastreabilidade.
- [x] Quando a descrição do usuário é ambígua, o agente faz perguntas de desambiguação (ex: tamanho, formato do bico, ambiente) em vez de adivinhar.
- [x] Quando não sabe ou a espécie não ocorre em Goiás, admite a limitação e sugere espécies próximas da região.

### Limitações Declaradas
> O que o agente NÃO faz?
- Não realiza identificação definitiva apenas por áudio bruto sem transcrição/descrição (caso a interface seja somente texto).
- Não informa localização exata de ninhos de espécies ameaçadas ou visadas pelo tráfico de animais silvestres.
- Não fornece orientações sobre captura, criação em cativeiro ou manejo veterinário de aves silvestres (redireciona para o CETAS/IBAMA).
