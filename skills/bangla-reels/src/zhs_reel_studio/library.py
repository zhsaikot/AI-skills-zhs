"""Shared logo library for developer, tech and gaming productions."""
import re

WEB = "Web Development/"
GROUPS = {
    WEB+"Frontend": "React|Next.js|Vue.js|Angular|Svelte|Tailwind CSS|Bootstrap|HTML5|CSS3|Vite|Nuxt",
    WEB+"Backend": "Node.js|Express.js|Laravel|Django|FastAPI|NestJS|WordPress",
    WEB+"Languages": "JavaScript|TypeScript|Python|PHP|Java|Rust",
    WEB+"Databases": "MySQL|PostgreSQL|MongoDB|Redis|Supabase|Firebase|Prisma",
    WEB+"Tools": "Git|GitHub|GitLab|Visual Studio Code|Figma|Postman|npm|Cursor|Antigravity",
    WEB+"Cloud and DevOps": "Docker|Kubernetes|Vercel|Netlify|Cloudflare|AWS|Azure",
    "Tech/AI": "ChatGPT|Gemini|Claude|OpenAI|Ollama",
    "Tech/Hardware": "NVIDIA|AMD|Intel|Apple|Samsung",
    "Tech/Apps": "Windows|Linux|Discord|OBS Studio|Spotify|Telegram|WhatsApp|Reddit|YouTube",
    "Gaming": "Steam|Xbox|PlayStation|Valorant|PUBG|Free Fire|Fortnite|Minecraft|GTA|Unity|Twitch",
}
CATEGORY = {name: group for group, names in GROUPS.items() for name in names.split("|")}
ALIASES = {
    "React":["reactjs","react.js","react js","রিঅ্যাক্ট","রিয়্যাক্ট","রিয়্যাক্ট","রিএক্ট"],
    "Next.js":["nextjs","next js","নেক্সট জেএস","নেক্সটজেএস"],
    "Node.js":["nodejs","node js","নোড জেএস","নোডজেএস"],
    "Vue.js":["vue","vuejs","vue js","ভিউ জেএস"],
    "Tailwind CSS":["tailwind","tailwindcss","টেইলউইন্ড","টেইলউইন্ড সিএসএস"],
    "Express.js":["expressjs","express js"],"GitHub":["git hub","গিটহাব","গিট হাব"],
    "JavaScript":["জাভাস্ক্রিপ্ট","জাভা স্ক্রিপ্ট"],"TypeScript":["টাইপস্ক্রিপ্ট"],
    "Python":["পাইথন"],"PHP":["পিএইচপি"],"CSS3":["css","সিএসএস"],"HTML5":["html","এইচটিএমএল"],
    "Laravel":["লারাভেল"],"WordPress":["ওয়ার্ডপ্রেস"],"Figma":["ফিগমা"],
    "MongoDB":["mongo db","মঙ্গোডিবি"],"PostgreSQL":["postgres"],"Vercel":["ভার্সেল"],
    "Supabase":["সুপাবেস"],"Firebase":["ফায়ারবেস"],"MySQL":["মাইএসকিউএল"],
}
DEV = {name.casefold():name.lower().replace(".","").replace(" ","")
       for name, group in CATEGORY.items() if group.startswith(WEB)}
DEV.update({"visual studio code":"vscode","express.js":"express","aws":"amazonwebservices",
            "tailwind css":"tailwindcss","nuxt":"nuxtjs"})
DEV.pop("antigravity")


def initialize(base):
    base = base.resolve()
    for group in GROUPS:
        (base/"Logos"/group).mkdir(parents=True,exist_ok=True)
    for topic in ("Web Development","Tech","Gaming"):
        for section in ("Screen Recordings","B-Roll","Screenshots"):
            (base/section/topic).mkdir(parents=True,exist_ok=True)
    (base/"Gameplay").mkdir(exist_ok=True)
    return {"arena":{"assets":(base/"Logos").as_posix()}}


def key(text):
    return re.sub(r"[ ._-]+","",text.casefold())


def index(root, names, brands):
    """Prefer explicit project entries, then loose files, then categorized artwork."""
    folders = [root] + [root/g for g in ("Web Development","Tech",*GROUPS)]
    lookup = {key(alias):name for name,aliases in names.items() for alias in [name,*aliases]}
    lookup.update({key(n):n for n in brands})
    for folder in folders:
        if not folder.is_dir() or (folder != root and root not in folder.resolve().parents):
            continue
        for f in sorted(folder.iterdir()):
            if f.suffix.lower() not in (".png",".webp") or not f.is_file() or root not in f.resolve().parents:
                continue
            name = lookup.get(key(f.stem), f.stem.replace("-", " ").replace("_", " "))
            brands.setdefault(name,{}).setdefault("file",f.relative_to(root).as_posix())
    if (root/"Web Development").is_dir():
        for name,group in CATEGORY.items():
            fields = brands.setdefault(name,{})
            fields.setdefault("file",group+"/"+key(name)+".png")
            fields.setdefault("label",group.split("/")[-1].upper())
