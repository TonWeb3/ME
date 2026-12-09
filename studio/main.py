import base64, io, os, re, secrets, uuid, zipfile
from contextlib import asynccontextmanager
from typing import Literal
from urllib.parse import urlparse
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from . import audio, bank, catalog, comfy, config, downloads, jobs, render, story as st

@asynccontextmanager
async def life(app):
    jobs.start(); yield

app = FastAPI(title="Story Studio", lifespan=life)

@app.middleware("http")
async def guard(request: Request, call_next):
    password = os.environ.get("STUDIO_PASSWORD")
    if password:
        try:
            given = base64.b64decode(request.headers.get("authorization", "")[6:]).decode().split(":", 1)[1]
        except Exception:
            given = ""
        if not secrets.compare_digest(given.encode(), password.encode()):
            return Response("Password required", 401, {"WWW-Authenticate": 'Basic realm="Story Studio"'})
    elif request.url.hostname not in ("127.0.0.1", "localhost", "testserver"):
        return Response("Set STUDIO_PASSWORD to allow other devices.", 403)
    # blocks other websites from sending commands to the studio
    if request.method not in ("GET", "HEAD") and request.headers.get("x-studio") != "1":
        return JSONResponse({"detail": "Missing X-Studio header"}, 403)
    return await call_next(request)

class Generate(BaseModel):
    style: Literal["blocky", "painted", "comic", "illustrated"]
    idea: str = Field("", max_length=600)
    reference: str = Field("", max_length=20000)
    shots: int = Field(6, ge=3, le=26)
    review: bool = False                  # hands-off by default: the AI writes it and the video is made
    genre: str = Field("", max_length=30)
    sample: bool = False
    fight: bool = False
    power: bool = False
    world: bool = False
    bank: list[str] = Field(default_factory=list, max_length=4)   # names of saved characters to reuse
    attempts: int = Field(0, ge=0, le=6)   # 0 = use the setting

class Settings(BaseModel):
    ollama_url: str; llm_model: str = Field(min_length=1, max_length=100)
    comfy_url: str; comfy_dir: str = ""; checkpoint: str = Field("sd_xl_base_1.0.safetensors", max_length=200)
    consistency_mode: Literal["none", "seed", "ipadapter"] = "seed"
    voice_enabled: bool; tts_backend: Literal["kokoro", "edge", "chatterbox"] = "kokoro"; tts_url: str = Field("", max_length=200)
    voice: st.Voice; duck_amount: float = Field(ge=0, le=1)
    voice_speed: float = Field(ge=.6, le=1.5); music_enabled: bool; music_volume: float = Field(ge=0, le=.6)
    sfx_enabled: bool; attempts: int = Field(ge=1, le=6); lora: str = Field("", max_length=200)
    lora_strength: float = Field(ge=0, le=1.5); pose_strength: float = Field(ge=.3, le=.8); grade: bool; grain: bool
    fps: Literal[24, 30, 60]; resolution: Literal["720x1280", "1080x1920", "1280x720", "1920x1080"] = "720x1280"
    captions_enabled: bool = True; caption_style: Literal["highlight", "word", "phrase", "off"] = "highlight"
    caption_position: Literal["bottom", "middle", "top"] = "bottom"
    image_steps: int = Field(ge=4, le=60); video_steps: int = Field(ge=4, le=50)
    cel_sharp: bool = False; parallax: bool = True; render_backend: Literal["auto", "gpu", "cpu"] = "auto"; auto_cleanup: bool = False; vlm_model: str = Field("", max_length=100)
    @field_validator("ollama_url", "comfy_url")
    @classmethod
    def url(cls, v):
        if urlparse(v).scheme not in ("http", "https") or not urlparse(v).netloc:
            raise ValueError("must start with http://")
        return v.rstrip("/")

class Line(BaseModel):
    text: str = Field(min_length=1, max_length=220)
    voice: st.Voice
    emotion: st.Emotion = "neutral"
    pace: float = Field(1.0, ge=.7, le=1.4)
    age: st.Age = "adult"

def need_voice():
    s = config.load()
    if not catalog.installed("voice", s, None):
        raise HTTPException(409, "Download the Kokoro voice on the Models page first.")
    return s

@app.post("/api/preview/line")
def preview_line(line: Line):
    s = need_voice()
    out = io.BytesIO()
    audio.sf.write(out, audio.speak(line.text, line.voice, line.emotion, line.pace, s, line.age), audio.SR, format="WAV")
    return Response(out.getvalue(), media_type="audio/wav")

