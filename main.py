import os
import base64
import time
import requests
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
CHAT_MODEL = "llama-3.3-70b-versatile"
SYSTEM_PROMPT = (
    "You are RoboMunch, an AI artist assistant. "
    "Help users with creative prompts and art ideas. "
    "Be concise and inspiring. Keep replies under 100 words."
)

app = FastAPI(title="RoboMunch Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    history: list = []


class ImageRequest(BaseModel):
    prompt: str


@app.get("/")
async def root():
    return {"status": "RoboMunch backend is running"}


@app.post("/chat")
async def chat(req: ChatRequest):
    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not configured")
    
    client = Groq(api_key=GROQ_API_KEY)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in req.history:
        role = turn.get("role", "user")
        content = turn.get("content", "")
        if role in ("user", "assistant"):
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": req.message})

    completion = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
        max_tokens=200,
        temperature=0.7,
    )

    reply = completion.choices[0].message.content.strip() if completion.choices else ""
    return {"reply": reply or "Sorry, I could not generate a response."}


@app.post("/generate-image")
async def generate_image(req: ImageRequest):
    if not HF_API_TOKEN:
        raise HTTPException(status_code=500, detail="HF_API_TOKEN not configured")

    url = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-2-1/v1/images/generations"
    headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
    payload = {
        "prompt": req.prompt,
        "n": 1,
        "response_format": "b64_json"
    }

    for attempt in range(3):
        response = requests.post(url, headers=headers, json=payload, timeout=120)
        print(f"HF status: {response.status_code}")
        print(f"HF response: {response.text[:200]}")
        
        if response.status_code == 200:
            data = response.json()
            b64 = data["data"][0]["b64_json"]
            return {"image": b64}
        
        if response.status_code == 503:
            print(f"Model loading, waiting 20 seconds... (attempt {attempt+1}/3)")
            time.sleep(20)
            continue
        
        raise HTTPException(
            status_code=response.status_code,
            detail=f"HF error: {response.text[:200]}"
        )
    
    raise HTTPException(status_code=503, detail="Model still loading, try again.")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)