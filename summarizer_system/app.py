from fastapi import UploadFile, FastAPI, HTTPException, File
from main import setup_rag_system
from pydantic import BaseModel
from fastapi.concurrency import run_in_threadpool
import os
import uuid
from contextlib import asynccontextmanager
from fastapi.responses import StreamingResponse
import shutil
import aiofiles
from gtts import gTTS
import io

@asynccontextmanager
async def lifespan(app: FastAPI):
    import models
    yield

app=FastAPI(lifespan=lifespan)
upload_dir="uploads"

class UploadResponse(BaseModel):
    file_path: str

class SummariseRequest(BaseModel):
    path:str

class SummariseResponse(BaseModel):
    summary:str

class TextInput(BaseModel):
    text:str
    language:str = "en"


@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail= "Only PDF files supported")
    file_id= f"{uuid.uuid4()}.pdf"
    file_path= os.path.join(upload_dir, file_id)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {"file_path": file_path}

@app.post("/summarise", response_model=SummariseResponse)
async def summarise_document(request: SummariseRequest):
    try:
        summary = await run_in_threadpool(setup_rag_system,request.path)
        return {"summary":summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/tts")
async def summary_tts(data: TextInput ):
    if not data.text:
        raise HTTPException(status_code=400, detail="text input cannot be empty")

    try:
        mp3_fp= io.BytesIO()
        tts = gTTS(text=data.text, lang=data.language, slow=False)
        tts.write_to_fp(mp3_fp)

        mp3_fp.seek(0)

        return StreamingResponse(mp3_fp, media_type= "audio/mpeg")
    except Exception as e:
        print(f"error during TTS generation: {e}")
        raise HTTPException(status_code=500, detail="internal server error during audio generation")

