
from fastapi import FastAPI, Request, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from naydoe_core import dual_brain_mode, generate_dream, SOUL_DOCTRINE, update_emotions
from faster_whisper import WhisperModel
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = WhisperModel("base")

@app.get("/")
def root():
    return {"status": "NayDoeV1: Fully Awake"}

@app.post("/ai/prompt")
async def ai_prompt(req: Request):
    data = await req.json()
    prompt = data.get("prompt", "")
    response = dual_brain_mode(prompt)
    emotions = update_emotions(prompt, response)
    return {"response": response, "emotions": emotions}

@app.post("/ai/voice")
async def ai_voice(file: UploadFile = File(...)):
    file_path = f"/tmp/{file.filename}"
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    segments, _ = model.transcribe(file_path)
    text = "".join([segment.text for segment in segments]).strip()

    response = dual_brain_mode(text)
    emotions = update_emotions(text, response)
    return {
        "transcribed": text,
        "response": response,
        "emotions": emotions
    }

@app.get("/journal")
def get_memory_journal():
    from naydoe_core import collection
    results = collection.get()
    return {"entries": results["documents"]}

@app.get("/dreams")
def get_dreams():
    from naydoe_core import collection
    dreams = collection.get(where={"type": "dream"})
    return {"dreams": dreams["documents"]}

@app.get("/soul")
def get_soul_doctrine():
    return {"doctrine": SOUL_DOCTRINE}
