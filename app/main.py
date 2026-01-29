from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.rag import build_cv_index
from app.agent import screen_candidate

app = FastAPI(title="HR AI Agent", version="1.0")

# (optional) CORS - util dacă vei avea un frontend pe alt port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # pentru dev; în prod pune domeniile tale
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

retriever = None  # global


class ScreenRequest(BaseModel):
    job_description: str


@app.on_event("startup")
def startup():
    global retriever
    # Construiește indexul o singură dată la pornire.
    # Dacă aici crapă, serverul va arăta eroarea clar.
    index = build_cv_index()

    # IMPORTANT: folosim retriever, nu query_engine.query()
    retriever = index.as_retriever(similarity_top_k=3)

    print("✅ Index built successfully. Retriever ready.")


@app.get("/health")
def health():
    return {"status": "ok", "index_ready": retriever is not None}


@app.post("/screen")
def screen(req: ScreenRequest):
    if retriever is None:
        raise HTTPException(status_code=503, detail="Index not ready")
    try:
        return screen_candidate(retriever, req.job_description)
    except TimeoutError:
        raise HTTPException(status_code=504, detail="LLM timed out")
    except Exception as e:
        # ca să vezi eroarea reală în Swagger
        raise HTTPException(status_code=500, detail=str(e))








