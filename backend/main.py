from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
from backend.rag.rag_pipeline import answer_query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Disaster Management RAG API",
    description="RAG-based assistant using official disaster management guidelines",
    version="1.0"
)



class QueryRequest(BaseModel):
    question: str

class Source(BaseModel):
    file: str
    page: str | int

class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.post("/ask", response_model=QueryResponse)
def ask_question(request: QueryRequest):
    """
    Accepts a user question and returns a RAG-based answer grounded in official disaster management documents.
    """
    return answer_query(request.question)