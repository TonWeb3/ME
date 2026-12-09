"""Narration and dialogue (Kokoro / Edge-TTS / Chatterbox), custom music/SFX library, foley, stereo mix, LUFS normalization, and word timings."""
import asyncio, io, re, shutil, subprocess, threading
import httpx, numpy as np, soundfile as sf
from . import config
SR = 24000
AUDIO_EXTS = (".wav", ".flac", ".ogg", ".mp3", ".m4a", ".aac")
# delivery presets: (speed, volume). Kokoro has no true emotions, so these shape pace and loudness.
EMOTIONS = {"neutral": (1.0, 1.0), "calm": (.92, .9), "excited": (1.12, 1.1), "tense": (1.05, .95),
            "sad": (.85, .8), "soft": (.9, .6)}
_model, _lock = None, threading.Lock()

# age shapes the voice: speak slower then speed the recording up (higher, younger) or the reverse (lower, older)
AGE_PITCH = {"child": 1.22, "young": 1.06, "adult": 1.0, "elder": .93}

def _to_stereo(arr):
    arr = np.asarray(arr, dtype=np.float32)
    if arr.ndim == 1:
        return np.stack([arr, arr], axis=1)
    if arr.shape[1] == 1:
        return np.repeat(arr, 2, axis=1)
    return arr[:, :2]

def _find_audio(folder, name):
    if not folder.exists() or not name:
        return None
    for ext in AUDIO_EXTS:
        p = folder / f"{name}{ext}"
        if p.exists():
            return p
    sub = folder / name
    if sub.is_dir():
        files = sorted(f for f in sub.iterdir() if f.is_file() and f.suffix.lower() in AUDIO_EXTS)
        if files:
            return files[0]
    return None

def _load_audio(path, target_samples=None, loop=False):
    ext = path.suffix.lower()
    if ext in (".wav", ".flac", ".ogg"):
        data, sr = sf.read(str(path), dtype="float32", always_2d=True)
        data = _to_stereo(data)
        if sr != SR and len(data) > 1:
            n_out = max(1, int(round(len(data) * SR / sr)))
            x_old = np.linspace(0, 1, len(data))
            x_new = np.linspace(0, 1, n_out)
            data = np.stack([np.interp(x_new, x_old, data[:, 0]), np.interp(x_new, x_old, data[:, 1])], axis=1).astype(np.float32)
    elif shutil.which("ffmpeg"):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        data = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    else:
        return None
    if len(data) == 0:
        return None
    if target_samples is not None:
        if loop and len(data) < target_samples:
            fade = min(int(.3 * SR), len(data) // 4)
            out = np.zeros((target_samples, 2), np.float32)
            pos = 0
            while pos < target_samples:
                chunk = data[:min(len(data), target_samples - pos)].copy()
                if pos > 0 and fade > 0 and len(chunk) > fade:
                    ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
                    chunk[:fade] *= ramp
                    out[pos - fade:pos] *= (1 - ramp)
                    pos -= fade
                    chunk = data[:min(len(data), target_samples - pos)].copy()
                    chunk[:fade] *= ramp
                end = min(target_samples, pos + len(chunk))
                out[pos:end] += chunk[:end - pos]
                pos = end
            data = out
        else:
            data = data[:target_samples]
    peak = np.abs(data).max()
    if peak > 1e-6:
        data = data * min(1.0, .85 / peak)
    return data

def library_info():
    """Lists custom audio tracks discovered in data/audio/music and data/audio/sfx."""
    scan = lambda d: sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and p.suffix.lower() in AUDIO_EXTS) if d.exists() else []
    return {"music": scan(config.AUDIO_MUSIC), "sfx": scan(config.AUDIO_SFX),
            "music_dir": str(config.AUDIO_MUSIC), "sfx_dir": str(config.AUDIO_SFX)}

