from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Get embeddings for a list of HR document chunks."""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return [item.embedding for item in response.data]
