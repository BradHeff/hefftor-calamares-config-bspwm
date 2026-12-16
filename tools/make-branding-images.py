#!/usr/bin/env python3
"""Render the HefftorLinux Calamares branding images.

Writes into branding/hefftorlinux of both calamares-basic and calamares-expert:
  welcome.png          product image on the Welcome page
  chooser/<id>.png     preview cards for the packagechooser pages
and, for each other edition in EDITIONS:
  editions/<name>/welcome.png   the Welcome image with that desktop's name

Needs Pillow. Fonts come from branding/hefftorlinux/fonts (Lato, OFL).
Run from the repository root:  python3 tools/make-branding-images.py
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "calamares-expert", "branding", "hefftorlinux")
TARGETS = [os.path.join(ROOT, d, "branding", "hefftorlinux")
           for d in ("calamares-expert", "calamares-basic")]

BG = (28, 29, 36)
SURFACE = (36, 38, 47)
TEXT = (230, 232, 255)
MUTED = (154, 161, 185)
ACCENT = (143, 150, 242)
GRAD = [(255, 59, 78), (196, 63, 201), (122, 124, 255)]  # sampled from logo.png


def font(weight, size):
    name = {"bold": "Lato-Bold.ttf", "regular": "Lato-Regular.ttf"}[weight]
    return ImageFont.truetype(os.path.join(SRC, "fonts", name), size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(w, h, stops, horizontal=True):
    img = Image.new("RGB", (w, h))
    px = img.load()
    n = w if horizontal else h
    for i in range(n):
        t = i / max(1, n - 1)
        seg = min(int(t * (len(stops) - 1)), len(stops) - 2)
        lt = t * (len(stops) - 1) - seg
        c = lerp(stops[seg], stops[seg + 1], lt)
        if horizontal:
            for y in range(h):
                px[i, y] = c
        else:
            for x in range(w):
                px[x, i] = c
    return img


def rounded_mask(w, h, r, scale=4):
    m = Image.new("L", (w * scale, h * scale), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * scale - 1, h * scale - 1), r * scale, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def welcome(desktop="bspwm"):
    w, h = 960, 420
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    logo = Image.open(os.path.join(SRC, "logo.png")).convert("RGBA").resize((220, 220), Image.LANCZOS)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((w // 2 - 150, 10, w // 2 + 150, 250), fill=(143, 100, 242, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    img.alpha_composite(logo, (w // 2 - 110, 20))
    d = ImageDraw.Draw(img)
    f = font("bold", 64)
    a, b = "Hefftor", "Linux"
    wa = d.textlength(a, font=f)
    wb = d.textlength(b, font=f)
    x = (w - wa - wb) / 2
    d.text((x, 262), a, font=f, fill=TEXT)
    # gradient-filled "Linux"
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((x + wa, 262), b, font=f, fill=255)
    grad = gradient(w, h, GRAD).convert("RGBA")
    img.paste(grad, (0, 0), mask)
    t = f"Arch based  •  {desktop}  •  made to be yours"
    f2 = font("regular", 24)
    d.text(((w - d.textlength(t, font=f2)) / 2, 352), t, font=f2, fill=MUTED)
    return img


def card(title, subtitle, tag):
    w, h = 640, 360
    base = gradient(w, h, [lerp(BG, GRAD[0], .35), lerp(BG, GRAD[1], .30), lerp(BG, GRAD[2], .40)])
    base = base.convert("RGBA")
    shade = gradient(w, h, [(0, 0, 0), BG], horizontal=False).convert("RGBA")
    shade.putalpha(150)
    base.alpha_composite(shade)
    logo = Image.open(os.path.join(SRC, "logo.png")).convert("RGBA").resize((300, 300), Image.LANCZOS)
    logo.putalpha(logo.getchannel("A").point(lambda v: v * 0.10))
    base.alpha_composite(logo, (w - 260, h - 250))
    d = ImageDraw.Draw(base)
    ft = font("regular", 18)
    tw = d.textlength(tag.upper(), font=ft)
    d.rounded_rectangle((40, 40, 40 + tw + 28, 74), 17, fill=(*ACCENT, 60), outline=(*ACCENT, 200))
    d.text((54, 45), tag.upper(), font=ft, fill=TEXT)
    size = 56
    while d.textlength(title, font=font("bold", size)) > w - 80 and size > 30:
        size -= 2
    d.text((40, 150), title, font=font("bold", size), fill=TEXT)
    d.text((42, 150 + size + 18), subtitle, font=font("regular", 22), fill=(205, 210, 235))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(base, (0, 0), rounded_mask(w, h, 22))
    return out


CARDS = {
    # kernel chooser
    "kernel-linux": ("Linux", "Latest stable kernel from Arch", "Kernel"),
    "kernel-lts": ("Linux LTS", "Long term support, fewer surprises", "Kernel"),
    "kernel-zen": ("Linux Zen", "Tuned for desktops and gaming", "Kernel"),
    "kernel-hardened": ("Linux Hardened", "Security focused kernel", "Kernel"),
    # graphics chooser
    "gpu-mesa": ("Open source drivers", "Mesa for AMD, Intel and older NVIDIA", "Graphics"),
    "gpu-nvidia": ("NVIDIA", "Open kernel modules, GTX 16 / RTX 20 and newer", "Graphics"),
    # browser chooser
    "browser-none": ("Extra browsers", "Firefox is included. Add more if you like", "Browser"),
    "browser-chromium": ("Chromium", "The open source base of Chrome", "Browser"),
    "browser-vivaldi": ("Vivaldi", "Packed with power user features", "Browser"),
    "browser-falkon": ("Falkon", "Lightweight Qt browser", "Browser"),
    "browser-qutebrowser": ("qutebrowser", "Keyboard driven, Vim style", "Browser"),
    # office chooser
    "office-none": ("No office suite", "You can add one later with pacman", "Office"),
    "office-fresh": ("LibreOffice Fresh", "Newest features, monthly updates", "Office"),
    "office-still": ("LibreOffice Still", "Older branch, more conservative", "Office"),
    "office-light": ("AbiWord + Gnumeric", "Small and quick documents and sheets", "Office"),
}


# Other editions built from this config (see tools/make-edition.py):
# folder name in editions/ -> desktop name on the Welcome image
EDITIONS = {"xfce": "XFCE", "gnome": "GNOME", "plasma": "Plasma", "plasma-tiling": "Plasma Tiling", "herbstluftwm": "herbstluftwm", "hyprland": "Hyprland"}


def main():
    if not os.path.isdir(os.path.join(SRC, "fonts")):
        sys.exit("fonts/ missing in " + SRC)
    imgs = {"welcome.png": welcome()}
    for key, (t, s, tag) in CARDS.items():
        imgs[os.path.join("chooser", key + ".png")] = card(t, s, tag)
    for tgt in TARGETS:
        os.makedirs(os.path.join(tgt, "chooser"), exist_ok=True)
        for rel, im in imgs.items():
            im.save(os.path.join(tgt, rel), optimize=True)
    for name, desktop in EDITIONS.items():
        out = os.path.join(ROOT, "editions", name)
        os.makedirs(out, exist_ok=True)
        welcome(desktop).save(os.path.join(out, "welcome.png"), optimize=True)
    print("wrote", len(imgs), "images to", len(TARGETS), "branding folders and",
          len(EDITIONS), "edition welcome images")


if __name__ == "__main__":
    main()