EDGE_VOICES = {"af_heart": "en-US-AriaNeural", "af_bella": "en-US-JennyNeural", "af_nicole": "en-US-MichelleNeural", "af_sarah": "en-US-AnaNeural",
               "am_michael": "en-US-GuyNeural", "am_adam": "en-US-ChristopherNeural", "am_fenrir": "en-US-EricNeural", "am_puck": "en-US-RogerNeural",
               "bf_emma": "en-GB-SoniaNeural", "bf_isabella": "en-GB-LibbyNeural", "bm_george": "en-GB-RyanNeural", "bm_lewis": "en-GB-ThomasNeural"}
EXAGGERATION = {"neutral": .45, "calm": .3, "excited": .85, "tense": .75, "sad": .65, "soft": .25}

def _decode_bytes_mono(raw_bytes):
    try:
        data, sr = sf.read(io.BytesIO(raw_bytes), dtype="float32")
        if data.ndim > 1:
            data = data.mean(axis=1)
        if sr != SR and len(data) > 1:
            n_out = max(1, int(round(len(data) * SR / sr)))
            data = np.interp(np.linspace(0, 1, n_out), np.linspace(0, 1, len(data)), data).astype(np.float32)
        return data
    except Exception:
        if not shutil.which("ffmpeg"):
            raise RuntimeError("FFmpeg is required to decode TTS audio.")
        pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"],
                             input=raw_bytes, capture_output=True, check=True).stdout
        return np.frombuffer(pcm, dtype=np.float32).copy()

def _speak_edge(text, voice, speed, r):
    try:
        import edge_tts
    except ImportError:
        raise RuntimeError("Edge-TTS is not installed. Run: pip install edge-tts (or switch TTS backend to Kokoro in Settings).")
    ev = EDGE_VOICES.get(voice, "en-US-AriaNeural")
    rate = f"{int(round((speed - 1.0) * 100)):+d}%"
    pitch = f"{int(round((r - 1.0) * 40)):+d}Hz"
    async def _gen():
        buf = bytearray()
        async for ch in edge_tts.Communicate(text, ev, rate=rate, pitch=pitch).stream():
            if ch["type"] == "audio":
                buf.extend(ch["data"])
        return bytes(buf)
    return _decode_bytes_mono(asyncio.run(_gen()))

def _speak_chatterbox(text, voice, emotion, speed, url):
    if not url:
        raise RuntimeError("Set your Chatterbox TTS server URL in Settings (e.g. http://127.0.0.1:8004).")
    r = httpx.post(url.rstrip("/") + "/v1/audio/speech", json={
        "model": "chatterbox", "input": text, "voice": voice, "speed": speed,
        "exaggeration": EXAGGERATION.get(emotion, .5), "response_format": "wav"
    }, timeout=120)
    if r.status_code != 200:
        raise RuntimeError(f"Chatterbox TTS error: {r.text[:250]}")
    return _decode_bytes_mono(r.content)

def speak(text, voice, emotion, pace, s, age="adult"):
    global _model
    speed, gain = EMOTIONS[emotion]
    r = AGE_PITCH.get(age, 1.0)
    eff_speed = min(2.0, max(.5, speed * pace * float(s["voice_speed"])))
    backend = s.get("tts_backend", "kokoro")
    if backend == "edge":
        wav = _speak_edge(text, voice, eff_speed, r)
    elif backend == "chatterbox":
        wav = _speak_chatterbox(text, voice, emotion, eff_speed, s.get("tts_url", ""))
        if r != 1.0 and len(wav) > 1:
            wav = np.interp(np.arange(0, len(wav) - 1, r), np.arange(len(wav)), wav).astype(np.float32)
    else:
        k_speed = min(2.0, max(.5, eff_speed / r))
        with _lock:
            if _model is None:
                from kokoro_onnx import Kokoro
                d = config.MODELS / "kokoro"
                _model = Kokoro(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))
            wav, sr = _model.create(text, voice=voice, speed=k_speed, lang="en-gb" if voice.startswith("b") else "en-us")
        assert sr == SR
        wav = np.asarray(wav, dtype=np.float32)
        if r != 1.0 and len(wav) > 1:
            wav = np.interp(np.arange(0, len(wav) - 1, r), np.arange(len(wav)), wav).astype(np.float32)
    peak = np.abs(wav).max() if len(wav) else 0
    return wav * (.7 * gain / peak) if peak else wav

