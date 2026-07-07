# AI Research Paper Skeptic Agent

A powerful, agentic web application designed to critically audit scientific research papers. By combining arXiv integrations, PDF text extraction, and the Gemini API, this tool evaluates methodology, detects potential pitfalls (e.g., p-hacking, small sample sizes, overclaiming), and provides actionable next steps for decision-makers.

## 🌟 Features

- **arXiv Search Integration**: Search and instantly fetch metadata and PDF links for millions of academic papers.
- **Smart PDF Extraction**: Automatically downloads and extracts key segments (Abstract, Introduction, Conclusion, References) to fit efficiently within LLM context windows.
- **Multi-Dimensional Skeptic Audit**: 
  - **Skepticism Index**: A 0-100 visual score gauge.
  - **Claims vs. Critique**: Compares author claims against a skeptical peer-review critique.
  - **Critical Pitfalls**: Checklists evaluating methodology, control groups, and replication likelihood.
  - **Action Plan**: Generates concrete next steps for stakeholders before relying on the findings.
- **Demo Mode**: Includes pre-computed, zero-setup audits of landmark papers (LK-99, Attention Is All You Need, Power Posing).
- **Premium Glassmorphic UI**: Beautiful dark-mode dashboard with fluid animations and responsive design.

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, FastAPI, `uv` (for dependency management), `google-genai` (Gemini API), `pypdf` (text extraction), `BeautifulSoup4`.
- **Frontend**: HTML5, Vanilla CSS (Glassmorphism & HSL Variables), Vanilla JavaScript.
- **Fonts & Icons**: Google Fonts (Outfit, Space Grotesk), FontAwesome.

## 🚀 Getting Started

### Prerequisites
- [uv](https://github.com/astral-sh/uv) installed on your system.
- A Gemini API Key (optional for Demo Mode, required for auditing new papers). You can get one from [Google AI Studio](https://aistudio.google.com/).

### Running Locally

1. **Navigate to the project directory:**
   ```bash
   cd path/to/paper-skeptic-agent
   ```

2. **Start the FastAPI Server:**
   Using `uv run`, the dependencies are automatically managed and the server will boot up:
   ```bash
   uv run backend/app.py
   ```

3. **Open the Application:**
   Navigate to `http://127.0.0.1:8000/` in your web browser.

## 🎮 Usage

### 1. Demo Mode
If you don't have an API key, you can still experience the full power of the agent. Go to the **Landmark Cases** tab and select any pre-computed example (like *LK-99*) to view an extensive skeptic audit instantly.

### 2. Live Skepticism Audit
- Click the **Settings** (gear icon) in the top right to configure your Gemini API Key securely (it's saved in your browser's local storage).
- Use the **Search arXiv** tab to find a paper.
- Click a search result to trigger the audit. The backend will fetch the paper, segment the text, and run a comprehensive analysis using the Gemini model.
- Alternatively, use the **Paste Abstract** tab to manually input text from non-arXiv sources.

## 📂 Project Structure

```text
paper-skeptic-agent/
├── README.md              # Project documentation
├── backend/
│   ├── app.py             # FastAPI backend, routing, PDF parsing, and Gemini SDK logic
│   └── examples.py        # Pre-computed skepticism data for Demo Mode
└── static/
    ├── index.html         # Main SPA layout and dashboard structure
    ├── styles.css         # Custom CSS, styling, and animations
    └── app.js             # Frontend logic, API handling, and UI interactions
```
