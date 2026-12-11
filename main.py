from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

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

@app.post("/generate-audio")
async def generate_audio(req: TTSRequest, x_api_key: str = Header(None)):
    if x_api_key != API_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized")

    # Agar + ya - sign missing ho toh auto-add karein
    rate = req.rate.strip()
    pitch = req.pitch.strip()
    if rate and not rate.startswith(("+", "-")):
        rate = "+" + rate
    if pitch and not pitch.startswith(("+", "-")):
        pitch = "+" + pitch

    try:
        communicate = edge_tts.Communicate(req.text, req.voice, rate=rate, pitch=pitch)
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]

        if not audio_data:
            raise HTTPException(status_code=500, detail="No audio received from Edge-TTS")

        return Response(content=audio_data, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
