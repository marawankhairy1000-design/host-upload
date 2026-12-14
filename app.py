from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from vercel import blob
import uuid

app = FastAPI()

@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
        raise HTTPException(status_code=400, detail="الملف لازم يكون فيديو بصيغة مدعومة")

    # اسم فريد فيه "marawan" عشان الرابط النهائي يبقى واضح
    safe_name = f"marawan_{uuid.uuid4().hex[:8]}_{file.filename}"
    pathname = f"videos/{safe_name}"

    contents = await file.read()

    # الرفع إلى Vercel Blob (access="public" عشان الرابط يكون مباشر)
    uploaded = await blob.put_blob(
        pathname=pathname,
        body=contents,
        access="public",
        content_type=file.content_type or "video/mp4",
    )

    # الرابط النهائي (بيحتوي على "marawan" لأن اسم المسار فيه "marawan")
    return JSONResponse({
        "url": uploaded.url,
        "pathname": uploaded.pathname,
        "size": len(contents),
    })

@app.get("/")
def home():
    return {"message": "Video to Link API - استخدم POST /upload لرفع فيديو"}
