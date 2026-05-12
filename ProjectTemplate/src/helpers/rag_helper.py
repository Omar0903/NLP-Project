# """TIP: Add module imports and setup here."""
# import json
# import faiss
# import torch

# from sentence_transformers import SentenceTransformer
# from transformers import (
#     AutoTokenizer,
#     AutoModelForCausalLM,
#     pipeline
# )

# path = "stores/vector_store/cleaned_resumes_dataset.json"

# with open(path, "r", encoding="utf-8") as f:
#     data = json.load(f)

# texts = [item["chunk_text"] for item in data]

# metadata = data

# index = faiss.read_index(
#     "stores/vector_store/resume_faiss.index"
# )

# embedding_model = SentenceTransformer(
#     "all-MiniLM-L6-v2"
# )

# model_name = "Qwen/Qwen2.5-1.5B-Instruct"

# tokenizer = AutoTokenizer.from_pretrained(
#     model_name
# )

# llm_model = AutoModelForCausalLM.from_pretrained(
#     model_name,
#     device_map="auto",
#     torch_dtype=(
#         torch.float16
#         if torch.cuda.is_available()
#         else torch.float32
#     )
# )

# llm = pipeline(
#     "text-generation",
#     model=llm_model,
#     tokenizer=tokenizer
# )

# def retrieve(query, k=5):

#     query_embedding = embedding_model.encode(
#         [query]
#     ).astype("float32")

#     distances, indices = index.search(
#         query_embedding,
#         k
#     )

#     results = []

#     for idx in indices[0]:

#         if idx < len(texts):

#             results.append({
#                 "text": texts[idx],
#                 "metadata": metadata[idx]
#             })

#     return results

# def ask_rag(query, k=5):

#     results = retrieve(query, k)

#     context = ""

#     for r in results:

#         context += f"""
# FILE: {r['metadata']['filename']}
# CHUNK: {r['metadata']['chunk_id']}

# TEXT:
# {r['text']}

# -------------------
# """

#     prompt = f"""
# You are a resume analysis assistant.

# Answer ONLY using the context below.

# If the answer is not found, say:
# "I could not find the answer in the documents."

# Context:
# {context}

# Question:
# {query}

# Answer:
# """

#     response = llm(
#         prompt,
#         max_new_tokens=256,
#         do_sample=False
#     )

#     return response[0]["generated_text"]
import os
import json
import faiss
import torch
import logging

from sentence_transformers import SentenceTransformer
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    pipeline
)

# Set up logging for error analysis tracking
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RAG_Helper")

# Define paths safely using absolute paths based on the current file location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "stores", "vector_store", "cleaned_resumes_dataset.json")
INDEX_PATH = os.path.join(BASE_DIR, "stores", "vector_store", "resume_faiss.index")

# --- EDGE CASE 1: Missing Store Files ---
if not os.path.exists(DATA_PATH) or not os.path.exists(INDEX_PATH):
    logger.error(f"Critical Error: Matrix files missing. Path check -> JSON: {os.path.exists(DATA_PATH)}, FAISS: {os.path.exists(INDEX_PATH)}")
    # Prevent application crash on import, initialize empty components
    data = []
    texts = []
    metadata = []
    index = None
else:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    texts = [item["chunk_text"] for item in data]
    metadata = data
    index = faiss.read_index(INDEX_PATH)

# Initialize models
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
model_name = "Qwen/Qwen2.5-1.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(model_name)

# --- EDGE CASE 2: OOM (Out of Memory) Fallback ---
try:
    llm_model = AutoModelForCausalLM.from_pretrained(
        model_name,
        device_map="auto",
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
    )
except RuntimeError as e:
    if "CUDA out of memory" in str(e):
        logger.warning("CUDA OOM detected! Falling back to CPU.")
        llm_model = AutoModelForCausalLM.from_pretrained(
            model_name,
            device_map="cpu",
            torch_dtype=torch.float32
        )
    else:
        raise e

llm = pipeline("text-generation", model=llm_model, tokenizer=tokenizer)

def retrieve(query: str, k: int = 5):
    # --- EDGE CASE 3: Guard against uninitialized Index ---
    if index is None or len(texts) == 0:
        logger.error("Retrieval failed: Vector index or dataset was not loaded correctly.")
        return []

    # --- EDGE CASE 4: k-bound limits ---
    if k > len(texts):
        logger.warning(f"Requested k={k} is greater than total dataset size ({len(texts)}). Clamping k to max dataset size.")
        k = len(texts)

    try:
        query_embedding = embedding_model.encode([query]).astype("float32")
        distances, indices = index.search(query_embedding, k)
        
        results = []
        for idx in indices[0]:
            # --- EDGE CASE 5: Out of Bound / Negative FAISS indices ---
            if idx == -1:
                logger.warning("FAISS returned an empty slot (-1 index). Not enough matches found.")
                continue
            
            if 0 <= idx < len(texts):
                results.append({
                    "text": texts[idx],
                    "metadata": metadata[idx]
                })
            else:
                logger.error(f"Index Out of Bounds Exception: FAISS returned index {idx}, but dataset max is {len(texts)-1}")
        
        return results
    except Exception as e:
        logger.error(f"Unexpected error during retrieval: {str(e)}")
        return []

def ask_rag(query: str, k: int = 5):
    results = retrieve(query, k)

    # --- EDGE CASE 6: No Context Found Empty Result ---
    if not results:
        return "I could not find the answer in the documents because no relevant context was found."

    context = ""
    for r in results:
        # --- EDGE CASE 7: Missing Metadata Keys ---
        filename = r['metadata'].get('filename', 'Unknown_File')
        chunk_id = r['metadata'].get('chunk_id', 'N/A')
        
        context += f"\nFILE: {filename}\nCHUNK: {chunk_id}\nTEXT:\n{r['text']}\n-------------------\n"

    messages = [
        {
            "role": "system", 
            "content": "You are a strict resume analysis assistant. You must answer questions ONLY using the provided context. If the context does not contain the answer or if the user asks about external knowledge (like current CEOs, stock prices, etc.), you must reply EXACTLY with: 'I could not find the answer in the documents.' Do NOT use your pre-trained knowledge."
        },
        {
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion:\n{query}"
        }
    ]

    try:
        # Pass messages directly so the pipeline uses the proper chat template
        response = llm(messages, max_new_tokens=256, do_sample=False)
        # The pipeline returns the generated text in the 'generated_text' list, 
        # specifically the assistant's reply when using messages.
        generated_text = response[0]["generated_text"][-1]["content"] if isinstance(response[0]["generated_text"], list) else response[0]["generated_text"]
        return generated_text.strip()
    except Exception as e:
        logger.error(f"LLM Generation failed: {str(e)}")
        return "An internal generation error occurred while analyzing the documents."