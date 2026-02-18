"""FastAPI application entry point for Brand Scouter API"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from api.routes import projects, websocket

app = FastAPI(
    title="Brand Scouter API",
    description="Automated brand research tool powered by Claude AI",
    version="2.0.0"
)

# CORS for React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],  # Vite & CRA default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static file serving for images
projects_dir = Path(__file__).parent / "projects"
if projects_dir.exists():
    app.mount("/static", StaticFiles(directory=str(projects_dir)), name="static")
else:
    print(f"[WARNING] Projects directory not found: {projects_dir}")

# Include routers
app.include_router(projects.router)
app.include_router(websocket.router)

@app.get("/")
async def root():
    return {
        "message": "Brand Scouter API",
        "version": "2.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
