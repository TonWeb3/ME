"""One-at-a-time generation queue; every video lives in its own library folder."""
import base64, json, queue, re, shutil, subprocess, threading, time, uuid
import httpx
from . import audio, bank, comfy, config, render, story as st

jobs, _q, _stop = {}, queue.Queue(), {}

def folder(i):
    return config.LIBRARY / i

def save(job):
    f = folder(job["id"]) / "job.json"
    tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(job)); tmp.replace(f)

def load_all():
    for f in config.LIBRARY.glob("*/job.json"):
        try:
            j = json.loads(f.read_text())
            if not isinstance(j, dict) or "id" not in j:
                continue
        except (ValueError, OSError):
            continue
        if j.get("status") in ("queued", "running"):
            j.update(status="error", message="Interrupted by a restart. Press Retry.")
        jobs[j["id"]] = j

def create(req):
    i = uuid.uuid4().hex[:12]; folder(i).mkdir(parents=True)
    job = {"id": i, "created": time.time(), "style": req["style"], "request": req, "story": req.get("story"),
           "title": (req.get("story") or {}).get("title") or req.get("idea") or "New story"}
    if req.get("series_id"):
        job["series_id"] = req["series_id"]
        job["series_title"] = req.get("series_title", "")
        job["episode"] = req.get("episode", 1)
    jobs[i] = job
    enqueue(i)
    return job

def enqueue(i):
    jobs[i].update(status="queued", progress=0, message="Waiting")
    _stop[i] = threading.Event(); save(jobs[i]); _q.put((i, _stop[i]))

def cancel(i):
    if i in _stop:
        _stop[i].set()
    if jobs[i]["status"] in ("queued", "running"):
        jobs[i].update(status="cancelled", message="Cancelled"); save(jobs[i])

def delete(i):
    cancel(i); jobs.pop(i, None); shutil.rmtree(folder(i), ignore_errors=True)

def cleanup_art(i):
    """Deletes intermediate art PNGs and audio.wav for a finished job to free disk space."""
    d = folder(i)
    freed = 0
    for target in (d / "art", d / "audio.wav"):
        if target.is_dir():
            freed += sum(p.stat().st_size for p in target.rglob("*") if p.is_file())
            shutil.rmtree(target, ignore_errors=True)
        elif target.is_file():
            freed += target.stat().st_size
            target.unlink(missing_ok=True)
    if i in jobs:
        jobs[i]["cleaned"] = True
        save(jobs[i])
    return freed

OUTFIT_WORDS = {"uniform": "in a military uniform", "armor": "in steel armour", "hero_suit": "in a bright superhero suit", "suit": "in a dark business suit and tie",
                "robe": "in a long robe", "rags": "in torn ragged clothes", "casual": ""}
POWER_WORDS = {"speed": "surrounded by speed lines and motion blur", "flight": "flying through the air", "electric": "crackling with blue lightning",
               "water": "controlling swirling water", "fire": "wreathed in flames", "ice": "with shards of ice around them", "wind": "with swirling wind around them",
               "earth": "lifting floating rocks", "darkness": "wrapped in dark purple smoke with glowing eyes", "light": "glowing with bright golden light", "heal": "glowing with soft green healing light"}
VEHICLE_WORDS = {"parked": "parked", "drive_by": "speeding past", "approach": "driving toward the viewer", "fly_over": "flying overhead", "hover": "hovering"}
AGE_WORDS = {"child": "young child", "young": "young", "elder": "elderly"}
CREATURE_WORDS = {"idle": "standing", "walk": "walking", "run": "running", "fly": "flying"}

def describe_person(a, x):
    """One character as picture-prompt words: who, which form, mask, what they hold, which power."""
    form = next((f for f in a["forms"] if x and f["name"] and f["name"] == x.form), a["forms"][0])
    age = (x.age if x and x.age else a.get("age", "adult"))
    bits = [f'{a["name"]}: a {AGE_WORDS.get(age, "")} {a["gender"]}'.replace("  ", " "), a["look"]]
    bits.append(form["look"] or OUTFIT_WORDS.get(form["outfit_style"], ""))
    if form["mask"] != "none":
        bits.append(f'wearing a {form["mask"].replace("_", " ")}')
    if form["headgear"] != "none":
        bits.append(f'wearing a {form["headgear"]}')
    if form["cape"]:
        bits.append("with a flowing cape")
    if x and x.holds != "none":
        bits.append(f"holding a {x.holds}")
    if x and x.power != "none":
        bits.append(POWER_WORDS[x.power])
    return ", ".join(b for b in bits if b)

