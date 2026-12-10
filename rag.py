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

import groq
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

# Versão do formato do índice. Aumente quando mudar o que o ingest.py grava
# (metadados, divisão em trechos): o app recria o índice mesmo sem mudança
# nos arquivos. 2 = trechos das notas com o título da seção ("secao").
INDEX_VERSION = 2

# Modelo de embeddings multilíngue: entende português melhor que o all-MiniLM
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Modelo de linguagem na Groq
LLM_MODEL = "openai/gpt-oss-120b"
# Modelo reserva, usado só quando o principal estoura o limite de uso (429).
# Na Groq, cada modelo tem a sua linha de limites (no plano gratuito, 200 mil
# tokens por dia para cada um dos dois).
LLM_FALLBACK_MODEL = "openai/gpt-oss-20b"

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


# Siglas que o modelo de embeddings só reconhece bem em maiúsculas (ou na
# grafia usual). Ex.: "mei" minúsculo não ficava perto dos trechos com "MEI".
ACRONYMS = {
    "mei": "MEI", "dasn": "DASN", "simei": "Simei", "pgmei": "PGMEI",
    "ccmei": "CCMEI", "cnpj": "CNPJ", "cpf": "CPF", "inss": "INSS",
    "fgts": "FGTS", "irpf": "IRPF", "icms": "ICMS", "iss": "ISS",
}
ACRONYM_PATTERN = re.compile(r"\b(" + "|".join(ACRONYMS) + r")\b", re.IGNORECASE)

# "das" é também contração de "de + as" ("data das declarações"). Só vira a
# sigla DAS depois destas palavras ou no fim da frase.
DAS_PREVIOUS_WORDS = {
    "um", "o", "do", "no", "ao", "pagar", "pago", "paguei", "emitir", "gerar",
    "boleto", "guia", "atrasar", "atrasado", "atraso", "valor",
}
DAS_PATTERN = re.compile(r"\bdas\b", re.IGNORECASE)


def normalize_query(text: str) -> str:
    """Escreve as siglas do MEI do jeito que aparecem nos documentos.

    Usada só na busca (retrieve): o prompt continua com a pergunta original.
    "me" nunca muda, porque as regras usam limites de palavra (\\b).
    """
    text = ACRONYM_PATTERN.sub(lambda m: ACRONYMS[m.group(1).lower()], text)

    def fix_das(match):
        before = re.search(r"(\w+)\W*$", text[: match.start()])
        previous = before.group(1).lower() if before else ""
        is_last_word = not re.search(r"\w", text[match.end():])
        if previous in DAS_PREVIOUS_WORDS or is_last_word:
            return "DAS"
        return match.group(0)

    return DAS_PATTERN.sub(fix_das, text)


def retrieve(store, query: str):
    """Busca os trechos da pergunta, com vagas reservadas.

    Ordem: UPDATE_K vagas para as atualizações (senão os PDFs antigos escondem
    a regra nova, ex.: LC 238/2026), MEI_K vagas para os PDFs do MEI (senão o
    IRPF ocupa tudo) e o resto da busca geral, até TOP_K, sem repetir trechos.
    As buscas do MEI e a geral usam MMR, para não repetir o mesmo assunto.
    A das atualizações não: a nota é pequena e dividida por assunto, e lá o
    MMR trocava o trecho certo (ex.: o teto de 2027) por outro "diferente".
    """
    # Transforma a pergunta em vetor uma vez só e reaproveita nas três buscas.
    # Antes, escreve as siglas em maiúsculas ("mei" -> "MEI").
    vector = store.embeddings.embed_query(normalize_query(query))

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
    """Modelo de linguagem da Groq, com um reserva para quando acabar a cota.

    Temperatura 0 = respostas mais consistentes. O gpt-oss "pensa" antes de
    responder, e esse raciocínio conta no max_tokens: com 2048 tokens e o
    raciocínio no padrão, às vezes não sobrava nada e a resposta saía vazia.
    Por isso: raciocínio "low" e 4096 tokens. Se o modelo principal responder
    com erro de limite (429), a mesma pergunta vai para o reserva, com os
    mesmos parâmetros. Outros erros não trocam de modelo.
    """
    params = {"temperature": 0, "max_tokens": 4096, "reasoning_effort": "low"}
    main = ChatGroq(model=LLM_MODEL, **params)
    fallback = ChatGroq(model=LLM_FALLBACK_MODEL, **params)
    return main.with_fallbacks([fallback], exceptions_to_handle=(groq.RateLimitError,))


# Nomes legíveis dos PDFs, para as fontes mostradas ao usuário
PDF_NAMES = {
    "MEI - 2026 - Perguntas e Respostas.pdf":
        "Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026)",
    "MEI e SIMEI - 2025 - Perguntas e Respostas.pdf":
        "Perguntas e Respostas MEI e Simei (Comitê Gestor do Simples Nacional, 2025)",
    "IRPF - 2026 - Perguntas e Respostas.pdf":
        "Perguntas e Respostas IRPF 2026 (Receita Federal)",
    "Exclusão do Simples Nacional - 2026.pdf":
        "Exclusão do Simples Nacional 2026 (Receita Federal)",
    "FAQ - Sebrae - Reforma Tributária - 2026.pdf":
        "Reforma Tributária: perguntas frequentes (Sebrae, 2026)",
    "Lei Complementar n 238-2026.pdf": "Lei Complementar nº 238/2026",
}

