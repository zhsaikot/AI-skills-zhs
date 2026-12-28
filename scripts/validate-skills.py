#!/usr/bin/env python3
"""
Repository validator for AI-skills-zhs.

Checks:
1. Agent Skills Standard (agentskills.io) YAML frontmatter on every skills/*/SKILL.md
2. Relative backtick file references inside every skills/*/SKILL.md
3. Local links & banner image paths in root README.md and skill READMEs
4. XML well-formedness for every SVG in assets/banners/
5. Complete sync between skills/ and .agents/skills/
   (allowing ../../assets/banners/ -> ../../../assets/banners/ in mirrored README.md)
"""

import json
import os
import re
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(REPO_ROOT, "skills")
AGENTS_DIR = os.path.join(REPO_ROOT, ".agents", "skills")
BANNERS_DIR = os.path.join(REPO_ROOT, "assets", "banners")

errors = []


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def validate_frontmatter():
    print("1. Validating SKILL.md frontmatter (agentskills.io)...")
    if not os.path.isdir(SKILLS_DIR):
        errors.append(f"Missing skills directory: {SKILLS_DIR}")
        return []

    skills = sorted(
        d for d in os.listdir(SKILLS_DIR) if os.path.isdir(os.path.join(SKILLS_DIR, d))
    )
    for skill in skills:
        smd = os.path.join(SKILLS_DIR, skill, "SKILL.md")
        if not os.path.isfile(smd):
            errors.append(f"{skill}: missing SKILL.md")
            continue
        text = read_text(smd)
        m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
        if not m:
            errors.append(f"{skill}: missing or malformed YAML frontmatter")
            continue
        fm = m.group(1)

        nm = re.search(r"^name:\s*(.+)$", fm, re.M)
        dm = re.search(r"^description:\s*(.+)$", fm, re.M)
        if not nm:
            errors.append(f"{skill}: missing required 'name' field")
        else:
            name = nm.group(1).strip().strip("\"'")
            if name != skill:
                errors.append(f"{skill}: name '{name}' does not match directory '{skill}'")
            if len(name) > 64:
                errors.append(f"{skill}: name exceeds 64 chars ({len(name)})")
            if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", name):
                errors.append(f"{skill}: invalid name format '{name}'")

        if not dm:
            errors.append(f"{skill}: missing required 'description' field")
        else:
            desc = dm.group(1).strip().strip("\"'")
            if not desc:
                errors.append(f"{skill}: empty description")
            if len(desc) > 1024:
                errors.append(f"{skill}: description exceeds 1024 chars ({len(desc)})")

        # Check relative backtick references inside SKILL.md
        for ref in re.findall(r"`((?:references|examples|templates|assets)/[^`\s*]+)`", text):
            ref_clean = ref.rstrip("/")
            target = os.path.join(SKILLS_DIR, skill, ref_clean.replace("/", os.sep))
            if not os.path.exists(target):
                errors.append(f"{skill}/SKILL.md: broken reference '{ref}'")

        print(f"   [OK] {skill}")
    return skills


def validate_svgs():
    print("2. Validating SVG banners XML...")
    if not os.path.isdir(BANNERS_DIR):
        errors.append(f"Missing banners directory: {BANNERS_DIR}")
        return
    for name in sorted(os.listdir(BANNERS_DIR)):
        if not name.endswith(".svg"):
            continue
        path = os.path.join(BANNERS_DIR, name)
        try:
            ET.parse(path)
            print(f"   [OK] {name}")
        except ET.ParseError as exc:
            errors.append(f"assets/banners/{name}: invalid XML ({exc})")


def validate_readme_links(skills):
    print("3. Validating local links & banner paths in READMEs...")
    readmes = [os.path.join(REPO_ROOT, "README.md")]
    for s in skills:
        for base in (SKILLS_DIR, AGENTS_DIR):
            p = os.path.join(base, s, "README.md")
            if os.path.isfile(p):
                readmes.append(p)

    for rpath in readmes:
        rdir = os.path.dirname(rpath)
        text = read_text(rpath)
        rel_readme = os.path.relpath(rpath, REPO_ROOT)
        targets = set()
        for pat in (r'src="([^"]+)"', r'href="([^"]+)"', r"\]\(([^)]+)\)"):
            for t in re.findall(pat, text):
                if t.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                targets.add(t)
        for t in sorted(targets):
            resolved = os.path.normpath(os.path.join(rdir, t.replace("/", os.sep)))
            if not os.path.exists(resolved):
                errors.append(f"{rel_readme}: broken local link '{t}'")
    print(f"   [OK] Checked {len(readmes)} README files")


