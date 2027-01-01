from fastapi import FastAPI

app=FastAPI(
    title="KhetDrishti",
    description="Plot-level agricultural advisory backend",
    version="1.0.0",
)

SUPPORTED_CROPS=["wheat", "rice", "maize", "soyabean", "onion", "tomato"]

@app.get("/")
def home():
    return {
        "message": "Welcome to KhetDrishti",
        "status": "running",
    }

@app.get("/api/crops")
def list_crops():
    return {
        "crops": SUPPORTED_CROPS,
        "count": len(SUPPORTED_CROPS),
    }

@app.get("/api/health")
def health():
    return {
        "status": "healthy",
    }