# From the project root: .venv/bin/python -m uvicorn backend.main:app --reload
from functools import cache
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from langchain_ollama import ChatOllama, OllamaEmbeddings
from pydantic import BaseModel
from supabase import AuthApiError, AuthError, PostgrestAPIError

from . import auth
from .custom_rag import build_index, build_rag_chain

app = FastAPI()
app.include_router(auth.router)


@app.exception_handler(AuthError)
@app.exception_handler(PostgrestAPIError)
def auth_error(request: Request, exc: Exception):
    if isinstance(exc, AuthApiError) and exc.status in (400, 401, 403, 422):
        error = auth.unauthorized()
        return JSONResponse({"detail": error.detail}, 401, headers=error.headers)
    if isinstance(exc, AuthApiError) and exc.status == 429:
        return JSONResponse({"detail": "Too many attempts"}, 429)
    return JSONResponse({"detail": "Authentication service unavailable"}, 503)


@app.exception_handler(httpx.RequestError)
def connection_error(request: Request, exc: httpx.RequestError):
    return JSONResponse({"detail": "Upstream service unavailable"}, 503)


@cache
def resources():
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    store, manifest = build_index(embeddings)
    llm = ChatOllama(model="llama3.2:3b", temperature=0)
    return store, manifest, embeddings, llm


@cache
def chain_for(role: auth.Role):
    return build_rag_chain(*resources(), authenticated_role=role)


def run_rag(question: str, role: auth.Role) -> str:
    return chain_for(role).invoke({"question": question})


class QueryRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {"status": "Dayglint API is running"}


@app.post("/query")
@app.post("/chat")
def query(request: QueryRequest, role: auth.Role = Depends(auth.get_user_role)):
    return {"answer": run_rag(question=request.question, role=role)}


@app.get("/me")
def me(role: auth.Role = Depends(auth.get_user_role)):
    return {"role": role}


frontend = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if frontend.is_dir():
    app.mount("/app", StaticFiles(directory=frontend, html=True), name="workspace")
