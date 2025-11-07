# main.py

from core.agent import JobSearchAgent
from core.resume_parser import parse_resume_pdf

def extract_resume_topics(resume_path):
    """Generate dynamic search terms from resume content."""
    parsed = parse_resume_pdf(resume_path)
    text = parsed["full_text"].lower()

    # quick keyword inference from resume
    import re
    skills = re.findall(r"\b(python|java|aws|azure|ml|machine learning|data|backend|frontend|ai|nlp|devops|cloud)\b", text)
    roles = re.findall(r"\b(engineer|developer|scientist|analyst|architect)\b", text)

    # make unique and concise search terms
    inferred_terms = list(set([f"{s} {r}" for s in skills for r in roles]))
    inferred_terms = inferred_terms[:5] or ["software engineer", "developer"]

    print(f"[INFO] Auto-generated search terms: {inferred_terms}")
    return inferred_terms


if __name__ == "__main__":
    resume_path = "C:/Users/10508869/MyAgent/resume job searcher/Resume.pdf"  

    manual_input = input("\n💬 Enter any additional job keywords (comma-separated): ").strip()
    manual_terms = [t.strip() for t in manual_input.split(",") if t.strip()]


    # auto-generate search terms from resume content
    inferred_terms = extract_resume_topics(resume_path)

    # initialize and run the agent
    agent = JobSearchAgent(
        resume_path=resume_path,
        search_terms=manual_terms+inferred_terms,
        llm_model="phi3:mini"
    )

    agent.run(max_loops=3)
