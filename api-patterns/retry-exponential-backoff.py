# Pattern B: Retry logic — mirrors retry patterns
import asyncio, time
from openai import AsyncOpenAI, RateLimitError, APIError
from dotenv import load_dotenv

load_dotenv()
client = AsyncOpenAI()

async def call_with_retry(messages, max_retries=3, base_delay=1.0):
    for attempt in range(max_retries):
        try:
            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=500,
                messages=messages
            )
            return response.choices[0].message.content
            
        except RateLimitError:
            # Exponential backoff: 1s, 2s, 4s
            delay = base_delay * (2 ** attempt)
            print(f"Rate limited. Retrying in {delay}s (attempt {attempt+1})")
            await asyncio.sleep(delay)
            
        except APIError as e:
            if e.status_code >= 500:  # server error — retry
                await asyncio.sleep(base_delay * (2 ** attempt))
            else:
                raise  # 4xx errors — don't retry, fix the request
    
    raise Exception("Max retries exceeded")