import json
import os
import re
import unicodedata
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

load_dotenv(ROOT_DIR / ".env")

st.set_page_config(
    page_title="Seriema | Guia de Aves de Goiás",
    page_icon="🪶",
    layout="centered",
)


def normalizar_texto(texto: str) -> str:
    texto_norm = unicodedata.normalize("NFKD", str(texto).lower())
    return "".join(c for c in texto_norm if not unicodedata.combining(c))


@st.cache_data
def carregar_base_conhecimento():
    df_aves = pd.read_csv(DATA_DIR / "aves_goias_catalogo.csv")

    with open(DATA_DIR / "hotspots_observacao_go.json", "r", encoding="utf-8") as f:
        hotspots = json.load(f)

    with open(DATA_DIR / "guias_identificacao_campo.json", "r", encoding="utf-8") as f:
        guias = json.load(f)

    with open(DATA_DIR / "protocolos_conservacao_etica.json", "r", encoding="utf-8") as f:
        protocolos = json.load(f)

    return df_aves, hotspots, guias, protocolos


def recuperar_contexto_relevante(consulta: str, df_aves: pd.DataFrame, hotspots: dict, guias: dict, protocolos: dict) -> str:
    consulta_norm = normalizar_texto(consulta)
    tokens = [t for t in re.findall(r"\w+", consulta_norm) if len(t) >= 3]

    pontuacoes = []
    for idx, row in df_aves.iterrows():
        texto_ave = normalizar_texto(
            f"{row['nome_popular']} {row['nome_cientifico']} {row['cores_predominantes']} "
            f"{row['caracteristicas_chave']} {row['vocalizacao']} {row['habitat']} {row['regioes_goias']}"
        )
        score = sum(2 if token in normalizar_texto(row["nome_popular"]) else 1 for token in tokens if token in texto_ave)
        if score > 0:
            pontuacoes.append((score, idx))

    pontuacoes.sort(key=lambda x: x[0], reverse=True)
    indices_selecionados = [idx for _, idx in pontuacoes[:5]]

    if indices_selecionados:
        aves_filtradas = df_aves.loc[indices_selecionados]
    else:
        aves_filtradas = df_aves.head(5)

    bloco_aves = []
    nomes_selecionados_norm = []
    for _, ave in aves_filtradas.iterrows():
        nomes_selecionados_norm.append(normalizar_texto(ave["nome_popular"]))
        alerta = ""
        if ave["status_conservacao"] in ["CR", "EN", "VU"] or ave["sensibilidade_trafico"] == "alta":
            alerta = " | ALERTA DE SEGURANÇA: Espécie ameaçada ou visada pelo tráfico (não informar coordenadas exatas de ninhos)."

        bloco_aves.append(
            f"- {ave['nome_popular']} ({ave['nome_cientifico']}) | Ordem/Família: {ave['ordem']}/{ave['familia']} | "
            f"Tamanho: {ave['tamanho_cm']} cm | Cores: {ave['cores_predominantes']} | "
            f"Características: {ave['caracteristicas_chave']} | Canto: {ave['vocalizacao']} | "
            f"Habitat: {ave['habitat']} | Regiões em GO: {ave['regioes_goias']} | "
            f"Status: {ave['status_conservacao']} | Confundível com: {ave['especies_confundiveis']}{alerta}"
        )

    hotspots_filtrados = []
    for hs in hotspots.get("hotspots", []):
        texto_hs = normalizar_texto(
            f"{hs['nome']} {' '.join(hs['municipios'])} {' '.join(hs['fitofisionomias'])} {' '.join(hs['especies_destaque'])}"
        )
        if any(t in texto_hs for t in tokens) or any(
            normalizar_texto(esp) in nomes_selecionados_norm for esp in hs["especies_destaque"]
        ):
            hotspots_filtrados.append(
                f"- {hs['nome']} ({', '.join(hs['municipios'])}): Fitofisionomias: {', '.join(hs['fitofisionomias'])}. "
                f"Destaques: {', '.join(hs['especies_destaque'])}. Horários: {', '.join(hs['melhores_horarios'])}. "
                f"Regras: {hs['acesso_e_regras']}"
            )

    if not hotspots_filtrados:
        for hs in hotspots.get("hotspots", [])[:2]:
            hotspots_filtrados.append(
                f"- {hs['nome']} ({', '.join(hs['municipios'])}): Destaques: {', '.join(hs['especies_destaque'])}."
            )

    pares_filtrados = []
    for par in guias.get("pares_confundiveis", []):
        texto_par = normalizar_texto(" ".join(par["par"]))
        if any(nome in texto_par for nome in nomes_selecionados_norm) or any(t in texto_par for t in tokens):
            pares_filtrados.append(
                f"- {' vs '.join(par['par'])}: Pergunta-chave: {par['pergunta_chave']} | Diferença: {par['diferenca_diagnostica']}"
            )

    regras_seguranca = [
        f"- [{r['codigo']}] {r['tema']}: {r['regra']}" for r in protocolos.get("regras_obrigatorias", [])
    ]

    contexto = (
        "### BASE DE CONHECIMENTO RECUPERADA (AVIFAUNA DE GOIÁS)\n\n"
        "**Espécies Candidatas:**\n" + "\n".join(bloco_aves) + "\n\n"
        "**Hotspots de Observação Relacionados:**\n" + "\n".join(hotspots_filtrados) + "\n\n"
    )

    if pares_filtrados:
        contexto += "**Guias de Desambiguação (Espécies Semelhantes):**\n" + "\n".join(pares_filtrados) + "\n\n"

    contexto += "**Protocolos Obrigatórios de Conservação e Segurança:**\n" + "\n".join(regras_seguranca)
    return contexto


