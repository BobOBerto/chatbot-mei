# app.py — interface do Chatbot MEI
# Para rodar:   python -m streamlit run app.py
# Se o banco de conhecimento não existir, o app o cria sozinho na 1ª vez.
import os

import groq
import streamlit as st

import ingest
import rag

st.set_page_config(page_title="Chatbot MEI", page_icon="💼")

# 1. VERIFICAÇÕES INICIAIS

if not os.getenv("GROQ_API_KEY"):
    st.error("Configure a chave GROQ_API_KEY no arquivo .env")
    st.stop()


# 2. RECURSOS (carregados uma vez só por servidor, graças ao cache)

@st.cache_resource(show_spinner=False)
def load_resources():
    # No 1º acesso na nuvem o banco ainda não existe: cria a partir de base/
    if not rag.index_exists():
        ingest.build_index()
    return rag.get_vectorstore(), rag.get_llm()


if rag.index_exists():
    loading_message = "Preparando o chatbot..."
else:
    loading_message = (
        "Preparando a base de conhecimento pela primeira vez. "
        "Isso pode levar alguns minutos..."
    )

with st.spinner(loading_message):
    store, llm = load_resources()


# 3. BARRA LATERAL: perguntas sugeridas e limpeza da conversa

SUGGESTIONS = [
    "Qual é o limite de faturamento do MEI?",
    "Como emito o boleto DAS?",
    "O que acontece se eu atrasar o DAS?",
    "Quando entregar a declaração anual do MEI?",
    "MEI pode contratar funcionário?",
]

if "messages" not in st.session_state:
    st.session_state.messages = []  # cada item: {"role", "content", "sources"}

clicked = None
with st.sidebar:
    st.header("Perguntas frequentes")
    for suggestion in SUGGESTIONS:
        if st.button(suggestion, width="stretch"):
            clicked = suggestion
    st.divider()
    if st.button("🗑️ Limpar conversa", width="stretch"):
        st.session_state.messages = []
        st.rerun()
    st.caption(
        "Respostas baseadas em documentos da Receita Federal e do Portal do "
        "Empreendedor. Não substitui a orientação de um contador."
    )


# 4. CABEÇALHO E HISTÓRICO

st.title("💼 Chatbot MEI")
st.write("Tire dúvidas sobre MEI, DAS, declaração anual e Receita Federal.")


EMPTY_REPLY = "Não consegui gerar uma resposta agora. Tente reformular a pergunta."


def show_sources(sources):
    """Mostra as fontes usadas numa caixa que abre e fecha."""
    if sources:
        with st.expander("📄 Fontes consultadas"):
            for src in sources:
                st.markdown(f"- {src}")


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        show_sources(msg.get("sources"))


# 5. NOVA PERGUNTA (digitada ou clicada na barra lateral)

question = st.chat_input("Digite sua pergunta...") or clicked

if question:
    with st.chat_message("user"):
        st.markdown(question)

    # Últimas trocas da conversa, para o bot entender perguntas como "e em 2027?"
    recent = st.session_state.messages[-4:]
    history = "\n".join(
        f"{'Usuário' if m['role'] == 'user' else 'Assistente'}: {m['content'][:500]}"
        for m in recent
    )
    # Pergunta anterior do usuário, para a busca manter o assunto
    previous = next(
        (m["content"] for m in reversed(recent) if m["role"] == "user"), ""
    )
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("assistant"):
        try:
            with st.spinner("Consultando a base..."):
                docs = rag.retrieve(store, f"{previous}\n{question}".strip())
                prompt = rag.build_prompt(question, rag.format_context(docs), history)

            # A resposta aparece aos poucos (streaming)
            answer = st.write_stream(chunk.content for chunk in llm.stream(prompt))
            if not isinstance(answer, str):  # sem nenhum pedaço de texto
                answer = "".join(str(part) for part in answer or [])

            # Resposta vazia (ex.: o modelo gastou os tokens só raciocinando):
            # avisa o usuário e grava o aviso no histórico, no lugar do vazio
            if not answer.strip():
                answer = EMPTY_REPLY
                st.markdown(answer)

            # Caixa de fontes só quando a própria resposta traz "Fontes:"
            # (recusas, cumprimentos e respostas vazias não mostram fontes).
            # Mesmos nomes legíveis do prompt (rag.citation), sem repetição.
            if "Fontes:" in answer:
                sources = list(dict.fromkeys(rag.citation(d.metadata) for d in docs))
            else:
                sources = []
            show_sources(sources)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer, "sources": sources}
            )
        except Exception as error:
            # Limite de uso da Groq (429), mesmo depois do modelo reserva:
            # mensagem simples, sem o texto técnico da API
            if isinstance(error, groq.RateLimitError) or getattr(error, "status_code", None) == 429:
                st.warning(
                    "O assistente atingiu o limite de uso no momento. "
                    "Tente novamente em alguns minutos."
                )
            else:
                st.error(f"Erro ao responder: {error}")
