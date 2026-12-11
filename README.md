# Week 4 Lab: การออกแบบซอฟต์แวร์เครือข่าย (Network Software Design)

แบบฝึกหัดบทที่ 4 ประกอบด้วย 2 ระบบที่รันด้วย Docker Compose

1. **Load Balancer** — HAProxy กระจายคำขอแบบ Round Robin ไปยัง Flask 2 เครื่อง
2. **Server Monitoring System** — เว็บแดชบอร์ดแสดงสถานะ Online / Offline ของเซิร์ฟเวอร์เป้าหมาย

## สมาชิกผู้พัฒนา
6814951009 ธนดล จิตหาญ

## โครงสร้างโปรเจกต์

```text
week4lab/
├── README.md
├── docs/screenshots/            # ภาพหน้าจอผลการทำงาน
├── exercise1-load-balancer/
│   ├── docker-compose.yml
│   ├── load_balancer/           # Dockerfile + haproxy.cfg
│   ├── server1/                 # Dockerfile + app.py
│   └── server2/                 # Dockerfile + app.py
└── exercise2-monitor/
    ├── docker-compose.yml
    ├── config/servers.json      # รายชื่อเซิร์ฟเวอร์ที่ต้องการตรวจสอบ
    ├── frontend/                # หน้าเว็บ (Flask + template)
    └── backend/                 # บริการตรวจสอบสถานะ (Flask)
```

## สิ่งที่ต้องมี
- Docker และ Docker Compose (v2: `docker compose` หรือ v1: `docker-compose`)

> ทั้งสองแบบฝึกหัดใช้พอร์ต **8080** ของเครื่องเหมือนกัน
> ให้รัน `docker compose down` ของข้อหนึ่งก่อนเริ่มอีกข้อ

---

## แบบฝึกหัดที่ 1: Load Balancer

```bash
cd exercise1-load-balancer
docker compose up --build
```

เปิด <http://localhost:8080> แล้วกดรีเฟรชหลายครั้ง ข้อความจะสลับกันระหว่าง
`I'm Docker Server 1` และ `I'm Docker Server 2`

ทดสอบจากเทอร์มินัล:

```bash
for i in 1 2 3 4; do curl -s http://localhost:8080; echo; done
```

ทดสอบ Failover (HAProxy ตัดเซิร์ฟเวอร์ที่ล่มออกอัตโนมัติด้วย health check):

```bash
docker compose stop server1     # รอประมาณ 6 วินาที แล้วเรียก curl อีกครั้ง จะได้ Server 2 อย่างเดียว
docker compose start server1    # กลับมาสลับกันตามเดิม
```

### ภาพผลการทดสอบ

| Server 1 | Server 2 |
|---|---|
<img width="1919" height="936" alt="image" src="https://github.com/user-attachments/assets/7eebd8f5-23bf-427e-a0bf-729356a14083" />
<img width="1919" height="1079" alt="image" src="https://github.com/user-attachments/assets/7606c18a-8008-49c9-8b83-1329fe4df9e2" />


หยุดระบบ: `docker compose down`

---

## แบบฝึกหัดที่ 2: Server Monitoring System

```bash
cd exercise2-monitor
docker compose up --build
```

เปิด <http://localhost:8080> หน้าเว็บจะแสดงสถานะของเซิร์ฟเวอร์ใน `config/servers.json`
และรีเฟรชอัตโนมัติทุก 10 วินาที

### จำลองเซิร์ฟเวอร์ล่ม

Backend อ่าน `servers.json` ใหม่ทุกครั้งที่ถูกเรียก จึงแก้ไฟล์แล้วรีเฟรชหน้าเว็บได้เลย (ไม่ต้อง restart)

```bash
cp config/servers.offline-demo.json config/servers.json
```

ไฟล์นี้เพิ่ม Server 3 (`192.168.1.10:22`) และ Server 4 (`myserver.local:8080`) ซึ่งเชื่อมต่อไม่ได้
จึงแสดงเป็น Offline

### ภาพผลการทดสอบ

**ตอนปกติ (Online)**

<img width="1228" height="815" alt="image" src="https://github.com/user-attachments/assets/1f47fd6c-b18f-49b5-a44f-8c064be77e48" />


**ตอนจำลองการล่ม (Offline)**

<img width="812" height="424" alt="image" src="https://github.com/user-attachments/assets/152eeed1-309a-4e44-aad0-94cfd798e2d6" />


หยุดระบบ: `docker compose down`

---

## จุดที่ปรับปรุงจากใบงานต้นฉบับ

ตรวจสอบโดยการรัน HAProxy 2.8 และ Flask จริงแล้ว

| จุดที่ปรับ | เหตุผล |
|---|---|
| เพิ่ม `mode http` ใน `haproxy.cfg` | ถ้าไม่มี HAProxy จะทำงานโหมด TCP (แจ้งเตือนว่า `option httplog` ใช้ไม่ได้) และกระจายโหลดต่อ "การเชื่อมต่อ" แทนที่จะเป็นต่อ "request" ทำให้เบราว์เซอร์ที่ใช้ keep-alive เห็นเซิร์ฟเวอร์เดิมซ้ำ ๆ |
| ใช้ `server1:9000` แทน `load-balance_server1:9000` | ชื่อเดิมขึ้นกับรูปแบบการตั้งชื่อคอนเทนเนอร์ของ Docker Compose แต่ละเวอร์ชัน ซึ่ง resolve ไม่ได้ จึงทำให้ HAProxy สตาร์ทไม่ผ่าน ชื่อ service ใช้ได้เสมอ |
| เพิ่ม `resolvers docker` และ `init-addr libc,none` | ให้ HAProxy สตาร์ทได้แม้ backend ยังไม่พร้อม และอัปเดตที่อยู่เมื่อคอนเทนเนอร์ถูกสร้างใหม่ |
| เพิ่ม `option httpchk` | health check ระดับ HTTP เพื่อตัดเซิร์ฟเวอร์ที่ล่มออกจากการกระจายโหลด |
| ลบ `frontend http_front` (พอร์ต 8080) | ไม่มี backend รองรับ และไม่มีผลต่อระบบ |
| ลบ `version:` ใน docker-compose.yml | Compose v2 ถือว่าเป็น field ที่เลิกใช้แล้วและแสดง warning |
| ใช้ `python:3.12-slim` และ `haproxy:2.8` | `python:3.9` หมดอายุการสนับสนุนแล้ว และการระบุเวอร์ชัน HAProxy ช่วยให้ผลลัพธ์เหมือนเดิมทุกครั้ง |
| Backend ตรวจเซิร์ฟเวอร์แบบขนาน (ThreadPool) | ถ้ามีเซิร์ฟเวอร์ Offline หลายตัว แต่ละตัวรอ timeout 3 วินาที การตรวจทีละตัวจะทำให้หน้าเว็บช้ามาก |
| `app.json.sort_keys = False` | Flask เรียงคีย์ JSON ตามตัวอักษรเป็นค่าเริ่มต้น (เช่น "Server 10" จะมาก่อน "Server 2") ปิดเพื่อคงลำดับตาม `servers.json` |
| Frontend ตั้ง `timeout` และอ่าน URL จาก `BACKEND_URL` | กันหน้าเว็บค้างถ้า backend ไม่ตอบ และทำให้ทดสอบนอก Docker ได้ |
| Backend แจ้ง error ชัดเจนถ้า `servers.json` เสียหาย | เดิมจะเกิด 500 โดยไม่มีข้อความ |
