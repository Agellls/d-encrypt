# app_short.py
import os
import base64
import hashlib
from typing import Optional
from fastapi import FastAPI, HTTPException, Form
from pydantic import BaseModel
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

app = FastAPI(title="Short Token Encrypt/Decrypt API")

# -------- helpers -----------
def base64url_encode_strip(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def base64url_decode_pad(s: str) -> bytes:
    b = s.encode()
    padding = b"=" * (-len(b) % 4)
    return base64.urlsafe_b64decode(b + padding)

def derive_key_scrypt(password: str, salt: bytes, n: int = 2**14, r: int = 8, p: int = 1, dklen: int = 32) -> bytes:
    return hashlib.scrypt(password.encode("utf8"), salt=salt, n=n, r=r, p=p, dklen=dklen)

# -------- models -----------
class EncryptRequest(BaseModel):
    plaintext: str
    passphrase: str
    # optional overrides (not recommended to change unless you know what you do)
    n: Optional[int] = None
    r: Optional[int] = None
    p: Optional[int] = None

class EncryptResponse(BaseModel):
    token: str

class DecryptRequest(BaseModel):
    token: str
    passphrase: str

class DecryptResponse(BaseModel):
    plaintext: str

# -------- endpoints -----------
@app.post("/encrypt", response_model=EncryptResponse)
def encrypt(
    plaintext: str = Form(...),
    passphrase: str = Form(...),
    n: Optional[int] = Form(None),
    r: Optional[int] = Form(None),
    p: Optional[int] = Form(None)
):
    n = n if n is not None else 2**14
    r = r if r is not None else 8
    p = p if p is not None else 1

    # SHORTER parameters:
    salt = os.urandom(8)   # 8 bytes (shortened)
    try:
        key = derive_key_scrypt(passphrase, salt, n=n, r=r, p=p, dklen=32)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"KDF failed: {e}")

    aesgcm = AESGCM(key)
    iv = os.urandom(8)  # 8 bytes (shortened; default GCM recommends 12B, but 8B allowed)
    pt = plaintext.encode("utf8")
    ct = aesgcm.encrypt(iv, pt, associated_data=None)  # ct includes auth tag

    token_bytes = salt + iv + ct
    token = base64url_encode_strip(token_bytes)
    return {"token": token}

@app.post("/decrypt", response_model=DecryptResponse)
def decrypt(
    token: str = Form(...),
    passphrase: str = Form(...)
):
    try:
        data = base64url_decode_pad(token)
    except Exception:
        raise HTTPException(status_code=400, detail="Token not valid base64url")

    # validate length: salt(8) + iv(8) + tag(16) minimal => 32 bytes minimal
    if len(data) < 8 + 8 + 16:
        raise HTTPException(status_code=400, detail="Token too short / malformed")

    salt = data[:8]
    iv = data[8:16]
    ct = data[16:]  # includes tag

    try:
        key = derive_key_scrypt(passphrase, salt, n=2**14, r=8, p=1, dklen=32)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"KDF failed: {e}")

    aesgcm = AESGCM(key)
    try:
        pt = aesgcm.decrypt(iv, ct, associated_data=None)
    except Exception:
        raise HTTPException(status_code=400, detail="Decryption failed (wrong passphrase or corrupted token)")
    return {"plaintext": pt.decode("utf8")}
