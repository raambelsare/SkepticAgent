# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "fastapi",
#   "uvicorn",
#   "requests",
#   "beautifulsoup4",
#   "google-genai",
#   "pypdf",
# ]
# ///

import os
import re
import json
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Optional, List
import requests
from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pypdf import PdfReader
from google import genai

from examples import EXAMPLES

app = FastAPI(title="AI Research Paper Skeptic Agent API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper function to parse arXiv XML search results
def parse_arxiv_xml(xml_data: str) -> List[dict]:
    root = ET.fromstring(xml_data)
    papers = []
    
    def strip_ns(tag: str) -> str:
        if tag.startswith("{"):
            return tag.split("}", 1)[1]
        return tag

    for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
        paper = {}
        authors = []
        
        # Check if it's an empty entry (arxiv returns a dummy entry if no results found)
        title_node = entry.find("{http://www.w3.org/2005/Atom}title")
        if title_node is None or title_node.text == "Error":
            continue
            
        for child in entry:
            tag = strip_ns(child.tag)
            if tag == "id":
                if child.text:
                    paper["id"] = child.text.split("/abs/")[-1].split("v")[0] # base id without version
                    paper["version_id"] = child.text.split("/abs/")[-1]
            elif tag == "title":
                paper["title"] = child.text.replace("\n", " ").strip() if child.text else ""
            elif tag == "summary":
                paper["summary"] = child.text.replace("\n", " ").strip() if child.text else ""
            elif tag == "published":
                paper["published"] = child.text.split("T")[0] if child.text else ""
            elif tag == "author":
                name_node = child.find("{http://www.w3.org/2005/Atom}name")
                if name_node is not None and name_node.text:
                    authors.append(name_node.text)
            elif tag == "link":
                if child.get("title") == "pdf":
                    paper["pdf_url"] = child.get("href")
            elif tag == "primary_category":
                paper["primary_category"] = child.get("term")
            elif tag in {"doi", "journal_ref", "comment"}:
                paper[tag] = child.text

        paper["authors"] = authors
        if "pdf_url" not in paper and "version_id" in paper:
            paper["pdf_url"] = f"https://arxiv.org/pdf/{paper['version_id']}.pdf"
        
        # Add entry only if it has a title
        if paper.get("title"):
            papers.append(paper)
            
    return papers

# Fetch papers from arXiv
def fetch_arxiv_papers(query: str, max_results: int = 5) -> List[dict]:
    base_url = "http://export.arxiv.org/api/query?"
    params = {
        "search_query": query,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending"
    }
    url = base_url + urllib.parse.urlencode(params)
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return parse_arxiv_xml(response.text)
        return []
    except Exception as e:
        print(f"Error fetching from arXiv: {e}")
        return []

# Fetch single paper details from arXiv
def fetch_arxiv_paper_by_id(arxiv_id: str) -> Optional[dict]:
    base_url = "http://export.arxiv.org/api/query?"
    params = {
        "id_list": arxiv_id,
        "max_results": 1
    }
    url = base_url + urllib.parse.urlencode(params)
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            papers = parse_arxiv_xml(response.text)
            return papers[0] if papers else None
        return None
    except Exception as e:
        print(f"Error fetching paper by ID: {e}")
        return None

# Download PDF and extract text (first 4 pages and last 2 pages)
def extract_pdf_text_from_url(pdf_url: str) -> str:
    print(f"Downloading PDF from {pdf_url}...")
    try:
        response = requests.get(pdf_url, timeout=15)
        if response.status_code != 200:
            print(f"Failed to download PDF. Status: {response.status_code}")
            return ""
            
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(response.content)
            temp_path = temp_file.name

        try:
            reader = PdfReader(temp_path)
            num_pages = len(reader.pages)
            print(f"PDF has {num_pages} pages.")
            
            pages_to_read = list(range(min(4, num_pages)))
            if num_pages > 4:
                pages_to_read.extend(range(max(4, num_pages - 2), num_pages))
            pages_to_read = sorted(list(set(pages_to_read)))
            
            extracted_text = ""
            for p in pages_to_read:
                extracted_text += f"\n--- PAGE {p+1} ---\n"
                extracted_text += reader.pages[p].extract_text()
            
            return extracted_text
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        return ""

# API Endpoints
@app.get("/api/examples")
def get_examples():
    return EXAMPLES

@app.get("/api/search")
def search_papers(q: str = Query(..., description="Search query")):
    # Check if the query is a direct arXiv ID
    arxiv_id_pattern = r'^\d{4}\.\d{4,5}(v\d+)?$'
    if re.match(arxiv_id_pattern, q.strip()):
        paper = fetch_arxiv_paper_by_id(q.strip())
        return [paper] if paper else []
        
    papers = fetch_arxiv_papers(q)
    return papers

@app.get("/api/paper/{arxiv_id}")
def get_paper_details(arxiv_id: str):
    paper = fetch_arxiv_paper_by_id(arxiv_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found on arXiv")
    return paper

@app.post("/api/analyze")
def analyze_paper(
    payload: dict = Body(..., description="Paper analysis settings")
):
    arxiv_id = payload.get("arxiv_id")
    title = payload.get("title")
    authors = payload.get("authors", [])
    abstract = payload.get("abstract", "")
    pdf_url = payload.get("pdf_url")
    custom_text = payload.get("custom_text")
    api_key = payload.get("api_key") or os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="No Gemini API Key provided. Please set it in the Settings panel."
        )

    # 1. Gather text content to analyze
    full_text_extracted = False
    text_content = ""
    
    if custom_text and custom_text.strip():
        text_content = custom_text
        full_text_extracted = True
    elif pdf_url:
        # Download and parse PDF in background
        text_content = extract_pdf_text_from_url(pdf_url)
        if text_content:
            full_text_extracted = True
            print("Successfully extracted PDF text segment.")
        else:
            print("PDF extraction failed, falling back to abstract only.")
            text_content = f"Title: {title}\nAbstract: {abstract}"
    else:
        text_content = f"Title: {title}\nAbstract: {abstract}"

    # 2. Build the LLM Prompt
    prompt = f"""
You are a world-class scientific skeptic, peer-reviewer, and research auditor. Your job is to conduct a thorough, unbiased, and highly critical audit of the following research paper's claims and methodology. You must approach the paper with a high degree of skepticism.

Paper Details:
- Title: {title}
- Authors: {', '.join(authors) if isinstance(authors, list) else authors}
- Published Date: {payload.get('published', 'Unknown')}
- Primary Category: {payload.get('primary_category', 'Unknown')}
- ArXiv ID: {arxiv_id or 'N/A'}
- Full Text Extracted: {'Yes (Segmented)' if full_text_extracted else 'No (Abstract/Metadata Only)'}

Paper Text Content for Audit:
--- START TEXT ---
{text_content[:25000]}  # Cap at 25k chars just in case
--- END TEXT ---

Perform a strict critique of the paper. You must return your analysis as a structured JSON object.

Your JSON response must contain exactly these fields and types:
{{
  "title": "String (the title of the paper)",
  "authors": ["List of Strings (the authors)"],
  "published": "String (date format YYYY-MM-DD or similar)",
  "primary_category": "String (the paper category)",
  "skepticism_score": Integer (between 0 and 100, where 0 means completely solid/highly reliable, and 100 means extreme skepticism/fraud/completely unreliable),
  "status": "String (Must be exactly one of: 'Solid / Highly Reliable', 'Minor Concerns', 'High Skepticism', 'Extreme Skepticism')",
  "summary": "String (A concise, layperson-friendly summary of your skepticism verdict, explaining the core doubts and concerns, max 4 sentences)",
  "claims_evaluation": [
    {{
      "claim": "String (the specific major claim made by the authors)",
      "evidence": "String (the methodology or evidence they present in the text to support it)",
      "critique": "String (your detailed skeptical critique of this claim and its evidence. Highlight why it might be invalid, weak, or unproven)"
    }}
  ],
  "pitfalls_detected": [
    {{
      "category": "String (e.g., 'Sample Size & Selection', 'Methodology & Controls', 'Statistical Validity', 'Reproducibility & Open Science', 'Funding & Bias')",
      "description": "String (detailed explanation of the pitfall or warning sign)",
      "severity": "String (Must be exactly one of: 'NONE', 'LOW', 'MEDIUM', 'HIGH')",
      "status": "String (Must be exactly one of: 'PASS', 'WARNING', 'FAIL')"
    }}
  ],
  "replication_likelihood": "String (A percentage estimate or range, e.g., 'Low (<15%)', 'Medium (50%)', 'High (>85%)')",
  "replication_rationale": "String (your scientific reasoning for the replication likelihood)",
  "actionable_next_steps": [
    "String (Actionable recommendation or question. Make this highly specific for decision-makers or researchers reading the paper. E.g., 'Ask the authors why they did not compare against Baseline X.', 'Do not use this model in production until replication checks are done on dataset Y.')"
  ],
  "suggested_reading": [
    "String (Queries or titles of existing literature that supports a contrary view, or represents baseline/prior research the user should consult)"
  ]
}}

Guidelines for analysis:
- Be fair but highly critical. Do not accept claims at face value.
- If the paper is abstract-only, flag the lack of full text as a reproducibility warning and state what *must* be checked in the full text.
- Check for common scientific pitfalls:
  - Small sample size (N < 50 for clinical/psychology, or few training runs for AI).
  - Lack of baseline comparisons (comparing only to weak baselines or omitting state-of-the-art baselines).
  - Confounding variables not controlled for.
  - P-hacking or selective reporting of metrics.
  - Overclaiming: e.g., claiming A causes B when they only showed correlation, or claiming a general capability from a narrow benchmark.
  - Conflict of interest: e.g., corporate funding, authors with commercial stakes.
  - No open code or open data links.
- Make the skepticism_score reflect the severity of the flaws. A high score (e.g. >70) means the paper should not be trusted for important decisions.

Return ONLY the JSON string. Do not wrap it in ```json ... ``` blocks, or if you do, ensure it is clean. The response must be parseable by json.loads().
"""

    # 3. Call Gemini
    try:
        client = genai.Client(api_key=api_key)
        # Try gemini-2.5-flash as the standard, high-context, fast model
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )
        
        response_text = response.text.strip()
        # Strip code block markdown if Gemini outputs it anyway
        if response_text.startswith("```"):
            # Remove ```json and ```
            response_text = re.sub(r'^```(?:json)?\n', '', response_text)
            response_text = re.sub(r'\n```$', '', response_text)
            response_text = response_text.strip()
            
        analysis_result = json.loads(response_text)
        
        # Ensure correct keys exist
        analysis_result["pdf_url"] = pdf_url
        analysis_result["arxiv_id"] = arxiv_id
        
        return analysis_result
        
    except Exception as e:
        print(f"Gemini API execution error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error executing Gemini analysis: {str(e)}"
        )

# Serve Frontend static assets
# Ensure the static folder exists
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static")
os.makedirs(static_dir, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def read_index():
    return FileResponse(os.path.join(static_dir, "index.html"))

if __name__ == "__main__":
    import uvicorn
    # Start the FastAPI server on port 8001 (or custom PORT)
    port = int(os.environ.get("PORT", 8001))
    uvicorn.run(app, host="127.0.0.1", port=port)
