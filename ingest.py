# ingest.py — lê os documentos, divide em trechos e salva o banco vetorial.
# Rode uma vez (e de novo sempre que mudar os documentos):
#   python ingest.py
import glob
import os
import shutil

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

import rag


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
            }
            docs.append(doc)
        print(f"  {name}: nota de atualização")
    return docs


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


def main():
    print(f"Lendo documentos de: {rag.DOCS_DIR}")
    docs = load_pdfs() + load_notes()

    # Divide em trechos de ~1000 caracteres, com 200 de sobreposição
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    print(f"Total: {len(chunks)} trechos")

    # Apaga o banco antigo para não duplicar trechos (com verificações de segurança)
    safe_remove_db(rag.CHROMA_DIR)

    print("Gerando embeddings (pode levar alguns minutos)...")
    store = rag.get_vectorstore()
    # Envia em lotes, para não estourar a memória
    batch = 200
    for start in range(0, len(chunks), batch):
        store.add_documents(chunks[start:start + batch])
        print(f"  {min(start + batch, len(chunks))}/{len(chunks)}")

    print(f"Pronto! Banco salvo em: {rag.CHROMA_DIR}")


if __name__ == "__main__":
    main()
