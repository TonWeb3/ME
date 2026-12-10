"""Everything the 3D styles can show. The story model is told this list, so it only writes what can be drawn."""
PROPS = ("none", "sword", "axe", "spear", "shield", "bow", "staff", "hammer", "pistol", "rifle", "torch", "lantern", "wrench", "shovel", "book", "flag", "briefcase", "phone", "paper", "key", "coffee", "bag", "gem", "potion", "camera", "microphone", "flashlight", "map")
OBJECTS = ("atm", "desk", "table", "chair", "bed", "tv", "computer", "sign", "clock_tower", "door", "safe", "crate", "barrel", "mailbox", "bench", "chest", "portal", "throne", "statue", "altar", "campfire", "tombstone", "console", "rocket", "bomb")
MASKS = ("none", "eye_mask", "half_mask", "full_mask", "gas_mask")
HEADGEAR = ("none", "cap", "helmet", "hood", "crown")
OUTFITS = ("casual", "uniform", "armor", "hero_suit", "suit", "robe", "rags")
POWERS = ("none", "speed", "flight", "electric", "water", "fire", "ice", "wind", "earth", "darkness", "light", "heal")
VEHICLES = ("car", "sports_car", "truck", "bike", "jet", "helicopter")
VEHICLE_MOVES = ("parked", "drive_by", "approach", "fly_over", "hover")
WEATHER = ("clear", "rain", "snow", "fog", "storm")
NEW_SCENES = ("city", "interior", "lab", "spaceship", "battlefield", "dungeon", "office", "stage")
CREATURES = ("dog", "wolf", "cat", "horse", "dragon", "robot")
CREATURE_MOVES = ("idle", "walk", "run", "fly")
TRANSITIONS = ("cut", "fade", "flash", "wipe", "zoom", "whip")
MUSIC = ("auto", "calm", "tense", "epic", "sad", "mystery")
AGES = ("child", "young", "adult", "elder")
EFFECTS = ("none", "crystal", "growth", "fire", "impact", "explosion")
REACTIONS = ("none", "alert", "question", "sweat", "anger", "heart")
POWER_COLOURS = {"speed": 0xffe27a, "flight": 0xdff3ff, "electric": 0x9fd8ff, "water": 0x4aa8ff, "fire": 0xff7a2a, "ice": 0xbfeaff,
                 "wind": 0xe6f2f2, "earth": 0x9a7a4a, "darkness": 0x6a3aa8, "light": 0xfff2b0, "heal": 0x7aff9a}

def _available_resources():
    """Inspects user-uploaded custom assets so the story writer can intentionally use them."""
    from . import config
    exts_a = (".wav", ".flac", ".ogg", ".mp3", ".m4a", ".aac")
    scan = lambda d, exts: sorted(p.stem for p in d.iterdir() if p.is_file() and p.suffix.lower() in exts) if d.exists() else []
    return {
        "music": scan(config.AUDIO_MUSIC, exts_a),
        "sfx": scan(config.AUDIO_SFX, exts_a),
        "characters": sorted(p.name for p in config.CUSTOM_MODELS.iterdir() if p.is_file() and p.suffix.lower() == ".glb") if config.CUSTOM_MODELS.exists() else [],
        "portraits": scan(config.PORTRAITS, (".png", ".jpg", ".jpeg", ".webp")),
    }