def word_timings(text, start, end, wav=None):
    """Syllable- and punctuation-weighted word timestamps, trimmed to actual speech activity when wav is available."""
    words = text.split()
    if not words:
        return []
    t0, t1 = start, end
    if wav is not None and len(wav) > 240:
        w = np.abs(wav)
        peak = float(w.max())
        if peak > 1e-5:
            win = 240  # 10 ms
            env = np.convolve(w, np.ones(win) / win, "same")
            active = np.flatnonzero(env > peak * .04)
            if len(active):
                t0 = start + active[0] / SR
                t1 = min(end, start + (active[-1] + win) / SR)
                if t1 <= t0 + .05:
                    t0, t1 = start, end
    weights = []
    for word in words:
        clean = re.sub(r"[^a-zA-Z0-9']", "", word)
        syl = max(1, len(re.findall(r"[aeiouy]+", clean.lower())))
        pause = .85 if word.endswith((".", "!", "?")) else .45 if word.endswith((",", ";", ":")) else 0.0
        weights.append(syl + .35 * len(clean) / 5.0 + pause)
    total_w = sum(weights) or 1.0
    span = max(.05, t1 - t0)
    out, cur = [], t0
    for word, wt in zip(words, weights):
        dur = span * (wt / total_w)
        out.append({"w": word, "s": round(cur, 3), "e": round(cur + dur, 3)})
        cur += dur
    if out:
        out[-1]["e"] = round(t1, 3)
    return out

def lines(story, shot, s):
    """(speaker, text, voice, age) in the order spoken."""
    out = []
    if shot.narration.strip():
        out.append(("", shot.narration.strip(), s["voice"], "adult"))
    if shot.dialogue.strip():
        c = next((c for c in story.cast if c.name == shot.speaker), None)
        age = next((x.age for x in shot.staging if x.who == shot.speaker and x.age), c.age if c else "adult")
        out.append((shot.speaker, shot.dialogue.strip(), c.voice if c else s["voice"], age))
    return out

def perform(story, s, check=lambda: None):
    """Records every line and returns per-shot cues, word timings, and lengths."""
    shots = []
    for shot in story.shots:
        at, cues = .2, []
        for who, text, voice, age in lines(story, shot, s):
            check()
            if s["voice_enabled"]:
                wav = speak(text, voice, shot.emotion, shot.pace, s, age); dur = len(wav) / SR
            else:
                wav = None; dur = max(1.2, len(text.split()) * .38 / (shot.pace * EMOTIONS[shot.emotion][0]))
            cues.append({"speaker": who, "text": text, "start": at, "end": at + dur, "wav": wav,
                         "words": word_timings(text, at, at + dur, wav)})
            at += dur + .25
        spoken = at - .25 if cues else 0
        shots.append({"cues": cues, "length": max(3.0, spoken + shot.pause)})
    return shots

def _srt_ts(sec):
    ms = max(0, int(round(sec * 1000)))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_srt(path, performance, chunk_words=5):
    """Writes an .srt subtitle file synchronized to the performed cues."""
    blocks, idx, at = [], 1, 0.0
    for p in performance:
        for cue in p["cues"]:
            words = cue.get("words") or [{"w": cue["text"], "s": cue["start"], "e": cue["end"]}]
            for k in range(0, len(words), chunk_words):
                part = words[k:k + chunk_words]
                text = " ".join(w["w"] for w in part).strip()
                if not text:
                    continue
                if cue.get("speaker") and k == 0:
                    text = f"{cue['speaker']}: {text}"
                blocks.append(f"{idx}\n{_srt_ts(at + part[0]['s'])} --> {_srt_ts(at + part[-1]['e'])}\n{text}\n")
                idx += 1
        at += p["length"]
    path.write_text("\n".join(blocks), encoding="utf-8")

