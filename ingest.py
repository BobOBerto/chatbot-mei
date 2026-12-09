# ingest.py — lê os documentos, divide em trechos e salva o banco vetorial.
# Rode uma vez (e de novo sempre que mudar os documentos):
#   python ingest.py
import glob
import hashlib
import os
import shutil

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

import rag


def base_signature() -> str:
    """Assinatura (hash) da base: versão do índice + nome e conteúdo de cada arquivo.

    Muda sempre que um PDF de base/ ou uma nota de conhecimento/ entra, sai
    ou tem o conteúdo alterado, e quando rag.INDEX_VERSION aumenta. Usa o
    conteúdo, e não a data: um clone novo do repositório (como no Community
    Cloud) muda as datas sem mudar nada. Fica gravada no marcador do índice;
    se não bater com a atual, o índice está desatualizado e precisa ser recriado.
    """
    paths = sorted(
        glob.glob(os.path.join(rag.DOCS_DIR, "*.pdf"))
        + glob.glob(os.path.join(rag.NOTES_DIR, "*.md"))
    )
    digest = hashlib.sha256(f"versao {rag.INDEX_VERSION}\n".encode("utf-8"))
    for path in paths:
        digest.update(os.path.basename(path).encode("utf-8") + b"\n")
        with open(path, "rb") as file:
            for block in iter(lambda: file.read(1 << 20), b""):
                digest.update(block)
    return digest.hexdigest()


def load_pdfs():
    """Carrega todos os PDFs da pasta DOCS_DIR, com arquivo, ano e página."""
    docs = []
    paths = sorted(glob.glob(os.path.join(rag.DOCS_DIR, "*.pdf")))
    if not paths:
        raise SystemExit(f"Nenhum PDF encontrado em: {rag.DOCS_DIR}")

    for path in paths:
        name = os.path.basename(path)
        pages = PyPDFLoader(path).load()
        text_size = sum(len(p.page_content.strip()) for p in pages)

        # PDF só com imagens (escaneado ou "Microsoft Print to PDF") não tem texto
        if text_size == 0:
            print(f"  AVISO: '{name}' não tem texto selecionável. Ignorado.")
            continue

        for page in pages:
            page.metadata = {
                "arquivo": name,
                "ano": rag.year_from_filename(name),
                "pagina": page.metadata.get("page", 0) + 1,  # pypdf conta do zero
                "atualizacao": name in rag.UPDATE_PDFS,
            }
        docs.extend(pages)
        print(f"  {name}: {len(pages)} páginas")
    return docs


def load_notes():
    """Carrega as notas de atualização (.md) da pasta conhecimento/."""
    docs = []
    for path in sorted(glob.glob(os.path.join(rag.NOTES_DIR, "*.md"))):
        name = os.path.basename(path)
        for doc in TextLoader(path, encoding="utf-8").load():
            doc.metadata = {
                "arquivo": name,
                "ano": rag.year_from_filename(name),
                "pagina": "-",
                "atualizacao": True,
            }
            docs.append(doc)
        print(f"  {name}: nota de atualização")
    return docs


def split_notes(notes):
    """Divide as notas por assunto: primeiro pelos títulos, depois pelos tópicos.

    Trechos curtos e de um assunto só ficam mais "parecidos" com a pergunta
    na busca. Cada trecho começa com o título da sua seção, para não perder
    o contexto (ex.: de qual lei o tópico está falando).
    """
    by_header = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")]
    )
    by_topic = RecursiveCharacterTextSplitter(
        chunk_size=350,
        chunk_overlap=0,
        separators=["\n\n", "\n- ", "\n", ". ", " "],
    )
    chunks = []
    for note in notes:
        for section in by_header.split_text(note.page_content):
            # "h1" é o título geral da nota; o que importa é a seção
            title = " > ".join(
                section.metadata[h] for h in ("h2", "h3") if h in section.metadata
            )
            for piece in by_topic.split_text(section.page_content):
                # Corte no meio de uma frase deixa ". " no início do trecho
                piece = piece.lstrip(". ")
                text = f"{title}\n{piece}" if title else piece
                # Título da seção mais específica: o rag.py o traduz na fonte oficial
                section_name = section.metadata.get("h3") or section.metadata.get("h2") or ""
                metadata = dict(note.metadata, secao=section_name)
                chunks.append(Document(page_content=text, metadata=metadata))
    return chunks


