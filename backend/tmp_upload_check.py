import requests

url = 'http://127.0.0.1:8002/api/v1/upload'
with open(r'D:\source.mp4', 'rb') as f:
    resp = requests.post(url, files={'file': ('source.mp4', f, 'video/mp4')}, timeout=60)
    print(resp.status_code)
    print(resp.text)
