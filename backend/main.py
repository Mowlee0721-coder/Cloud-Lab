
import json
from pathlib import Path

from fastapi import FastAPI

app = FastAPI(
    title="Cloud-Lab API",
    description="On-Demand Cloud Environment Platform",
    version="1.0.0"
)


@app.get("/")
def root():
    return {"message": "Welcome to Cloud-Lab API"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "cloud-lab-backend"
    }


# Environment Catalog Configuration
BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = BASE_DIR / "environments" / "catalog.json"


@app.get("/api/environments")
def get_environments():
    with CATALOG_PATH.open("r", encoding="utf-8") as file:
        environments = json.load(file)

    return {
        "total": len(environments),
        "environments": environments
    }
