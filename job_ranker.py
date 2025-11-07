# core/job_ranker.py

from typing import List, Dict, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from core.embeddings import get_embedding


def compute_job_similarity(resume_text: str, jobs: List[Dict]) -> List[Tuple[Dict, float]]:
    """
    Compute similarity between a resume and multiple job postings.
    Returns list of (job, similarity_score) sorted by relevance.
    """

    # Get embedding for the full resume
    resume_emb = np.array(get_embedding(resume_text)).reshape(1, -1)

    results = []
    for job in jobs:
        job_text = (
            job.get("title", "") + " " +
            job.get("description", "") + " " +
            " ".join(job.get("tags", []))
        )
        job_emb = np.array(get_embedding(job_text)).reshape(1, -1)
        sim = cosine_similarity(resume_emb, job_emb)[0][0]
        results.append((job, sim))

    # Sort descending by similarity
    ranked = sorted(results, key=lambda x: x[1], reverse=True)
    return ranked


def print_top_matches(ranked_jobs: List[Tuple[Dict, float]], top_n: int = 5):
    """Pretty print top N job matches."""
    print("\n🔍 Top Job Matches:")
    print("-" * 50)
    for i, (job, score) in enumerate(ranked_jobs[:top_n]):
        print(f"{i+1}. {job['title']} ({job['company']}) — Score: {score:.3f}")
        print(f"   Location: {job.get('location', 'N/A')}")
        print(f"   Tags: {', '.join(job.get('tags', []))}")
        print(f"   URL: {job['url']}")
        print("-" * 50)
