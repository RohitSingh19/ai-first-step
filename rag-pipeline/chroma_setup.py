import chromadb

# Initialize ChromaDB persistent client
chroma = chromadb.PersistentClient(path="./chroma_db")

# Get or create the HR knowledge base collection
collection = chroma.get_or_create_collection("hr_knowledge_base")

# Export for use in other modules
client = chroma