def _tone(f, n):
    return np.sin(2 * np.pi * f * np.arange(n) / SR)

def music(total, mood):
    n_total = int(total * SR)
    key = {"sunset": "dusk", "morning": "day"}.get(mood, mood)
    custom = _find_audio(config.AUDIO_MUSIC, mood) or _find_audio(config.AUDIO_MUSIC, key)
    if custom:
        loaded = _load_audio(custom, n_total, loop=True)
        if loaded is not None:
            fade = min(int(.4 * SR), n_total // 4)
            if fade > 0:
                ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
                loaded[:fade] *= ramp; loaded[-fade:] *= ramp[::-1]
            return loaded
    chords = {"night": [(110, 130.8, 164.8), (98, 123.5, 146.8)], "dusk": [(110, 130.8, 164.8), (87.3, 110, 130.8)],
              "magic": [(146.8, 185, 220), (164.8, 207.7, 246.9)], "day": [(130.8, 164.8, 196), (98, 123.5, 146.8)],
              "calm": [(130.8, 164.8, 196), (110, 138.6, 164.8)], "sad": [(110, 130.8, 164.8), (98, 116.5, 146.8)],
              "tense": [(110, 130.8, 155.6), (116.5, 138.6, 164.8)], "mystery": [(123.5, 146.8, 174.6), (130.8, 155.6, 185)],
              "epic": [(98, 146.8, 196), (110, 164.8, 220)]}
    left, right = np.zeros(n_total, np.float32), np.zeros(n_total, np.float32)
    step = (2 if mood in ("tense", "epic") else 4) * SR; i = 0
    while i * step < n_total:
        n = min(step, n_total - i * step)
        env = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / SR)
        notes = chords[key][i % 2]
        sub = .22 * _tone(notes[0] * .5, n)
        left[i * step:i * step + n] += (sub + sum(_tone(f * 1.0015, n) + .25 * _tone(f * 2.003, n) for f in notes)) / 4.2 * env
        right[i * step:i * step + n] += (sub + sum(_tone(f * .9985, n) + .25 * _tone(f * 1.997, n) for f in notes)) / 4.2 * env
        i += 1
    return np.stack([left, right], axis=1)

def ambience(weather, length):
    """Rain, wind and thunder under the shot. None when the weather is clear."""
    if weather in (None, "", "clear"):
        return None
    n = int(length * SR)
    custom = _find_audio(config.AUDIO_SFX, weather)
    if custom:
        loaded = _load_audio(custom, n, loop=True)
        if loaded is not None:
            return loaded
    t = np.arange(n) / SR; rng = np.random.default_rng(7)
    nl, nr = rng.standard_normal(n), rng.standard_normal(n)
    if weather in ("rain", "storm"):
        out_l = np.convolve(nl, np.ones(6) / 6, "same") * (.5 if weather == "storm" else .35)
        out_r = np.convolve(nr, np.ones(6) / 6, "same") * (.5 if weather == "storm" else .35)
        if weather == "storm":
            for at in (length * .3, length * .7):
                a = int(at * SR); m = min(n - a, int(1.6 * SR))
                if m > 0:
                    th = np.convolve(rng.standard_normal(m), np.ones(120) / 120, "same") * np.exp(-np.arange(m) / SR * 2.2) * 7
                    out_l[a:a + m] += th; out_r[a:a + m] += th * .92
        return np.stack([out_l, out_r], axis=1).astype(np.float32)
    low_l = np.convolve(nl, np.ones(220) / 220, "same") * (6 if weather == "snow" else 7)
    low_r = np.convolve(nr, np.ones(220) / 220, "same") * (6 if weather == "snow" else 7)
    mod = .6 + .4 * np.sin(t * 1.3)
    return np.stack([low_l * mod, low_r * mod], axis=1).astype(np.float32)

