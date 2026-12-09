# rag.py — configuração e peças do RAG, compartilhadas por ingest.py e app.py

# O Chroma exige SQLite 3.35+, e o Linux do Streamlit Community Cloud pode ter
# um mais antigo. Lá o requirements.txt instala o pysqlite3-binary, que traz um
# SQLite novo; aqui ele passa a responder pelo nome "sqlite3". Precisa vir
# antes de qualquer import do Chroma. No Windows o pacote não existe e nada muda.
import sys

try:
    import pysqlite3

    sys.modules["sqlite3"] = pysqlite3
except ImportError:
    pass

import os
import re
from datetime import date

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_groq import ChatGroq

# Pasta onde estão estes arquivos .py
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# Carrega o .env que fica na raiz do projeto
load_dotenv(os.path.join(PROJECT_DIR, ".env"))

# Pasta com os PDFs da Receita (base/, dentro do repositório, para o deploy).
# Caminho relativo ao projeto.
DOCS_DIR = os.path.abspath(
    os.path.join(PROJECT_DIR, os.getenv("DOCS_DIR", "base"))
)

# Notas de atualização escritas à mão (dentro do repositório)
NOTES_DIR = os.path.join(PROJECT_DIR, "conhecimento")

# Fatos que entram em TODO prompt, independentemente da busca. É .txt de
# propósito: o ingest.py só indexa os .md desta pasta.
ESSENTIAL_FACTS_FILE = os.path.join(NOTES_DIR, "fatos_essenciais.txt")

# Onde o banco vetorial fica salvo. Pode vir do .env (ou dos secrets da nuvem).
# Sem a variável: no Windows, uma pasta fora do projeto, porque o Chroma não
# consegue reabrir o índice quando o caminho tem acento (ex.: "Estágio"); no
# Linux (Streamlit Community Cloud), chroma_db/ dentro do projeto (ignorado pelo Git).
DEFAULT_CHROMA_DIR = "C:/chroma/chatbot-mei" if sys.platform == "win32" else "chroma_db"
CHROMA_DIR = os.path.abspath(
    os.path.join(PROJECT_DIR, os.getenv("CHROMA_DIR") or DEFAULT_CHROMA_DIR)
)
COLLECTION = "mei_receita"

# Arquivo gravado só quando o ingest termina: sem ele, o índice está incompleto
INDEX_DONE_FILE = os.path.join(CHROMA_DIR, "indice_completo.txt")

# Modelo de embeddings multilíngue: entende português melhor que o all-MiniLM
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Modelo de linguagem na Groq
LLM_MODEL = "openai/gpt-oss-120b"

# Quantos trechos buscar para cada pergunta
TOP_K = 10  # trechos curtos (~400 caracteres): 10 cabem no espaço de 4 dos antigos

# Quantas dessas vagas ficam reservadas para as fontes de atualização
# (notas de conhecimento/ e os PDFs abaixo), que prevalecem sobre os PDFs antigos
UPDATE_K = 3

# PDFs que trazem mudanças recentes. As notas .md já contam como atualização.
UPDATE_PDFS = {"Lei Complementar n 238-2026.pdf"}

# PDFs sobre o MEI em si. Também ganham vagas reservadas, porque o IRPF tem
# 83% dos trechos do índice e tende a ocupar toda a busca geral.
MEI_PDFS = [
    "MEI - 2026 - Perguntas e Respostas.pdf",
    "MEI e SIMEI - 2025 - Perguntas e Respostas.pdf",
    "Exclusão do Simples Nacional - 2026.pdf",
]
MEI_K = 2

# MMR (Relevância Marginal Máxima): entre os FETCH_K trechos mais parecidos,
# escolhe os que trazem informação nova, para não repetir o mesmo assunto.
# MMR_LAMBDA perto de 1 = mais relevância; perto de 0 = mais variedade.
FETCH_K = 20
MMR_LAMBDA = 0.7

# Resposta fixa para perguntas fora do tema. O app.py reconhece o início dela
# para não mostrar as fontes nesses casos.
OFF_TOPIC_START = "Desculpe, essa pergunta foge do meu tema."
OFF_TOPIC_REPLY = (
    f"{OFF_TOPIC_START} Posso ajudar com dúvidas sobre MEI, Simples Nacional "
    "e obrigações com a Receita Federal."
)


def year_from_filename(filename: str) -> str:
    """Extrai o ano do nome do arquivo (ex.: 'MEI - 2026 - ...pdf' -> '2026')."""
    match = re.search(r"(20\d{2})", filename)
    return match.group(1) if match else "sem data"


def get_embeddings():
    """Modelo que transforma textos em vetores. Na 1ª vez, baixa ~220 MB.

    O FastEmbed roda o modelo em ONNX, sem o PyTorch: bem mais leve, o que
    cabe na memória do Streamlit Community Cloud.
    """
    return FastEmbedEmbeddings(model_name=EMBEDDING_MODEL)


def index_exists() -> bool:
    """True se o banco vetorial foi criado por completo a partir da base atual.

    A 1ª linha do marcador é a assinatura dos arquivos da base no momento da
    indexação. Se algum PDF ou nota mudou desde então, o índice está velho.
    """
    if not os.path.isfile(INDEX_DONE_FILE):
        return False
    import ingest  # aqui dentro: o ingest.py também importa este módulo

    with open(INDEX_DONE_FILE, encoding="utf-8") as marker:
        saved = marker.readline().strip()
    return saved == ingest.base_signature()


