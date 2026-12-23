from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

sentences = [
    "How do I reset my password?",
    "I forgot my password and need account access.",
    "How do I make creamy chicken pasta?",
]

model = SentenceTransformer(MODEL_NAME)
embeddings = model.encode(sentences)

print("shape:", embeddings.shape)
print("numbers per sentence:", embeddings.shape[1])
print("first 5 numbers of sentence 1:", embeddings[0][:5])
