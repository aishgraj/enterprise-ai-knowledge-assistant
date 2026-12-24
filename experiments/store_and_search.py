import os

import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

DATABASE_URL = os.environ["DATABASE_URL"]
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
FILENAME = "synthetic_faq.txt"

chunks = [
    "How do I reset my password?",
    "I forgot my password and need account access.",
    "How do I make creamy chicken pasta?",
]
query = "I can't log in to my account"

model = SentenceTransformer(MODEL_NAME)
chunk_embeddings = model.encode(chunks)
query_embedding = model.encode(query)

with psycopg.connect(DATABASE_URL) as conn:
    register_vector(conn)

    # Start clean so the script can be run repeatedly.
    # Deleting the document also deletes its chunks (ON DELETE CASCADE).
    conn.execute("DELETE FROM documents WHERE filename = %s", (FILENAME,))

    size = sum(len(c.encode("utf-8")) for c in chunks)
    doc_id = conn.execute(
        "INSERT INTO documents (filename, content_type, size_bytes) "
        "VALUES (%s, %s, %s) RETURNING id",
        (FILENAME, "text/plain", size),
    ).fetchone()[0]

    for index, (text, embedding) in enumerate(zip(chunks, chunk_embeddings)):
        conn.execute(
            "INSERT INTO chunks (document_id, chunk_index, content, embedding) "
            "VALUES (%s, %s, %s, %s)",
            (doc_id, index, text, embedding),
        )
    print(f"Stored document {doc_id} with {len(chunks)} chunks.\n")

    # Read one embedding back and compare it with the original.
    stored = conn.execute(
        "SELECT embedding FROM chunks WHERE document_id = %s AND chunk_index = 0",
        (doc_id,),
    ).fetchone()[0]
    stored = stored.to_numpy()
    print("stored vector length:", len(stored))
    print("first 5 stored:  ", stored[:5])
    print("first 5 original:", chunk_embeddings[0][:5], "\n")

    # Rank the chunks by closeness to the query.
    print(f"Query: {query!r}")
    rows = conn.execute(
        "SELECT chunk_index, content, 1 - (embedding <=> %s) AS similarity "
        "FROM chunks WHERE document_id = %s "
        "ORDER BY embedding <=> %s",
        (query_embedding, doc_id, query_embedding),
    ).fetchall()
    for chunk_index, content, similarity in rows:
        print(f"  {similarity:.4f}  [chunk {chunk_index}] {content}")

# --- Recorded results (all-MiniLM-L6-v2, PostgreSQL 17 + pgvector, 2026-12-24) ---
# Stored 1 document and 3 chunks. The vector read back had 384 numbers and
# matched the original exactly.
# Query "I can't log in to my account", similarity (1 - cosine distance):
#   0.5925  chunk 1  I forgot my password and need account access.
#   0.5871  chunk 0  How do I reset my password?
#   0.0255  chunk 2  How do I make creamy chicken pasta?
# The top two differ by only about 0.005, too small to treat as a real ranking.
# Data was still present after `docker restart kb-postgres` (chunk count 3).
