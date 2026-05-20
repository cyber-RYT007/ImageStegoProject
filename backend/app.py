from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
from cryptography.fernet import Fernet
from stego import encode_image, decode_image
import shutil

app = FastAPI()

import os
KEY_FILE = "secret.key"
if os.path.exists(KEY_FILE):
    with open(KEY_FILE, "rb") as f:
        KEY = f.read()
else:
    KEY = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(KEY)

@app.post("/encode")
async def encode(image: UploadFile = File(...), secret: str = Form(...)):
    in_path = f"input_{image.filename}"
    out_path = f"stego_{image.filename}"

    with open(in_path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    encode_image(in_path, out_path, secret, KEY)

    return FileResponse(out_path, filename="stego.png")


@app.post("/decode")
async def decode(image: UploadFile = File(...)):
    in_path = f"decode_{image.filename}"

    with open(in_path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    secret = decode_image(in_path, KEY)

    return PlainTextResponse(secret)