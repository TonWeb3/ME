"""Everything the studio can need, and whether it is present."""
import shutil
import httpx
from . import config

HF = "https://huggingface.co/"
W22 = HF + "Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/"
KOK = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODELS = {
 "llm": {"name": "Story writer (Ollama)", "kind": "ollama", "size": "depends on model", "used_by": ["blocky", "painted", "comic", "illustrated"]},
 "voice": {"name": "Kokoro narrator voice", "kind": "files", "size": "about 340 MB", "used_by": [],
           "files": [(KOK + "kokoro-v1.0.onnx", "local", "kokoro/kokoro-v1.0.onnx"), (KOK + "voices-v1.0.bin", "local", "kokoro/voices-v1.0.bin")]},
 "image": {"name": "SDXL image model", "kind": "files", "size": "about 7 GB", "used_by": ["comic", "illustrated"],
           "files": [(HF + "stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors", "comfy", "checkpoints/sd_xl_base_1.0.safetensors")]},
 "video": {"name": "Wan 2.2 5B video model", "kind": "files", "size": "about 18 GB", "used_by": ["illustrated"],
           "files": [(W22 + "diffusion_models/wan2.2_ti2v_5B_fp16.safetensors", "comfy", "diffusion_models/wan2.2_ti2v_5B_fp16.safetensors"),
                     (W22 + "vae/wan2.2_vae.safetensors", "comfy", "vae/wan2.2_vae.safetensors"),
                     (HF + "Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors", "comfy", "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors")]},
}

def target(settings, root, rel):
    if root == "local":
        return config.MODELS / rel
    if not settings["comfy_dir"]:
        return None
    return config.pathlib.Path(settings["comfy_dir"]).expanduser() / "models" / rel

def get_json(url):
    try:
        return httpx.get(url, timeout=2).raise_for_status().json()
    except (httpx.HTTPError, ValueError):
        return None

def installed(key, settings, tags):
    m = MODELS[key]
    if m["kind"] == "ollama":
        want = settings["llm_model"]
        want = want if ":" in want else want + ":latest"
        return any(t["name"] == want for t in (tags or {}).get("models", []))
    paths = [target(settings, r, rel) for _, r, rel in m["files"]]
    return all(p and p.exists() for p in paths)

_chromium = False

def chromium_ok():
    global _chromium
    if _chromium:
        return True
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            _chromium = config.pathlib.Path(p.chromium.executable_path).exists()
            return _chromium
    except Exception:
        return False

def status():
    s = config.load()
    tags = get_json(s["ollama_url"] + "/api/tags")
    tools = {
        "ffmpeg": ("FFmpeg", bool(shutil.which("ffmpeg")), "Install FFmpeg and add it to PATH."),
        "three": ("three.js", (config.ROOT / "node_modules/three/build/three.module.js").exists(), "Run: npm install"),
        "chromium": ("Render browser", chromium_ok(), "Run: python -m playwright install chromium"),
        "ollama": ("Ollama running", tags is not None, "Install Ollama from ollama.com and start it."),
        "comfy": ("ComfyUI running", get_json(s["comfy_url"] + "/system_stats") is not None, "Install and start ComfyUI (comic and thriller styles)."),
    }
    models = {k: {**{f: m[f] for f in ("name", "size", "used_by")}, "installed": installed(k, s, tags)} for k, m in MODELS.items()}
    if s["llm_model"]:
        models["llm"]["name"] += f": {s['llm_model']}"
    need = {"blocky": ["ffmpeg", "three", "chromium", "ollama", "llm"],
            "painted": ["ffmpeg", "three", "chromium", "ollama", "llm"],
            "comic": ["ffmpeg", "chromium", "ollama", "llm", "comfy", "image"],
            "illustrated": ["ffmpeg", "chromium", "ollama", "llm", "comfy", "image", "video"]}
    styles = {}
    for st, items in need.items():
        items = items + (["voice"] if s["voice_enabled"] else [])
        styles[st] = [tools[i][0] if i in tools else models[i]["name"] for i in items
                      if not (tools[i][1] if i in tools else models[i]["installed"])]
    return {"tools": {k: {"name": n, "ok": ok, "fix": f} for k, (n, ok, f) in tools.items()}, "models": models, "missing": styles}
