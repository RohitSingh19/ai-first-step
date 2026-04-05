# Part 2: Query — answers employee HR questions
import json
from openai import OpenAI
from dotenv import load_dotenv
from chroma_setup import collection
from embed import embed_texts

load_dotenv()
openai_client = OpenAI()

def query_hr(question: str, category_filter: str = None, top_k: int = 3) -> dict:
    """
    Full RAG query for HR questions.
    category_filter: optionally restrict search to one policy category.
    """

    # Step 1: Embed the employee's question
    q_embedding = embed_texts([question])[0]

    # Step 2: Retrieve relevant HR policy chunks
    query_params = {
        "query_embeddings": [q_embedding],
        "n_results":        top_k,
        "include":          ["documents", "metadatas", "distances"]
    }
    if category_filter:
        # filter to a specific HR policy type
        query_params["where"] = {"category": {"$eq": category_filter}}

    results   = collection.query(**query_params)
    chunks    = results["documents"][0] if results["documents"] else []
    metadatas = results["metadatas"][0] if results["metadatas"] else []
    distances = results["distances"][0] if results["distances"] else []

    # Debug: Print what was found
    print(f"[DEBUG] Found {len(chunks)} chunks. Top distance: {distances[0] if distances else 'N/A'}")

    # Low confidence guard — HR answers must be accurate
    # Threshold: distances > 0.85 will be rejected (ChromaDB: 0=exact, 1=no match)
    if not chunks or distances[0] > 0.85:
        return {
            "answer":     "I couldn't find relevant HR policy information for your question.",
            "sources":    [],
            "confidence": "low",
            "policy_reference": "N/A",
            "escalate_to_hr":   True,   # flag for human HR review
            "follow_up_suggested": "Please contact HR directly at hr@company.com"
        }

    # Step 3: Build context from retrieved chunks
    context = "\n\n---\n\n".join([
        f"[Policy: {m['source']} | Category: {m['category']} | Chunk: {m['chunk_index']}]\n{chunk}"
        for chunk, m in zip(chunks, metadatas)
    ])

    system_prompt = """You are an HR assistant for a software company.
Answer employee questions accurately using ONLY the HR policy documents provided.

Rules:
- If the answer is not in the provided context, say: "This isn't covered in my current policy documents. Please contact HR directly at hr@company.com"
- Never guess or invent policy details — incorrect HR information causes real harm
- Always mention the relevant policy document name in your answer
- For questions about specific employee data (salary, leave balance), say: "Please check your HR portal or contact HR directly"

Return JSON:
{
  "answer": string,
  "policy_reference": string,
  "confidence": "high" | "medium" | "low",
  "escalate_to_hr": boolean,
  "follow_up_suggested": string | null
}"""

    user_prompt = f"""HR Policy Context:
{context}

Employee Question: {question}"""

    # Step 4: Generate answer
    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=600,
        temperature=0.1,           # low temp — HR answers must be consistent
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt}
        ]
    )

    answer = json.loads(response.choices[0].message.content)
    answer["tokens_used"] = response.usage.total_tokens
    return answer


# --- Test with real HR questions ---

questions = [
    ("How many days of annual leave do I get per year?",        "leave"),
    ("What is the process for applying for maternity leave?",    "leave"),
    ("When is the salary credited each month?",                 "payroll"),
    ("What documents do I need to submit on my first day?",     "onboarding"),
    ("What is the company's remote work policy?",               None),    # no filter — search all
]

for question, category in questions:
    print(f"\nQ: {question}")
    result = query_hr(question, category_filter=category)
    print(f"A: {result['answer']}")
    if result.get('policy_reference'):
        print(f"   Ref: {result['policy_reference']} | Confidence: {result['confidence']}")
    if result.get("escalate_to_hr"):
        print(f"   *** ESCALATE TO HR TEAM ***")