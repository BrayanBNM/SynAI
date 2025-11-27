import os, time, httpx
from dotenv import load_dotenv

# Load .env from the same folder as providers.py
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")

# print("OPENAI_API_KEY:", OPENAI_API_KEY)
# print("GEMINI_API_KEY:", GEMINI_API_KEY)
# print("PERPLEXITY_API_KEY:", PERPLEXITY_API_KEY)


def normalize(provider, answer, elapsed_ms=None, error=None):
    return {
        "provider": provider,
        "answer": answer,
        "elapsed_ms": elapsed_ms,
        "error": error
    }

async def ask_openai(question: str):
    start = time.time()
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "gpt-4o",   # or "gpt-4" if you have access
        "messages": [{"role": "user", "content": question}],
        "temperature": 0.7
    }
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            answer = data["choices"][0]["message"]["content"]
            return normalize("openai", answer, int((time.time()-start)*1000))
    except Exception as e:
        return normalize("openai", "", int((time.time()-start)*1000), str(e))

async def ask_gemini(question: str):
    start = time.time()
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    params = {"key": GEMINI_API_KEY}
    payload = {"contents": [{"parts": [{"text": question}]}]}
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, params=params, json=payload)
            r.raise_for_status()
            data = r.json()
            candidates = data.get("candidates", [])
            text = candidates[0]["content"]["parts"][0]["text"] if candidates else ""
            return normalize("gemini", text, int((time.time()-start)*1000))
    except Exception as e:
        return normalize("gemini", "", int((time.time()-start)*1000), str(e))

async def ask_perplexity(question: str):
    start = time.time()
    url = "https://api.perplexity.ai/chat/completions"
    headers = {"Authorization": f"Bearer {PERPLEXITY_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "sonar",
        "messages": [{"role": "user", "content": question}],
        "temperature": 0.7
    }
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            answer = data["choices"][0]["message"]["content"]
            return normalize("perplexity", answer, int((time.time()-start)*1000))
    except Exception as e:
        return normalize("perplexity", "", int((time.time()-start)*1000), str(e))
