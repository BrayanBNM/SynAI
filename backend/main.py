import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from backend.providers import ask_openai, ask_gemini, ask_perplexity

load_dotenv()

app = FastAPI()

# Serve frontend static files under /static and return index.html for root.
# Mounting at '/' previously swallowed API POSTs (StaticFiles only accepts GET/HEAD)
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/")
async def root():
    return FileResponse("frontend/index.html")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    question: str
    providers: list[str] = ["openai", "gemini", "perplexity"]


@app.post("/ask")
async def ask(request: AskRequest):
    tasks = []
    if "openai" in request.providers:
        tasks.append(ask_openai(request.question))
    if "gemini" in request.providers:
        tasks.append(ask_gemini(request.question))
    if "perplexity" in request.providers:
        tasks.append(ask_perplexity(request.question))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    responses = []
    for provider, result in zip(request.providers, results):
        if isinstance(result, Exception):
            responses.append({
                "provider": provider,
                "answer": None, 
                "error": str(result),
                "elapsed_ms": None
            })
        else:
            # `result` is the normalized dict returned by provider functions
            responses.append({
                "provider": provider,
                "answer": result.get("answer"),
                "elapsed_ms": result.get("elapsed_ms"),
                "error": result.get("error")
            })

    return {"question": request.question, "responses": responses}