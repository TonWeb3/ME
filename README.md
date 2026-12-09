# Story Studio
Local video story generator: FastAPI dashboard, Ollama writer, three visual styles.

## Install first
Python 3.11 or 3.12, Node.js, FFmpeg, [Ollama](https://ollama.com).
For the comic and thriller styles also [ComfyUI](https://github.com/comfyanonymous/ComfyUI) (recent version).

## Install & Start
```bash
pip install -r requirements.txt
python -m playwright install chromium
npm install
python main.py
```

Open http://127.0.0.1:8097. For phone/tablet on the same Wi-Fi: `python main.py --lan`
and use the printed password. Only on a trusted network; do not expose it to the internet.

## ComfyUI (comic and illustrated styles)
`comfy-cli` is included in `requirements.txt`:
```bash
comfy --workspace=ComfyUI install --nvidia   # or --amd / --cpu
comfy --workspace=ComfyUI launch
```
Then set **Settings → ComfyUI folder** to your `ComfyUI` directory and download models on the **Models** page.

If videos fail on Linux with a missing browser library, run once: `python -m playwright install --with-deps chromium` (asks for sudo).

## First run
1. Dashboard > "Make a test video" (needs no Ollama; needs the voice model if narration is on).
2. Settings > ComfyUI folder (filled in automatically by `setup_comfy.sh`).
3. Models > download what your style needs. Restart ComfyUI if it does not list a new model.
4. Create > choose a style, optionally paste a real-event reference, review the script, generate.

## Voices
On the script review page: give up to 4 characters their own voice, set emotion, pace and pause per shot,
and preview a line or the full soundtrack before rendering. Music lowers automatically during speech
(Settings > "Lower music during speech"). Emotions are presets of speed and loudness; Kokoro does not act.
For real-event stories, dialogue that is not word for word in your reference is removed from the AI draft.

## Status
| Part | State |
|---|---|
| Dashboard, library, settings, script review | Tested |
| Blocky video with music and effects | Tested |
| Voice download and narration | Tested |
| Ollama writing | Tested against a stand-in server only |
| Comic and thriller via ComfyUI | Tested against a stand-in server only; needs a real run |
| SDXL, Wan and Ollama downloads | Not downloaded here |

## Limits
- Character consistency in comic/thriller relies on the text description; no character LoRA yet.
- Comic style animates one drawing per shot (camera, snap, particles); no face swaps yet.
- Thriller clips are about 3 s and play back and forth if narration is longer.
- No vision-model quality check yet. Music and effects are simple synthesised sounds.
- Real-event scripts can still contain mistakes. Check them before publishing.
- SDXL and Wan need a capable GPU. Check model licences.

## Files
`studio/` backend, `render/` animation pages, `static/` web interface, `data/` settings, models, videos.

## Tests
    pip install pytest && python -m pytest tests

## Multi-character stories, fights, pose-swap and picking pictures

- **Cast (up to 4)**: each character has a name, voice, look and three colours. The script page lets you place who is in each shot.
- **Blocky 3D**: every character is built from your colours with ink outlines. Per shot you set position (left/centre/right/back), a move (walk, point, punch, kick, block, dodge, hit, fall, down) and who it is aimed at. Crowds of background blocks (`few` or `crowd`), hit sparks, flash, camera shake and a fight camera are included. Hit sounds follow the exact blow timing. Use **Make a fight test** on the Dashboard to see it.
- **Comic and illustrated**: tick who is in a shot, add up to three extra poses. Each pose is a new picture made from your chosen one (img2img "pose swap", strength in Settings), cut in with a white flash, speed lines, shake and zoom when the shot's effect is `impact`.
- **Picture attempts**: each shot is drawn several times (Settings or the Create page). The job stops at **Choose images**; pick the best, or tick "Draw more". Picks are remembered if you retry.
- **Style LoRA**: put a LoRA in `ComfyUI/models/loras` and type its file name in Settings. A consistent style (and a character LoRA) is the biggest quality gain for drawn styles.
- **Retention and publishing**: the AI is told to write a 3-second hook, short shots, a twist and a loop or cliffhanger ending. The script page lists plain warnings (long opening, long shots, flat ending). Finished videos show titles, description, hashtags and the "altered or synthetic content" disclosure.
- **Look**: optional colour grade and film grain (Settings).

Not slow-motion yet; blocky fights run at normal speed.

**Painted look (blocky 3D)**: Settings → "Painted look" adds a brush-patch filter, ink lines from depth and normals, glow and a warm grade, inspired by the MIT-licensed bay-ride project (a lighter version, not a copy of its code). For the drawn styles, the painted look comes from your checkpoint or style LoRA.

## Fourth style: Painted 3D storybook

Inspired by the MIT-licensed *bay-ride* project. Smooth 3D characters (same cast, staging, crowd and fight system as blocky) in four painted worlds (bay, meadow, harbor, cliff) with toon shading, ink lines, brush patches, glow, animated sea, clouds, and morning/day/sunset/dusk/night lighting. Blocky is unchanged.

## Painted 3D storybook (rebuilt)

The painted style now uses real human-proportioned characters. The body is `heroine.glb` from the MIT-licensed bay-ride project (`render/models/NOTICE.txt`), recoloured per cast member and posed through its skeleton for walking, punching, kicking, blocking, dodging, hits and falls. Faces (eyes, brows, mouth) are drawn on by Story Studio and change with each shot's expression. Sky, sea, clouds, the four worlds and the paint pass are our own code. All painted characters share her body shape: women keep her long hair, men get a broader build and short hair, and her hat and glasses are hidden.

## Gender and expressions (all styles)

Each cast member is a man or a woman. Each shot has an expression (neutral, happy, angry, sad, scared, surprised, determined). Blocky and painted change brows, eyes and mouth (and move the mouth while a character speaks, in painted). Hits show pain. The drawn styles add gender and expression to the picture prompt, and extra poses can change the expression.

## Story types: level-ups, masks, props, powers, vehicles, weather

The story writer is told exactly what each video style can show (`studio/capabilities.py` builds that text), so it writes stories the renderer can draw.

- **Forms** (per character): a named look such as "Recruit" or "Knight" with an outfit style (casual, uniform, armor, hero_suit, suit, robe, rags), mask, headgear, cape and accent colour. Each shot says which form a character wears, so a level-up is just a different form in a later shot, shown with a flash.
- **Held items**: sword, axe, spear, shield, bow, staff, hammer, pistol, rifle, torch, lantern, wrench, shovel, book, flag, briefcase.
- **Powers**: speed, flight, electric, water, fire, ice, wind, earth, darkness, light, heal. Each has its own effect, and blows spark in the attacker's power colour.
- **Vehicles**: car, sports car, truck, bike, jet, helicopter; parked, drive by, approach, fly over, hover; a character can ride one.
- **Weather**: rain, snow, fog, storm (with lightning).
- Blocky and painted draw all of this. Comic and illustrated only receive it as words in the picture prompt, so results depend on the image model.
- Try it: Dashboard → "Make a powers test". Everything is editable on the Script page (Forms under each character; form, holding and power per character per shot; vehicles and weather per shot).
- Limits: painted outfits are recoloured clothes plus add-on pieces, not new clothing meshes; vehicles are simple models; not yet tested on a GPU box.

## How you use it now (hands-off)

Open **Create**, pick a style, write a few words about the story (or leave it empty), choose a genre and a length, and press Generate. For a true story, paste the source text. The AI writes the story using everything the chosen style can draw (characters, outfits, level-ups, masks, props, powers, vehicles, creatures, places, weather, explosions, title cards, flashbacks, transitions, slow motion), picks matching voices and music, and the finished video appears in the Library. There is nothing to edit. If you do want control, open "Advanced" and tick "Let me review the script".

Genres: action, adventure, fantasy, sci-fi, superhero, military, mystery, horror (no gore), comedy, drama, romance, kids, historical, true story. Historical and true-story videos get a reminder to check names, dates and quotes before you publish, because a local model can get facts wrong.

Character bank: in the script review you can save a character; ticking it under Advanced on later videos keeps the same person, voice and looks across a series.

## Running on a server

1. Copy the folder, then run `pip install -r requirements.txt`, `python -m playwright install chromium`, and `npm install`.
2. Install Ollama and pull the story model (`ollama pull qwen3:8b`); for comic/illustrated run `comfy --workspace=ComfyUI install --nvidia` and download models on the Models page.
3. Start with a password: `STUDIO_PASSWORD=choose-one python main.py --lan --port 8097`, then open `http://SERVER-IP:8097` (on vast.ai use the port forwarding they give you). The connection is not encrypted, so put it behind HTTPS (for example a Cloudflare tunnel or nginx) if it is exposed to the internet.

### Minimum server requirements

| What you want | CPU | RAM | GPU | Disk |
|---|---|---|---|---|
| Blocky + painted (3D, no image AI) | 4 cores | 16 GB | 8 GB VRAM for the story model (qwen3:8b); without a GPU it runs but the story takes minutes | 30 GB |
| + Comic (SDXL pictures) | 4 cores | 16 GB | 12 GB VRAM | 45 GB |
| + Illustrated (Wan 2.2 video) | 8 cores | 32 GB | 24 GB VRAM (16 GB works at lower resolution) | 80 GB |

Also needed: Linux (Ubuntu 22.04 or newer), Python 3.10+, Node 18+, ffmpeg, and an internet connection for the first model downloads. The 3D styles are rendered by a headless browser on the CPU, so more cores make blocky and painted faster (painted is the slowest). Expect roughly 2 to 10 minutes per short video on a 24 GB GPU server, longer on CPU only. These figures are estimates; they were not measured on a GPU machine.

## Checks before you publish

After every 3D video (blocky, painted) the studio samples the finished render twice a second and flags a character that is outside the frame or hovering above the ground for more than about 1.5 seconds. These appear under "Checks before you publish" with the story-safety warnings (graphic words, real-event reminder). The drawn styles do not have this picture check yet.

The writer is also told the story craft that works for short videos: one ordinary person and one decision, an opening image that raises a question, and a last line that changes how the first shot reads.
