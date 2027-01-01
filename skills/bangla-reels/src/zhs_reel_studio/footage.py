"""Index a job-specific set of local or Drive-synced game recordings."""
from .paths import portable_relative, resolve_media_path

VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def collect(project, folder):
    """Each configured directory is specific to one game. Never search a whole drive."""
    library = project.get("gameFootage", [])
    if not isinstance(library, list):
        raise ValueError("gameFootage must be a list")
    report = []
    if not library:
        return report
    assets = project.setdefault("broll", [])
    seen = {resolve_media_path(a["source"],folder) for a in assets}
    seen.add(resolve_media_path(project["source"],folder))
    for group in library:
        name = group["game"]
        roots = group["folders"]
        aliases = group.get("aliases", [])
        if not isinstance(roots,list) or not roots or not isinstance(aliases,list) or not all(
            isinstance(x,str) and x.strip() for x in [name,*aliases,*roots]
        ):
            raise ValueError("Specify game, folders and optional aliases")
        tags = [name,*aliases]
        record = dict(game=name, added=[], unavailable=[], shots=[], unmatched=[])
        for raw in roots:
            root = resolve_media_path(raw, folder)
            if not root.is_dir() or root == root.parent:
                record["unavailable"].append(raw)
                continue
            try:
                files = sorted(root.iterdir())
            except OSError:
                record["unavailable"].append(raw)
                continue
            for path in files:
                if (path.suffix.lower() not in VIDEO or path.is_symlink() or not path.is_file()
                        or path.resolve() in seen or path.resolve().parent != root):
                    continue
                seen.add(path.resolve())
                record["added"].append(len(assets))
                assets.append(dict(source=portable_relative(path,folder),tags=tags,game=name))
        report.append(record)
    return report
