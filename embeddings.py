# core/embeddings.py
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Union

# Load once (you can swap with another model later, like OpenAI or Cohere)
model = SentenceTransformer("all-MiniLM-L6-v2")

def get_embedding(text: str) -> np.ndarray:
    """Return embedding for a single text."""
    if not text or not text.strip():
        return np.zeros(model.get_sentence_embedding_dimension())
    return model.encode(text, normalize_embeddings=True)


def embed_resume_sections(sections: dict) -> dict:
    """Return embeddings for each resume section."""
    embeddings = {}
    for section, content in sections.items():
        embeddings[section] = get_embedding(content)
    return embeddings

def embed_job_postings(job_list: List[Dict[str, Union[str, float]]]) -> Dict[str, np.ndarray]:
    """
    Generate embeddings for job postings.
    Expected job_list format:
        [{"title": "Data Scientist", "description": "We are hiring..."}, ...]
    """
    return [
        {
            "title": job["title"],
            "embedding": get_embedding(job["description"]),
            "source": job.get("source", "unknown")
        }
        for job in job_list
    ]

def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    if not np.any(vec1) or not np.any(vec2):
        return 0.0
    return float(np.dot(vec1, vec2))

if __name__ == "__main__":
    sample_resume = {
        "summary": "Machine learning engineer experienced with LLMs and vector databases.",
        "skills": "Python, PyTorch, LangChain, FAISS, RAG systems."
    }
    embeddings = embed_resume_sections(sample_resume)
    print({k: v.shape for k, v in embeddings.items()})
