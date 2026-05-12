"""
TIP: This is the main entry point of the FastAPI application. 
Implement the FastAPI app and integrate routers and databases here according to the README.
"""
from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from routes.rag_routes import router as rag_router

app = FastAPI(
    title="Resume RAG API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rag_router)

@app.get("/")
def home():

    return {
        "message": "API Running"
    }