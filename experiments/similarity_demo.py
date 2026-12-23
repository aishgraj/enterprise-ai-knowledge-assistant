import numpy as np
from sentence_transformers import SentenceTransformer, util

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

sentences = [
    "How do I reset my password?",
    "I forgot my password and need account access.",
    "How do I make creamy chicken pasta?",
]

model = SentenceTransformer(MODEL_NAME)
embeddings = model.encode(sentences)


def cosine_similarity(a, b):
    """Dot product divided by the lengths of both vectors."""
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


pairs = [(0, 1), (0, 2), (1, 2)]
for i, j in pairs:
    score = cosine_similarity(embeddings[i], embeddings[j])
    check = float(util.cos_sim(embeddings[i], embeddings[j]))
    print(f"Sentence {i + 1} vs {j + 1}: {score:.4f} (library check: {check:.4f})")
    print(f"   {sentences[i]!r}  <->  {sentences[j]!r}")

# --- Recorded results (all-MiniLM-L6-v2, 384 dimensions, 2026-12-23) ---
# Prediction made before running: sentence 1 and 2 would be most similar.
# Sentence 1 vs 2: 0.7410  (highest; prediction correct)
# Sentence 1 vs 3: 0.0788
# Sentence 2 vs 3: 0.0571  (lowest)
# Note: 1 and 3 share "How do I" but score low, so the model compares
# meaning, not shared words. Scores are specific to this model.
