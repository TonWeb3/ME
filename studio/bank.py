"""Character bank: save a character once, reuse the same person, voice and looks in every story of a series."""
import json, re, threading
from . import config

_lock = threading.Lock()
FILE = lambda: config.DATA / "bank.json"

def _read():
    f = FILE()
    try:
        return json.loads(f.read_text()) if f.exists() else {}
    except ValueError:
        return {}

def all_characters():
    return list(_read().values())

def get(names):
    b = _read()
    return [b[n] for n in names if n in b]

def save(character: dict):
    name = character["name"].strip()
    if not name or not re.fullmatch(r"[^\n]{1,40}", name):
        raise ValueError("A character needs a name")
    with _lock:
        b = _read(); b[name] = {**character, "name": name}
        if len(b) > 200:
            raise ValueError("The bank is full (200 characters)")
        tmp = config.DATA / "bank.tmp"; tmp.write_text(json.dumps(b, indent=1)); tmp.replace(FILE())

def delete(name):
    with _lock:
        b = _read(); b.pop(name, None)
        tmp = config.DATA / "bank.tmp"; tmp.write_text(json.dumps(b, indent=1)); tmp.replace(FILE())

def apply(story, chosen):
    """Make every banked character in the story exactly the saved one (the model may have drifted); add any it left out."""
    from .story import Character
    if not chosen:
        return story
    saved = {c["name"]: c for c in chosen}
    cast = []
    for c in story.cast:
        cast.append(Character.model_validate(saved.pop(c.name)) if c.name in saved else c)
    for c in saved.values():
        if len(cast) < 4:
            cast.append(Character.model_validate(c))
    story.cast = cast
    return story
