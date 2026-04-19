# AI-Powered Order Change Assistant

This project is a hybrid AI (RAG + rule based) workflow application for handling distributor delivery date change requests.

## Features
- RAG-based policy lookup using PDF documents
- SQL Server integration for order data
- Python-based business rule validation
- Audit logging for accepted and rejected requests
- Streamlit chat interface

## Tech Stack
- Python
- Streamlit
- SQL Server
- LangChain
- ChromaDB
- Groq LLM
- Gemini Embeddings

## Project Flow
1. User submits delivery change request
2. System validates order eligibility
3. System validates requested date
4. System asks for confirmation
5. System updates requested delivery date
6. System writes audit log

## Setup
```bash
pip install -r requirements.txt
python ingest.py
streamlit run src/app.py