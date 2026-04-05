#--Part 1: Ingestion
import os, chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()
chroma = chromadb.PersistentClient(path="./chroma_db")
collection = chroma.get_or_create_collection("hr_knowledge_base")


def chunk_text(text: str, chunk_size=400, overlap=50) -> list[str]:
    """Split HR documents into overlapping chunks by word count."""
    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for i in range(0, len(words), step):
        chunk = " ".join(words[i : i + chunk_size])
        if chunk:
            chunks.append(chunk)
    return chunks

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Get embeddings for a list of HR document chunks."""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return [item.embedding for item in response.data]

def ingest_hr_document(file_path: str, doc_id: str, category: str):
    """
    Load an HR policy file, chunk it, embed it, store in ChromaDB.
    category: 'leave' | 'payroll' | 'onboarding' | 'policy' | 'benefits'
    """
    with open(file_path) as f:
        text = f.read()

    chunks     = chunk_text(text)
    embeddings = embed_texts(chunks)

    collection.add(
        ids        = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))],
        documents  = chunks,
        embeddings = embeddings,
        metadatas  = [
            {
                "source":      doc_id,
                "category":    category,     # enables filtered retrieval
                "chunk_index": i
            }
            for i in range(len(chunks))
        ]
    )
    print(f"[{category.upper()}] '{doc_id}' → {len(chunks)} chunks stored")


# Ingest your entire HR knowledge base
ingest_hr_document("rag-pipeline/data/leave_policy.txt",      "leave_policy_v3",    "leave")
ingest_hr_document("rag-pipeline/data/payroll_guide.txt",     "payroll_guide_v2",   "payroll")
ingest_hr_document("rag-pipeline/data/onboarding_sop.txt",    "onboarding_sop_v1",  "onboarding")
ingest_hr_document("rag-pipeline/data/benefits_handbook.txt", "benefits_handbook",  "benefits")
ingest_hr_document("rag-pipeline/data/code_of_conduct.txt",   "code_of_conduct_v2", "policy")