def get_vectorstore(embeddings=None):
    """Abre o banco vetorial salvo em disco."""
    return Chroma(
        collection_name=COLLECTION,
        embedding_function=embeddings or get_embeddings(),
        persist_directory=CHROMA_DIR,
    )


def retrieve(store, query: str):
    """Busca os trechos da pergunta, com vagas reservadas.

    Ordem: UPDATE_K vagas para as atualizações (senão os PDFs antigos escondem
    a regra nova, ex.: LC 238/2026), MEI_K vagas para os PDFs do MEI (senão o
    IRPF ocupa tudo) e o resto da busca geral, até TOP_K, sem repetir trechos.
    As buscas do MEI e a geral usam MMR, para não repetir o mesmo assunto.
    A das atualizações não: a nota é pequena e dividida por assunto, e lá o
    MMR trocava o trecho certo (ex.: o teto de 2027) por outro "diferente".
    """
    # Transforma a pergunta em vetor uma vez só e reaproveita nas três buscas
    vector = store.embeddings.embed_query(query)

    def search(k, filter=None):
        return store.max_marginal_relevance_search_by_vector(
            vector, k=k, fetch_k=FETCH_K, lambda_mult=MMR_LAMBDA, filter=filter
        )

    groups = [
        store.similarity_search_by_vector(vector, k=UPDATE_K, filter={"atualizacao": True}),
        search(MEI_K, {"arquivo": {"$in": MEI_PDFS}}),
        search(TOP_K),
    ]

    picked, seen = [], set()
    for docs in groups:
        for doc in docs:
            key = (doc.metadata.get("arquivo"), doc.page_content)
            if key not in seen and len(picked) < TOP_K:
                seen.add(key)
                picked.append(doc)
    return picked


def get_llm():
    """Modelo de linguagem da Groq. Temperatura 0 = respostas mais consistentes."""
    return ChatGroq(model=LLM_MODEL, temperature=0, max_tokens=2048)


def citation(meta: dict) -> str:
    """Citação de um trecho, só com o que está nos metadados.

    PDFs: (arquivo, ano, página N). Notas de atualização não têm página:
    (arquivo, ano).
    """
    page = meta.get("pagina")
    parts = [str(meta.get("arquivo")), str(meta.get("ano"))]
    if page not in (None, "", "-"):
        parts.append(f"página {page}")
    return "(" + ", ".join(parts) + ")"


def format_context(docs) -> str:
    """Junta os trechos recuperados, cada um com a citação pronta para copiar."""
    parts = []
    for i, doc in enumerate(docs, start=1):
        parts.append(f"Trecho {i}\nCitação: {citation(doc.metadata)}\n{doc.page_content}")
    return "\n\n".join(parts)


def load_essential_facts() -> str:
    """Lê os fatos essenciais (um por linha). Sem o arquivo, volta vazio."""
    if not os.path.isfile(ESSENTIAL_FACTS_FILE):
        return ""
    with open(ESSENTIAL_FACTS_FILE, encoding="utf-8") as facts:
        lines = [line.strip() for line in facts if line.strip()]
    return "\n".join(f"- {line}" for line in lines)


def build_prompt(question: str, context: str, history: str = "") -> str:
    """Monta as instruções enviadas ao modelo."""
    today = date.today().strftime("%d/%m/%Y")
    facts = load_essential_facts() or "(nenhum)"
    return f"""Você é o assistente virtual de atendimento sobre MEI (Microempreendedor
Individual) e obrigações com a Receita Federal. Hoje é {today}.

Regras:
0. Primeiro, veja se a pergunta é sobre MEI, Simples Nacional, Receita Federal,
   impostos ou obrigações de pequenos negócios (pode ser uma continuação da
   conversa). Se NÃO for (ex.: geografia, receitas culinárias, esportes), não
   tente responder, não use os trechos e não cite fontes. Responda apenas,
   exatamente, com esta frase:
   "{OFF_TOPIC_REPLY}"
1. Responda em português do Brasil, em linguagem simples, para um empreendedor leigo.
2. Use APENAS as informações dos "Fatos essenciais" e dos trechos abaixo. Os fatos
   essenciais valem sempre e prevalecem sobre os trechos. Se a resposta não estiver
   em nenhum deles, diga que não encontrou essa informação na base e sugira o
   Portal do Empreendedor (gov.br/mei) ou a Receita Federal.
3. Os trechos têm anos diferentes. Se houver conflito, prevalece o mais recente,
   e as "Notas de atualização" prevalecem sobre os PDFs. Diga de que ano é a informação.
4. Cite as fontes no fim da resposta copiando EXATAMENTE a linha "Citação" dos
   trechos que você usou. Nunca invente, deduza ou altere um número de página:
   se a citação não tem página, cite sem página. A página vem SOMENTE da linha
   "Citação". Números no meio do texto de um trecho (ex.: "326. O MEI pode
   contratar...", "108.") são números de PERGUNTA do documento, não de página.
   Nunca cite pelo número do trecho (ex.: "Trecho 3" ou "fonte 6") e não
   acrescente nada depois da citação.
5. Você não é contador nem advogado. Em casos específicos ou de risco, recomende
   procurar um contador ou a Receita Federal.

Conversa até agora:
{history or "(início da conversa)"}

Fatos essenciais (sempre válidos, prevalecem sobre os trechos):
{facts}

Trechos da base de conhecimento:
{context}

Pergunta: {question}
"""
