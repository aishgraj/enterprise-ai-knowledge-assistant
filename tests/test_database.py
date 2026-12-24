import os

import numpy as np
import psycopg
import pytest
from pgvector.psycopg import register_vector

DATABASE_URL = os.environ.get("DATABASE_URL")
DIMENSIONS = 384

pytestmark = pytest.mark.skipif(
    DATABASE_URL is None, reason="DATABASE_URL is not set"
)


@pytest.fixture
def conn():
    """A connection whose changes are always rolled back after the test."""
    with psycopg.connect(DATABASE_URL) as connection:
        register_vector(connection)
        yield connection
        connection.rollback()


def unit_vector(position: int) -> np.ndarray:
    """A 384-number vector that is 1.0 at one position and 0.0 elsewhere."""
    vector = np.zeros(DIMENSIONS, dtype=np.float32)
    vector[position] = 1.0
    return vector


def add_document(conn) -> int:
    return conn.execute(
        "INSERT INTO documents (filename, content_type, size_bytes) "
        "VALUES ('test.txt', 'text/plain', 10) RETURNING id"
    ).fetchone()[0]


def add_chunk(conn, doc_id, index, text, embedding):
    conn.execute(
        "INSERT INTO chunks (document_id, chunk_index, content, embedding) "
        "VALUES (%s, %s, %s, %s)",
        (doc_id, index, text, embedding),
    )


def test_embedding_round_trip_is_lossless(conn):
    original = np.random.default_rng(0).random(DIMENSIONS, dtype=np.float32)
    doc_id = add_document(conn)
    add_chunk(conn, doc_id, 0, "hello", original)

    stored = conn.execute(
        "SELECT embedding FROM chunks WHERE document_id = %s", (doc_id,)
    ).fetchone()[0].to_numpy()

    assert len(stored) == DIMENSIONS
    assert np.allclose(stored, original)


def test_nearest_neighbour_search_orders_by_closeness(conn):
    doc_id = add_document(conn)
    add_chunk(conn, doc_id, 0, "A", unit_vector(0))
    add_chunk(conn, doc_id, 1, "B", unit_vector(1))
    add_chunk(conn, doc_id, 2, "C", unit_vector(0) + unit_vector(1))

    rows = conn.execute(
        "SELECT content FROM chunks WHERE document_id = %s "
        "ORDER BY embedding <=> %s",
        (doc_id, unit_vector(0)),
    ).fetchall()

    # A points exactly the same way as the query, C partly, B not at all.
    assert [row[0] for row in rows] == ["A", "C", "B"]


def test_deleting_document_deletes_its_chunks(conn):
    doc_id = add_document(conn)
    add_chunk(conn, doc_id, 0, "A", unit_vector(0))

    conn.execute("DELETE FROM documents WHERE id = %s", (doc_id,))

    remaining = conn.execute(
        "SELECT count(*) FROM chunks WHERE document_id = %s", (doc_id,)
    ).fetchone()[0]
    assert remaining == 0


def test_wrong_vector_size_is_rejected(conn):
    doc_id = add_document(conn)
    with pytest.raises(psycopg.errors.DataException):
        add_chunk(conn, doc_id, 0, "bad", np.zeros(3, dtype=np.float32))


def test_duplicate_chunk_index_is_rejected(conn):
    doc_id = add_document(conn)
    add_chunk(conn, doc_id, 0, "first", unit_vector(0))
    with pytest.raises(psycopg.errors.UniqueViolation):
        add_chunk(conn, doc_id, 0, "second", unit_vector(1))
