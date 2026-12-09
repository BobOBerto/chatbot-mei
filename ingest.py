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


def main():
    print(f"Lendo documentos de: {rag.DOCS_DIR}")
    docs = load_pdfs() + load_notes()

    # Divide em trechos de ~1000 caracteres, com 200 de sobreposição
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    print(f"Total: {len(chunks)} trechos")

    # Apaga o banco antigo para não duplicar trechos
    if os.path.exists(rag.CHROMA_DIR):
        shutil.rmtree(rag.CHROMA_DIR)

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
