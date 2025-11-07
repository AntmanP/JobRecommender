# storage/vector_store.py

import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict
import uuid
import time

class ChromaVectorStore:
    def __init__(self, persist_dir="data/chroma_store"):
        # Initialize persistent Chroma client
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(name="jobs")

    def add(self, embeddings, metadatas):
            if not embeddings:
                print("[WARN] Empty embeddings list received. Skipping add().")
                return
            ids = [str(time.time_ns() + i) for i in range(len(embeddings))]
            self.collection.add(
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )

    def search(self, query_vector: List[float], top_k: int = 5):
        """Return top_k most similar items."""
        results = self.collection.query(
            query_embeddings=[query_vector],
            n_results=top_k
        )

        matches = []
        for meta, dist in zip(results["metadatas"][0], results["distances"][0]):
            matches.append((meta, 1 - dist))  # convert distance → similarity
        return matches

    def clear(self):
        """Delete all entries."""
        self.client.delete_collection("jobs")
        self.collection = self.client.get_or_create_collection(name="jobs")
