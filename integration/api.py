"""REST API over the inference engine. The frontend only talks to this.

Run from the project root:
    uvicorn integration.api:app --reload --port 8000
Interactive docs (try every endpoint in the browser): http://localhost:8000/docs
"""
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from inference_engine import DiagnosisEngine

app = FastAPI(title="Car Fault Diagnosis API", version="1.0")

# Allow any frontend (Streamlit, React, plain HTML) during development.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

engine = DiagnosisEngine()


class DiagnoseRequest(BaseModel):
    symptoms: List[str] = Field(..., min_length=1, examples=[["Engine overheating", "Temperature gauge in red zone"]])
    top_n: Optional[int] = Field(5, ge=1, le=50, description="How many fault areas to return")


@app.get("/health")
def health():
    return {"status": "ok", "data_source": engine.kb.source, "symptoms": len(engine.get_symptom_list())}


@app.get("/symptoms")
def symptoms(q: Optional[str] = Query(None, description="Optional text filter")):
    """Symptom names for the selection list (each name appears once)."""
    items = engine.search_symptoms(q) if q else engine.get_symptom_list()
    return {"count": len(items), "symptoms": items}


@app.post("/diagnose")
def diagnose(req: DiagnoseRequest):
    """Possible fault areas, diagnostic procedures and findings for the selected symptoms."""
    report = engine.diagnose_by_names(req.symptoms, top_n=req.top_n)
    if not report["reported_symptoms"]:
        raise HTTPException(status_code=422, detail={"message": "No known symptoms.",
                                                     "unknown_symptoms": report["unknown_symptoms"]})
    return report


@app.get("/rules")
def rules():
    """The IF-THEN rules the engine uses (for the 'explain' screen)."""
    return {"rules": engine.list_rules()}