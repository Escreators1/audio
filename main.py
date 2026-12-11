import asyncio
import io
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts
from gtts import gTTS

app = FastAPI()
API_SECRET = "mera_secret_key_123"

@app.api_route("/", methods=["GET", "HEAD"])
async def home():
    return {"status": "API is running"}

class TTSRequest(BaseModel):
    text: str
    voice: str = "hi-IN-MadhurNeural"
    rate: str = "-10%"
    pitch: str = "-5Hz"

def create_gtts_audio(text: str) -> bytes:
    tts = gTTS(text=text, lang="hi", slow=False)
    mp3_fp = io.BytesIO()
    tts.write_to_fp(mp3_fp)
    return mp3_fp.getvalue()

@app.post("/generate-audio")
async def generate_audio(req: TTSRequest, x_api_key: str = Header(None)):
    if x_api_key != API_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized")

    rate = req.rate.strip()
    pitch = req.pitch.strip()
    if rate and not rate.startswith(("+", "-")):
        rate = "+" + rate
    if pitch and not pitch.startswith(("+", "-")):
        pitch = "+" + pitch

    # 1. Pehle Edge-TTS try karein
    try:
        communicate = edge_tts.Communicate(req.text, req.voice, rate=rate, pitch=pitch)
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]

        if audio_data:
            return Response(content=audio_data, media_type="audio/mpeg")
    except Exception as edge_err:
        print(f"Edge-TTS blocked ({edge_err}), switching to gTTS fallback...")

    # 2. Agar Microsoft IP block kare toh gTTS fallback se audio banayein
    try:
        fallback_audio = await asyncio.to_thread(create_gtts_audio, req.text)
        return Response(content=fallback_audio, media_type="audio/mpeg")
    except Exception as fallback_err:
        raise HTTPException(status_code=500, detail=f"Both TTS engines failed: {fallback_err}")
