#Version 1: bare minimum code to test the connection to the OpenAI API and get a response.

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file
client = OpenAI()  # Initialize the OpenAI client

response = client.chat.completions.create(
    model = "gpt-4o-mini", 
    max_tokens = 500,
    messages = [
        {"role": "system", "content": "You are a backend engineer who is an expert in Python and .net"},
        {"role": "user", "content": "What is the best way to handle HTTP calls which innvolves heavy processing in the backend?"}
    ]
)

print(response)  # Print the entire response object for debugging


answer = response.choices[0].message.content
print(answer)


##Additional info about tokens and cost
print(f"\nTokens used: {response.usage.total_tokens}")
print(f"Cost: ~${response.usage.total_tokens / 1000 * 0.00015:.5f}")