@app.post("/api/preview/soundtrack")
def preview_soundtrack(story: st.Story):
    s = need_voice() if config.load()["voice_enabled"] else config.load()
    out = io.BytesIO()
    audio.mix(out, story, audio.perform(story, s), s)
    return Response(out.getvalue(), media_type="audio/wav")

def job_or_404(i):
    if i not in jobs.jobs:
        raise HTTPException(404, "Not found")
    return jobs.jobs[i]

def view(j):
    d = jobs.folder(j["id"])
    extra = {}
    if j.get("story"):
        try:
            sy = st.Story.model_validate(j["story"])
            extra = {"notes": st.retention_notes(sy), "qa": j.get("qa", []), "safety": st.safety_notes(sy) + (['This is about real events or history. Check names, dates and quotes against a reliable source before you publish.'] if (j.get("request") or {}).get("reference") or (j.get("request") or {}).get("genre") in st.REAL_GENRES else []), "publish": st.publish_pack(sy)}
        except ValueError:
            pass
    return {**{k: v for k, v in j.items() if k != "request"}, **extra,
            "video": (d / "video.mp4").exists() and j["status"] == "done",
            "srt": (d / "captions.srt").exists(),
            "has_temp": (d / "art").exists() or (d / "audio.wav").exists()}

@app.get("/api/status")
def status():
    return {**catalog.status(), "styles": st.STYLES, "downloads": downloads.state}

@app.get("/api/downloads")
def progress():
    return downloads.state

@app.post("/api/models/{key}/download")
def download(key: str):
    if key not in catalog.MODELS:
        raise HTTPException(404, "Unknown model")
    try:
        downloads.start(key)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}

@app.post("/api/models/{key}/cancel")
def stop_download(key: str):
    downloads.cancel(key); return {"ok": True}

@app.get("/api/settings")
def get_settings():
    return config.load()

@app.put("/api/settings")
def put_settings(s: Settings):
    return config.save(s.model_dump())

ASSET_DIRS = {
    "music": (config.AUDIO_MUSIC, audio.AUDIO_EXTS),
    "sfx": (config.AUDIO_SFX, audio.AUDIO_EXTS),
    "portraits": (config.PORTRAITS, (".png", ".jpg", ".jpeg", ".webp")),
    "characters": (config.CUSTOM_MODELS, (".glb",)),
}

@app.get("/api/assets")
def list_assets():
    out = {}
    for k, (d, exts) in ASSET_DIRS.items():
        d.mkdir(parents=True, exist_ok=True)
        out[k] = sorted(p.name for p in d.iterdir() if p.is_file() and p.suffix.lower() in exts)
    return out

@app.post("/api/assets/{kind}")
async def upload_asset(kind: Literal["music", "sfx", "portraits", "characters"], request: Request):
    d, exts = ASSET_DIRS[kind]
    raw_name = (request.headers.get("x-filename") or "").strip()
    safe = re.sub(r"[^a-zA-Z0-9._-]+", "_", os.path.basename(raw_name)).strip("._")
    if not safe or not any(safe.lower().endswith(e) for e in exts):
        raise HTTPException(400, f"File must end with {', '.join(exts)}")
    data = await request.body()
    if not data or len(data) > 50 * 1024 * 1024:
        raise HTTPException(400, "File must be between 1 byte and 50 MB")
    d.mkdir(parents=True, exist_ok=True)
    (d / safe).write_bytes(data)
    return {"ok": True, "name": safe}

@app.delete("/api/assets/{kind}/{name}")
def delete_asset(kind: Literal["music", "sfx", "portraits", "characters"], name: str):
    d, _ = ASSET_DIRS[kind]
    target = (d / name).resolve()
    if d.resolve() not in target.parents or not target.exists():
        raise HTTPException(404, "Not found")
    target.unlink()
    return {"ok": True}

class SeriesReq(BaseModel):
    style: Literal["blocky", "painted", "comic", "illustrated"]
    title: str = Field(min_length=1, max_length=80)
    episodes: list[str] = Field(min_length=2, max_length=10)
    genre: str = Field("", max_length=30)
    shots: int = Field(8, ge=3, le=26)
    bank: list[str] = Field(default_factory=list, max_length=4)
    review: bool = False

