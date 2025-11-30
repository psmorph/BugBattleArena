# src/llm_ollama.py
import requests
import json

def llm_ollama(prompt: str, model: str = "phi3", temperature: float = 0.1) -> str:
    """
    Calls the local Ollama model via HTTP.
    Requires Ollama running: https://ollama.com
    Default model: phi3 (lightweight, good for CPU-only laptops)
    """
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "temperature": temperature,
        "stream": False
    }

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
    except Exception as e:
        return f"[ERROR calling Ollama] {e}"

    try:
        data = response.json()
    except Exception:
        return "[ERROR parsing Ollama response]"

    # Ollama returns a dictionary with 'response' containing text
    return data.get("response", "").strip()
