import os
import sys

# Ensure Python can find your helper module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from helpers.rag_helper import retrieve

# 1. Define your Ground Truth (Test cases where you KNOW the true file)
# CHANGE the "expected_file" strings below to match actual filenames in your dataset!
test_dataset = [
    {
        "query": "Looking for a specialist in Python and FastAPI backend development",
        "expected_file": "Image_96.pdf" 
    },
    {
        "query": "Find a candidate with experience managing machine learning infrastructure",
        "expected_file": "Image_70.pdf"
    },
    {
        "query": "Who has experience with cloud architecture and AWS budget tracking?",
        "expected_file": "25.pdf"
    },
    {
        "query": "Resumes showing a background in UI/UX design and Figma prototyping",
        "expected_file": "198.pdf"
    },
    {
        "query": "Does Elon Musk or Tony Stark have a resume in this dataset?",
        "expected_file": "111.pdf"
    }
]

def evaluate_retriever(k=5):
    hits = 0
    reciprocal_ranks = []
    
    print(f"=== Starting Retrieval Accuracy Evaluation (top_k={k}) ===\n")
    
    for i, test in enumerate(test_dataset, 1):
        query = test["query"]
        expected = test["expected_file"]
        
        # Call your helper's retrieval function directly
        results = retrieve(query, k=k)
        
        # Extract the filenames that FAISS actually found
        retrieved_files = [r['metadata'].get('filename', '') for r in results]
        
        print(f"Query {i}: '{query}'")
        print(f" -> Expected File: {expected}")
        print(f" -> Actually Retrieved: {retrieved_files}")
        
        # Calculate Hit Rate & Reciprocal Rank
        if expected in retrieved_files:
            hits += 1
            rank = retrieved_files.index(expected) + 1
            rr = 1.0 / rank
            print(f" MATCH FOUND at Position {rank}! (Reciprocal Rank: {rr:.2f})")
        else:
            rr = 0.0
            print("  MISSED! Expected file was not in top_k chunks.")
            
        reciprocal_ranks.append(rr)
        print("-" * 50)
        
    # Final Metric Calculations
    hit_rate = (hits / len(test_dataset)) * 100
    mrr = sum(reciprocal_ranks) / len(test_dataset)
    
    print("\n=== FINAL RETRIEVAL ACCURACY METRICS ===")
    print(f"Total Test Queries: {len(test_dataset)}")
    print(f"Hit Rate (Precision@{k}): {hit_rate:.1f}%")
    print(f" Mean Reciprocal Rank (MRR): {mrr:.2f}")
    
    return {
        "total_queries": len(test_dataset),
        "hit_rate": hit_rate,
        "mrr": mrr
    }

if __name__ == "__main__":
    evaluate_retriever(k=3)