def is_same_or_inside(path: str, parent: str) -> bool:
    """True se 'path' for igual a 'parent' ou estiver dentro dele."""
    path = os.path.normcase(os.path.abspath(path))
    parent = os.path.normcase(os.path.abspath(parent))
    return path == parent or path.startswith(parent.rstrip("\\/") + os.sep)


def safe_remove_db(path: str):
    """Apaga o banco antigo, mas só se for mesmo um banco do Chroma.

    Proteção contra um CHROMA_DIR errado no .env apagar outra coisa.
    """
    path = os.path.abspath(path)
    if not os.path.exists(path):
        return

    # Nunca a raiz de um disco (ex.: C:\)
    if os.path.dirname(path) == path:
        raise SystemExit(f"CHROMA_DIR aponta para a raiz de um disco: {path}. Nada foi apagado.")

    # Nunca o projeto, a pasta dos PDFs, ou uma pasta que contenha um deles
    for protected in (rag.PROJECT_DIR, rag.DOCS_DIR):
        if is_same_or_inside(protected, path):
            raise SystemExit(f"CHROMA_DIR ({path}) contém {protected}. Nada foi apagado.")

    # Pasta vazia: não há nada para apagar
    if not os.listdir(path):
        return

    # Só apaga se tiver cara de banco do Chroma
    if not os.path.isfile(os.path.join(path, "chroma.sqlite3")):
        raise SystemExit(
            f"A pasta {path} não parece um banco do Chroma (falta chroma.sqlite3). "
            "Confira o CHROMA_DIR no .env. Nada foi apagado."
        )

    shutil.rmtree(path)


def build_index():
    """Cria o banco vetorial do zero. Usado pelo comando abaixo e pelo app.py."""
    print(f"Lendo documentos de: {rag.DOCS_DIR}")
    pdfs = load_pdfs()
    notes = load_notes()

    # PDFs: trechos de ~400 caracteres, com 80 de sobreposição. O modelo de
    # embeddings só lê os primeiros 128 tokens (~500 caracteres) de cada trecho;
    # com 1000 caracteres, quase metade do texto ficava invisível para a busca.
    splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=80)
    pdf_chunks = splitter.split_documents(pdfs)
    # Notas: um trecho por assunto
    note_chunks = split_notes(notes)
    chunks = pdf_chunks + note_chunks
    print(f"Total: {len(chunks)} trechos ({len(pdf_chunks)} dos PDFs, {len(note_chunks)} das notas)")

    # Apaga o banco antigo para não duplicar trechos (com verificações de segurança)
    safe_remove_db(rag.CHROMA_DIR)

    print("Gerando embeddings (pode levar alguns minutos)...")
    store = rag.get_vectorstore()
    # Envia em lotes, para não estourar a memória
    batch = 200
    for start in range(0, len(chunks), batch):
        store.add_documents(chunks[start:start + batch])
        print(f"  {min(start + batch, len(chunks))}/{len(chunks)}")

    # Marca o índice como completo, com a assinatura da base que o gerou
    # (o app confere este arquivo em rag.index_exists)
    with open(rag.INDEX_DONE_FILE, "w", encoding="utf-8") as marker:
        marker.write(f"{base_signature()}\n{len(chunks)} trechos\n")

    print(f"Pronto! Banco salvo em: {rag.CHROMA_DIR}")


if __name__ == "__main__":
    build_index()
