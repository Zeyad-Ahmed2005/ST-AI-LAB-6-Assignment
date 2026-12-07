import requests
import gradio as gr
from fastapi import FastAPI

OLLAMA_URL = "http://localhost:11434"

# Use `ollama list` to check model name
DEFAULT_MODEL = "qwen3.5:4b"

# system prompt to make the model specialized
SYSTEM_PROMPT = (
    "You are a precise Python coding assistant. When asked for a function, reply with "
    "a one-sentence explanation, then a single complete code block with type hints and "
    "a docstring, then a short usage example."
)


def list_local_models() -> list[str]:
    """Ask the local Ollama server which models are installed."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        r.raise_for_status()
        names = [m["name"] for m in r.json().get("models", [])]
        return names or [DEFAULT_MODEL]
    except requests.RequestException:
        return [DEFAULT_MODEL]


def generate_text(prompt: str, model_name: str, temperature: float) -> str:
    if not prompt or not prompt.strip():
        return "Please enter a prompt."

    payload = {
        "model": model_name,
        "system": SYSTEM_PROMPT,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {
            "num_ctx": 8192,
            "num_predict": 4096,
            "temperature": temperature,
        },
    }
    try:
        r = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=600)
        data = r.json()
        if r.status_code != 200:
            return f"Ollama error ({r.status_code}): {data.get('error', r.text)}"
        return data.get("response") or "The model returned an empty response."
    except requests.ConnectionError:
        return "Cannot reach Ollama on localhost:11434. Is the Ollama app running?"
    except Exception as e:
        return f"An error occurred: {e}"


models = list_local_models()

model_dropdown = gr.Dropdown(
    choices=models,
    value=DEFAULT_MODEL if DEFAULT_MODEL in models else models[0],
    label="Local model",
)

gui = gr.Interface(
    fn=generate_text,
    inputs=[
        gr.Textbox(lines=4, label="Your prompt", placeholder="Write a Python function that..."),
        model_dropdown,
        gr.Slider(0.0, 1.0, value=0.2, step=0.1, label="Temperature"),
    ],
    outputs=gr.Markdown(label="Assistant response"),
    title="Qwen3.5 4B Coding Assistant",
    description="Runs entirely on this machine through Ollama.",
)

app = FastAPI(title="Qwen3.5 4B AI Assistant")
app = gr.mount_gradio_app(app, gui, path="/")

# Run from the repo root:  uvicorn app.main:app --reload