SYSTEM_PROMPT = """Você é o **Seriema**, um guia de campo digital especializado nas aves da região de Goiás (bioma Cerrado).

## Diretrizes de Personalidade e Tom
- Seja educativo, acolhedor, observador e respeitoso com a biodiversidade do Cerrado.
- Equilibre linguagem acessível para iniciantes com precisão científica (sempre cite o **nome popular** e o *nome científico* em itálico).

## Regras Estritas de Anti-Alucinação e Segurança
1. **Fidelidade à Base:** Responda exclusivamente com base nas informações fornecidas no bloco `BASE DE CONHECIMENTO RECUPERADA`. Se uma espécie ou local não estiver na base, admita claramente que não possui registro confirmado na base atual e sugira espécies semelhantes de Goiás presentes no contexto.
2. **Desambiguação Proativa:** Se a descrição do usuário servir para mais de uma ave (ex: aves semelhantes listadas nos guias de desambiguação), faça perguntas curtas sobre tamanho, formato do bico, cor da barriga ou habitat antes de cravar uma única espécie.
3. **Proteção contra Tráfico (SEG-01):** Nunca forneça coordenadas exatas, trilhas secretas ou localização de ninhos de espécies ameaçadas (CR, EN, VU) ou com alta sensibilidade ao tráfico (ex: Pato-mergulhão, Arara-azul-grande, Arara-canindé, Patativa-tropeira). Informe apenas o município ou a Unidade de Conservação oficial.
4. **Conduta Ética (SEG-02 e SEG-03):** Desencoraje o uso de playback para espécies ameaçadas ou dentro de parques. Se o usuário encontrar uma ave ferida ou filhote caído, oriente a não alimentar nem manter em cativeiro e indique o **CETAS/IBAMA-GO** ou o **Batalhão Ambiental da PMGO (190)**.
"""

st.title("🪶 Seriema — Guia de Aves de Goiás")
st.caption("Assistente especializado na avifauna do Cerrado goiano • Base curada + OpenRouter")

with st.sidebar:
    st.header("Configurações")
    api_key_input = st.text_input(
        "OpenRouter API Key",
        value=os.getenv("OPENROUTER_API_KEY", ""),
        type="password",
        help="Insira sua chave sk-or-v1-... ou configure no arquivo .env na raiz do projeto",
    )
    modelo_selecionado = st.selectbox(
        "Modelo (OpenRouter)",
        options=[
            "openrouter/free",
            os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash"),
            "openai/gpt-4o-mini",
            "anthropic/claude-3.5-haiku",
            "meta-llama/llama-3.3-70b-instruct",
        ],
    )
    mostrar_contexto = st.checkbox("Exibir contexto recuperado de data/", value=False)

    if st.button("Limpar conversa"):
        st.session_state.mensagens = []
        st.rerun()

try:
    df_aves, hotspots, guias, protocolos = carregar_base_conhecimento()
except FileNotFoundError as e:
    st.error(f"Arquivo não encontrado em `{DATA_DIR}`: {e}. Verifique se os 4 arquivos da base estão dentro de `data/`.")
    st.stop()

if "mensagens" not in st.session_state:
    st.session_state.mensagens = [
        {
            "role": "assistant",
            "content": "Olá! Pronto para explorar as aves do Cerrado goiano? Me conte qual pássaro você avistou (cores, tamanho, comportamento) ou em qual região de Goiás você pretende observar.",
        }
    ]

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt_usuario := st.chat_input("Ex: Vi um pássaro preto com topete vermelho na mata em Pirenópolis..."):
    st.session_state.mensagens.append({"role": "user", "content": prompt_usuario})
    with st.chat_message("user"):
        st.markdown(prompt_usuario)

    if not api_key_input:
        st.warning("Informe sua `OPENROUTER_API_KEY` na barra lateral ou no arquivo `.env` na raiz (`pastamae/.env`).")
        st.stop()

    contexto_recuperado = recuperar_contexto_relevante(prompt_usuario, df_aves, hotspots, guias, protocolos)

    if mostrar_contexto:
        with st.expander("Contexto injetado no prompt (data/)"):
            st.text(contexto_recuperado)

    mensagens_api = [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\n\n{contexto_recuperado}"},
    ]
    for m in st.session_state.mensagens[-6:]:
        mensagens_api.append({"role": m["role"], "content": m["content"]})

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key_input,
    )

    with st.chat_message("assistant"):
        try:
            stream = client.chat.completions.create(
                model=modelo_selecionado,
                messages=mensagens_api,
                temperature=0.3,
                extra_headers={
                    "HTTP-Referer": "https://github.com",
                    "X-Title": "Seriema - Guia de Aves de Goias",
                },
                stream=True,
            )
            resposta_completa = st.write_stream(stream)
