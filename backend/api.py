from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any
import shutil
import os

from config import settings
from memory_engine import initialize_memory, add_memory, recall_with_links
from local_llm import generate_response
from google_sync import fetch_recent_emails
from document_ingest import ingest_pdf

app = FastAPI(title="AI Digital Memory API")

# --- CORS config ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev, allow all. Reduce in prod.
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Global state ---
print("Initializing Memory...")
memory_data, index = initialize_memory()
print("Memory Ready!")


# --- Schemas ---
class ChatRequest(BaseModel):
    query: str
    
class ChatResponse(BaseModel):
    answer: str
    context: List[Any]


# --- Endpoints ---
@app.get("/")
def read_root():
    return {"status": "ok", "message": "AI Digital Memory is running."}


@app.get("/memories")
def get_memories(limit: int = 50):
    return {"memories": memory_data[-limit:]}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    user_input = request.query

    # 1. Recall a larger pool to avoid getting stuck on past conversations
    recalled_all = recall_with_links(
        user_input,
        memory_data,
        index,
        top_k=20,
        max_link_expansion=3
    )

    # Filter out conversation history to prioritize factual data
    factual_recalled = [m for m in recalled_all if m.get('source') != 'conversation']
    
    # If we didn't find any factual data, fall back to whatever we got (for conversational context)
    recalled = factual_recalled[:15] if factual_recalled else recalled_all[:10]

    # 2. Build Context
    memory_block = "\n".join([
        f"[{m.get('source', 'legacy')} - {m.get('source_id', 'unknown')}] {m.get('content')}"
        for m in recalled
    ])
    
    if not memory_block.strip():
        memory_block = "No strongly relevant factual memory found."

    prompt = f"""Instruct: You are a highly intelligent digital memory assistant. Your goal is to provide a highly relevant, accurate, and concise answer to the user's question based strictly on the provided factual Memory Context. Do not hallucinate or make up outside information. If the context does not contain the answer, politely state that you do not have enough information in your memory to answer.

Memory Context:
{memory_block}

User Question: {user_input}

Final Answer:"""

    # 3. Generate
    response_text = generate_response(prompt, max_new_tokens=250)

    # 4. Store conversation
    add_memory(user_input, memory_data, index, source="conversation", source_id="user")
    add_memory(response_text, memory_data, index, source="conversation", source_id="assistant")

    return ChatResponse(answer=response_text, context=recalled)


@app.post("/sync/gmail")
def sync_gmail():
    emails = fetch_recent_emails(max_results=5)
    
    count = 0
    for email in emails:
        add_memory(email, memory_data, index, source="gmail", source_id="inbox")
        count += 1
        
    return {"status": "success", "synced_count": count}


@app.post("/ingest")
async def ingest_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    os.makedirs(settings.DOCUMENTS_DIR, exist_ok=True)
    file_path = os.path.join(settings.DOCUMENTS_DIR, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    count = ingest_pdf(file_path, file.filename, add_memory, memory_data, index)
    
    return {"status": "success", "filename": file.filename, "chunks_added": count}
