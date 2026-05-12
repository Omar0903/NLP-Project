from fastapi import HTTPException
import logging

from helpers.rag_helper import ask_rag, retrieve
from me import evaluate_retriever

# Configure logging for error tracking and analysis
logger = logging.getLogger("RAG_Controller")

def chat_controller(request):
    """
    Handles request validation, passes the query to the RAG pipeline, 
    and returns the generated response alongside debugging context.
    """

# --- EDGE CASE 8: Maliciously long inputs (Prompt Injection / DOS prevention) ---
    if len(request.query) > 1000:
        logger.warning(f"Rejected query due to character limit breach: {len(request.query)} chars.")
        raise HTTPException(
            status_code=400,
            detail="Query length exceeds maximum limit of 1000 characters."
        )

    # --- EDGE CASE 9: Empty or purely whitespace queries ---
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty or purely whitespaces."
        )

    # --- EDGE CASE 10: Absurdly large k requests ---
    if request.top_k <= 0 or request.top_k > 20:
        raise HTTPException(
            status_code=400,
            detail="top_k value must be between 1 and 20 to preserve context structural limits."
        )

    try:
        # Run the full pipeline (Retrieval + Generation)
        answer = ask_rag(request.query, request.top_k)

# Fetch the raw text snippets for debug visibility
        raw_context = retrieve(request.query, request.top_k)

        # Process raw context to return structured CV info
        cvs = []
        # Use a set to avoid showing the exact same filename multiple times if it has multiple chunks
        seen_files = set()
        for r in raw_context:
            filename = r['metadata'].get('filename', 'Unknown File')
            if filename not in seen_files:
                seen_files.add(filename)
                cvs.append({
                    "filename": filename,
                    "snippet": r['text']
                })

        return {
            "query": request.query,
            "status": "success",
            "answer": answer,
            "cvs": cvs
        }

    except Exception as e:
        logger.error(f"Unhandled error execution in controller: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An internal server error occurred while processing your request."
        )

def evaluate_controller(request):
    """
    Runs the evaluation on the test dataset using the requested top_k.
    """
    if request.top_k <= 0 or request.top_k > 20:
        raise HTTPException(
            status_code=400,
            detail="top_k value must be between 1 and 20."
        )

    try:
        metrics = evaluate_retriever(k=request.top_k)
        return {
            "status": "success",
            "top_k": request.top_k,
            "metrics": metrics
        }
    except Exception as e:
        logger.error(f"Error during evaluation: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An internal server error occurred during evaluation."
        )