# AI Resume Analyzer

An intelligent resume analysis API built with **FastAPI**, **Pydantic**, and **OpenAI GPT-4o-mini**. Submit a resume and a job description — get back a match score, identified strengths, missing skills, and actionable recommendations.

---

## Features

- **Match Score** — 0–100 fit score between the resume and job description
- **Strengths** — what the candidate does well relative to the role
- **Missing Skills** — gaps between the resume and job requirements
- **Recommendations** — concrete steps to improve the resume for the role
- **Graceful fallback** — structured response when no API key is configured
- **Auto-generated docs** — OpenAPI UI at `/docs`

---

## Quick Start

### 1. Clone & enter the project

```bash
git clone <your-repo-url>
cd resume-analyzer
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your OpenAI API key

```bash
# macOS / Linux
export OPENAI_API_KEY="sk-..."

# Windows PowerShell
$env:OPENAI_API_KEY="sk-..."

# Or create a .env file (never commit this)
echo "OPENAI_API_KEY=sk-..." > .env
```

Get your key at [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)

### 5. Run the server

```bash
uvicorn main:app --reload --port 8000
```

Visit [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive API explorer.

---

## API Reference

### `GET /health`

Check server status and whether OpenAI is configured.

**Response:**

```json
{
  "status": "ok",
  "timestamp": "2025-06-14T12:00:00Z",
  "version": "1.0.0",
  "openai_configured": true,
  "model": "gpt-4o-mini"
}
```

---

### `POST /analyze-resume`

Analyze a resume against a job description.

**Request body:**

```json
{
  "resume_text": "string (min 50 chars)",
  "job_description": "string (min 20 chars)"
}
```

**Response:**

```json
{
  "match_score": 82,
  "strengths": [
    "5 years of Python experience directly matches the requirement",
    "REST API design and FastAPI usage align with backend role",
    "Proven track record delivering ML models to production"
  ],
  "missing_skills": [
    "Kubernetes / container orchestration not mentioned",
    "No experience with Terraform or infrastructure-as-code",
    "TypeScript listed as a requirement but absent from resume"
  ],
  "recommendations": [
    "Add a dedicated 'Skills' section listing Python, FastAPI, PostgreSQL prominently",
    "Include any Docker or container exposure, even personal projects",
    "Quantify ML impact: mention latency improvements or accuracy gains",
    "Consider a short TypeScript course and add it to your learning section"
  ]
}
```

---

## Full Example

### cURL

```bash
curl -X POST http://localhost:8000/analyze-resume \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Jane Doe | jane@example.com\n\nEXPERIENCE\nSenior Software Engineer – Acme Corp (2020–2024)\n- Built REST APIs with FastAPI and Python serving 2M req/day\n- Designed PostgreSQL schemas and optimized slow queries by 60%\n- Deployed ML classification models to AWS, reducing fraud by 35%\n- Led a team of 4 engineers, conducted weekly code reviews\n\nSKILLS\nPython, FastAPI, PostgreSQL, Docker, AWS, scikit-learn, pandas\n\nEDUCATION\nB.Sc. Computer Science – State University, 2019",
    "job_description": "We are looking for a Senior Backend Engineer to join our platform team.\n\nRequirements:\n- 4+ years Python experience\n- FastAPI or Django REST Framework\n- PostgreSQL and query optimization\n- Kubernetes and Docker\n- Terraform for infrastructure\n- TypeScript (nice to have)\n- Experience with ML pipelines preferred"
  }'
```

### Python (httpx)

```python
import httpx

payload = {
    "resume_text": "...",        # paste your resume text
    "job_description": "...",   # paste the job description
}

response = httpx.post("http://localhost:8000/analyze-resume", json=payload)
print(response.json())
```

### Sample Response

```json
{
  "match_score": 82,
  "strengths": [
    "5+ years of Python experience exceeds the 4-year requirement",
    "Direct FastAPI usage aligns perfectly with the backend stack",
    "PostgreSQL and query optimization experience is a strong match",
    "AWS deployment and ML pipeline experience is highly relevant",
    "Leadership experience adds value for a senior role"
  ],
  "missing_skills": [
    "Kubernetes not mentioned — listed as a key requirement",
    "Terraform / infrastructure-as-code has no coverage in resume",
    "TypeScript not present (listed as nice-to-have)"
  ],
  "recommendations": [
    "Add a 'Technologies' section and explicitly list Docker and any container orchestration work",
    "If you have any Kubernetes exposure (even personal), include it with context",
    "Quantify the ML model impact more precisely (e.g. precision/recall, latency)",
    "Mention any Terraform or AWS CDK usage, even at a basic level",
    "Add TypeScript to a learning roadmap or side-projects section"
  ]
}
```

---

## Fallback Mode (No API Key)

When `OPENAI_API_KEY` is not set, the API returns a structured fallback:

```json
{
  "match_score": 50,
  "strengths": [
    "Resume was received and parsed successfully",
    "Fallback mode: OpenAI API key is not configured"
  ],
  "missing_skills": [
    "Cannot perform AI analysis without OPENAI_API_KEY",
    "Configure the API key to enable full analysis"
  ],
  "recommendations": [
    "Set the OPENAI_API_KEY environment variable to enable AI-powered analysis",
    "Restart the server after adding the API key",
    "Visit https://platform.openai.com/api-keys to generate a key"
  ]
}
```

---

## Project Structure

```
resume-analyzer/
├── main.py            # FastAPI app — routes, models, OpenAI logic
├── requirements.txt   # Pinned dependencies
├── .gitignore         # Git exclusions (env files, caches, venvs)
└── README.md          # This file
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115 |
| Validation | Pydantic v2 |
| AI Model | OpenAI GPT-4o-mini |
| Server | Uvicorn (ASGI) |
| HTTP client | httpx |

---

## License

MIT
