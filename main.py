from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, StreamingResponse, PlainTextResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI

app = FastAPI()

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return PlainTextResponse(
        "Too many requests! Slow down 🐢",
        status_code=429
    )


@app.get("/")
def home():
    return {"message": "Hello! API is running"}
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse
import time

app = FastAPI()

# memory to store request times
request_log = {}

MAX_REQUESTS = 3      # only 3 times
TIME_WINDOW = 30      # in 30 seconds

@app.get("/")
def home():
    return {"message": "API is running"}

@app.get("/limited")
def limited(request: Request):
    ip = request.client.host
    current_time = time.time()

    if ip not in request_log:
        request_log[ip] = []

    # remove old requests
    request_log[ip] = [
        t for t in request_log[ip]
        if current_time - t < TIME_WINDOW
    ]

    if len(request_log[ip]) >= MAX_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Slow down!"
        )

    request_log[ip].append(current_time)
    return {"message": "You are allowed 😊"}
@app.get("/pdf")
def get_pdf():
    return FileResponse(
        path="files/sample.pdf",
        media_type="application/pdf",
        filename="sample.pdf"
    )
@app.get("/video")
def get_video():
    return FileResponse(
        path="files/sample.mp4",
        media_type="video/mp4",
        filename="sample.mp4"
    )
from fastapi.responses import StreamingResponse
import os

from fastapi import Request  # Make sure this is imported

@app.get("/stream")
@limiter.limit("3/minute")
def stream_video(request: Request):
    video_path = "files/sample.mp4"

    def iterfile():
        with open(video_path, "rb") as video:
            yield from video

    return StreamingResponse(
        iterfile(),
        media_type="video/mp4"
    )
