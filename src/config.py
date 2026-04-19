from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

# =========================
# Base Paths
# =========================
BASE_DIR = Path(r"D:\Data Analytics\Projects\Gen AI Projects\Agentic RAG-Order")
SRC_DIR = BASE_DIR / "src"
DATA_DIR = BASE_DIR / "data" / "docs"
DB_DIR = BASE_DIR / "db" / "chroma_db"
SQL_DIR = BASE_DIR / "SQL Queries"

# =========================
# API Keys
# =========================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# =========================
# LLM / Embedding Settings
# =========================
LLM_MODEL = "llama-3.3-70b-versatile"
EMBEDDING_MODEL = "models/gemini-embedding-001"

# =========================
# Chunking Settings
# =========================
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# =========================
# Retrieval Settings
# =========================
TOP_K = 4

# =========================
# Supported File Types
# =========================
SUPPORTED_EXTENSIONS = [".pdf"]

# =========================
# SQL Server Settings
# =========================
SQL_SERVER = r"localhost\SQLEXPRESS"
SQL_DATABASE = "Transactions"
SQL_DRIVER = "ODBC Driver 17 for SQL Server"

SQL_SERVER_CONNECTION_STRING = (
    f"DRIVER={{{SQL_DRIVER}}};"
    f"SERVER={SQL_SERVER};"
    f"DATABASE={SQL_DATABASE};"
    "Trusted_Connection=yes;"
)

# =========================
# App Settings
# =========================
APP_TITLE = "Agentic Order Change Assistant"
APP_ICON = "📦"
APP_LAYOUT = "wide"