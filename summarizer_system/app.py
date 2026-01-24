from fastapi import UploadFile, FastAPI, HTTPException, File
from main import setup_rag_system
from pydantic import BaseModel
from fastapi.concurrency import run_in_threadpool
import os
import uuid
from contextlib import asynccontextmanager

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

