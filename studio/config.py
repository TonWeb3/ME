import json, os, pathlib, threading
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = pathlib.Path(os.environ.get("STUDIO_DATA", ROOT / "data"))
LIBRARY, MODELS = DATA / "library", DATA / "models"
AUDIO_MUSIC, AUDIO_SFX, PORTRAITS = DATA / "audio" / "music", DATA / "audio" / "sfx", DATA / "portraits"
CUSTOM_MODELS = MODELS / "characters"
for d in (LIBRARY, MODELS, AUDIO_MUSIC, AUDIO_SFX, PORTRAITS, CUSTOM_MODELS):
    d.mkdir(parents=True, exist_ok=True)
RESOLUTIONS = {"720x1280": (720, 1280), "1080x1920": (1080, 1920), "1280x720": (1280, 720), "1920x1080": (1920, 1080)}
def _default_comfy_dir():
    for name in ("ComfyUI", "comfy"):
        p = ROOT / name
        if p.exists():
            return str(p)
    return str(ROOT / "ComfyUI")

DEFAULTS = {"ollama_url": "http://127.0.0.1:11434", "llm_model": "qwen3:8b",
            "comfy_url": "http://127.0.0.1:8188", "comfy_dir": _default_comfy_dir(), "checkpoint": "sd_xl_base_1.0.safetensors",
            "consistency_mode": "seed", "voice_enabled": True, "tts_backend": "kokoro", "tts_url": "",
            "voice": "af_heart", "voice_speed": 1.0, "music_enabled": True, "music_volume": 0.18,
            "sfx_enabled": True, "duck_amount": 0.7, "fps": 30, "resolution": "720x1280",
            "captions_enabled": True, "caption_style": "highlight", "caption_position": "bottom",
            "image_steps": 28, "video_steps": 20, "attempts": 3, "lora": "", "lora_strength": 0.8,
            "pose_strength": 0.55, "grade": True, "grain": True, "cel_sharp": False, "parallax": True,
            "render_backend": "auto", "auto_cleanup": False, "vlm_model": ""}
_lock = threading.Lock()

def size(settings=None):
    s = settings or load()
    return RESOLUTIONS.get(s.get("resolution", "720x1280"), (720, 1280))

def load():
    f = DATA / "settings.json"
    saved = json.loads(f.read_text()) if f.exists() else {}
    out = {**DEFAULTS, **{k: v for k, v in saved.items() if k in DEFAULTS}}
    if not (out.get("comfy_dir") or "").strip():
        out["comfy_dir"] = _default_comfy_dir()
    return out

def save(new):
    with _lock:
        merged = {**load(), **new}
        tmp = DATA / "settings.tmp"
        tmp.write_text(json.dumps(merged, indent=2))
        tmp.replace(DATA / "settings.json")
    return merged
