"""Turns a story into frames in a headless browser (GPU-first with SwiftShader fallback), then into an MP4."""
import base64, subprocess, tempfile
from playwright.sync_api import sync_playwright
from . import config

SWIFTSHADER_ARGS = ["--use-angle=swiftshader", "--use-gl=angle", "--enable-unsafe-swiftshader"]
GPU_ARGS = ["--ignore-gpu-blocklist"]

def _launch(p, backend="auto"):
    """Try hardware WebGL when backend is 'auto' or 'gpu', falling back cleanly to SwiftShader."""
    if backend in ("auto", "gpu"):
        try:
            b = p.chromium.launch(args=GPU_ARGS)
            pg = b.new_page()
            pg.set_content("<canvas id=c></canvas>")
            ok = pg.evaluate("(() => { const gl = document.getElementById('c').getContext('webgl2'); return !!gl; })()")
            pg.close()
            if ok:
                return b
            b.close()
        except Exception:
            pass
    return p.chromium.launch(args=SWIFTSHADER_ARGS)

def _make_router(page_name, assets):
    assets = assets or {}
    three = config.ROOT / "node_modules/three/build"
    files = {"/": config.ROOT / "render" / page_name, "/three.module.js": three / "three.module.js",
             "/three.core.js": three / "three.core.js", "/kit.js": config.ROOT / "render" / "kit.js",
             "/fx2d.js": config.ROOT / "render" / "fx2d.js", **{"/assets/" + k: v for k, v in assets.items()}}
    types = {".js": "text/javascript", ".html": "text/html", ".png": "image/png", ".glb": "model/gltf-binary"}
    jsm = (config.ROOT / "node_modules/three/examples/jsm").resolve()
    models_dir = (config.ROOT / "render" / "models").resolve()
    custom_dir = config.CUSTOM_MODELS.resolve()
    def lookup(path):
        if path.startswith("/addons/"):
            f = (jsm / path[len("/addons/"):]).resolve()
            return f if jsm in f.parents and f.suffix == ".js" else None
        if path.startswith("/models/"):
            f = (config.ROOT / "render" / path[1:]).resolve()
            return f if models_dir in f.parents and f.suffix == ".glb" and f.exists() else None
        if path.startswith("/custom_models/"):
            from urllib.parse import unquote
            f = (custom_dir / unquote(path[len("/custom_models/"):])).resolve()
            return f if custom_dir in f.parents and f.suffix == ".glb" and f.exists() else None
        return files.get(path)
    def serve(route):
        f = lookup("/" + route.request.url.split("/", 3)[3])
        if f and f.exists():
            route.fulfill(content_type=types[f.suffix], body=f.read_bytes())
        else:
            route.fulfill(status=404, body="")
    return serve

def preview_shot(page_name, data, shot_index, assets=None, backend="auto"):
    """Renders a single JPEG frame at the midpoint of shot_index for fast visual preview."""
    w, h = int(data.get("width", 720)), int(data.get("height", 1280))
    shots = data["shots"]
    shot_index = max(0, min(len(shots) - 1, int(shot_index)))
    t_mid = sum(sh["length"] for sh in shots[:shot_index]) + shots[shot_index]["length"] * .5
    with sync_playwright() as p:
        b = _launch(p, backend)
        try:
            page = b.new_page(viewport={"width": w, "height": h})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route("http://studio.local/**", _make_router(page_name, assets))
            page.goto("http://studio.local/")
            page.wait_for_function("window.ready === true", timeout=30000)
            page.evaluate("d => window.load(d)", data)
            url = page.evaluate("t => window.frame(t)", t_mid)
            if errors:
                raise RuntimeError(errors[0])
            return base64.b64decode(url.split(",", 1)[1])
        finally:
            b.close()

def video(page_name, data, audio, out, fps, check, progress, assets=None, backend="auto"):
    w, h = int(data.get("width", 720)), int(data.get("height", 1280))
    total = sum(sh["length"] for sh in data["shots"])
    count = round(total * fps)
    with tempfile.TemporaryFile() as log:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
                               "-i", str(audio), "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE, stderr=log)
        try:
            with sync_playwright() as p:
                b = _launch(p, backend)
                page = b.new_page(viewport={"width": w, "height": h})
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.route("http://studio.local/**", _make_router(page_name, assets))
                page.goto("http://studio.local/")
                page.wait_for_function("window.ready === true", timeout=30000)
                page.evaluate("d => window.load(d)", data)
                seen = {}                                  # problem -> [first time, samples]
                every = max(1, int(fps // 2))
                for i in range(count):
                    url = page.evaluate("t => window.frame(t)", i / fps)
                    if i % every == 0:
                        for m in page.evaluate("() => window.qa ? window.qa() : []"):
                            seen.setdefault(m, [i / fps, 0])[1] += 1
                    if errors:
                        raise RuntimeError(errors[0])
                    ff.stdin.write(base64.b64decode(url.split(",", 1)[1]))
                    if i % 12 == 0:
                        check(); progress(i / count)
                b.close()
            ff.stdin.close()
            problems = [f"At {int(t // 60)}:{int(t % 60):02d} {m} (about {n // 2 + 1} s)" for m, (t, n) in seen.items() if n >= 3]
            if ff.wait():
                log.seek(0)
                raise RuntimeError("FFmpeg failed: " + log.read().decode(errors="ignore")[-300:])
            return problems
        finally:
            if ff.poll() is None:
                ff.kill()
