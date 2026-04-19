from src.rag_pipeline import RAGPipeline


def main():
    rag = RAGPipeline()
    rag.ingest_documents()


if __name__ == "__main__":
    main()