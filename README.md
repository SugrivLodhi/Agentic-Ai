# Agentic-AI

Python examples using the **OpenAI Python SDK** for **ChatGPT / Chat Completions** (`main.py`), plus other scripts that still call Google Gemini (see table below).

## Prerequisites

- **Python 3.10+** (3.11 or 3.12 recommended)
- An **OpenAI API key** from [OpenAI API keys](https://platform.openai.com/api-keys)

## Project layout

| File | API | Purpose |
|------|-----|---------|
| `main.py` | **OpenAI** | Zero-shot system prompt: Python programmer persona; non-coding questions get a refusal. Reads **`.env`**. |
| `persona_base_prompting.py` | Gemini (OpenAI-compatible URL) | Persona-style assistant. |
| `few_shot_prompting.py` | Gemini (OpenAI-compatible URL) | Few-shot / JSON-style output. |
| `chainofthough.py` | Gemini (OpenAI-compatible URL) | Step-by-step `PLAN: { ... }` lines. |

> Note: The filename `chainofthough.py` is spelled as in the repo (missing “t” in “thought”).

## Setup

### 1. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
cd C:\Users\Sugriv\Documents\Agentic-Ai
python -m venv venv
.\venv\Scripts\activate
```

**macOS / Linux**

```bash
cd /path/to/Agentic-Ai
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment file (credentials and model)

1. Copy the example env file:

   ```bash
   copy .env.example .env
   ```

   On macOS/Linux use: `cp .env.example .env`

2. Edit **`.env`** and set at least:

   | Variable | Required | Description |
   |----------|----------|-------------|
   | `OPENAI_API_KEY` | **Yes** (for `main.py`) | Your OpenAI secret key (`sk-...`). |
   | `OPENAI_MODEL` | No | Chat Completions model id. Default in code: `gpt-4o-mini` (fast, low cost). Other examples: `gpt-4o`, `gpt-4.1-mini`. OpenAI does not ship a model named “flash”; pick the model you want from the [models docs](https://platform.openai.com/docs/models). |
   | `OPENAI_BASE_URL` | No | Only if you use a custom base URL (e.g. Azure OpenAI or a proxy). Otherwise omit for the default OpenAI endpoint. |

**`.env` is gitignored** — do not commit real keys.

## How to run

From the project root, with the venv activated and `.env` configured:

**OpenAI (`main.py`)**

```bash
python main.py
```

**Other scripts (still use Gemini keys in code until you migrate them)**

```bash
python persona_base_prompting.py
python few_shot_prompting.py
python chainofthough.py
```

## Configuration summary

- **`main.py`:** Official OpenAI Chat Completions API via `openai` package; model and key come from **`.env`** (`OPENAI_API_KEY`, optional `OPENAI_MODEL`, optional `OPENAI_BASE_URL`).
- **Other `.py` files:** Still point at the Gemini-compatible base URL and embedded keys unless you update them the same way as `main.py`.

## Git ignore

`.gitignore` excludes `venv/` and **`.env`** so secrets and the virtual environment are not committed.

## License

Add a license file if you plan to share this repository publicly.
