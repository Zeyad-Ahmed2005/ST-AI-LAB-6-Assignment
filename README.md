# Local AI Assistant

A specialized assistant that runs entirely on my machine: Ollama serves the model, FastAPI + Gradio provide the UI.

**Model:** `qwen3.5-coder:4b`

## Setup

1. Install [Ollama](https://ollama.com) and pull the model: `ollama pull qwen3.5-4b`
2. Create a virtual environment and install dependencies:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run from the repo root: `uvicorn app.main:app --reload`
4. Open http://127.0.0.1:8000
