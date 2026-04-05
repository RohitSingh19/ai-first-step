# Pattern C: Count tokens BEFORE sending — avoids surprise bills
import tiktoken

def count_tokens(messages: list, model: str = "gpt-4o-mini") -> int:
    enc = tiktoken.encoding_for_model(model)
    total = 0
    for msg in messages:
        total += 4  # every message has 4 overhead tokens
        total += len(enc.encode(msg["content"]))
    total += 2  
    return total

def estimate_cost(token_count: int, model="gpt-4o-mini") -> float:
    rates = {
        "gpt-4o-mini": 0.00015,  
        "gpt-4o":      0.005,
    }
    return (token_count / 1000) * rates.get(model, 0.005)

# Use before sending — especially in batch processing loops
your_document_text = """Artificial Intelligence is transforming industries. 
Machine learning models help businesses automate tasks and gain insights from data. 
Token counting helps manage API costs effectively."""

messages = [{"role": "user", "content": your_document_text}]
tokens = count_tokens(messages)
cost   = estimate_cost(tokens)

if tokens > 100_000:
    raise ValueError(f"Document too large: {tokens} tokens (${cost:.4f})")

print(f"Sending {tokens} tokens (~${cost:.5f})")