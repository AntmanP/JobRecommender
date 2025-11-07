# core/agent.py

import time
import json
import requests
from typing import List, Dict
from core.resume_parser import parse_resume_pdf
from core.embeddings import get_embedding
from core.job_ranker import compute_job_similarity, print_top_matches
from fetchers.linkedin_jobs import fetch_jobs_from_arbeitnow
from storage.vector_store import ChromaVectorStore
import requests
import textwrap
import time

class JobSearchAgent:
    def __init__(self, resume_path: str, search_terms: List[str], llm_model:str):
        self.resume_path = resume_path
        self.search_terms = search_terms
        self.vector_store = ChromaVectorStore()
        self.resume_data = None
        self.resume_vector = None
        self.search_memory = []
        self.llm_model = llm_model

    # -----------------------------------------
    # 🧩 STEP 1: Parse + Embed Resume
    # -----------------------------------------
    def load_resume(self):
        print("[INFO] Parsing and embedding resume...")
        self.resume_data = parse_resume_pdf(self.resume_path)
        self.resume_vector = get_embedding(self.resume_data["full_text"])
        self.vector_store.add(
            [self.resume_vector.tolist()],
            [{"type": "resume", "name": "User Resume"}]
        )
        print("[INFO] Resume loaded and stored.\n")

    # -----------------------------------------
    # 🔍 STEP 2: Fetch Jobs (safe version)
    # -----------------------------------------
    def fetch_jobs(self, query: str) -> List[Dict]:
        print(f"[INFO] Fetching jobs for: {query}")
        try:
            jobs_linkedin = fetch_jobs_from_arbeitnow(query, "United States", limit=20)
        except Exception as e:
            print(f"[WARN] LinkedIn fetch failed: {e}")
            jobs_linkedin = []

        job_vectors, job_meta = [], []
        for job in jobs_linkedin:
            title = job.get("title", "").strip()
            desc = job.get("description", "").strip()

            if not title and not desc:
                continue  # skip empty listings

            job_text = f"{title} {desc}"
            job_vector = get_embedding(job_text)
            job_vectors.append(job_vector.tolist())
            job_meta.append({
                "type": "job",
                "title": title or "Untitled",
                "company": job.get("company", "Unknown"),
                "url": job.get("url", ""),
                "location": job.get("location", "N/A")
            })

        # only add if we actually have jobs
        if job_vectors:
            self.vector_store.add(job_vectors, job_meta)
            print(f"[INFO] Added {len(job_vectors)} jobs to vector store.")
        else:
            print(f"[WARN] No valid job data to embed for '{query}'.")

        return jobs_linkedin

    # -----------------------------------------
    # 🧠 STEP 3: Local LLM Critique (Ollama)
    # -----------------------------------------
    def llm_critique_results(self, resume_text: str, top_jobs: list) -> dict:
        """Ultra-light critique optimized for CPU models like phi3:mini."""
        def shorten(text, limit=400):
            return text[:limit].replace("\n", " ") + "..." if len(text) > limit else text

        if not top_jobs:
            return {
                "summary": "No jobs found to critique.",
                "action": "expand",
                "suggested_keywords": []
            }

        resume_snippet = shorten(resume_text, 600)
        job_snippets = "\n".join([
            f"- {shorten(j.get('title', 'Untitled'), 40)} at {shorten(j.get('company', 'Unknown'), 40)}: "
            f"{shorten(j.get('description', ''), 200)}"
            for j in top_jobs[:2]
        ])

        prompt = (
            "Given the short resume and job list below, say if these roles fit well or not. "
            "Respond ONLY in compact JSON like this:\n"
            '{"summary":"<short sentence>","action":"continue|expand|refine","suggested_keywords":["kw1","kw2"]}\n\n'
            f"Resume: {resume_snippet}\n\nJobs:\n{job_snippets}\n"
        )

        # try up to 2 quick attempts
        for attempt in range(2):
            try:
                r = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": self.llm_model,  # "phi3:mini"
                        "prompt": prompt[:1500],
                        "stream": False,
                        "options": {"num_predict": 120, "temperature": 0.3},
                    },
                    timeout=30,
                )

                if r.status_code != 200:
                    print(f"[WARN] Ollama error {r.status_code}: {r.text[:150]}")
                    continue

                text = r.json().get("response", "").strip()

                # try to parse JSON directly
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    start, end = text.find("{"), text.rfind("}")
                    if start != -1 and end != -1:
                        return json.loads(text[start:end + 1])
                    return {"summary": text[:120], "action": "expand", "suggested_keywords": []}

            except requests.Timeout:
                print(f"[WARN] phi3 timed out (attempt {attempt+1}) — shortening input.")
                prompt = prompt[: int(len(prompt) * 0.6)]
                time.sleep(2)
            except Exception as e:
                print(f"[WARN] phi3 call failed: {e}")
                time.sleep(2)

        # ultimate fallback (no LLM result)
        return {
            "summary": "LLM did not respond — skipping critique.",
            "action": "expand",
            "suggested_keywords": [],
        }



    # -----------------------------------------
    # 🌀 STEP 4: Agent Control Loop
    # -----------------------------------------
    def run(self, max_loops: int = 3):
        """Main reasoning loop."""
        self.vector_store.clear()
        self.load_resume()

        for i in range(max_loops):
            if i >= len(self.search_terms):
                print("[INFO] All queries exhausted.")
                break

            query = self.search_terms[i]
            self.search_memory.append(query)
            jobs = self.fetch_jobs(query)

            ranked = compute_job_similarity(self.resume_data["full_text"], jobs)
            top_jobs = [job for job, _ in ranked[:5]]
            print_top_matches(ranked, top_n=5)

            # 🧩 STEP 5: Critique & Iterate
            if not top_jobs:
                print("[WARN] No top jobs found to critique. Skipping LLM critique for this loop.")
                continue  # go to next iteration

            critique = self.llm_critique_results(self.resume_data["full_text"], top_jobs)
            print(f"\n🧩 LLM Critique Summary: {critique['summary']}")
            print(f"🔁 Suggested Action: {critique['action']}")
            print(f"🔑 Suggested Keywords: {critique['suggested_keywords']}")

            if critique["action"] == "continue":
                print("[INFO] ✅ Suitable jobs found. Stopping search.")
                break
            elif critique["action"] in ("expand", "refine"):
                self.search_terms.extend(critique["suggested_keywords"][:2])

            time.sleep(2)
