from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.db.database import connect_to_mongo, close_mongo_connection
from app.api.endpoints import router as api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to MongoDB
    await connect_to_mongo()
    yield
    # Shutdown: Close connection
    await close_mongo_connection()

app = FastAPI(
    title="Adaptive Diagnostic Engine",
    description="A 1-Dimension Adaptive Testing Prototype based on IRT.",
    version="1.0.0",
    lifespan=lifespan
)

# Include the main API router
app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Welcome to the Adaptive Diagnostic Engine API"}
