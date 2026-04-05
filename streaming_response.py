#Version 2: code to test streaming responses from the OpenAI API. This allows us to receive and process the response in real-time as it's generated, which is useful for long responses or when we want to display partial results immediately.

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file
client = OpenAI()  # Initialize the OpenAI client

print("Starting streaming response test...")
with client.chat.completions.create(
    model="gpt-4o-mini",
    max_tokens=300,
    stream=True,       # this single flag enables streaming
    messages=[
        {"role": "system", "content": "You are a concise technical writer."},
        {"role": "user",   "content": "Explain RabbitMQ vs Kafka vs AWS SQS in 3 bullet points."}
    ]
) as stream:
    full_response = ""
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            print(delta, end="", flush=True)
            full_response += delta  # accumulate full text

print("\n\n--- Full response captured ---")
print(f"Total chars: {len(full_response)}")
