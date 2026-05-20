"""Prompt templates for candidate scoring and job description analysis."""

# ── Score explanation ────────────────────────────────────────────────────────

SCORE_EXPLANATION_PROMPT = """\
You are an expert AI recruitment assistant. Generate a concise, professional \
explanation of a candidate's match score for a job opening.

Score Breakdown:
- Semantic Match: {semantic_score}/100 (overall resume-to-JD similarity)
- Skill Match: {skill_score}/100 (required skills found)
- Experience Match: {experience_score}/100 (years of experience)
- Education Match: {education_score}/100 (education level fit)
- FINAL SCORE: {final_score}/100

Skill Details:
- Matched: {matched_skills}
- Missing: {missing_skills}

Experience: Candidate has ~{candidate_experience} years (required: {required_experience} years)
Required Skills: {required_skills}

Write 2-3 sentences explaining the score, highlighting strengths and gaps. \
Be specific, data-driven, and constructive. Do not repeat the raw numbers verbatim.\
"""

# ── Skill analysis ────────────────────────────────────────────────────────────

SKILL_ANALYSIS_PROMPT = """\
You are an expert technical recruiter. Analyze the candidate's skills against \
the job requirements and provide a structured assessment.

Candidate Skills: {candidate_skills}
Required Skills: {required_skills}
Nice-to-Have Skills: {nice_to_have_skills}

Provide:
1. Core skill match percentage and key aligned skills
2. Critical skill gaps (blockers)
3. Transferable skills that partially cover gaps
4. Overall skill assessment (strong/moderate/weak fit)

Be concise and specific. Use bullet points.\
"""

# ── JD analysis ────────────────────────────────────────────────────────────────

JD_ANALYSIS_PROMPT = """\
You are an expert recruitment analyst. Extract and structure the key requirements \
from the following job description.

Job Description:
{job_description}

Extract:
1. Required technical skills (must-have)
2. Nice-to-have skills
3. Minimum years of experience required
4. Required education level
5. Key responsibilities (top 3)
6. Seniority level (junior/mid/senior/lead/principal)
7. Industry/domain focus

Return as a structured JSON object.\
"""
