# 🔐 FastAPI Short Token Encrypt/Decrypt API

API sederhana untuk **enkripsi dan dekripsi teks pendek** menggunakan **AES-256-GCM** + **scrypt KDF**, dengan hasil token yang **pendek (~45–60 karakter)** — ideal untuk **callback WhatsApp**, query param, atau webhook yang sensitif panjang URL.

---

## 🚀 Fitur

- 🔑 Enkripsi & dekripsi berbasis passphrase (contoh: `"whoami"`)
- 🧩 Token ringkas menggunakan **salt (8B)** + **IV (8B)**
- 📦 API ringan berbasis **FastAPI + Uvicorn**
- ⚡ Aman untuk penggunaan internal / callback ringan

---

## 📦 Instalasi

```bash
git clone https://github.com/yourusername/short-token-api.git
cd short-token-api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## ▶️ Menjalankan Server

```bash
uvicorn app_short:app --host 0.0.0.0 --port 8000
```

Server akan berjalan di:  
👉 http://127.0.0.1:8000

---

## 🔧 Endpoint

### 1️⃣ `/encrypt`

**POST** — Enkripsi teks

**Body JSON:**

```json
{
  "plaintext": "11|20|no",
  "passphrase": "whoami"
}
```

**Response:**

```json
{
  "token": "m2s8A9xVq4... (±50 chars)"
}
```

### 2️⃣ `/decrypt`

**POST** — Dekripsi token

**Body JSON:**

```json
{
  "token": "m2s8A9xVq4...",
  "passphrase": "whoami"
}
```

**Response:**

```json
{
  "plaintext": "11|20|no"
}
```

---

## 📏 Rata-rata Panjang Output

| Plaintext          | Panjang Token   |
| ------------------ | --------------- |
| `11\|20\|no`       | ~50 karakter    |
| data lebih panjang | ~65–80 karakter |

---

## ⚠️ Catatan Keamanan

- Versi ini menurunkan ukuran salt & iv untuk mempersingkat token.
- Aman untuk penggunaan internal, tidak direkomendasikan untuk data sensitif publik.
- Gunakan passphrase kuat (hindari `1234` atau `password`).
- Jika digunakan di produksi publik, naikkan `salt=16` & `iv=12`.

---

## 🧰 Stack

- **FastAPI**
- **Uvicorn**
- **cryptography**

---

## 🧑‍💻 Contoh Jalankan

```bash
curl -X POST http://127.0.0.1:8000/encrypt \
  -H "Content-Type: application/json" \
  -d '{"plaintext":"11|20|no","passphrase":"whoami"}'
```

---

## 📜 Lisensi

MIT License © 2025 — Made for lightweight secure callbacks 🚀
