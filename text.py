import requests

r = requests.post("http://127.0.0.1:11434/api/generate", json={
    "model": "phi3:mini",
    "prompt": "Hello from Python",
    "stream": False
})
print(r.json())