import os
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.api_routes import router
from backend.analytics_routes import router as analytics_router

app = FastAPI(
    title="NetVision Backend",
    description="Backend API for the Network Attack Visualization Platform",
    version="1.1.0"
)

# Enable CORS so the React dev server (port 5173) can also call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the exact frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the trained model in the background as soon as the server starts,
# so the first prediction does not have to wait for TensorFlow.
@app.on_event("startup")
async def warm_up_model():
    import threading
    from backend import model_service
    threading.Thread(target=model_service.status, daemon=True).start()


# API routes
app.include_router(router, prefix="/api")
app.include_router(analytics_router, prefix="/api/analytics")

# ── One-server mode ────────────────────────────────────────────────
# If the React app has been built (frontend/dist), serve it from this same
# server, so the whole platform runs at http://localhost:8000
DIST_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")

if os.path.isdir(DIST_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(DIST_DIR, "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa(full_path: str):
        """Serve built files, and index.html for every React route (/, /home, /analytics ...)."""
        candidate = os.path.join(DIST_DIR, full_path)
        if full_path and os.path.isfile(candidate):
            return FileResponse(candidate)
        return FileResponse(os.path.join(DIST_DIR, "index.html"))
else:
    @app.get("/")
    async def root():
        return {"message": "Welcome to the NetVision Backend API. Go to /docs for the Swagger UI. Build the frontend (npm run build) to serve the website here."}

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
