"""ComfyUI client supporting configurable checkpoints, style/character LoRAs, portrait consistency, and aspect ratios."""
import random, time, uuid
import httpx

NEG = "text, watermark, logo, photo, blurry, deformed hands, extra limbs"

def _n(kind, **inputs):
    return {"class_type": kind, "inputs": inputs}

def _base(prompt, lora, strength, checkpoint="sd_xl_base_1.0.safetensors", char_lora="", char_strength=.75, portrait=""):
    """Checkpoint, optional style & character LoRAs, optional IP-Adapter portrait, and text encoders."""
    g = {"1": _n("CheckpointLoaderSimple", ckpt_name=checkpoint or "sd_xl_base_1.0.safetensors")}
    model, clip = ["1", 0], ["1", 1]
    if lora:
        g["8"] = _n("LoraLoader", model=model, clip=clip, lora_name=lora, strength_model=strength, strength_clip=strength)
        model, clip = ["8", 0], ["8", 1]
    if char_lora and char_lora != lora:
        g["10"] = _n("LoraLoader", model=model, clip=clip, lora_name=char_lora, strength_model=char_strength, strength_clip=char_strength)
        model, clip = ["10", 0], ["10", 1]
    if portrait:
        g["11"] = _n("IPAdapterUnifiedLoader", model=model, preset="PLUS FACE (portraits)")
        g["12"] = _n("LoadImage", image=portrait)
        g["13"] = _n("IPAdapter", model=["11", 0], ipadapter=["11", 1], image=["12", 0],
                     weight=.75, start_at=0.0, end_at=1.0, weight_type="standard")
        model = ["13", 0]
    g["2"] = _n("CLIPTextEncode", text=prompt, clip=clip); g["3"] = _n("CLIPTextEncode", text=NEG, clip=clip)
    return g, model

def image_graph(prompt, steps, seed, lora="", strength=.8, checkpoint="sd_xl_base_1.0.safetensors",
                width=768, height=1344, char_lora="", char_strength=.75, portrait=""):
    g, model = _base(prompt, lora, strength, checkpoint, char_lora, char_strength, portrait)
    g.update({"4": _n("EmptyLatentImage", width=width, height=height, batch_size=1),
              "5": _n("KSampler", model=model, positive=["2", 0], negative=["3", 0], latent_image=["4", 0], seed=seed,
                      steps=steps, cfg=6.5, sampler_name="dpmpp_2m", scheduler="karras", denoise=1.0),
              "6": _n("VAEDecode", samples=["5", 0], vae=["1", 2]), "7": _n("SaveImage", images=["6", 0], filename_prefix="studio")})
    return g

def pose_graph(image, prompt, steps, seed, denoise, lora="", strength=.8, checkpoint="sd_xl_base_1.0.safetensors",
               char_lora="", char_strength=.75, portrait=""):
    """Pose swap: redraw the picked picture with a changed pose, keeping its colours, face and layout."""
    g, model = _base(prompt, lora, strength, checkpoint, char_lora, char_strength, portrait)
    g.update({"4": _n("LoadImage", image=image), "5": _n("VAEEncode", pixels=["4", 0], vae=["1", 2]),
              "6": _n("KSampler", model=model, positive=["2", 0], negative=["3", 0], latent_image=["5", 0], seed=seed,
                      steps=steps, cfg=6.5, sampler_name="dpmpp_2m", scheduler="karras", denoise=denoise),
              "7": _n("VAEDecode", samples=["6", 0], vae=["1", 2]), "9": _n("SaveImage", images=["7", 0], filename_prefix="studio_pose")})
    return g