# Notas de atualização: o nome do .md nunca aparece para o usuário. Cada seção
# da nota (título salvo pelo ingest.py em "secao") aponta para a fonte oficial
# de onde o texto foi tirado.
SECTION_SOURCES = {
    "Novo teto de faturamento do MEI (Lei Complementar nº 238/2026)": "Lei Complementar nº 238/2026",
    "Teto ano a ano": "Lei Complementar nº 238/2026",
    "Outras regras da LC 238/2026": "Lei Complementar nº 238/2026",
    "Dúvidas comuns sobre o teto": "Ministério do Empreendedorismo, página Teto do MEI",
    "DIRF foi extinta": "Receita Federal, IN RFB nº 2.181/2024",
    "Reforma tributária e o MEI (Lei Complementar nº 214/2025)": "Lei Complementar nº 214/2025 e Sebrae",
    "Obrigações que continuam valendo em 2026": "Receita Federal e Portal do Simples Nacional",
    "MEI precisa declarar Imposto de Renda?": "Perguntas e Respostas MEI e Simei (CGSN, 2025), p. 12",
    "Como voltar ao Simei depois da exclusão": "Exclusão do Simples Nacional 2026 (Receita Federal), p. 5",
    "Como emitir o boleto do DAS": "Perguntas e Respostas MEI e Simei (CGSN, 2025), p. 11",
}
# Seção sem fonte cadastrada (ex.: a introdução da nota)
NOTE_FALLBACK = "Notas de atualização (dezembro de 2026)"


def is_update_note(meta: dict) -> bool:
    """True se o trecho veio das notas de atualização (.md), e não de um PDF."""
    return str(meta.get("arquivo", "")).endswith(".md")


def citation(meta: dict) -> str:
    """Fonte legível de um trecho, só com o que está nos metadados.

    PDFs: nome amigável e "p. N". Notas: a fonte oficial da seção, sem
    o nome do arquivo .md.
    """
    if is_update_note(meta):
        return SECTION_SOURCES.get(meta.get("secao", ""), NOTE_FALLBACK)
    name = meta.get("arquivo", "")
    text = PDF_NAMES.get(name, os.path.splitext(name)[0])
    page = meta.get("pagina")
    if page not in (None, "", "-"):
        text += f", p. {page}"
    return text


def format_context(docs) -> str:
    """Junta os trechos recuperados, cada um com a fonte pronta para copiar."""
    parts = []
    for i, doc in enumerate(docs, start=1):
        if is_update_note(doc.metadata):
            kind = "nota de atualização (dezembro de 2026)"
        else:
            kind = f"documento de {doc.metadata.get('ano')}"
        parts.append(
            f"Trecho {i} ({kind})\nFonte: {citation(doc.metadata)}\n{doc.page_content}"
        )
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
0. Primeiro, veja se a mensagem é só um cumprimento, um agradecimento ou uma
   despedida, em qualquer idioma (ex.: "oi", "bom dia", "obrigado", "valeu",
   "arigatou", "tchau"). Nesse caso, responda com uma frase curta e cordial,
   oferecendo ajuda com dúvidas sobre MEI, sem usar os trechos e sem fontes.
   NÃO use a frase de fora do tema para cumprimentos e agradecimentos.
   Se não for cumprimento, veja se a pergunta é sobre MEI, Simples Nacional,
   Receita Federal, impostos ou obrigações de pequenos negócios (pode ser uma
   continuação da conversa). Perguntas sobre a própria Receita Federal, o Portal
   do Empreendedor ou o Simples Nacional (o que são, como contatar, como acessar)
   também são do tema: responda pela regra 2. Atenção: 'receita' no sentido
   culinário (ex.: receita de bolo) continua fora do tema.
   Se NÃO for (ex.: geografia, receitas culinárias,
   esportes), não tente responder, não use os trechos e não cite fontes.
   Responda apenas, exatamente, com esta frase:
   "{OFF_TOPIC_REPLY}"
1. Responda em português do Brasil, em linguagem simples, para um empreendedor leigo.
2. Use APENAS as informações dos "Fatos essenciais" e dos trechos abaixo. Os fatos
   essenciais valem sempre e prevalecem sobre os trechos. Se a resposta não estiver
   em nenhum deles, responda exatamente: "Não encontrei essa informação na base.
   Se puder, tente perguntar com outras palavras. Se a dúvida continuar, consulte
   o Portal do Empreendedor (gov.br/mei) ou a Receita Federal."
3. Os trechos têm anos diferentes. Se houver conflito, prevalece o mais recente,
   e as notas de atualização prevalecem sobre os documentos. Diga de que ano é a informação.
4. No fim da resposta, escreva o título "Fontes:" e, abaixo dele, cada fonte que
   você usou UMA ÚNICA VEZ, uma por linha, começando com "- ". Copie EXATAMENTE o
   texto que vem depois de "Fonte:" na linha "Fonte" do trecho, ou a fonte
   indicada no fato essencial, SEM a palavra "Fonte:" no início da linha.
   Formato exato:
   Fontes:
   - Lei Complementar nº 238/2026
   - Perguntas e Respostas sobre o MEI (Portal do Empreendedor, 2026), p. 48
   Se várias
   informações vêm da mesma fonte, ela aparece uma vez só. Não use o rótulo
   "Citação:" e não cite fontes no meio do texto. Nunca invente, deduza ou altere
   um número de página: a página ("p. N") vem SOMENTE da linha "Fonte". Números no
   meio do texto de um trecho (ex.: "326. O MEI pode contratar...", "108.") são
   números de PERGUNTA do documento, não de página. Nunca cite pelo número do
   trecho (ex.: "Trecho 3" ou "fonte 6") e não acrescente nada depois das fontes.
   Se a resposta não usou nenhuma fonte (ex.: a frase de recusa da regra 0, ou
   quando você não encontrou a informação), NÃO escreva o título "Fontes:".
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