def effect(kind):
    custom = _find_audio(config.AUDIO_SFX, kind)
    if custom:
        loaded = _load_audio(custom)
        if loaded is not None:
            return loaded
    if kind == "explosion":
        n = int(2.2 * SR); t = np.arange(n) / SR; noise = np.random.default_rng(5).standard_normal(n)
        return (np.convolve(noise, np.ones(80) / 80, "same") * np.exp(-t * 2.2) * 6 + np.sin(2 * np.pi * (70 * t - 25 * t * t)) * np.exp(-t * 3) * 1.4)
    n = int(1.6 * SR); t = np.arange(n) / SR
    if kind == "crystal":
        return sum(_tone(f, n) * np.exp(-t * d) for f, d in ((880, 3), (1318, 4), (1760, 5))) / 3
    noise = np.random.default_rng(1).standard_normal(n)
    if kind == "fire":
        return np.convolve(noise, np.ones(30) / 30, "same") * np.exp(-t * 1.5) * 3
    if kind == "growth":
        return np.sin(2 * np.pi * (220 * t + 150 * t * t)) * np.sin(np.pi * t / 1.6) * .6
    return None

def impact(kind):
    custom = _find_audio(config.AUDIO_SFX, kind)
    if custom:
        loaded = _load_audio(custom)
        if loaded is not None:
            return loaded
    n = int(.45 * SR); t = np.arange(n) / SR
    noise = np.random.default_rng(3).standard_normal(n)
    if kind == "clank":
        return (np.diff(noise, prepend=0) * np.exp(-t * 18) * .5 + (np.sin(2 * np.pi * 1850 * t) + np.sin(2 * np.pi * 2790 * t)) * np.exp(-t * 14) * .5)
    low = np.convolve(noise, np.ones(40) / 40, "same") * np.exp(-t * 22) * 4
    return np.sin(2 * np.pi * (110 * t - 120 * t * t)) * np.exp(-t * 11) * 1.2 + low

def whoosh(kind="whip"):
    custom = _find_audio(config.AUDIO_SFX, "whoosh")
    if custom:
        loaded = _load_audio(custom)
        if loaded is not None:
            return loaded
    dur = .26 if kind == "whip" else .36
    n = int(dur * SR); t = np.arange(n) / SR
    noise = np.random.default_rng(11).standard_normal(n)
    env = np.sin(np.pi * t / dur) ** 1.6
    smooth = np.convolve(noise, np.ones(18) / 18, "same")
    sweep = np.sin(2 * np.pi * (180 * t + 420 * t * t)) * .25
    return (smooth * 2.2 + sweep) * env

def footstep():
    custom = _find_audio(config.AUDIO_SFX, "footstep")
    if custom:
        loaded = _load_audio(custom)
        if loaded is not None:
            return loaded
    n = int(.11 * SR); t = np.arange(n) / SR
    noise = np.random.default_rng(19).standard_normal(n)
    thud = np.sin(2 * np.pi * (95 * t - 160 * t * t)) * np.exp(-t * 45) * .6
    grit = np.convolve(noise, np.ones(14) / 14, "same") * np.exp(-t * 38) * 1.2
    return thud + grit

def chime():
    custom = _find_audio(config.AUDIO_SFX, "chime")
    if custom:
        loaded = _load_audio(custom)
        if loaded is not None:
            return loaded
    n = int(.9 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 523.25 * t) * .5 + np.sin(2 * np.pi * 783.99 * t) * .35 + np.sin(2 * np.pi * 1046.5 * t) * .2) * np.exp(-t * 4.5) * np.minimum(1, t / .02)

def duck_curve(size, spans, amount):
    """1.0 normally; falls to (1 - amount) just before speech and recovers gently after it."""
    curve = np.ones(size, np.float32); low = 1 - amount
    attack, release = int(.2 * SR), int(.5 * SR)
    for start, end in spans:
        a, b = int(start * SR), int(end * SR)
        shape = np.concatenate([np.linspace(1, low, attack), np.full(max(0, b - a), low), np.linspace(low, 1, release)])
        first = a - attack; lo, hi = max(0, first), min(size, first + len(shape))
        if hi > lo:
            curve[lo:hi] = np.minimum(curve[lo:hi], shape[lo - first:hi - first])
    return curve

