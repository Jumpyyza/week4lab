import json
import os
import socket
from concurrent.futures import ThreadPoolExecutor

from flask import Flask, jsonify

app = Flask(__name__)
app.json.sort_keys = False  # คงลำดับเซิร์ฟเวอร์ตามที่เขียนใน servers.json

CONFIG_PATH = os.environ.get(
    "SERVERS_CONFIG", os.path.join(os.getcwd(), "config", "servers.json")
)
TIMEOUT_SECONDS = 3


def check_server(host, port):
    """ตรวจสอบสถานะเซิร์ฟเวอร์โดยการพยายามเชื่อมต่อ TCP"""
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT_SECONDS):
            return "Online"
    except Exception:
        return "Offline"


@app.route('/status', methods=['GET'])
def status():
    # โหลดเซิร์ฟเวอร์เป้าหมายจากไฟล์ config ทุกครั้งที่ถูกเรียก
    # (แก้ servers.json แล้วรีเฟรชหน้าเว็บได้เลย ไม่ต้อง restart)
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as file:
            servers = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        return jsonify({"error": f"Cannot read servers.json: {exc}"}), 500

    # ตรวจพร้อมกันทุกเครื่อง เพื่อไม่ให้เซิร์ฟเวอร์ที่ Offline หลายตัวทำให้หน้าเว็บช้า
    with ThreadPoolExecutor(max_workers=max(1, len(servers))) as pool:
        results = list(
            pool.map(lambda s: check_server(s["host"], s["port"]), servers)
        )

    return jsonify({s["name"]: r for s, r in zip(servers, results)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9500)
