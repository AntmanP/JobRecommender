import requests

def qfetch_remoteok_jobs(tags=None, limit=20):
    url = "https://remoteok.com/api"
    resp = requests.get(url)
    resp.raise_for_status()
    data = resp.json()

    jobs = []
    for j in data[1:]:  # first element is metadata
        if tags and not any(t in (j.get("tags") or []) for t in tags): # the api response returns a json string with tag as one of the properties.
            continue
        jobs.append({
            "id": j.get("id"),
            "title": j.get("position"),
            "company": j.get("company"),
            "location": j.get("location"),
            "tags": j.get("tags"),
            "description": j.get("description"),
            "url": j.get("url"),
            "date_posted": j.get("date"),
        })
        if len(jobs) >= limit:
            break
    return jobs

# core/job_fetcher.py
from typing import List, Dict

def fetch_remoteok_jobs(query: str) -> List[Dict]:
    """
    Mock RemoteOK fetcher for testing pipeline.
    Returns a static JSON-like list of job postings related to software/ML.
    """
    print(f"[MOCK] Fetching jobs for query: {query}")

    sample_jobs = [
        {
            "title": "Software Engineer",
            "company": "TechNova",
            "location": "Remote",
            "url": "https://example.com/job1",
            "description": (
                "We are looking for a Software Engineer with strong Python and cloud experience. "
                "Work on backend APIs, distributed systems, and CI/CD automation."
            ),
        },
        {
            "title": "Machine Learning Engineer",
            "company": "DataCore AI",
            "location": "Remote",
            "url": "https://example.com/job2",
            "description": (
                "Join our ML team to build deep learning pipelines and deploy models at scale. "
                "Skills: PyTorch, TensorFlow, and AWS SageMaker."
            ),
        },
        {
            "title": "Software Developer",
            "company": "NextGen Systems",
            "location": "Remote",
            "url": "https://example.com/job3",
            "description": (
                "Develop software applications using JavaScript and Node.js. "
                "Experience with databases and RESTful APIs is a plus."
            ),
        },
    ]

    # Optionally filter by query keywords (case-insensitive)
    filtered = [
        job for job in sample_jobs if query.lower() in job["title"].lower() or query.lower() in job["description"].lower()
    ]

    # If no matches, return all (to avoid empty result bottleneck)
    return filtered if filtered else sample_jobs

if __name__ == "__main__":
    results = fetch_remoteok_jobs(tags=["python", "ml"], limit=10)
    for r in results:
        print(f"{r['title']} @ {r['company']} ({r['location']})")
        print(f"URL: {r['url']}\n")
