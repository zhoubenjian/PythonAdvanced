"""统一定位 RAG 资源，避免各子包分别推算目录层级。"""

from pathlib import Path


RAG_DIR = Path(__file__).resolve().parent
PDF_PATH = RAG_DIR / "pdf" / "dotnet-csharp.pdf"
INDEX_PATH = RAG_DIR / "data" / "index.pkl"
QUESTIONS_PATH = RAG_DIR / "evaluation" / "questions.jsonl"