def describe(style, scenes=(), moods=(), settings=None):
    """Plain text for the story model: exact style capabilities + live available resources."""
    from . import config
    three_d = style in ("blocky", "painted")
    w, h = config.size(settings)
    orient = "widescreen (16:9)" if w > h else "vertical (9:16)"
    res = _available_resources()
    out = [f"WHAT THE VIDEO STYLE ('{style}', {orient}) CAN ACTUALLY RENDER (build the story ONLY around these available resources):"]
    if three_d:
        out.append(f"- Scenes: {', '.join(scenes)}. Moods: {', '.join(moods)}. Weather per shot: {', '.join(WEATHER)}.")
        out.append("- Cameras: push_in, orbit, pull_up, fight, closeup (tight on speaker's face), ots (over-the-shoulder dialogue). Effects: " + ", ".join(EFFECTS) + " (explosion = a fireball with smoke and shaking camera).")
        out.append(f"- Creatures per shot (max 2): {', '.join(CREATURES)}, with move {', '.join(CREATURE_MOVES)} (dragon flies). Pets, monsters and robots are creatures.")
        if style == "painted" and res["characters"]:
            out.append(f"- Custom 3D character rigs installed: {', '.join(res['characters'])}.")
    else:
        out.append(f"- Cameras: push_in, orbit, pull_up, fight, closeup, ots. Mood lighting: morning, day, sunset, dusk, night, magic. Weather: {', '.join(WEATHER)}.")
        if res["portraits"]:
            out.append(f"- Reference character portraits available: {', '.join(res['portraits'])}.")
    out.append(f"- Held props (stage.holds): {', '.join(PROPS[1:])}. Pair everyday props (paper, phone, key, coffee, bag, gem, potion, microphone, flashlight, map) with moves (hold_up, phone, sit, shrug) and use prop_text for short readable labels on paper/flag/signs.")
    out.append(f"- Placeable scene objects per shot (shot.objects, max 3; each has kind, slot left/center/right/back, optional label text): {', '.join(OBJECTS)}. Use these to build the exact props, landmarks, and set pieces your story needs in any scene (e.g., clock_tower, atm, safe, portal, chest, campfire, desk, sign with label, console, rocket, tombstone).")
    out.append(f"- Masks: {', '.join(MASKS[1:])}. Headgear: {', '.join(HEADGEAR[1:])}. A cape can be on or off.")
    out.append(f"- Outfit styles: {', '.join(OUTFITS)}. Military: uniform with cap. Knight: armor with helmet. Superhero: hero_suit with cape.")
    out.append(f"- Powers (stage.power): {', '.join(POWERS[1:])}. Shown as glowing auras and bursts around that character.")
    out.append(f"- Vehicles per shot (max 2): {', '.join(VEHICLES)}, with move {', '.join(VEHICLE_MOVES)}; a rider can sit on a bike or in a car.")
    out.append(f"- Ages (character.age and stage.age): {', '.join(AGES)}. Use stage.age to show a younger or older version of the same character, for example in a flashback.")
    out.append("- Per shot: title_card (a short caption such as 'Ten years later' shown full screen), prop_text (short readable text shown on a check/paper/sign, e.g. '$95,000' or 'WELCOME'), reaction (" + ", ".join(REACTIONS[1:]) + " floating comic badge), split (true = 2-panel comic split-screen for phone calls or standoffs), flashback (true = sepia memory look), transition into the shot "
               + ", ".join(TRANSITIONS) + ", speed (normal or slow = slow motion for a big moment), music " + ", ".join(MUSIC) + " (auto follows the mood).")
    if res["music"]:
        out.append(f"- Custom music tracks installed (prefer these moods when fitting): {', '.join(res['music'])}.")
    if res["sfx"]:
        out.append(f"- Custom SFX installed: {', '.join(res['sfx'])}.")
    out.append("HOW TO USE RESOURCES WELL (STRICT — DO NOT BREAK THESE RULES):")
    out.append("- NEVER invent landmarks, buildings, or objects that are NOT in the lists above. Build your story around the real scenes AND placeable shot.objects above (e.g., place a clock_tower, atm, safe, chest, portal, campfire, desk, sign, console, rocket, tombstone, or throne right into the shot whenever the story needs it!).")
    out.append("- MAKE EVERY SHOT VISUALLY ACTIVE: never leave characters just standing 'idle' shot after shot. Use real movement (walk, point, reach, hold_up, phone, sit, shrug, punch, kick, block, dodge, hit, fall, cheer), give characters props (key, lantern, paper, phone, sword, pistol, briefcase, book, torch), add dialogue between characters in at least 2 shots, and use powers, effects (crystal, fire, explosion, impact, growth), vehicles, creatures, weather, reactions, and 'whip' transitions where the plot calls for them.")
    out.append("- Write concrete, dramatic story beats with real conflict and a twist — NEVER write vague repetitive poetry.")
    out.append("- Level-ups and transformations: give the character forms (for example Recruit, Soldier, Commander). In the shot where the change happens, set that character's stage.form to the new form and add a power, so the video shows a flash and the new look. Keep the same form in the shots that follow.")
    out.append("- Keep one outfit style per form. A character only changes clothes when the story changes their form.")
    out.append("- A prop must make sense: swords and axes for close fights, guns for aimed shots (move point), a shield with block, paper with hold_up, phone with phone.")
    out.append("- Use a power only when it matters to the plot, one power per character per shot, and show its effect with a move (punch, point, reach, cheer).")
    out.append("- Do not use a vehicle unless the story needs it. A vehicle is only visible if it is in that shot's vehicles list.")
    if three_d:
        out.append(f"- Everything in the shot must fit cleanly in a {orient} frame: at most 3 characters, 1 vehicle large in frame.")
    else:
        out.append("- This style draws pictures: describe forms, props, masks, prop_text, and powers in the character look and image_prompt too. Keep shots simple: one main subject, at most 2 characters.")
    out.append("- Keep violence stylised and non-graphic (no blood or gore) so the video can earn money on YouTube.")
    return "\n".join(out)

# default colours for an outfit style when the form does not set its own: (clothes, trousers)
OUTFIT_COLOURS = {"uniform": ("#5a6b3a", "#3f4a2a"), "armor": ("#9aa3ad", "#6a717a"), "hero_suit": ("#2a4fb8", "#1f3a8a"),
                  "suit": ("#23262e", "#1b1d24"), "robe": ("#6a3a8a", "#4a2a66"), "rags": ("#5a4a3a", "#4a3a2a")}
