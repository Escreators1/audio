from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

app = FastAPI()
@app.api_route("/", methods=["GET", "HEAD"])
async def home():
    return {"status": "API is running"}
API_SECRET = "mera_secret_key_123" # Security ke liye

class TTSRequest(BaseModel):
    text: str
    voice: str = "hi-IN-MadhurNeural"
    rate: str = "-10%"
    pitch: str = "-5Hz"

@app.post("/generate-audio")
async def generate_audio(req: TTSRequest, x_api_key: str = Header(None)):
    if x_api_key != API_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    communicate = edge_tts.Communicate(req.text, req.voice, rate=req.rate, pitch=req.pitch)
    audio_data = b""
    
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data += chunk["data"]
            
    return Response(content=audio_data, media_type="audio/mpeg")
