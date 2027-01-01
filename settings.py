"""Shared settings: settings.json (your choices), keys.env (your private keys), and where Blender is.

settings.json and keys.env live next to this file. Both are optional: anything missing uses the defaults below.
keys.env is never uploaded anywhere by these tools and is listed in .gitignore.
"""
import glob
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SETTINGS = os.path.join(ROOT, "settings.json")
KEYS = os.path.join(ROOT, "keys.env")
DOTENV = os.path.join(ROOT, ".env")              # written by the ElevenLabs setup ("elevenlabs onboard init"); keys.env wins

DEFAULTS = {
    "voice": {"provider": "edge", "speed": 1.0,         # "..._higher": play that voice so many times faster and higher
              "edge_voice": "en-US-BrianNeural", "edge_higher": 1.26,
              "kokoro_voice": "am_puck", "kokoro_higher": 1.0,
              "elevenlabs_voice": "pNInz6obpgDQGcFmaJgB", "elevenlabs_model": "eleven_v3",
              "elevenlabs_higher": 1.34, "elevenlabs_tempo": 1.11},      # tempo: faster again, but not higher
    "huss": False,              # True: "make_video.py check" wants HUSS HUSS HUSS in every video
    "music": "music/town_music.mp3",   # put under every video by itself ("" = no song, a soft bed is made instead)
    "music_db": 14,             # how far the music stays under the voice (bigger = quieter)
    "main_character": "",       # the same hero in every video: a name from "make_video.py cast" ("" = no fixed hero)
    "blender": "",
    "render_jobs": 3,
    "gpu_backend": "",          # "" = Blender decides, "opengl" = for PCs where full-size pictures crash (built-in graphics)
}


def load():
    cfg = json.loads(json.dumps(DEFAULTS))
    if os.path.exists(SETTINGS):
        mine = json.load(open(SETTINGS, encoding="utf8"))
        for k, v in mine.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    return cfg


def key(name):
    """A key from the environment, keys.env or .env (lines like NAME=value). Never printed."""
    if os.environ.get(name):
        return os.environ[name].strip()
    for path in (KEYS, DOTENV):
        if not os.path.exists(path):
            continue
        for line in open(path, encoding="utf8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if k.strip() == name and v.strip().strip('"'):
                    return v.strip().strip('"')
    return None


def blender_exe(required=True):
    """Find Blender: settings.json "blender", the BLENDER env var, PATH, then the usual install folders."""
    cands = [load().get("blender") or "", os.environ.get("BLENDER", ""), shutil.which("blender") or ""]
    if sys.platform == "win32":
        for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("LOCALAPPDATA", "")):
            cands += sorted(glob.glob(os.path.join(base, "Blender Foundation", "Blender*", "blender.exe")),
                            key=_ver, reverse=True)
        cands += sorted(glob.glob(os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "WindowsApps",
                                               "BlenderFoundation.Blender*", "Blender", "blender.exe")), reverse=True)
        cands += sorted(glob.glob(r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"))
    elif sys.platform == "darwin":
        cands += ["/Applications/Blender.app/Contents/MacOS/Blender",
                  os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender")]
    else:
        cands += ["/usr/bin/blender", "/snap/bin/blender"]
    for c in cands:
        if c and os.path.isfile(c):
            return c
    if required:
        sys.exit("Blender was not found. Install it free from https://www.blender.org/download/ "
                 "(or run: python setup_check.py) and try again.")
    return None


def _ver(path):
    import re
    m = re.search(r"Blender\s*([\d.]+)", path)
    return tuple(int(x) for x in m.group(1).split(".") if x) if m else (0,)
