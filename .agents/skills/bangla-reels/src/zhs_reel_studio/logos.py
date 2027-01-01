"""Fetch a matching logo from fixed public sources. Never transmit project data."""
import hashlib
import io
import json
import re
from pathlib import Path
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .library import DEV

OFFICIAL = {
    "antigravity": "https://antigravity.google/assets/image/antigravity-logo.png",
}
CATALOG = {
    "antigravity":"google-antigravity", "chatgpt":"chatgpt", "youtube":"youtube",
    "steam":"steam", "xbox":"xbox", "playstation":"playstation", "discord":"discord",
    "nvidia":"nvidia", "valorant":"valorant", "pubg":"pubg", "free fire":"free-fire",
    "fortnite":"fortnite", "minecraft":"minecraft", "gta":"grand-theft-auto",
    "gemini":"google-gemini", "claude":"claude", "unity":"unity",
    "github":"github", "obs studio":"obs", "twitch":"twitch", "spotify":"spotify",
    "telegram":"telegram", "whatsapp":"whatsapp", "reddit":"reddit", "docker":"docker",
    "visual studio code":"visual-studio-code", "linux":"linux", "windows":"windows",
}
LIMIT = 4 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(url):
    request = Request(url, headers={"User-Agent": "ZHS-Reel-Studio/3.5"})
    with build_opener(NoRedirect()).open(request, timeout=6) as response:
        data = response.read(LIMIT+1)
    if len(data) > LIMIT:
        raise ValueError("Image too large")
    return data


def normalize(data, suffix):
    from PIL import Image
    with Image.open(io.BytesIO(data), formats=["PNG","WEBP","ICO"]) as img:
        w,h = img.size
        if min(w,h) < 64 or max(w,h) > 3072 or not .45 <= w/h <= 2.2:
            raise ValueError("Unsupported logo dimensions")
        img = img.convert("RGBA")
        if not img.getbbox() or all(a==b for a,b in img.getextrema()):
            raise ValueError("Empty logo")
        img.thumbnail((1024,1024), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="WEBP" if suffix==".webp" else "PNG", lossless=True)
        return buf.getvalue()


def valid_local_image(path):
    """Decode real PNG/WebP files; never mistake a corrupt local file for usable art."""
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError("Arena artwork requires Pillow: python -m pip install Pillow") from exc
    try:
        with Image.open(path, formats=["PNG", "WEBP"]) as img:
            img.load()
            return img.convert("RGBA").getbbox() is not None
    except (OSError, ValueError, SyntaxError, OverflowError, Image.DecompressionBombError):
        return False


def provenance(path):
    note = path.with_name(path.name+".source.json")
    if note.is_file() and not note.is_symlink() and path.stat().st_size <= 8*LIMIT:
        try:
            record = json.loads(note.read_text(encoding="utf8"))
            if record["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest():
                return record["url"]
        except (OSError, ValueError, KeyError, TypeError):
            pass
    return None


def acquire(name, path: Path, settings):
    """Never replace creator files or accept network addresses from a timeline."""
    key = name.casefold()
    slug = settings.get("catalog", CATALOG.get(key, DEV.get(key)))
    urls = [OFFICIAL[key]] if key in OFFICIAL else []
    svg_to_bytes = None
    if key in DEV and "catalog" not in settings:
        icon = DEV[key]
        # A missing or broken optional native module must not block raster fallback.
        try:
            from resvg_py import svg_to_bytes
        except (ImportError, OSError):
            pass
        if svg_to_bytes is not None:
            urls.append(f"https://raw.githubusercontent.com/devicons/devicon/master/icons/{icon}/{icon}-original.svg")
    if isinstance(slug,str) and re.fullmatch("[a-z0-9][a-z0-9-]{0,79}",slug):
        urls.append(f"https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/png/{slug}.png")
    if not urls:
        return {"reason":"no verified source"}
    for url in urls:
        try:
            data = download(url)
            if url.endswith(".svg"):
                svg = data.decode("utf-8")
                if re.search(r"<!DOCTYPE|<!ENTITY|<image|<script|@import|href\s*=\s*[\"'](?!#)|url\(\s*(?!#)",svg,re.I):
                    continue
                try:
                    data = svg_to_bytes(svg_string=svg,width=512,height=512,skip_system_fonts=True)
                except (ValueError,RuntimeError,TypeError,OSError):
                    continue
            image = normalize(data,path.suffix.lower())
        except (OSError, URLError, ValueError, SyntaxError, OverflowError):
            continue
        path.parent.mkdir(parents=True,exist_ok=True)
        try:
            with path.open("xb") as f:
                f.write(image)
        except FileExistsError:
            return {}
        record = dict(url=url,sha256=hashlib.sha256(image).hexdigest())
        try:
            with path.with_name(path.name+".source.json").open("x", encoding="utf8") as f:
                json.dump(record,f,indent=2)
        except FileExistsError:
            pass
        return {"sourceUrl":url}
    return {"reason":"source unavailable or image rejected"}
