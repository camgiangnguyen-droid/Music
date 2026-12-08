# Music Hub v0.3

Local audio converter for files you have permission to use. Platform watch URLs are not downloadable media files. Use official export/download options first.

Install Python 3.10+ and FFmpeg (macOS: `brew install ffmpeg`). Then from the repository run:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and choose Tải âm thanh, upload a permitted file, select format and confirm rights. GitHub Pages does not run Python. Local backend is intended for personal use, not public exposure. Voice cloning is not implemented.
