import json
from pathlib import Path
import sys
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "web"))
import pipeline

app = FastAPI(title="Sepse na UTI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "xgboost": pipeline.HAS_XGBOOST,
        "engine": "XGBoost nativo" if pipeline.HAS_XGBOOST else "HistGradientBoosting",
    }


@app.post("/inspect")
async def inspect_endpoint(file: UploadFile = File(...)):
    raw = await file.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    try:
        return pipeline.inspect_csv(text)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Erro ao ler CSV: {exc}") from exc


@app.post("/analyze")
async def analyze_endpoint(file: UploadFile = File(...), config: str = Form("{}")):
    raw = await file.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    try:
        cfg = json.loads(config) if config else {}
        cfg["filename"] = file.filename or cfg.get("filename", "dataset.csv")
        result_json = pipeline.run_pipeline(text, cfg)
        return json.loads(result_json)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Erro ao processar pipeline: {exc}") from exc
