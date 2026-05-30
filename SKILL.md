---
name: job-match
description: "Analyze a job posting against a CV/resume to score fit, explain reasoning, and generate a tailored cover letter."
version: 1.0.0
author: Christian Nnorom
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Jobs, Career, CV, Resume, Cover Letter, Recruitment]
    related_skills: []
---

# Job Match Agent

Analyze a job posting against a candidate CV to produce a fit score, reasoning, and tailored cover letter.

## Workflow

When the user wants to analyze a job, follow these steps in order:

### Step 1 — Extract CV text

The user will provide a PDF file path. Run:

```bash
python scripts/read_cv.py "PATH_TO_CV.pdf"
```

This prints the full CV text to stdout.

### Step 2 — Fetch job description

If the user provides a URL:

```bash
python scripts/fetch_job.py "https://example.com/job-posting"
```

If the user pastes raw text directly, skip this step and use the text as-is.

### Step 3 — Score the fit

Once you have both CV text and job description text, reason through the following and produce a structured response:

```
SCORING CRITERIA:
- Required skills match (0-40 pts): How many required skills/technologies from the job appear in the CV?
- Experience level match (0-20 pts): Does the candidate's years/type of experience match what's asked?
- Domain/industry match (0-20 pts): Is the candidate's background relevant to this role/company?
- Nice-to-have match (0-20 pts): How many preferred/bonus skills are present?

OUTPUT FORMAT:
## Job Fit Analysis

**Role:** [Job title and company]
**Overall Score:** [X/100]

### Breakdown
- Required Skills: X/40 — [brief reasoning]
- Experience Level: X/20 — [brief reasoning]
- Domain Match: X/20 — [brief reasoning]
- Nice-to-haves: X/20 — [brief reasoning]

### Strengths
[3-5 bullet points of strongest matches]

### Gaps
[2-4 bullet points of missing or weak areas]

### Verdict
[2-3 sentences: should they apply? what to emphasise?]
```

### Step 4 — Generate cover letter

Using the CV and job description, write a tailored cover letter:

```
COVER LETTER RULES:
- 3-4 paragraphs, professional but not stiff
- Opening: name the role and lead with the strongest match
- Middle: 2 specific examples from CV that directly address job requirements
- Closing: express genuine interest, clear call to action
- Do NOT use generic phrases like "I am writing to express my interest"
- Mirror the language/keywords from the job description naturally
- Keep under 400 words

OUTPUT FORMAT:
## Cover Letter

[Full cover letter text]

---
Word count: [X]
Key terms matched: [comma-separated list of JD keywords used]
```

## Quick Reference

| Action | Command |
|--------|---------|
| Extract CV | `python scripts/read_cv.py "path/to/cv.pdf"` |
| Fetch job URL | `python scripts/fetch_job.py "https://..."` |
| Full analysis | Run steps 1-4 in sequence |

## Usage Examples

User: "Analyse this job for me [URL] using my CV at C:\Users\Me\cv.pdf"
→ Run read_cv.py, run fetch_job.py, score fit, generate cover letter

User: "Here's a job description [pastes text] and my CV is at C:\cv.pdf"
→ Run read_cv.py, use pasted text as job description, score fit, generate cover letter

## Notes
- Always show the score breakdown before the cover letter
- If CV extraction fails, ask user to paste CV text directly
- If job URL fetch fails, ask user to paste the job description text
- Be honest in the gap analysis — a useful score requires accurate assessment