"""Cross-platform portable path resolution, hashing, and snapshot rewriting."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any


def to_posix(path: str | Path) -> str:
    """Normalize a path string to forward slashes for cross-platform JSON portability."""
    return str(path).replace("\\", "/")


def resolve_media_path(raw: str | None, base_dir: Path) -> Path | None:
    """Resolve a relative or absolute media path against the project's base directory."""
    if not raw:
        return None
    p = Path(raw)
    if p.is_absolute():
        return p.resolve()
    return (base_dir / p).resolve()


def portable_relative(target: Path, from_dir: Path) -> str:
    """Return a POSIX relative path if on the same drive/root, otherwise POSIX absolute path."""
    try:
        rel = os.path.relpath(target.resolve(), from_dir.resolve())
        return to_posix(rel)
    except ValueError:
        # Different Windows drives (e.g., C:\ vs D:\)
        return to_posix(target.resolve())


def rewrite_project_paths(project: dict[str, Any], source_dir: Path, target_dir: Path) -> dict[str, Any]:
    """Rewrite relative media/theme paths so a copied timeline.json remains reopenable from target_dir."""
    updated = dict(project)
    def relocate(g):
        from .scenes import TYPES
        if not isinstance(g,dict) or ("type" in g and g["type"] not in TYPES):
            return g
        return {**g, **{key:portable_relative(source_dir / g[key],target_dir)
                        for key in ("image","mobile","cutout") if g.get(key)}}
    if "graphics" in project:
        updated["graphics"] = [relocate(g) for g in project["graphics"]]
    if "sceneInputs" in project:
        updated["sceneInputs"] = {key:relocate(g) for key,g in project["sceneInputs"].items()}
    if "gameFootage" in project:
        updated["gameFootage"] = [
            dict(g, folders=[portable_relative(source_dir / root, target_dir) for root in g["folders"]])
            for g in project["gameFootage"]
        ]
    if "arena" in project:
        root = (source_dir / project["arena"].get("assets", "assets")).resolve()
        updated["arena"] = dict(project["arena"], assets=portable_relative(root, target_dir))
    for key in ("source", "music", "pop", "whoosh"):
        val = updated.get(key)
        if val:
            resolved = resolve_media_path(val, source_dir)
            if resolved is not None:
                updated[key] = portable_relative(resolved, target_dir)

    theme = updated.get("theme")
    if isinstance(theme, str) and theme.endswith(".json"):
        resolved_theme = resolve_media_path(theme, source_dir)
        if resolved_theme is not None:
            updated["theme"] = portable_relative(resolved_theme, target_dir)

    if isinstance(updated.get("broll"), list):
        new_broll = []
        for item in updated["broll"]:
            copy_item = dict(item)
            if copy_item.get("source"):
                res = resolve_media_path(copy_item["source"], source_dir)
                if res is not None:
                    copy_item["source"] = portable_relative(res, target_dir)
            new_broll.append(copy_item)
        updated["broll"] = new_broll

    return updated


def stable_hash(data: Any) -> str:
    """Compute a deterministic short SHA-256 hex digest for incremental render caching."""
    import json

    payload = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def file_fingerprint(path: Path) -> dict[str, Any]:
    """Return lightweight stat fingerprint for cache invalidation without hashing gigabytes."""
    st = path.stat()
    return {"path": to_posix(path.resolve()), "size": st.st_size, "mtime_ns": st.st_mtime_ns}
