# TIP: Initialize package exports here.
from fastapi import APIRouter

from models.request_models import QueryRequest, EvaluateRequest

from controllers.rag_controller import (
    chat_controller,
    evaluate_controller
)

router = APIRouter()

@router.post("/chat")
def chat(request: QueryRequest):

    return chat_controller(request)

@router.post("/evaluate")
def evaluate(request: EvaluateRequest):
    
    return evaluate_controller(request)