from threading import Semaphore

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from rembg import remove
from io import BytesIO
from PIL import Image

MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 25_000_000
slots = Semaphore(2)  # each picture needs a lot of memory and processor time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins during development
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/remove-background")
def remove_background(image: UploadFile = File(...)):
    input_image = image.file.read(MAX_BYTES + 1)
    if len(input_image) > MAX_BYTES:
        raise HTTPException(413, "The picture is larger than 10 MB")
    try:
        width, height = Image.open(BytesIO(input_image)).size
    except Exception:
        raise HTTPException(400, "This file is not a picture")
    if width * height > MAX_PIXELS:
        raise HTTPException(413, "The picture has too many pixels")

    if not slots.acquire(timeout=30):
        raise HTTPException(503, "Busy, please try again in a moment")
    try:
        output_image = remove(input_image)
    finally:
        slots.release()

    output_buffer = BytesIO(output_image)
    output_buffer.seek(0)

    return StreamingResponse(
        output_buffer,
        media_type="image/png",
        headers={"Content-Disposition": "attachment; filename=removed-background.png"},
    )
