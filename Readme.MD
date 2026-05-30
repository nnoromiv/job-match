# Job Match Agent — Hermes Agent Skill

A custom [Hermes Agent](https://hermes-agent.nousresearch.com) skill that analyses a job posting against your CV, scores your fit out of 100, and writes a tailored cover letter — delivered to your WhatsApp.

Built for the [Hermes Agent Challenge](https://dev.to/challenges/hermes).

---

## What It Does

1. Extracts text from your CV (PDF)
2. Fetches a job description from a URL or accepts pasted text
3. Scores your fit out of 100 across four criteria with honest reasoning
4. Generates a tailored cover letter using your CV content and the job's own keywords

## Demo

https://dev.to/nnoromiv/i-built-a-job-match-agent-with-hermes-agent-and-it-texts-me-the-results-on-whatsapp-281o

---

## Installation

**1. Install dependencies**

```bash
pip install pdfplumber httpx beautifulsoup4
```

**2. Copy the skill into your Hermes skills folder**

```
C:\Users\<you>\AppData\Local\hermes\skills\job-match\
```

Or on Linux/macOS:

```
~/.hermes/skills/job-match/
```

**3. Tell Hermes your CV path once**

```
Please remember my CV is always at: /path/to/your/cv.pdf
```

Hermes saves this to memory — you never need to repeat it.

---

## Usage

From any Hermes interface (terminal, WhatsApp, Telegram):

```
Job match this: https://some-job-posting-url.com
```

Or with pasted text:

```
Job match this: [paste job description text]
```

Hermes will run the full analysis and return the score breakdown and cover letter.

---

## Folder Structure

```
job-match/
├── SKILL.md              # Skill definition — workflow, scoring rubric, cover letter rules
└── scripts/
    ├── read_cv.py        # Extracts text from a PDF CV (pdfplumber + pypdf fallback)
    └── fetch_job.py      # Scrapes job description from a URL (httpx + beautifulsoup4)
```

---

## Scoring Criteria

| Dimension | Points |
|---|---|
| Required skills match | 0–40 |
| Experience level match | 0–20 |
| Domain / industry match | 0–20 |
| Nice-to-have skills | 0–20 |

The agent scores honestly — gaps are called out clearly, not papered over.

---

## Requirements

- [Hermes Agent](https://hermes-agent.nousresearch.com) installed and running
- Python 3.9+
- `pdfplumber`, `httpx`, `beautifulsoup4`

---

## Author

Christian Nnorom — [github.com/nnoromiv](https://github.com/nnoromiv) — [nnoromiv.com](https://nnorom.vercel.app)