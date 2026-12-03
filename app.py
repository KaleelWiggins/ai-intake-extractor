import os
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
import anthropic
from extract import extract, Intake

app = FastAPI(title="AI Intake Extractor")
API_KEY = os.getenv("INTAKE_API_KEY")

class ExtractRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/extract", response_model=Intake)
def extract_endpoint(req: ExtractRequest, x_api_key: str | None = Header(default=None)):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    try:
        return extract(req.text)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except anthropic.APIError:
        raise HTTPException(status_code=503, detail="AI service unavailable, try again")