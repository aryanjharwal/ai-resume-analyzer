import os
import json
import logging
from datetime import datetime
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Resume Analyzer",
    description="Analyzes resumes against job descriptions using OpenAI GPT-4o-mini",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ResumeRequest(BaseModel):
    resume_text: str = Field(..., min_length=50, description="The full text of the resume")
    job_description: str = Field(..., min_length=20, description="The job description to match against")


class AnalysisResponse(BaseModel):
    match_score: int = Field(..., ge=0, le=100, description="Match score between 0 and 100")
    strengths: List[str] = Field(..., description="Candidate strengths relative to the job")
    missing_skills: List[str] = Field(..., description="Skills required by the job but missing from resume")
    recommendations: List[str] = Field(..., description="Actionable recommendations to improve the resume")


SYSTEM_PROMPT = """You are an expert technical recruiter and career coach with deep knowledge of hiring practices.
Analyze the resume against the job description and return a structured JSON evaluation.

Return ONLY valid JSON with exactly these fields:
{
  "match_score": <integer 0-100>,
  "strengths": [<list of strength strings>],
  "missing_skills": [<list of missing skill strings>],
  "recommendations": [<list of actionable recommendation strings>]
}

Scoring guide:
- 90-100: Exceptional match — nearly all requirements met
- 70-89: Strong match — most requirements met, minor gaps
- 50-69: Moderate match — core skills present, notable gaps
- 30-49: Weak match — some transferable skills, significant gaps
- 0-29: Poor match — few relevant qualifications

Be specific and actionable. Identify concrete skills, not vague categories."""


def _fallback_response(resume_text: str, job_description: str) -> dict:
    """Return a structured fallback when OpenAI is unavailable."""
    return {
        "match_score": 50,
        "strengths": [
            "Resume was received and parsed successfully",
            "Fallback mode: OpenAI API key is not configured",
        ],
        "missing_skills": [
            "Cannot perform AI analysis without OPENAI_API_KEY",
            "Configure the API key to enable full analysis",
        ],
        "recommendations": [
            "Set the OPENAI_API_KEY environment variable to enable AI-powered analysis",
            "Restart the server after adding the API key",
            "Visit https://platform.openai.com/api-keys to generate a key",
        ],
    }


async def _analyze_with_openai(resume_text: str, job_description: str) -> dict:
    """Call GPT-4o-mini to analyze the resume against the job description."""
    from openai import AsyncOpenAI, APIError

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.warning("OPENAI_API_KEY not set — returning fallback response")
        return _fallback_response(resume_text, job_description)

    client = AsyncOpenAI(api_key=api_key)

    user_message = f"""RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Analyze the resume against this job description and return structured JSON."""

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=1024,
        )

        raw = response.choices[0].message.content
        data = json.loads(raw)

        return {
            "match_score": int(data.get("match_score", 50)),
            "strengths": [str(s) for s in data.get("strengths", [])],
            "missing_skills": [str(s) for s in data.get("missing_skills", [])],
            "recommendations": [str(r) for r in data.get("recommendations", [])],
        }

    except APIError as exc:
        logger.error("OpenAI API error: %s", exc)
        raise HTTPException(status_code=502, detail=f"OpenAI API error: {exc}")
    except (json.JSONDecodeError, KeyError, ValueError) as exc:
        logger.error("Failed to parse OpenAI response: %s", exc)
        raise HTTPException(status_code=502, detail="Failed to parse AI response — please retry")


@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint."""
    api_key_configured = bool(os.getenv("OPENAI_API_KEY"))
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "version": "1.0.0",
        "openai_configured": api_key_configured,
        "model": "gpt-4o-mini",
    }


@app.post("/analyze-resume", response_model=AnalysisResponse, tags=["Resume Analysis"])
async def analyze_resume(request: ResumeRequest):
    """
    Analyze a resume against a job description using GPT-4o-mini.

    Returns a match score, identified strengths, missing skills,
    and actionable recommendations.
    """
    logger.info("Received analyze-resume request (resume_len=%d, jd_len=%d)",
                len(request.resume_text), len(request.job_description))

    result = await _analyze_with_openai(request.resume_text, request.job_description)

    logger.info("Analysis complete — match_score=%d", result["match_score"])
    return AnalysisResponse(**result)
