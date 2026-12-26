from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

from src.pipeline.orchestrator import HybridExtractionPipeline
from src.schemas.response import ExtractionResponse

app = FastAPI(
    title="Job NER Extractor 2.0",
    description="Offline Hybrid Multilingual Information Extraction System",
    version="2.0.0",
)

pipeline = HybridExtractionPipeline()


class JobRequest(BaseModel):
    text: str


@app.post("/extract", response_model=ExtractionResponse)
def extract_entities(request: JobRequest):
    return pipeline.process(request.text)


# The same interface published on GitHub Pages; here it calls /extract.
app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True), name="web")


if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