CAMERA_WORDS = {"closeup": "dramatic close-up portrait, intense facial focus, shallow depth of field",
                "ots": "cinematic over-the-shoulder framing, foreground silhouette",
                "fight": "dynamic low-angle action shot, dramatic motion energy, slight dutch tilt",
                "pull_up": "sweeping wide-angle establishing shot, dramatic scale",
                "orbit": "cinematic three-quarter angle, deep background perspective",
                "push_in": "dramatic medium shot, strong focal point"}
MOOD_WORDS = {"night": "moody dark night shadows with dramatic rim lighting",
              "dusk": "dramatic twilight sky, deep shadows and warm amber highlights",
              "sunset": "rich golden hour backlighting, long dramatic shadows",
              "morning": "crisp early morning light rays, atmospheric mist",
              "magic": "luminous ethereal glow, floating arcane light",
              "day": "vivid natural sunlight, crisp shadows"}

def shot_prompt(story, shot, style, width=720, height=1280):
    people = {a["name"]: a for a in story.actors()}
    staged = {x.who: x for x in shot.staging}
    names = [n for n in (shot.present or list(staged)) if n in people] or [story.actors()[0]["name"]]
    cast = "; ".join(describe_person(people[n], staged.get(n)) for n in names)
    feel = "" if shot.expression == "neutral" else f", {shot.expression} facial expression"
    cam = CAMERA_WORDS.get(shot.camera, "")
    light = MOOD_WORDS.get(shot.mood, "")
    crowd = {"few": ", a few blurred dark silhouettes of onlookers far behind", "crowd": ", a crowd of blurred dark silhouettes far behind"}.get(shot.crowd, "")
    cars = "".join(f", a {v.kind.replace('_', ' ')} {VEHICLE_WORDS[v.move]}" for v in shot.vehicles)
    pets = "".join(f", a {c.kind} {CREATURE_WORDS[c.move]}" for c in shot.creatures)
    objs = "".join(f", a {o.kind.replace('_', ' ')}" + (f' labeled "{o.label.strip()}"' if o.label.strip() else "") for o in shot.objects)
    old = ", faded sepia old-photograph memory look" if shot.flashback else ""
    boom = ", a huge fiery explosion with smoke and debris" if shot.effect == "explosion" else ""
    sky = "" if shot.weather == "clear" else f", {shot.weather} weather"
    txt = f', clearly showing legible text "{shot.prop_text.strip()}"' if (shot.prop_text or "").strip() else ""
    comp = "widescreen cinematic composition" if width > height else "vertical composition"
    bits = [st.STYLES[style]["look"], cam, light, cast, (shot.image_prompt or shot.narration or shot.dialogue) + feel + cars + pets + objs + boom + sky + txt + crowd + old, comp]
    return ". ".join(b for b in bits if b)

def _safe_name(name):
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", name).strip("_") or "char"

def _primary_actor(story, shot):
    actors = story.actors()
    by = {a["name"]: a for a in actors}
    staged = [x.who for x in shot.staging]
    names = [n for n in (shot.present or staged) if n in by]
    return by[names[0]] if names else actors[0]

def _ensure_portrait(actor, style, s, art, banked_names, check):
    """Generates or reuses a reference portrait for IP-Adapter consistency."""
    slug = _safe_name(actor["name"])
    dest = (config.PORTRAITS / f"{slug}_{style}.png") if actor["name"] in banked_names else (art / f"ref_{slug}.png")
    if not dest.exists():
        prompt = f"{st.STYLES[style]['look']}. character portrait, head and shoulders, front view, plain background. {describe_person(actor, None)}"
        dest.write_bytes(comfy.keyframe(s, prompt, check, seed=actor.get("seed"), width=768, height=768, char_lora=actor.get("lora", "")))
    return dest.read_bytes(), f"ref_{slug}.png"

