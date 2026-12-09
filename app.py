# app.py — interface do Chatbot MEI
# Antes da 1ª execução, crie o banco:   python ingest.py
# Para rodar:                           python -m streamlit run app.py
import os

import streamlit as st

import rag

st.set_page_config(page_title="Chatbot MEI", page_icon="💼")

# 1. VERIFICAÇÕES INICIAIS

if not os.getenv("GROQ_API_KEY"):
    st.error("Configure a chave GROQ_API_KEY no arquivo .env")
    st.stop()

if not os.path.exists(rag.CHROMA_DIR):
    st.error("Banco de conhecimento não encontrado. Rode antes: python ingest.py")
    st.stop()


# 2. RECURSOS (carregados uma vez só, graças ao cache)

@st.cache_resource
def load_resources():
    retriever = rag.get_vectorstore().as_retriever(search_kwargs={"k": rag.TOP_K})
    return retriever, rag.get_llm()


with st.spinner("Preparando o chatbot..."):
    retriever, llm = load_resources()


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
                docs = retriever.invoke(f"{previous}\n{question}".strip())
                prompt = rag.build_prompt(question, rag.format_context(docs), history)

            # A resposta aparece aos poucos (streaming)
            answer = st.write_stream(chunk.content for chunk in llm.stream(prompt))

            # Lista de fontes, sem repetição
            sources = list(dict.fromkeys(
                f"{d.metadata.get('arquivo')} — {d.metadata.get('ano')}, "
                f"p. {d.metadata.get('pagina')}"
                for d in docs
            ))
            show_sources(sources)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer, "sources": sources}
            )
        except Exception as error:
            st.error(f"Erro ao responder: {error}")
