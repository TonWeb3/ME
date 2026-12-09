"""Background model downloads with progress, resume and cancel."""
import json, shutil, threading
import httpx
from . import catalog, config

state, _cancel, _lock = {}, {}, threading.Lock()

def start(key):
    s = config.load()
    m = catalog.MODELS[key]
    if m["kind"] == "files" and any(catalog.target(s, r, rel) is None for _, r, rel in m["files"]):
        raise ValueError("Set your ComfyUI folder in Settings first.")
    with _lock:
        if state.get(key, {}).get("status") == "downloading":
            return
        state[key] = {"status": "downloading", "done": 0, "total": 0, "detail": "Starting"}
        _cancel[key] = threading.Event()
    threading.Thread(target=_run, args=(key, s), daemon=True).start()

def cancel(key):
    if key in _cancel:
        _cancel[key].set()

def _run(key, s):
    st, stop = state[key], _cancel[key]
    try:
        m = catalog.MODELS[key]
        if m["kind"] == "ollama":
            _pull(s, st, stop)
        else:
            for n, (url, root, rel) in enumerate(m["files"], 1):
                dest = catalog.target(s, root, rel)
                if not dest.exists():
                    _fetch(url, dest, st, stop, f"File {n} of {len(m['files'])}: {dest.name}")
        st.update(status="cancelled" if stop.is_set() else "done", detail="")
    except InterruptedError:
        st.update(status="cancelled", detail="Partial file kept; download again to resume")
    except Exception as e:
        st.update(status="error", detail=str(e)[:300])

def _fetch(url, dest, st, stop, label):
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    for attempt in range(2):
        have = part.stat().st_size if part.exists() else 0
        headers = {"Range": f"bytes={have}-"} if have else {}
        with httpx.stream("GET", url, headers=headers, follow_redirects=True, timeout=60) as r:
            if r.status_code == 416 and have and attempt == 0:
                part.unlink(missing_ok=True)
                continue
            r.raise_for_status()
            if r.status_code != 206:
                have = 0
            length = int(r.headers.get("content-length", 0))
            total = have + length if length else 0
            if total and shutil.disk_usage(dest.parent).free < length:
                raise OSError("Not enough free disk space")
            st.update(done=have, total=total, detail=label)
            with open(part, "ab" if have else "wb") as f:
                for chunk in r.iter_bytes(1 << 20):
                    if stop.is_set():
                        raise InterruptedError
                    f.write(chunk)
                    st["done"] += len(chunk)
        break
    if total and part.stat().st_size != total:
        raise OSError("Download incomplete; try again to resume")
    part.replace(dest)

def _pull(s, st, stop):
    layers, ok = {}, False
    with httpx.stream("POST", s["ollama_url"] + "/api/pull", json={"model": s["llm_model"]}, timeout=None) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if stop.is_set():
                raise InterruptedError
            if not line:
                continue
            d = json.loads(line)
            if "error" in d:
                raise RuntimeError(d["error"])
            if "digest" in d:
                layers[d["digest"]] = (d.get("completed", 0), d.get("total", 0))
            st.update(detail=d.get("status", ""), done=sum(a for a, _ in layers.values()), total=sum(b for _, b in layers.values()))
            ok = ok or d.get("status") == "success"
    if not ok:
        raise RuntimeError("Ollama stopped before the download finished")
