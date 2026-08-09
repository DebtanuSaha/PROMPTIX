import httpx
import tempfile
import os

url = "http://127.0.0.1:8000/api/v1/upload"
with tempfile.NamedTemporaryFile("wb", suffix=".mp4", delete=False) as f:
    f.write(b"fake mp4 content")
    path = f.name
try:
    with open(path, "rb") as fp:
        files = {"file": ("test.mp4", fp, "video/mp4")}
        r = httpx.post(url, files=files, timeout=30.0)
    print("status_code=", r.status_code)
    print("text=", r.text)
except Exception as exc:
    print("ERROR", exc)
finally:
    os.unlink(path)
