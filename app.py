from pathlib import Path
import tempfile, subprocess, shutil
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.background import BackgroundTask

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["https://camgiangnguyen-droid.github.io"], allow_methods=["POST","GET"], allow_headers=["*"])
ROOT = Path(__file__).resolve().parent

@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")

@app.get("/api/health")
def health():
    return {"ffmpeg": bool(shutil.which("ffmpeg"))}

@app.post("/api/convert")
def convert(file: UploadFile = File(...), format: str = Form("MP3"), quality: str = Form("192")):
    formats = {"MP3": ("mp3", ["-c:a","libmp3lame","-b:a",quality+"k"]), "WAV": ("wav",["-c:a","pcm_s16le"]), "M4A": ("m4a",["-c:a","aac","-b:a",quality+"k"])}
    if format not in formats or quality not in ("128","192","320"):
        raise HTTPException(400,"Invalid format or quality")
    if not shutil.which("ffmpeg"):
        raise HTTPException(503,"FFmpeg is not installed")
    folder = Path(tempfile.mkdtemp(prefix="music-hub-"))
    try:
        src = folder / "input"
        total = 0
        with src.open("wb") as out:
            while chunk := file.file.read(1024*1024):
                total += len(chunk)
                if total > 100*1024*1024:
                    raise HTTPException(413,"Maximum file size is 100 MB")
                out.write(chunk)
        ext, args = formats[format]
        target = folder / ("audio."+ext)
        subprocess.run(["ffmpeg","-nostdin","-v","error","-protocol_whitelist","file,pipe","-i",str(src),"-vn","-map","0:a:0",*args,str(target)],check=True,timeout=180,capture_output=True)
        return FileResponse(target,filename="audio."+ext,background=BackgroundTask(shutil.rmtree,folder,ignore_errors=True))
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        shutil.rmtree(folder,ignore_errors=True)
        raise HTTPException(422,"Audio conversion failed or timed out")
    except Exception:
        shutil.rmtree(folder,ignore_errors=True)
        raise
