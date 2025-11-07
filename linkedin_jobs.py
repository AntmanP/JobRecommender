import requests

def fetch_jobs_from_arbeitnow(role: str, location: str = None, limit: int = 10):
    """
    Fetch job listings from the Arbeitnow Job Board API.
    No authentication required.
    """
    url = "https://www.arbeitnow.com/api/job-board-api"
    response = requests.get(url, timeout=20)

    if response.status_code != 200:
        print(f"[WARN] Arbeitnow fetch failed with status {response.status_code}")
        return []

    data = response.json()
    jobs = data.get("data", [])

    # Filter locally by role and location
    filtered = [
        job for job in jobs
        if role.lower() in job.get("title", "").lower()
        or (location and location.lower() in job.get("location", "").lower())
    ][:limit]

    results = []
    for job in filtered:
        results.append({
            "title": job.get("title"),
            "company": job.get("company_name"),
            "location": job.get("location"),
            "description": job.get("description"),
            "url": job.get("url"),
            "remote": job.get("remote"),
            "tags": job.get("tags"),
        })

    return results


# Example usage
if __name__ == "__main__":
    jobs = fetch_jobs_from_arbeitnow("machine learning engineer", "remote", limit=5)
    for j in jobs:
        print(f"{j['title']} @ {j['company']} ({j['location']})")
        print(f"➡️ {j['url']}\n")