def normalize_loudness(stereo, target_lufs=-14.0):
    """Gated integrated loudness normalization targeting -14 LUFS with a -1 dBTP soft limiter."""
    stereo = _to_stereo(stereo)
    if len(stereo) == 0:
        return stereo
    block = int(.4 * SR)
    hop = max(1, block // 4)
    if len(stereo) >= block:
        powers = []
        for i in range(0, len(stereo) - block + 1, hop):
            p = float(np.mean(stereo[i:i + block] ** 2))
            if p > 1e-7:  # absolute gate (~ -70 LUFS)
                powers.append(p)
        if powers:
            mean_p = float(np.mean(powers))
            gated = [p for p in powers if p >= mean_p * .1]  # -10 dB relative gate
            p_int = float(np.mean(gated)) if gated else mean_p
        else:
            p_int = float(np.mean(stereo ** 2))
    else:
        p_int = float(np.mean(stereo ** 2))
    if p_int <= 1e-9:
        return stereo
    cur_lufs = -0.691 + 10.0 * np.log10(p_int)
    gain = min(8.0, 10.0 ** ((target_lufs - cur_lufs) / 20.0))
    out = stereo * gain
    # soft limiter knee above 0.80 -> asymptotic ceiling at 0.90 (-0.9 dBTP)
    mag = np.abs(out)
    over = mag > .8
    if np.any(over):
        out[over] = np.sign(out[over]) * (.8 + .1 * np.tanh((mag[over] - .8) * 10.0))
    return out.astype(np.float32)

def mix(path, story, performance, s):
    size = int(sum(p["length"] for p in performance) * SR) + 1
    bed, fx_track, voice = (np.zeros((size, 2), np.float32) for _ in range(3))
    def put(track, sig, when, gain):
        st_sig = _to_stereo(sig)
        a = int(when * SR); b = min(size, a + len(st_sig))
        if b > a:
            track[a:b] += st_sig[:b - a] * gain
    at, spans = 0.0, []
    for idx, (shot, p) in enumerate(zip(story.shots, performance)):
        if s["music_enabled"]:
            put(bed, music(p["length"], shot.mood if shot.music == "auto" else shot.music), at, float(s["music_volume"]))
        for cue in p["cues"]:
            if cue["wav"] is not None:
                put(voice, cue["wav"], at + cue["start"], 1.0)
                spans.append((at + cue["start"], at + cue["end"]))
        if s["sfx_enabled"]:
            if idx > 0 and shot.transition in ("whip", "zoom", "flash"):
                put(fx_track, whoosh(shot.transition), at, .26 if shot.transition == "whip" else .18)
            if (shot.title_card or "").strip():
                put(fx_track, chime(), at + .05, .24)
            if any(x.move == "walk" for x in shot.staging) or (not shot.staging and shot.action == "walk"):
                step_t, fs = p["length"] * .18, footstep()
                while step_t < p["length"] * .84:
                    put(fx_track, fs, at + step_t, .16)
                    step_t += .52
        fx = effect(shot.effect) if s["sfx_enabled"] else None
        if fx is not None:
            put(fx_track, fx, at + (.5 if shot.effect == "explosion" else .3), .5 if shot.effect == "explosion" else .22)
        amb = ambience(shot.weather, p["length"]) if s["sfx_enabled"] else None
        if amb is not None:
            put(fx_track, amb, at, .12)
        if s["sfx_enabled"]:
            from .story import strike_times, pose_times
            hits = strike_times(shot, p["length"])
            if not hits and shot.effect == "impact":
                hits = [(x, "thump") for x in pose_times(shot, p["length"])]
            for when, kind in hits:
                put(fx_track, impact(kind), at + when, .5)
        at += p["length"]
    duck = duck_curve(size, spans, float(s["duck_amount"]))[:, None]
    out = normalize_loudness(voice + bed * duck + fx_track * (1 - (1 - duck) * .5))
    sf.write(path, out, SR, format="WAV")