def vlm_qa(s, art, story):
    """Optional local vision-model QA via Ollama for comic/illustrated keyframes."""
    model = (s.get("vlm_model") or "").strip()
    if not model:
        return []
    out = []
    for n, shot in enumerate(story.shots):
        key = art / f"s{n}.png"
        if not key.exists():
            continue
        try:
            b64 = base64.b64encode(key.read_bytes()).decode("ascii")
            prompt = (f"Inspect this generated frame for Shot {n + 1} (expected: {shot.image_prompt or shot.narration or shot.dialogue}). "
                      "Reply ONLY with a short single-line issue if there are obvious defects like deformed hands, stray text/watermarks, "
                      "or missing main subject. Reply 'OK' if it looks good.")
            r = httpx.post(s["ollama_url"] + "/api/chat", json={
                "model": model, "stream": False, "keep_alive": 0,
                "messages": [{"role": "user", "content": prompt, "images": [b64]}]
            }, timeout=90)
            if r.status_code == 200:
                ans = r.json().get("message", {}).get("content", "").strip()
                if ans and not ans.upper().startswith("OK"):
                    out.append(f"Shot {n + 1} visual check: {ans[:160]}")
        except Exception:
            break
    return out

def draw(job, story, s, d, data, assets, check, step):
    """Draw several attempts per shot, wait for the person's pick, then pose-swap and animate the chosen ones."""
    art = d / "art"; art.mkdir(exist_ok=True)
    w, h = config.size(s)
    land = w > h
    img_w, img_h = (1344, 768) if land else (768, 1344)
    vid_w, vid_h = (1280, 704) if land else (704, 1280)
    mode = s.get("consistency_mode", "seed")
    banked = set(job.get("request", {}).get("bank", []))
    total = len(story.shots); cands = job.setdefault("candidates", {}); more = set(job.pop("more", None) or [])
    review = bool(job["request"].get("manual") or job["request"].get("review"))
    attempts = int(job["request"].get("attempts") or s["attempts"]) if review else 1   # hands-off runs draw one picture per shot
    for n, shot in enumerate(story.shots):
        names = [x for x in cands.get(str(n), []) if (art / x).exists()]
        want = len(names) + 3 if n in more else attempts
        actor = _primary_actor(story, shot)
        p_bytes, p_name = (None, "")
        if mode == "ipadapter" and len(names) < want:
            step(8, f"Preparing reference portrait for {actor['name']}")
            p_bytes, p_name = _ensure_portrait(actor, job["style"], s, art, banked, check)
        while len(names) < want:
            check(); step(10 + 40 * n // total, f"Drawing shot {n + 1} of {total} (attempt {len(names) + 1} of {want})")
            f = art / f"s{n}_c{len(names)}.png"
            seed = (actor["seed"] + n * 97 + len(names) * 13) % (2**32) if mode in ("seed", "ipadapter") else None
            f.write_bytes(comfy.keyframe(s, shot_prompt(story, shot, job["style"], w, h), check,
                                         seed=seed, width=img_w, height=img_h, char_lora=actor.get("lora", ""),
                                         portrait_bytes=p_bytes, portrait_name=p_name))
            names.append(f.name)
        cands[str(n)] = names
    save(job)
    if review and job.get("picks") is None and any(len(v) > 1 for v in cands.values()):
        return "pick"
    picks = job.get("picks") or {}
    for n, shot in enumerate(story.shots):
        check(); chosen = cands[str(n)][min(picks.get(str(n), 0), len(cands[str(n)]) - 1)]
        key, mark = art / f"s{n}.png", art / f"s{n}.src"
        if not (key.exists() and mark.exists() and mark.read_text() == chosen):
            for old in art.glob(f"s{n}_[pm]*.png"):
                old.unlink()
            key.write_bytes((art / chosen).read_bytes()); mark.write_text(chosen)
        item = data["shots"][n]; names = [key.name]
        actor = _primary_actor(story, shot)
        prompt = shot_prompt(story, shot, job["style"], w, h)
        p_bytes, p_name = _ensure_portrait(actor, job["style"], s, art, banked, check) if mode == "ipadapter" else (None, "")
        for m, text in enumerate(shot.poses[:3]):
            f = art / f"s{n}_p{m}.png"
            if not f.exists():
                step(52 + 12 * n // total, f"Changing pose in shot {n + 1} of {total}")
                seed = (actor["seed"] + n * 97 + m * 31 + 7) % (2**32) if mode in ("seed", "ipadapter") else None
                f.write_bytes(comfy.pose(s, f"{job['id']}_{n}_{m}.png", key.read_bytes(), f"{prompt}, {text}", check,
                                         seed=seed, char_lora=actor.get("lora", ""), portrait_bytes=p_bytes, portrait_name=p_name))
            assets[f.name] = f
        item["cuts"] = [{"at": at, "img": f"s{n}_p{m}.png", "impact": shot.effect == "impact"}
                        for m, at in enumerate(st.pose_times(shot, item["length"]))]
        if job["style"] == "illustrated":
            first_cut = item["cuts"][0]["at"] if item["cuts"] else item["length"]
            step(64 + 8 * n // total, f"Animating shot {n + 1} of {total} (slow)")
            names = []
            for m, png in enumerate(comfy.clip(s, f"{job['id']}_{n}.png", key.read_bytes(), shot.motion_prompt or "gentle camera push in", check, width=vid_w, height=vid_h)):
                f = art / f"s{n}_m{m:04}.png"; f.write_bytes(png); names.append(f.name)
            if first_cut > len(names) / 24:
                names += names[-2:0:-1]
        item["frames"] = names
        assets.update({x: art / x for x in names}); assets[key.name] = key
    return "ok"

def build_render_data(style, story, performance, s):
    w, h = config.size(s)
    return {"style": style, "width": w, "height": h, "skin": story.skin, "hair": story.hair, "outfit": story.outfit, "source_fps": 24,
            "actors": story.actors(), "fight": {"cycle": st.CYCLE, "strike": st.STRIKE_AT},
            "grade": s["grade"] and style != "blocky", "grain": s["grain"] and style != "blocky",
            "cel_sharp": bool(s.get("cel_sharp", False)), "parallax": bool(s.get("parallax", True)),
            "captions": {"enabled": s.get("captions_enabled", True), "style": s.get("caption_style", "highlight"),
                         "position": s.get("caption_position", "bottom")},
            "shots": [dict(x.model_dump(), length=q["length"], cuts=[],
                           cues=[{k: v for k, v in c.items() if k != "wav"} for c in q["cues"]])
                      for x, q in zip(story.shots, performance)]}

def produce(job, check, step):
    s = config.load(); d = folder(job["id"]); req = job["request"]
    if job["story"]:
        story = st.Story.model_validate(job["story"])
    else:
        step(3, "Writing the story")
        prev_summary = ""
        prev_id = req.get("prev_job_id")
        if prev_id and prev_id in jobs and jobs[prev_id].get("story"):
            ps = jobs[prev_id]["story"]
            beats = " ".join((sh.get("narration") or sh.get("dialogue") or "") for sh in ps.get("shots", [])[:6])
            prev_summary = f"Episode '{ps.get('title', '')}': {beats[:420]}"
        story = st.write(s, job["style"], req.get("idea") or "a surprising adventure", req.get("reference", ""), req.get("shots", 6), bank.get(req.get("bank", [])), req.get("genre", ""), prev_summary)
        job.update(story=story.model_dump(), title=story.title)
        if req.get("review"):
            return "review"
    check(); step(12, "Recording narration")
    performance = audio.perform(story, s, check)
    audio.write_srt(d / "captions.srt", performance)
    data = build_render_data(job["style"], story, performance, s)
    assets = {}
    qa_notes = []
    if job["style"] in ("comic", "illustrated"):
        if draw(job, story, s, d, data, assets, check, step) == "pick":
            return "pick"
        qa_notes.extend(vlm_qa(s, d / "art", story))
    step(72, "Mixing sound"); audio.mix(d / "audio.wav", story, performance, s)
    page = {"blocky": "blocky.html", "painted": "painted.html"}.get(job["style"], "motion.html")
    qa_notes.extend(render.video(page, data, d / "audio.wav", d / "video.part.mp4", int(s["fps"]), check,
                                 lambda p: step(75 + int(p * 23), "Rendering video"), assets,
                                 backend=s.get("render_backend", "auto")))
    job["qa"] = qa_notes
    (d / "video.part.mp4").replace(d / "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(d / "video.mp4"), "-frames:v", "1",
                    "-vf", "scale=360:-2", str(d / "thumb.jpg")], check=True)
    if s.get("auto_cleanup"):
        cleanup_art(job["id"])
    return "done"

def work():
    while True:
        i, stop = _q.get()
        job = jobs.get(i)
        if not job or stop.is_set():
            continue
        def check():
            if stop.is_set():
                raise InterruptedError
        def step(p, m):
            check(); job.update(status="running", progress=p, message=m); save(job)
        try:
            step(1, "Starting")
            result = produce(job, check, step)
            check()
            job.update(status=result, progress=100 if result == "done" else 10,
                       message={"done": "Finished", "pick": "Choose your favourite pictures"}.get(result, "Script ready for your review"))
        except InterruptedError:
            job.update(status="cancelled", message="Cancelled")
        except Exception as e:
            job.update(status="error", message=str(e)[:500])
        if i in jobs and folder(i).exists():
            save(job)

def start():
    load_all(); threading.Thread(target=work, daemon=True).start()