def video_graph(image, prompt, steps, seed, frames, width=704, height=1280):
    return {"1": _n("UNETLoader", unet_name="wan2.2_ti2v_5B_fp16.safetensors", weight_dtype="default"),
            "2": _n("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan"),
            "3": _n("VAELoader", vae_name="wan2.2_vae.safetensors"),
            "4": _n("CLIPTextEncode", text=prompt, clip=["2", 0]), "5": _n("CLIPTextEncode", text=NEG, clip=["2", 0]),
            "6": _n("LoadImage", image=image),
            "7": _n("Wan22ImageToVideoLatent", vae=["3", 0], width=width, height=height, length=frames, batch_size=1, start_image=["6", 0]),
            "8": _n("ModelSamplingSD3", model=["1", 0], shift=8.0),
            "9": _n("KSampler", model=["8", 0], positive=["4", 0], negative=["5", 0], latent_image=["7", 0], seed=seed,
                    steps=steps, cfg=5.0, sampler_name="uni_pc", scheduler="simple", denoise=1.0),
            "10": _n("VAEDecode", samples=["9", 0], vae=["3", 0]), "11": _n("SaveImage", images=["10", 0], filename_prefix="studio_video")}

def list_node_choices(url, node_type, field):
    try:
        j = httpx.get(f"{url}/object_info/{node_type}", timeout=3).raise_for_status().json()
        return list(j.get(node_type, {}).get("input", {}).get("required", {}).get(field, [[]])[0])
    except Exception:
        return []

def run(url, graph, check, timeout=7200):
    r = httpx.post(url + "/prompt", json={"prompt": graph, "client_id": uuid.uuid4().hex}, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"ComfyUI rejected the job: {r.text[:400]}")
    pid, end = r.json()["prompt_id"], time.time() + timeout
    while time.time() < end:
        try:
            check()
        except InterruptedError:
            httpx.post(url + "/queue", json={"delete": [pid]}, timeout=10)
            httpx.post(url + "/interrupt", json={"prompt_id": pid}, timeout=10)
            raise
        h = httpx.get(f"{url}/history/{pid}", timeout=60).json().get(pid)
        if h:
            if h.get("status", {}).get("status_str") == "error":
                raise RuntimeError("ComfyUI failed on this shot. Check its console (often out of memory).")
            images = [i for o in h.get("outputs", {}).values() for i in o.get("images", [])]
            if images:
                return [httpx.get(url + "/view", params=i, timeout=120).raise_for_status().content for i in images]
            if h.get("status", {}).get("completed"):
                raise RuntimeError("ComfyUI returned no images")
        time.sleep(1)
    raise TimeoutError("ComfyUI took too long")

def upload(url, name, data):
    r = httpx.post(url + "/upload/image", files={"image": (name, data, "image/png")}, data={"overwrite": "true"}, timeout=60)
    j = r.raise_for_status().json()
    return f"{j['subfolder']}/{j['name']}" if j.get("subfolder") else j["name"]

def keyframe(s, prompt, check, seed=None, width=768, height=1344, char_lora="", portrait_bytes=None, portrait_name=""):
    sd = seed if seed is not None else random.randrange(2**32)
    ref = upload(s["comfy_url"], portrait_name, portrait_bytes) if portrait_bytes else ""
    return run(s["comfy_url"], image_graph(prompt, int(s["image_steps"]), sd, s["lora"], float(s["lora_strength"]),
                                           s.get("checkpoint", "sd_xl_base_1.0.safetensors"), width, height,
                                           char_lora=char_lora, portrait=ref), check)[0]

def pose(s, name, png, prompt, check, seed=None, char_lora="", portrait_bytes=None, portrait_name=""):
    ref = upload(s["comfy_url"], name, png)
    pref = upload(s["comfy_url"], portrait_name, portrait_bytes) if portrait_bytes else ""
    sd = seed if seed is not None else random.randrange(2**32)
    return run(s["comfy_url"], pose_graph(ref, prompt, int(s["image_steps"]), sd,
                                          float(s["pose_strength"]), s["lora"], float(s["lora_strength"]),
                                          s.get("checkpoint", "sd_xl_base_1.0.safetensors"),
                                          char_lora=char_lora, portrait=pref), check)[0]

def clip(s, name, png, prompt, check, width=704, height=1280):
    ref = upload(s["comfy_url"], name, png)
    return run(s["comfy_url"], video_graph(ref, prompt, int(s["video_steps"]), random.randrange(2**32), 81, width, height), check)
