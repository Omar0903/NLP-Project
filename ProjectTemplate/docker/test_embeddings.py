from sentence_transformers import SentenceTransformer

# تحميل الموديل
model = SentenceTransformer('all-MiniLM-L6-v2')

# جمل تجريبية
texts = [
    "I love machine learning",
    "AI is transforming the world",
    "Cats are cute"
]

# تحويل النصوص إلى vectors
embeddings = model.encode(texts)

# طباعة النتائج
print("Shape:", embeddings.shape)
print("First vector sample:")
print(embeddings[0])