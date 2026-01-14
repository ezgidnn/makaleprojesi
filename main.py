from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import whisper
import os
import subprocess
from groq import Groq

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")
FRONTEND_VIDEO_DIR = os.path.join(FRONTEND_DIR, "videos")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")

os.makedirs(AUDIO_DIR, exist_ok=True)

app = FastAPI()
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

model = whisper.load_model("base")

def extract_audio(video_filename: str) -> str:
    video_path = os.path.join(FRONTEND_VIDEO_DIR, video_filename)
    audio_path = os.path.join(
        AUDIO_DIR, f"{os.path.splitext(video_filename)[0]}.wav"
    )

    command = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        audio_path
    ]

    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return audio_path



def hybrid_contextual_summary(raw_text: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "Sen bağlam farkındalığına sahip bir özetleme sistemisin.\n\n"
                    "Özetleme iki aşamalıdır:\n"
                    "1. Aşama (Extractive):\n"
                    "- Transkriptten videonun amacını, ana problemlerini ve kapsamını ifade eden TÜM önemli cümleleri seç.\n"
                    "- Önemli cümle sayısı içeriğe göre değişebilir.\n"
                    "- Cümleler birebir metinden alınmalıdır.\n"
                    "- Retorik, kişisel örnek, duygusal ve tekrar eden cümleleri seçme.\n\n"
                    "2. Aşama (Bağlamsal):\n"
                    "- Seçilen cümleleri kullanarak akıcı ve okunabilir bir özet oluştur.\n"
                    "- Anlamı koru, yeni bilgi veya yorum ekleme.\n"
                    "- Sadece bağlam sağlamak için tarafsız açıklayıcı cümleler ekleyebilirsin.\n\n"
                    "GENEL KURALLAR:\n"
                    "- Birinci tekil şahıs kullanma.\n"
                    "- Konuşmacı gibi yazma.\n"
                    "- Akademik, üçüncü tekil şahıs dili kullan.\n"
                    "- Sadece nihai özeti yaz."
                )
            },
            {
                "role": "user",
                "content": raw_text
            }
        ],
        temperature=0.2,
        max_tokens=600
    )

    return response.choices[0].message.content.strip()

class VideoRequest(BaseModel):
    filename: str

# ================== ENDPOINT ==================
@app.post("/transcribe_video")
def transcribe_video(req: VideoRequest):
    audio_path = extract_audio(req.filename)

    result = model.transcribe(audio_path, language="tr")
    raw_text = result["text"]

    summary = hybrid_contextual_summary(raw_text)

    segments = []
    for seg in result["segments"]:
        segments.append({
            "id": seg["id"],
            "start": round(seg["start"], 2),
            "end": round(seg["end"], 2),
            "text": seg["text"].strip()
        })

    return {
        "video": req.filename,
        "summary": summary,
        "segments": segments
    }

@app.get("/", response_class=HTMLResponse)
def read_index():
    with open(os.path.join(FRONTEND_DIR, "index.html"), "r", encoding="utf-8") as f:
        return f.read()
