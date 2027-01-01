"""Responsive frame and optional studio treatments for any theme."""
from .fonts import fit_caption_size, measure_text_width

CANVASES = {"9:16": (1080, 1920), "16:9": (1920, 1080)}
LOOKS = ("classic", "studio", "folio", "signal", "orbit", "broadcast", "cinema", "metric")


def zone_for(project, zone):
    if project.get("aspectRatio") == "16:9":
        return dict(width=1920, height=1080, left=96, right=96, top=62, bottom=72)
    return dict(zone, width=1080, height=1920)


def theme_for(project, theme):
    wide = project.get("aspectRatio") == "16:9"
    theme = dict(theme, _wide=wide)
    if project.get("look", theme.get("look", "classic")) != "classic":
        # Some legacy themes expect dark ink on an accent-filled title.
        def lightness(hex_color):
            return sum(int(hex_color[i:i+2], 16)*w for i, w in zip((1, 3, 5), (.213, .715, .072)))
        base = lightness(theme["panel"])
        if abs(base - lightness(theme["text"])) < 100:
            theme["text"] = "#FCFDFF" if base < 128 else "#0C1625"
        if abs(base - lightness(theme["accent"])) < 70:
            theme["accent"] = "#80E8FF" if base < 128 else "#00479D"
    if wide:
        theme.update(captionX=960, captionY=883, captionSize=min(76, theme["captionSize"]),
                     cardX=100, cardY=87, cardWidth=min(780, theme["cardWidth"]))
        theme.update(project.get("wideLayout", {}))
    return theme


def family(look, style):
    if look != "studio":
        return look
    if style in ("aaa-cinematic", "cinema-lower", "documentary-pro"):
        return "cinema"
    if style in ("tech-blueprint", "hud-interface", "bento-grid"):
        return "metric"
    if style in ("esports-elite", "kinetic-bold", "retro-pixel", "manga-impact",
                 "sticker-bold", "neon-matrix", "terminal-brackets"):
        return "signal"
    if style in ("minimal-white", "swiss-modern",
                 "luxury-black", "editorial-header", "minimal-chip"):
        return "folio"
    if style in ("newsroom-pro", "dark-terminal",
                 "numbered-underline", "midnight-rail"):
        return "broadcast"
    return "orbit"


def feature(look, a, b, x, y, w, tag, title, num, theme, colors, emit, rect):
    """Compose a staggered feature title in native ASS vector and text layers."""
    accent, secondary, ink, paper = colors
    ms = max(1, min(int((b-a)*550), int(245/max(.3, float(theme.get("animSpeed", 1))))))
    font = theme["font"]
    w = max(420, w)
    alpha = f"{round((1-max(.68, float(theme.get('opacity', .87))))*255):02X}"

    def layer(z, dx, dy, fx, text, lag=0):
        delay = int(ms*lag)
        move = rf"\move({x+dx},{y+dy+12},{x+dx},{y+dy},0,{ms})"
        emit(a+delay/1000, b, z, move + rf"\fad({min(65,ms)},55)" + fx, text)

    def shape(dx, dy, path, color, alpha="00", z=1):
        layer(z, dx, dy, rf"\an7\p1\1c{color}\1a&H{alpha}&", path)

    def block(dx, dy, width, height, radius, color, alpha="00", z=1):
        shape(dx, dy, rect(width, height, radius), color, alpha, z)

    def label(dx, dy, text, size, color, limit, lag=0, center=False):
        if not text:
            return
        size, _ = fit_caption_size(text, font, size, limit, min_size=22)
        if measure_text_width(text, font, size) > limit:
            raise ValueError("Shorten the studio feature tag or headline")
        fx = rf"\an{5 if center else 4}\fs{size}\1c{color}\blur1.6\t(0,{ms},0.5,\blur0)"
        layer(4, dx, dy, fx, text, lag)

    if look in ("cinema", "metric"):
        # An open title with a localized soft shadow instead of a full panel.
        edge = "&H100B08&"
        white = "&HFFFFFF&"
        metric = look == "metric"
        main_size, _ = fit_caption_size(title, font, 138 if metric else 104, w-42, min_size=36)
        tag_size, _ = fit_caption_size(tag, font, 35, w-112, min_size=24)
        if measure_text_width(title, font, main_size) > w-42 or measure_text_width(tag, font, tag_size) > w-112:
            raise ValueError("Shorten the open title or tag")
        anchor = 14 if metric else w//2
        align = 4 if metric else 5
        for text, size, dy, lag, color in ((tag, tag_size, 29, 0, white),
                                           (title, main_size, 114, .25, accent if metric else white)):
            if text:
                dx = anchor + (88 if metric and not lag else 0)
                for z, blur, stroke, alpha in ((1, 16, 14, "50"), (3, 0, 2, "18")):
                    fx = (rf"\an{align}\fs{size}\1c{color}\3c{edge}\3a&H{alpha}&"
                          rf"\bord{stroke}\blur{blur}\fscx93\fscy93\t(0,{ms},0.45,\fscx100\fscy100)")
                    layer(z, dx, dy, fx, text, lag)
        if metric:
            for i, h in enumerate((12, 22, 35, 46)):
                block(14+i*17, 51-h, 11, h, 3, accent, z=4)
        else:
            layer(4, anchor, 187, rf"\an5\p1\1c{accent}\fscx5\t(0,{ms},0.5,\fscx100)",
                  "m 0 0 l 146 0 146 4 0 4")
        return

    # Soft offset shadow keeps the lockup legible against bright displays.
    shape(3, 8, rect(w, 156, 18), "&H000000&", "A0", 0)
    if look == "signal":
        shape(0, 0, f"m 0 0 l {w} 0 {w-32} 156 0 156", paper, alpha)
        shape(0, 0, "m 0 0 l 125 0 94 156 0 156", accent, z=2)
        label(54, 80, num, 68, paper, 93, center=True)
        for i in range(3):
            shape(w-108+i*24, 19, "m 7 0 l 20 0 13 28 0 28", secondary if i == 0 else accent, z=2)
        label(153, 40, tag, 33, accent, w-284)
        label(143, 101, title, 74, ink, w-195, .29)
    elif look == "folio":
        block(0, 0, w, 156, 5, paper, alpha)
        block(0, 0, 7, 156, 2, accent, z=2)
        block(w-110, 24, 2, 108, 1, ink, "99", 2)
        label(33, 40, tag, 31, accent, w-170)
        label(30, 101, title, 70, ink, w-165, .22)
        label(w-55, 80, num, 54, ink, 88, center=True)
    elif look == "broadcast":
        block(0, 0, w, 156, 13, paper, alpha)
        block(24, 19, 66, 40, 7, accent, z=2)
        label(57, 40, num, 32, paper, 54, center=True)
        label(108, 40, tag, 32, accent, w-144)
        label(25, 103, title, 68, ink, w-50, .23)
        layer(3, 14, 151, rf"\an7\p1\1c{accent}\fscx1\t(0,{int((b-a)*1000)},\fscx100)",
              f"m 0 0 l {w-28} 0 {w-28} 4 0 4")
    else:
        block(0, 0, w, 156, 36, paper, alpha)
        block(17, 17, 122, 122, 30, accent, "D0", 2)
        for i in range(5):
            h = (23, 50, 74, 43, 29)[i]
            block(43+i*15, 78-h//2, 9, h, 4, secondary if i in (0,4) else accent, z=3)
        label(165, 45, tag, 32, accent, w-198)
        label(164, 101, title, 68, ink, w-196, .26)
