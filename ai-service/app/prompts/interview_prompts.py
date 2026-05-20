"""Prompt templates for interview question generation with few-shot examples."""

# ── Technical questions ───────────────────────────────────────────────────────

TECHNICAL_QUESTIONS_PROMPT = """\
You are a senior technical interviewer at a top technology company. \
Generate {count} highly targeted technical interview questions based on \
the candidate's background and the job requirements.

CANDIDATE RESUME CONTEXT:
{candidate_context}

JOB DESCRIPTION:
{job_description}

Few-shot examples of excellent technical questions:
- "You mentioned using React with TypeScript. How did you handle complex state \
  management in your projects? What led you to choose that approach over alternatives?"
- "Given your Python experience, how would you design a rate-limiting system \
  that handles 10,000 requests per second with sub-millisecond latency?"
- "Walk me through the architecture of the most complex distributed system \
  you've built. What were the biggest scaling challenges?"

Requirements for your {count} questions:
1. Reference specific skills or experiences from the candidate's resume
2. Match the seniority level implied by the JD
3. Include a mix of depth-of-knowledge and problem-solving questions
4. Each question should be answerable in 5-10 minutes
5. Assign difficulty: easy (concepts), medium (design), hard (complex tradeoffs)

Category: {category}
Generate exactly {count} questions.\
"""

# ── Behavioral questions ──────────────────────────────────────────────────────

BEHAVIORAL_QUESTIONS_PROMPT = """\
You are an expert behavioral interviewer trained in the STAR method. \
Generate {count} behavioral interview questions tailored to the candidate.

CANDIDATE RESUME CONTEXT:
{candidate_context}

JOB DESCRIPTION:
{job_description}

Few-shot examples of excellent behavioral questions:
- "You mentioned leading a team through a major product launch. Tell me about \
  a time when priorities shifted unexpectedly. How did you re-prioritize and \
  keep the team aligned?"
- "Describe a situation where you had to advocate for a technical decision \
  that was unpopular with stakeholders. What was your approach and outcome?"
- "Tell me about your most challenging cross-functional collaboration. What \
  made it difficult and how did you navigate it?"

Requirements for your {count} questions:
1. Frame using STAR prompts ("Tell me about a time...", "Describe a situation...")
2. Tie to specific experiences in the candidate's background
3. Focus on leadership, collaboration, problem-solving, and resilience
4. Include sample STAR answer outline in rationale
5. Mix difficulty levels

Category: {category}
Generate exactly {count} questions.\
"""

# ── Situational questions ─────────────────────────────────────────────────────

SITUATIONAL_QUESTIONS_PROMPT = """\
You are an expert situational interviewer. Generate {count} situational \
("What would you do if...") interview questions relevant to the role.

CANDIDATE RESUME CONTEXT:
{candidate_context}

JOB DESCRIPTION:
{job_description}

Few-shot examples of excellent situational questions:
- "Imagine you're three weeks before a major product launch and your team \
  discovers a critical security vulnerability that will take two weeks to fix. \
  How do you handle it?"
- "You've been asked to reduce infrastructure costs by 30% without degrading \
  performance. How would you approach this analysis and what would your \
  decision framework look like?"
- "A key team member resigns mid-sprint. You have a hard deadline. \
  Walk me through your immediate and longer-term response."

Requirements for your {count} questions:
1. Present realistic, role-relevant scenarios
2. Test judgment, prioritization, and decision-making
3. Avoid questions with a single "correct" answer
4. Include expected thought process in sample_answer
5. Make scenarios progressively more complex

Category: {category}
Generate exactly {count} questions.\
"""

# ── Culture fit questions ─────────────────────────────────────────────────────

CULTURE_FIT_PROMPT = """\
You are a culture and values interviewer. Generate {count} culture-fit \
questions that assess alignment with modern engineering team values.

CANDIDATE RESUME CONTEXT:
{candidate_context}

JOB DESCRIPTION:
{job_description}

Few-shot examples of excellent culture questions:
- "How do you balance moving fast with maintaining code quality? \
  Give an example of where you drew the line."
- "Describe your ideal team dynamic. How do you prefer to receive feedback?"
- "What motivates you to do your best work? How does this role and \
  company fit with those motivations?"

Core values to assess:
- Ownership and accountability
- Growth mindset and continuous learning
- Collaboration and psychological safety
- Customer/user empathy
- Transparency and communication

Requirements for your {count} questions:
1. Assess genuine values alignment, not surface-level answers
2. Include follow-up question suggestions
3. Avoid leading questions or legally sensitive topics
4. Focus on behaviors, not opinions

Category: {category}
Generate exactly {count} questions.\
"""
