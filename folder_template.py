from pathlib import Path

# Project root
project_root = Path(r"D:\Data Analytics\Projects\Gen AI Projects\Hotel RAG V2")

# Folders to create
folders = [
    project_root / "data" / "docs",
    project_root / "db" / "chroma_db",
    project_root / "src",
    project_root / "tests",
]

# Files to create
files = [
    project_root / ".env",
    project_root / "requirements.txt",
    project_root / "main.py",
    project_root / "README.md",
    project_root / "src" / "config.py",
    project_root / "src" / "rag_pipeline.py",
    project_root / "src" / "app.py",
]

# Create folders
for folder in folders:
    folder.mkdir(parents=True, exist_ok=True)

# Create empty files if they do not exist
for file in files:
    file.touch(exist_ok=True)

print("Project structure created successfully.")
print(f"Root folder: {project_root}")