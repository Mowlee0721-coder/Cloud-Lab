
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
