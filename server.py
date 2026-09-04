import os
import sys
import shutil
import glob
import time
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from video_engine import VideoEngine

app = FastAPI(title="VideoCraft Studio AI", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static directory from bundle or source
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STATIC_DIR = os.path.join(BASE_DIR, "static")

# Persistent user data directories (where the app/exe lives)
if getattr(sys, 'frozen', False):
    USER_DATA_DIR = os.path.dirname(sys.executable)
else:
    USER_DATA_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOADS_DIR = os.path.join(USER_DATA_DIR, "uploads")
OUTPUTS_DIR = os.path.join(USER_DATA_DIR, "outputs")
TEMP_DIR = os.path.join(USER_DATA_DIR, "temp_render")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

engine = VideoEngine(temp_dir=TEMP_DIR, output_dir=OUTPUTS_DIR)

# Project State: starts completely empty by default (No auto-selection)
project_state = {
    "images": [],
    "audio_path": None,
    "transcript": "",
    "audio_duration": 0.0,
    "timeline": []
}

render_job = {
    "status": "idle",
    "progress": 0,
    "message": "Ready",
    "output_video": None,
    "logs": []
}

def log_msg(msg: str):
    render_job["logs"].append(f"[{time.strftime('%H:%M:%S')}] {msg}")
    render_job["message"] = msg
    if len(render_job["logs"]) > 100:
        render_job["logs"].pop(0)

@app.get("/api/state")
def get_state():
    return {
        "audio_loaded": project_state["audio_path"] is not None,
        "audio_name": os.path.basename(project_state["audio_path"]) if project_state["audio_path"] else None,
        "audio_duration": project_state["audio_duration"],
        "images_count": len(project_state["images"]),
        "has_transcript": bool(project_state["transcript"]),
        "timeline_count": len(project_state["timeline"]),
        "render_job": render_job
    }

@app.post("/api/reset")
def reset_project():
    project_state["images"] = []
    project_state["audio_path"] = None
    project_state["transcript"] = ""
    project_state["audio_duration"] = 0.0
    project_state["timeline"] = []
    render_job["status"] = "idle"
    render_job["progress"] = 0
    render_job["message"] = "Ready"
    render_job["output_video"] = None
    render_job["logs"] = []
    return {"success": True, "message": "Project reset. Ready for new files."}

class AnalyzePathRequest(BaseModel):
    images_folder: str
    audio_path: str
    transcript_path: Optional[str] = None
    transcript_text: Optional[str] = None

@app.post("/api/analyze-paths")
def analyze_paths(req: AnalyzePathRequest):
    if not os.path.exists(req.images_folder):
        raise HTTPException(status_code=400, detail=f"Images folder not found: {req.images_folder}")
    if not os.path.exists(req.audio_path):
        raise HTTPException(status_code=400, detail=f"Audio file not found: {req.audio_path}")

    # Gather images
    image_files = sorted(
        glob.glob(os.path.join(req.images_folder, "*.[pP][nN][gG]")) +
        glob.glob(os.path.join(req.images_folder, "*.[jJ][pP][gG]")) +
        glob.glob(os.path.join(req.images_folder, "*.[jJ][pP][eE][gG]")) +
        glob.glob(os.path.join(req.images_folder, "*.[wW][eE][bB][pP]"))
    )
    if not image_files:
        raise HTTPException(status_code=400, detail="No valid images found in the specified folder.")

    dur = engine.get_audio_duration(req.audio_path)
    
    # Run accurate pause & speech analysis
    transcript_text = req.transcript_text or ""
    if req.transcript_path and os.path.exists(req.transcript_path):
        with open(req.transcript_path, "r", encoding="utf-8", errors="ignore") as f:
            transcript_text = f.read()

    timeline = engine.calculate_accurate_timeline(
        images=image_files,
        audio_path=req.audio_path,
        transcript_path=req.transcript_path,
        transcript_text=transcript_text
    )

    project_state["images"] = image_files
    project_state["audio_path"] = req.audio_path
    project_state["transcript"] = transcript_text
    project_state["audio_duration"] = dur
    project_state["timeline"] = timeline

    return {
        "success": True,
        "message": f"Successfully analyzed audio ({dur:.1f}s) and aligned {len(image_files)} scenes to natural speech pauses!",
        "audio_duration": dur,
        "images_count": len(image_files),
        "timeline": timeline
    }

@app.post("/api/upload")
async def upload_and_analyze(
    audio: UploadFile = File(...),
    images: List[UploadFile] = File(...),
    transcript: Optional[UploadFile] = File(None),
    transcript_text: Optional[str] = Form(None)
):
    session_id = f"upload_{int(time.time())}"
    session_dir = os.path.join(UPLOADS_DIR, session_id)
    os.makedirs(session_dir, exist_ok=True)

    # Save audio
    audio_path = os.path.join(session_dir, audio.filename)
    with open(audio_path, "wb") as f:
        shutil.copyfileobj(audio.file, f)

    # Save images
    saved_images = []
    img_dir = os.path.join(session_dir, "images")
    os.makedirs(img_dir, exist_ok=True)
    for img in sorted(images, key=lambda x: x.filename):
        p = os.path.join(img_dir, img.filename)
        with open(p, "wb") as f:
            shutil.copyfileobj(img.file, f)
        saved_images.append(p)

    text_content = transcript_text or ""
    transcript_path = None
    if transcript:
        transcript_path = os.path.join(session_dir, transcript.filename)
        with open(transcript_path, "wb") as f:
            shutil.copyfileobj(transcript.file, f)
        with open(transcript_path, "r", encoding="utf-8", errors="ignore") as f:
            text_content = f.read()

    dur = engine.get_audio_duration(audio_path)
    timeline = engine.calculate_accurate_timeline(
        images=saved_images,
        audio_path=audio_path,
        transcript_path=transcript_path,
        transcript_text=text_content
    )

    project_state["images"] = saved_images
    project_state["audio_path"] = audio_path
    project_state["transcript"] = text_content
    project_state["audio_duration"] = dur
    project_state["timeline"] = timeline

    return {
        "success": True,
        "message": f"Uploaded & analyzed {len(saved_images)} images and audio ({dur:.1f}s)!",
        "images_count": len(saved_images),
        "audio_duration": dur,
        "timeline": timeline
    }

@app.post("/api/quick-load")
def quick_load():
    parent_dir = os.path.dirname(BASE_DIR)
    images_dir = os.path.join(parent_dir, "images")
    audio_path = os.path.join(parent_dir, "voiceover.mp3")
    transcript_path = os.path.join(parent_dir, "transcribe.txt")

    if not os.path.exists(images_dir) or not os.path.exists(audio_path):
        raise HTTPException(status_code=400, detail="Parent workspace files not found.")

    image_files = sorted(glob.glob(os.path.join(images_dir, "*.png")) + glob.glob(os.path.join(images_dir, "*.jpg")))
    dur = engine.get_audio_duration(audio_path)
    
    transcript_text = ""
    if os.path.exists(transcript_path):
        with open(transcript_path, "r", encoding="utf-8", errors="ignore") as f:
            transcript_text = f.read()

    timeline = engine.calculate_accurate_timeline(
        images=image_files,
        audio_path=audio_path,
        transcript_path=transcript_path,
        transcript_text=transcript_text
    )

    project_state["images"] = image_files
    project_state["audio_path"] = audio_path
    project_state["transcript"] = transcript_text
    project_state["audio_duration"] = dur
    project_state["timeline"] = timeline

    return {
        "success": True,
        "message": f"Loaded demo project with {len(image_files)} scenes and speech alignment!",
        "audio_duration": dur,
        "images_count": len(image_files),
        "timeline": timeline
    }

@app.get("/api/timeline")
def get_timeline():
    return project_state["timeline"]

class UpdateTimelineItem(BaseModel):
    id: int
    motion: Optional[str] = None
    duration: Optional[float] = None

@app.post("/api/timeline/update")
def update_timeline(items: List[UpdateTimelineItem]):
    id_map = {item.id: item for item in items}
    cur_start = 0.0
    for entry in project_state["timeline"]:
        if entry["id"] in id_map:
            up = id_map[entry["id"]]
            if up.motion:
                entry["motion"] = up.motion
            if up.duration is not None and up.duration > 0:
                entry["duration"] = round(up.duration, 3)
        
        entry["start"] = round(cur_start, 3)
        entry["end"] = round(cur_start + entry["duration"], 3)
        cur_start += entry["duration"]
        
    return {"success": True, "timeline": project_state["timeline"]}

class FullTimelineSaveRequest(BaseModel):
    timeline: List[dict]

@app.post("/api/timeline/save")
def save_full_timeline(req: FullTimelineSaveRequest):
    cur_start = 0.0
    for idx, item in enumerate(req.timeline):
        item["id"] = idx
        dur = float(item.get("duration", 3.0))
        item["duration"] = round(dur, 3)
        item["start"] = round(cur_start, 3)
        item["end"] = round(cur_start + dur, 3)
        cur_start += dur
    project_state["timeline"] = req.timeline
    return {"success": True, "timeline": project_state["timeline"]}

@app.get("/api/audio")
def get_audio():
    if project_state["audio_path"] and os.path.exists(project_state["audio_path"]):
        return FileResponse(project_state["audio_path"], media_type="audio/mpeg")
    raise HTTPException(status_code=404, detail="Audio file not loaded")

@app.get("/api/images-pool")
def get_images_pool():
    pool = []
    for idx, p in enumerate(project_state["images"]):
        pool.append({
            "id": idx,
            "filename": os.path.basename(p),
            "url": f"/api/image/{idx}"
        })
    return {"images": pool}

@app.get("/api/image/{item_id}")
def get_image(item_id: int):
    if 0 <= item_id < len(project_state["images"]):
        return FileResponse(project_state["images"][item_id])
    raise HTTPException(status_code=404, detail="Image not found")

@app.get("/api/image-by-name/{filename}")
def get_image_by_name(filename: str):
    for p in project_state["images"]:
        if os.path.basename(p) == filename:
            return FileResponse(p)
    raise HTTPException(status_code=404, detail="Image not found")

class RenderRequest(BaseModel):
    is_preview: bool = False
    preview_count: int = 10
    resolution: str = "1376x768"
    fps: int = 30
    workers: int = 4

def run_render_task(req: RenderRequest):
    try:
        render_job["status"] = "rendering"
        render_job["progress"] = 0
        render_job["logs"] = []
        log_msg("Initializing render pipeline with speech-aligned cuts...")

        w, h = map(int, req.resolution.split("x"))
        fps = req.fps
        workers = req.workers

        timeline = project_state["timeline"]
        if req.is_preview:
            timeline = timeline[:req.preview_count]
            out_name = f"preview_{int(time.time())}.mp4"
            log_msg(f"Rendering preview with {len(timeline)} speech-accurate scenes ({w}x{h} @ {fps}fps)...")
        else:
            out_name = f"videocraft_master_{int(time.time())}.mp4"
            log_msg(f"Rendering full video with {len(timeline)} scenes ({w}x{h} @ {fps}fps, {workers} workers)...")

        def progress_cb(pct, text):
            render_job["progress"] = pct
            log_msg(text)

        output_file = engine.render_video(
            timeline=timeline,
            audio_path=project_state["audio_path"],
            output_filename=out_name,
            width=w,
            height=h,
            fps=fps,
            max_workers=workers,
            progress_cb=progress_cb
        )

        render_job["status"] = "completed"
        render_job["progress"] = 100
        render_job["output_video"] = out_name
        log_msg(f"Render complete! Video ready: {out_name}")

    except Exception as e:
        render_job["status"] = "error"
        render_job["message"] = str(e)
        log_msg(f"ERROR: {str(e)}")

@app.post("/api/render")
def start_render(req: RenderRequest, bg_tasks: BackgroundTasks):
    if not project_state["timeline"] or not project_state["audio_path"]:
        raise HTTPException(status_code=400, detail="No project loaded. Please select images and voiceover first.")
    if render_job["status"] == "rendering":
        raise HTTPException(status_code=400, detail="A render job is already in progress.")

    bg_tasks.add_task(run_render_task, req)
    return {"success": True, "message": "Render job queued successfully!"}

@app.get("/api/render/status")
def get_render_status():
    return render_job

@app.get("/api/videos/{filename}")
def get_video(filename: str):
    file_path = os.path.join(OUTPUTS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    return FileResponse(file_path, media_type="video/mp4")

@app.get("/api/download/{filename}")
def download_video(filename: str):
    file_path = os.path.join(OUTPUTS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    safe_name = filename if filename.endswith('.mp4') else f"{filename}.mp4"
    return FileResponse(
        file_path,
        media_type="video/mp4",
        filename=safe_name,
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'}
    )

@app.post("/api/open-folder")
def open_folder(data: Optional[dict] = None):
    filename = data.get("filename") if data else None
    if filename:
        file_path = os.path.join(OUTPUTS_DIR, filename)
        if os.path.exists(file_path):
            import subprocess
            subprocess.Popen(f'explorer /select,"{os.path.abspath(file_path)}"')
            return {"success": True, "path": file_path}
    import subprocess
    subprocess.Popen(f'explorer "{os.path.abspath(OUTPUTS_DIR)}"')
    return {"success": True, "path": OUTPUTS_DIR}

app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
