"""Shared helpers: secrets, database connection, embeddings."""
import os
import tomllib
from pathlib import Path

import numpy as np
import psycopg
from google import genai
from google.genai import types
from pgvector.psycopg import register_vector

ROOT = Path(__file__).resolve().parents[1]
EMBED_MODEL = "gemini-embedding-001"  # supports task_type (doc vs query); checked Dec 2026
DIM = 768                             # smaller than the 3072 default: cheaper, still good


def secret(key: str) -> str:
    """Read from .streamlit/secrets.toml locally, or an environment variable when deployed."""
    f = ROOT / ".streamlit" / "secrets.toml"
    if f.exists():
        val = tomllib.loads(f.read_text()).get(key)
        if val:
            return val
    if key in os.environ:
        return os.environ[key]
    try:  # Streamlit Community Cloud: secrets pasted in the app's Settings
        import streamlit as st
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    raise KeyError(f"Missing secret {key}: add it to .streamlit/secrets.toml")


def connect() -> psycopg.Connection:
    conn = psycopg.connect(secret("DATABASE_URL"))
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)  # lets us pass numpy arrays as vector values
    return conn


_client = None


def embed(texts: list[str], task: str) -> list[np.ndarray]:
    """task = 'RETRIEVAL_DOCUMENT' for chunks, 'RETRIEVAL_QUERY' for user questions."""
    global _client
    _client = _client or genai.Client(api_key=secret("GEMINI_API_KEY"))
    out = []
    for i in range(0, len(texts), 50):  # batch size 50 is a safe guess, not a documented limit
        res = _client.models.embed_content(
            model=EMBED_MODEL,
            contents=texts[i:i + 50],
            config=types.EmbedContentConfig(task_type=task, output_dimensionality=DIM),
        )
        for e in res.embeddings:
            v = np.array(e.values, dtype=np.float32)
            out.append(v / np.linalg.norm(v))  # docs: non-3072 vectors must be normalised
    return out
