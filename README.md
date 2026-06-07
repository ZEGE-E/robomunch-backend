# RoboMunch Backend (Backend Server 1)

FastAPI backend for the RoboMunch artist chatbot. Connects to HuggingFace Inference API for text generation and image generation.

## Setup

### 1. Clone and install dependencies

```bash
cd robomunch-backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your HuggingFace token
```

Get a free HuggingFace token at: https://huggingface.co/settings/tokens

### 3. Run the server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

or run directly with Python:

```bash
python main.py
```

The server will be accessible at:
- Local: http://localhost:8000
- Network: http://YOUR_LOCAL_IP:8000 (use this in the Flutter app)

If you are testing from an Android emulator, use:
- http://10.0.2.2:8000

If you are testing from a physical Android device, use your PC's local network IP:
- http://192.168.x.x:8000

### Finding your local IP

**Windows:**
```
ipconfig
```
Look for `IPv4 Address` under your active adapter (e.g., `192.168.1.105`).

**macOS/Linux:**
```
ifconfig | grep "inet "
```

## Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/` | Health check |
| POST | `/chat` | Chat with RoboMunch (text generation) |
| POST | `/generate-image` | Generate image from text prompt |

### POST /chat

**Request:**
```json
{
  "message": "Give me a creative art prompt",
  "history": []
}
```

**Response:**
```json
{
  "reply": "A surreal portrait of a neon-lit cyborg gazelle..."
}
```

### POST /generate-image

**Request:**
```json
{
  "prompt": "A surreal digital painting of a cosmic jellyfish"
}
```

**Response:**
```json
{
  "image": "<base64 encoded PNG>"
}
```

## Notes

- Both your phone and computer **must be on the same WiFi/hotspot network**
- The HuggingFace free tier may have cold-start delays (first request can take 20-60s)
- For image generation, the model may be loading — retry after ~30s if you get a 503
