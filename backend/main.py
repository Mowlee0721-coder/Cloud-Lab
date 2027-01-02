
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
    with CATALOG_PATH.open("r", encoding="utf-8-sig") as file:
        environments = json.load(file)

    return {
        "total": len(environments),
        "environments": environments
    }



# Environment Setup Script API
from fastapi import HTTPException

SCRIPTS_DIR = BASE_DIR / "backend" / "scripts"


@app.get("/api/environments/{environment_id}/setup")
def get_environment_setup(environment_id: str):
    environments = get_environments()["environments"]

    environment = next(
        (item for item in environments if item["id"] == environment_id),
        None
    )

    if environment is None:
        raise HTTPException(status_code=404, detail="Environment not found")

    script_name = environment.get("setup_script")

    if not script_name:
        raise HTTPException(status_code=404, detail="Setup script not configured")

    script_path = (SCRIPTS_DIR / script_name).resolve()

    if script_path.parent != SCRIPTS_DIR.resolve():
        raise HTTPException(status_code=400, detail="Invalid setup script path")

    if not script_path.is_file():
        raise HTTPException(status_code=404, detail="Setup script file not found")

    return {
        "environment_id": environment["id"],
        "environment_name": environment["name"],
        "setup_script": script_name,
        "available": True
    }
