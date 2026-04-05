#Version 3: code to test asynchronous calls to the OpenAI API. This allows us to make multiple API calls concurrently, which is useful for processing multiple records or requests in parallel without blocking.

import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()
client = AsyncOpenAI()

async def analyse_health_record(record: dict) -> dict:
    """Analyse a health record and return structured findings."""
    
    prompt = f"""Analyse this health record and return JSON only.
Schema: {{"status": "normal"|"anomaly", "flags": [str], "confidence": 0.0-1.0}}

Record: {record}"""
    
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=200,
        temperature=0.1,   # low temp for consistent structured output
        messages=[
            {"role": "system", "content": "You are a clinical data validator. Return valid JSON only."},
            {"role": "user",   "content": prompt}
        ]
    )
    
    import json
    result_text = response.choices[0].message.content.strip()
    return json.loads(result_text)  # always validate JSON.parse

async def main():
    # Process multiple records concurrently
    records = [
        {"heart_rate": 72,  "age": 35, "device_id": "001"},
        {"heart_rate": 180, "age": 35, "device_id": "002"},
        {"heart_rate": 55,  "age": 72, "device_id": "003"},
    ]
    
    # concurrent — all 3 records analysed in parallel
    tasks = [analyse_health_record(r) for r in records]
    results = await asyncio.gather(*tasks)
    
    for record, result in zip(records, results):
        print(f"Device {record['device_id']}: {result}")

asyncio.run(main())