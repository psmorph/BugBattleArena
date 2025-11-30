import json, time, html
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from llm_ollama import ask_ollama
import uvicorn

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Payload(BaseModel):
    message: str
    agent: str = "fixer"
    model: str = "phi3"

def role_prompt(agent: str, user_msg: str) -> str:
    # basic role instructions — expand if you want stronger behavior
    if agent == "critic":
        prefix = "You are a Critic agent. Provide a concise analysis of why the tests failed and what needs to change."
    elif agent == "tester":
        prefix = "You are a Tester agent. Describe failing cases and suggest unit tests to reproduce the bug."
    else:  # fixer
        prefix = "You are a Fixer agent. Output corrected Python code or a minimal patch that fixes the issue."
    return f"{prefix}\nUser:\n{user_msg}"

def iter_stream_text(text: str, chunk_size: int = 80):
    # yields SSE-formatted chunks from a full text (simple emulation)
    for i in range(0, len(text), chunk_size):
        data = {"delta": text[i:i+chunk_size]}
        yield f"data: {json.dumps(data)}\n\n"
        time.sleep(0.03)
    yield f"data: {json.dumps({'done': True})}\n\n"

@app.post("/chat")
async def chat(payload: Payload):
    # synchronous non-streaming endpoint (JSON)
    prompt = role_prompt(payload.agent, payload.message)
    text = ask_ollama(prompt, model=payload.model)
    return {"reply": text}

@app.post("/stream")
async def stream(request: Request):
    # streaming endpoint expects JSON in body: {"message": "...", "agent":"fixer"}
    body = await request.json()
    msg = body.get("message", "")
    agent = body.get("agent", "fixer")
    model = body.get("model", "phi3")
    prompt = role_prompt(agent, msg)
    out = ask_ollama(prompt, model=model)  # single call, then chunk
    return StreamingResponse(iter_stream_text(out), media_type="text/event-stream")

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
