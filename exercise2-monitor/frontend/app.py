import os

import requests
from flask import Flask, render_template

app = Flask(__name__)

# ใน Docker Compose ชื่อ "backend" คือชื่อ service ของ backend
BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:9500/status")


@app.route('/')
def index():
    # เรียก Backend API เพื่อดึงสถานะของเซิร์ฟเวอร์
    try:
        response = requests.get(BACKEND_URL, timeout=10)
        server_status = response.json()
    except Exception:
        server_status = {"error": "Cannot connect to backend"}

    return render_template('index.html', server_status=server_status)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9500)
