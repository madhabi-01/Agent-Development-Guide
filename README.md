# Agent Development Guide — Setup

This repository contains a demo AI Tool Agent implementation.

Quick setup

1) Create and activate a virtual environment (optional but recommended):

```powershell
# create venv
python -m venv .venv
# activate (PowerShell)
.\.venv\Scripts\Activate.ps1
```

2) Install dependencies:

```powershell
python -m pip install -r .\requirements.txt
```

3) (Optional) If you want to use a .env file for secrets, install python-dotenv and add a `.env` file with your API key:

```powershell
python -m pip install python-dotenv
# create .env with content:
# OPENAI_API_KEY=sk-xxxxREPLACE_WITH_YOURSxxxx
```

4) Run the demo:

```powershell
python .\example_usage.py
```

Notes
- The project contains a mocked LLM for demo runs when `OPENAI_API_KEY` is not set; set the env var to enable real API integration.
- If you previously ran `requirement text.py`, it was an accidental file that has been removed. Use `requirements.txt` instead.

If you'd like, I can also:
- Add an `install_requirements.py` helper that installs deps programmatically.
- Make the agent strict and raise an error when `OPENAI_API_KEY` is missing.
- Add a CLI flag to toggle demo/mock mode.

Which would you like next?