@app.post("/api/series")
def new_series(sr: SeriesReq):
    needed = catalog.status()["missing"][sr.style]
    if needed:
        raise HTTPException(409, "Download or start first: " + ", ".join(needed))
    sid = uuid.uuid4().hex[:8]
    created, prev_id = [], ""
    for ep_num, idea in enumerate(sr.episodes, 1):
        idea = idea.strip()
        if not idea:
            continue
        req = {"style": sr.style, "idea": f"{sr.title} — Episode {ep_num}: {idea}", "reference": "",
               "shots": sr.shots, "review": sr.review, "manual": sr.review, "genre": sr.genre,
               "bank": sr.bank, "attempts": 0, "series_id": sid, "series_title": sr.title,
               "episode": ep_num, "prev_job_id": prev_id}
        j = jobs.create(req)
        prev_id = j["id"]
        created.append(view(j))
    if not created:
        raise HTTPException(400, "Add at least one episode idea")
    return created

@app.post("/api/jobs/{i}/hooks")
def gen_hooks(i: str, story: st.Story):
    job_or_404(i)
    s = config.load()
    try:
        hooks = st.write_hooks(s, story)
    except Exception as e:
        raise HTTPException(502, str(e)[:300])
    return {"hooks": [h.model_dump() for h in hooks]}

