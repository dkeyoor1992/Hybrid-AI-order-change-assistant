from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq

from config import (
    DATA_DIR,
    DB_DIR,
    GROQ_API_KEY,
    GEMINI_API_KEY,
    LLM_MODEL,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K,
)


class RAGPipeline:
    def __init__(self):
        # =========================
        # Embedding Model
        # =========================
        self.embedding_model = GoogleGenerativeAIEmbeddings(
            model=EMBEDDING_MODEL,
            google_api_key=GEMINI_API_KEY
        )

        # =========================
        # LLM
        # =========================
        self.llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name=LLM_MODEL,
            temperature=0
        )

        # =========================
        # Vector Store
        # =========================
        self.vectorstore = None

    def load_documents(self):
        # =========================
        # Load all PDF policy files from data/docs
        # =========================
        loader = DirectoryLoader(
            path=str(DATA_DIR),
            glob="*.pdf",
            loader_cls=PyPDFLoader
        )
        documents = loader.load()
        return documents

    def split_documents(self, documents):
        # =========================
        # Split documents into chunks
        # =========================
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        chunks = splitter.split_documents(documents)
        return chunks

    def create_vectorstore(self, chunks):
        # =========================
        # Create and persist Chroma DB
        # =========================
        self.vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=self.embedding_model,
            persist_directory=str(DB_DIR)
        )
        return self.vectorstore

    def load_vectorstore(self):
        # =========================
        # Load existing Chroma DB
        # =========================
        self.vectorstore = Chroma(
            persist_directory=str(DB_DIR),
            embedding_function=self.embedding_model
        )
        return self.vectorstore

    def retrieve_context(self, query):
        # =========================
        # Retrieve top matching chunks
        # =========================
        if self.vectorstore is None:
            self.load_vectorstore()

        retriever = self.vectorstore.as_retriever(search_kwargs={"k": TOP_K})
        results = retriever.invoke(query)
        return results

    def generate_answer(self, query, retrieved_docs):
        # =========================
        # Build context from retrieved docs
        # =========================
        context = "\n\n".join([doc.page_content for doc in retrieved_docs])

        # =========================
        # Prompt
        # =========================
        prompt = f"""
You are an enterprise policy assistant for a B2B order change system.

Answer the user's question only from the provided policy context.

Rules:
1. Do not make up information.
2. If the answer is not available in the context, say:
   "I could not find this information in the policy documents."
3. Keep the answer clear, professional, and concise.
4. If relevant, mention the policy rule in simple business language.
5. Do not decide live order eligibility from policy alone. Policy documents are for guidance only.

Context:
{context}

Question:
{query}
"""

        response = self.llm.invoke(prompt)
        return response.content

    def ingest_documents(self):
        # =========================
        # Full ingestion pipeline
        # =========================
        documents = self.load_documents()
        chunks = self.split_documents(documents)
        self.create_vectorstore(chunks)

        print(f"Total documents loaded: {len(documents)}")
        print(f"Total chunks created: {len(chunks)}")
        print("Document ingestion completed successfully.")

    def ask(self, query):
        # =========================
        # Ask question to RAG pipeline
        # =========================
        retrieved_docs = self.retrieve_context(query)
        answer = self.generate_answer(query, retrieved_docs)
        return answer, retrieved_docs