def validate_sync():
    print("4. Checking skills/ <-> .agents/skills/ sync...")
    if not os.path.isdir(AGENTS_DIR):
        errors.append("Missing .agents/skills directory")
        return

    def list_rel(root):
        out = set()
        for dirpath, dirnames, files in os.walk(root):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in files:
                if fn.endswith((".pyc", ".pyo")):
                    continue
                full = os.path.join(dirpath, fn)
                out.add(os.path.relpath(full, root).replace("\\", "/"))
        return out

    s_files = list_rel(SKILLS_DIR)
    a_files = list_rel(AGENTS_DIR)

    for extra in sorted(s_files - a_files):
        errors.append(f"Sync drift: missing in .agents/skills/: {extra}")
    for extra in sorted(a_files - s_files):
        errors.append(f"Sync drift: extra file in .agents/skills/: {extra}")

    for rel in sorted(s_files & a_files):
        p1 = os.path.join(SKILLS_DIR, rel.replace("/", os.sep))
        p2 = os.path.join(AGENTS_DIR, rel.replace("/", os.sep))
        try:
            c1 = read_text(p1).replace("\r\n", "\n")
            c2 = read_text(p2).replace("\r\n", "\n")
            if rel.endswith("/README.md"):
                c1 = c1.replace("../../assets/banners/", "../../../assets/banners/")
            same = c1 == c2
        except UnicodeDecodeError:
            with open(p1, "rb") as f1, open(p2, "rb") as f2:
                same = f1.read() == f2.read()
        if not same:
            errors.append(f"Sync drift: content differs for {rel}")

    if not any("Sync drift" in e for e in errors):
        print(f"   [OK] {len(s_files)} files in sync")


def validate_index_and_discovery(skills):
    print("5. Validating skills-index.json & discovery files...")
    index_path = os.path.join(REPO_ROOT, "skills-index.json")
    if not os.path.isfile(index_path):
        errors.append("Missing skills-index.json at repository root")
    else:
        try:
            data = json.loads(read_text(index_path))
            entries = data.get("skills", [])
            if not isinstance(entries, list) or not entries:
                errors.append("skills-index.json: 'skills' must be a non-empty list")
            else:
                required_keys = {
                    "id",
                    "name",
                    "category",
                    "description",
                    "tags",
                    "compatible_agents",
                    "raw_skill_url",
                }
                index_ids = []
                for item in entries:
                    missing = required_keys - set(item.keys())
                    if missing:
                        errors.append(f"skills-index.json: {item.get('id','?')} missing keys {sorted(missing)}")
                    index_ids.append(item.get("id"))
                if sorted(index_ids) != sorted(skills):
                    errors.append(
                        f"skills-index.json IDs {sorted(index_ids)} do not match skills/ {sorted(skills)}"
                    )
                print(f"   [OK] skills-index.json ({len(entries)} skills matched)")
        except json.JSONDecodeError as exc:
            errors.append(f"skills-index.json: invalid JSON ({exc})")

    for rel in ("llms.txt", "docs/llms.txt", "docs/index.html", "docs/robots.txt", "docs/sitemap.xml"):
        p = os.path.join(REPO_ROOT, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            errors.append(f"Missing discovery/site file: {rel}")
    sitemap = os.path.join(REPO_ROOT, "docs", "sitemap.xml")
    if os.path.isfile(sitemap):
        try:
            ET.parse(sitemap)
            print("   [OK] docs/sitemap.xml valid XML")
        except ET.ParseError as exc:
            errors.append(f"docs/sitemap.xml: invalid XML ({exc})")

    html_path = os.path.join(REPO_ROOT, "docs", "index.html")
    if os.path.isfile(html_path):
        html = read_text(html_path)
        m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)
        if not m:
            errors.append("docs/index.html: missing JSON-LD structured data")
        else:
            try:
                json.loads(m.group(1))
                print("   [OK] docs/index.html JSON-LD valid JSON")
            except json.JSONDecodeError as exc:
                errors.append(f"docs/index.html: invalid JSON-LD ({exc})")


def main():
    skills = validate_frontmatter()
    validate_svgs()
    validate_readme_links(skills)
    validate_sync()
    validate_index_and_discovery(skills)

    if errors:
        print("\nVALIDATION FAILED:")
        for e in errors:
            print(f"  [FAIL] {e}")
        sys.exit(1)

    print("\nALL CHECKS PASSED!")


if __name__ == "__main__":
    main()