@app.get("/api/jobs/{i}/pack.zip")
def publish_zip(i: str):
    j = job_or_404(i)
    d = jobs.folder(i)
    if not (d / "video.mp4").exists():
        raise HTTPException(404, "Video not ready")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(d / "video.mp4", f"story-{i}.mp4")
        if (d / "captions.srt").exists():
            zf.write(d / "captions.srt", f"story-{i}.srt")
        if (d / "thumb.jpg").exists():
            zf.write(d / "thumb.jpg", f"story-{i}-thumb.jpg")
        if j.get("story"):
            sy = st.Story.model_validate(j["story"])
            pk = st.publish_pack(sy)
            txt = ("TITLES:\n" + "\n".join("- " + t for t in pk["titles"]) +
                   "\n\nDESCRIPTION:\n" + pk["description"] +
                   "\n\nHASHTAGS:\n" + pk["hashtags"] +
                   "\n\nTAGS:\n" + ", ".join(pk["tags"]) +
                   "\n\nDISCLOSURE:\n" + pk["disclosure"] + "\n")
            zf.writestr("publish.txt", txt)
    return Response(buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="story-{i}-pack.zip"'})

@app.get("/api/audio/library")
def audio_library():
    return audio.library_info()

@app.get("/api/comfy/assets")
def comfy_assets():
    s = config.load()
    return {"checkpoints": comfy.list_node_choices(s["comfy_url"], "CheckpointLoaderSimple", "ckpt_name"),
            "loras": comfy.list_node_choices(s["comfy_url"], "LoraLoader", "lora_name")}

@app.get("/api/bank")
def bank_list():
    return bank.all_characters()

@app.put("/api/bank")
def bank_save(c: st.Character):
    try:
        bank.save(c.model_dump())
    except ValueError as e:
        raise HTTPException(400, str(e))
    return bank.all_characters()

@app.delete("/api/bank/{name}")
def bank_delete(name: str):
    bank.delete(name); return bank.all_characters()

@app.get("/api/jobs")
def list_jobs():
    return [view(j) for j in sorted(list(jobs.jobs.values()), key=lambda j: -j["created"])]

@app.post("/api/jobs")
def new_job(g: Generate):
    req = g.model_dump()
    req["manual"] = g.review          # stays true after the script is approved, so picture picking still happens
    if g.sample:
        if g.style not in ("blocky", "painted"):
            raise HTTPException(400, "Test videos are for the 3D styles")
        base = (st.SAMPLE_WORLD if g.world else st.SAMPLE_POWER if g.power else st.SAMPLE_FIGHT if g.fight else st.SAMPLE).model_copy(deep=True)
        req.update(story=st.for_style(base, g.style).model_dump())
        needed = [m for m in catalog.status()["missing"][g.style] if not m.startswith(("Ollama", "Story writer"))]
    else:
        needed = catalog.status()["missing"][g.style]
    if needed:
        raise HTTPException(409, "Download or start first: " + ", ".join(needed))
    return view(jobs.create(req))

@app.get("/api/jobs/{i}")
def one(i: str):
    return view(job_or_404(i))

@app.put("/api/jobs/{i}/story")
def approve(i: str, story: st.Story):
    j = job_or_404(i)
    if j["status"] in ("queued", "running"):
        raise HTTPException(409, "This job is busy")
    if j.get("candidates") and j.get("story") and j["style"] in ("comic", "illustrated"):
        old = st.Story.model_validate(j["story"])
        art = jobs.folder(i) / "art"
        cands, dirty = j["candidates"], False
        for n, shot in enumerate(story.shots):
            same_prompt = n < len(old.shots) and jobs.shot_prompt(old, old.shots[n], j["style"]) == jobs.shot_prompt(story, shot, j["style"])
            if not same_prompt:
                cands.pop(str(n), None); dirty = True
                for f in art.glob(f"s{n}[_.]*"):
                    f.unlink(missing_ok=True)
            elif old.shots[n].poses != shot.poses:
                for f in art.glob(f"s{n}_p*.png"):
                    f.unlink(missing_ok=True)
        for k in [k for k in list(cands) if int(k) >= len(story.shots)]:
            cands.pop(k, None); dirty = True
        if dirty:
            j["picks"] = None
    j.update(story=story.model_dump(), title=story.title)
    j["request"]["review"] = False
    jobs.enqueue(i); return view(j)

class Picks(BaseModel):
    picks: dict[str, int]

class More(BaseModel):
    shots: list[int] = Field(max_length=16)

@app.get("/api/jobs/{i}/art/{name}")
def art(i: str, name: str):
    job_or_404(i)
    if not re.fullmatch(r"s\d{1,2}_c\d{1,2}\.png", name) or not (jobs.folder(i) / "art" / name).exists():
        raise HTTPException(404, "Not found")
    return FileResponse(jobs.folder(i) / "art" / name, headers={"Cache-Control": "max-age=3600"})

@app.put("/api/jobs/{i}/picks")
def choose(i: str, p: Picks):
    j = job_or_404(i)
    if j["status"] != "pick":
        raise HTTPException(409, "Nothing to choose right now")
    cands = j.get("candidates", {})
    picks = {}
    for n, names in cands.items():
        k = p.picks.get(n, 0)
        if not 0 <= k < len(names):
            raise HTTPException(400, f"Bad choice for shot {int(n) + 1}")
        picks[n] = k
    j["picks"] = picks
    jobs.enqueue(i); return view(j)

@app.post("/api/jobs/{i}/more")
def more(i: str, m: More):
    j = job_or_404(i)
    if j["status"] != "pick":
        raise HTTPException(409, "Nothing to choose right now")
    j["more"] = [n for n in m.shots if str(n) in j.get("candidates", {})][:16]
    j["picks"] = None
    jobs.enqueue(i); return view(j)

@app.post("/api/jobs/{i}/retry")
def retry(i: str):
    if job_or_404(i)["status"] in ("queued", "running"):
        raise HTTPException(409, "This job is busy")
    jobs.enqueue(i); return view(jobs.jobs[i])

@app.post("/api/jobs/{i}/cancel")
def cancel(i: str):
    job_or_404(i); jobs.cancel(i); return {"ok": True}

@app.delete("/api/jobs/{i}")
def delete(i: str):
    job_or_404(i)
    if jobs.jobs[i]["status"] == "running":
        raise HTTPException(409, "Cancel it first")
    jobs.delete(i); return {"ok": True}

@app.post("/api/jobs/{i}/preview/{shot_idx}")
def preview_shot(i: str, shot_idx: int, story: st.Story):
    j = job_or_404(i)
    if not 0 <= shot_idx < len(story.shots):
        raise HTTPException(400, "Invalid shot index")
    s = config.load()
    if j["style"] in ("blocky", "painted"):
        perf = audio.perform(story, {**s, "voice_enabled": False})
        data = jobs.build_render_data(j["style"], story, perf, s)
        page = "blocky.html" if j["style"] == "blocky" else "painted.html"
        jpg = render.preview_shot(page, data, shot_idx, backend=s.get("render_backend", "auto"))
        return Response(jpg, media_type="image/jpeg")
    art = jobs.folder(i) / "art"
    for name in (f"s{shot_idx}.png", f"s{shot_idx}_c0.png"):
        if (art / name).exists():
            return FileResponse(art / name, media_type="image/png")
    raise HTTPException(409, "No drawn image for this shot yet. Generate images first.")

@app.post("/api/jobs/{i}/cleanup")
def cleanup_job(i: str):
    j = job_or_404(i)
    if j["status"] in ("queued", "running"):
        raise HTTPException(409, "Wait until the job finishes first")
    return {"freed": jobs.cleanup_art(i)}

@app.get("/api/jobs/{i}/{name}")
def media(i: str, name: Literal["video.mp4", "thumb.jpg", "captions.srt"], download: bool = False):
    job_or_404(i)
    f = jobs.folder(i) / name
    if not f.exists():
        raise HTTPException(404, "Not ready")
    dl = f"story-{i}.{name.split('.')[-1]}" if download else None
    return FileResponse(f, filename=dl)

@app.get("/")
def home():
    return FileResponse(config.ROOT / "static/index.html")

app.mount("/static", StaticFiles(directory=config.ROOT / "static"), name="static")
