import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from models   import ChatRequest, ChatResponse, RecommendedItem
from session  import get_or_create, update, clear, stats
from pipeline import run_pipeline

# ── App ───────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # pipeline.py runs model loading at import time
    print("✅ FastAPI ready")
    yield
    print("👋 Shutting down")

app = FastAPI(
    title="Restaurant Chatbot API",
    description="ML-powered chatbot: Intent → NER → RAG → LLaMA",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],     # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "message": "Restaurant Chatbot API is running 🍽️"}


@app.get("/health")
def health():
    return {"status": "ok", **stats()}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    # 1. Get or create session
    session_id, session = get_or_create(req.session_id)

    # 2. Run full ML pipeline
    result = run_pipeline(
        message=req.message,
        restaurant_id=req.restaurant_id,
        history=session["history"],
        last_items=session["last_items"],
    )

    # 3. Save turn to session
    update(
        session_id=session_id,
        user_msg=req.message,
        assistant_msg=result["response_text"],
        last_items=result["new_items"],
    )

    # 4. Return response
    return ChatResponse(
        session_id=session_id,
        response_text=result["response_text"],
        recommended_items=[RecommendedItem(**i)
                           for i in result["recommended_items"]],
        intent=result["intent"],
        entities=result["entities"],
        confidence=result["confidence"],
    )


@app.delete("/session/{session_id}")
def end_session(session_id: str):
    cleared = clear(session_id)
    if not cleared:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "cleared", "session_id": session_id}


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)