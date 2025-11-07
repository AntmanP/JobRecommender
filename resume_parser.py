# core/resume_parser.py
import re
from pathlib import Path
from typing import Dict
import fitz

def clean_text(text: str) -> str:
    """Normalize whitespace and remove junk."""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def segment_resume_sections(text: str) -> Dict[str, str]:
    """Roughly segment resume into sections."""
    sections = {}
    section_titles = [
        "experience", "projects", "education", "skills",
        "summary", "certifications", "publications"
    ]

    lines = text.splitlines()
    current_section = "general"
    sections[current_section] = ""

    for line in lines:
        lower_line = line.lower().strip()
        matched = None
        for title in section_titles:
            if title in lower_line and len(line.split()) < 8:
                matched = title
                break
        if matched:
            current_section = matched
            sections[current_section] = ""
        else:
            sections[current_section] += " " + line.strip()

    return {k: v.strip() for k, v in sections.items() if v.strip()}


def parse_resume_pdf(pdf_path: str) -> Dict:
    """Parse PDF resume and return structured text sections."""
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"File not found: {pdf_path}")

    raw_text = extract_text_from_pdf_pymupdf(str(pdf_path))
    sections = segment_resume_sections(raw_text)  # Segment before cleaning
    
    # Clean each section individually
    cleaned_sections = {k: clean_text(v) for k, v in sections.items()}
    cleaned_full_text = clean_text(raw_text)

    parsed = {
        "full_text": cleaned_full_text,
        "sections": cleaned_sections,
        "raw_text_length": len(cleaned_full_text)
    }
    return parsed


def extract_text_from_pdf_pymupdf(pdf_path: str) -> str:
    """Extract text from PDF using PyMuPDF (faster, no OCR)."""
    doc = fitz.open(pdf_path)
    text = ""
    for page_num in range(doc.page_count):
        page = doc[page_num]
        text += f"\n\n--- Page {page_num + 1} ---\n\n" + page.get_text()
    doc.close()
    return text


##if __name__ == "__main__":
  #  pdf_file = "C:/Users/10508869/MyAgent/resume job searcher/Resume.pdf"  
 #   parsed = parse_resume_pdf(pdf_file)
 #   print(f"\n? Total text length: {parsed['raw_text_length']}")
 #   print(f"? Sections found: {list(parsed['sections'].keys())}")