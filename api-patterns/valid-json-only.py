# Pattern A: JSON mode — guarantees valid JSON output
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
client = OpenAI()


response = client.chat.completions.create(
    model="gpt-4o-mini",
    max_tokens=500,
    response_format={"type": "json_object"},  # JSON mode
    messages=[
        {
            "role": "system",
            "content": """Extract entities from clinical text.
Return JSON: {"medications": [str], "conditions": [str], "dosages": [str]}"""
        },
        {
            "role": "user",
            "content": "Patient takes Metformin 500mg twice daily for Type 2 Diabetes."
        }
    ]
)

import json
data = json.loads(response.choices[0].message.content)
# data = {"medications": ["Metformin"], "conditions": ["Type 2 Diabetes"], "dosages": ["500mg twice daily"]}
print(data["medications"])  # safe to access — always valid JSON