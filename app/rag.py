from pathlib import Path
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader

from app.config import init_llamaindex  # ca să setezi Settings o singură dată

DATA_DIR = Path(__file__).resolve().parent.parent / "data"  # root/data

def build_cv_index():
    init_llamaindex()

    if not DATA_DIR.exists():
        raise ValueError(f"Folderul data nu există: {DATA_DIR}")

    # verifică dacă are fișiere (nu doar folder gol)
    files = [p for p in DATA_DIR.rglob("*") if p.is_file()]
    if not files:
        raise ValueError(f"Folderul data este gol: {DATA_DIR}. Pune CV-uri (pdf/docx/txt).")

    docs = SimpleDirectoryReader(str(DATA_DIR)).load_data()
    return VectorStoreIndex.from_documents(docs)





