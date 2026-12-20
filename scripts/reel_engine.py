"""
reel_engine - storyboard JSON + an assets folder -> a directed 1080x1920 reel.

The engine owns the craft: type system, beat structure, staging, transitions.
The storyboard owns the decisions: what the reel says, which pieces appear,
where each piece sits, how long each beat lasts.

Nothing here is specific to one client. See references/storyboard-schema.md.
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

try:
    from PIL import features
    HAS_RAQM = features.check("raqm")
except Exception:
    HAS_RAQM = False


def hexc(s, a=255):
    s = s.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def prog(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_io(t):
    return 3 * t * t - 2 * t * t * t


def cover(img, size):
    tw, th = size
    sw, sh = img.size
    s = max(tw / sw, th / sh)
    img = img.resize((max(1, int(sw * s + 0.5)), max(1, int(sh * s + 0.5))), Image.LANCZOS)
    x = (img.width - tw) // 2
    y = (img.height - th) // 2
    return img.crop((x, y, x + tw, y + th))


def rounded(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=r, fill=255)
    out = img.copy()
    out.putalpha(Image.composite(img.getchannel("A"), Image.new("L", img.size, 0), m))
    return out


def shadowed(img, blur=28, op=120, off=(0, 18)):
    pad = blur * 2 + abs(off[0]) + abs(off[1])
    canvas = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255))
    sh.putalpha(Image.composite(Image.new("L", img.size, op), Image.new("L", img.size, 0), img.getchannel("A")))
    canvas.paste(sh, (pad + off[0], pad + off[1]), sh)
    canvas = canvas.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(img, (pad, pad))
    return canvas


def with_alpha(img, a):
    if a >= 0.999:
        return img
    out = img.copy()
    out.putalpha(out.getchannel("A").point(lambda v: int(v * clamp(a))))
    return out


def reveal(img, p, direction="rtl"):
    if p >= 0.999:
        return img
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    if direction == "rtl":
        d.rectangle([w * (1 - p), 0, w, h], fill=255)
    else:
        d.rectangle([0, 0, w * p, h], fill=255)
    out = img.copy()
    out.putalpha(Image.composite(img.getchannel("A"), Image.new("L", (w, h), 0), m))
    return out


def vignette_mask(w, h, strength=0.5, inner=0.42, outer=1.2, cx=0.5, cy=0.5):
    yy, xx = np.mgrid[0:h, 0:w]
    dx = (xx / w - cx) / 0.75
    dy = (yy / h - cy) / 0.75
    r = np.sqrt(dx * dx + dy * dy)
    f = np.clip((r - inner) / (outer - inner), 0, 1)
    v = 1 - strength * (f ** 1.6)
    return Image.fromarray((np.stack([v, v, v], -1) * 255).astype(np.uint8), "RGB")


def bg_gradient(w, h, top, bottom):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return g.resize((w, h))


class Reel:
    def __init__(self, storyboard, root, assets_root=None):
        if not HAS_RAQM:
            raise SystemExit(
                "This engine needs Pillow built with libraqm for Arabic shaping.\n"
                "Fix: python -m pip install --upgrade --force-reinstall pillow"
            )
        self.sb = storyboard
        self.root = root
        self.assets_root = assets_root or root
        self.W, self.H = storyboard["meta"]["size"]
        self.fps = storyboard["meta"].get("fps", 30)
        self.dur = storyboard["meta"]["duration"]
        pal = storyboard["palette"]
        self.ink = hexc(pal["ink"])
        self.cream = hexc(pal["cream"])
        self.gold = hexc(pal["gold"])
        self.gold_l = hexc(pal.get("gold_light", pal["gold"]))
        self._fonts = {}
        self._cache = {}
        self._keylight = None
        self._build()

    # ---------------------------------------------------------------- type
    def font(self, family, size):
        key = (family, size)
        if key not in self._fonts:
            path = os.path.join(self.root, "fonts", {"display": "Almarai-ExtraBold.ttf",
                                                     "body": "Cairo.ttf",
                                                     "latin": "Inter.ttf"}[family])
            f = ImageFont.truetype(path, size)
            if family == "body":
                try:
                    f.set_variation_by_axes([0, 600])
                except Exception:
                    pass
            self._fonts[key] = f
        return self._fonts[key]

    def text(self, s, family, size, color, direction="rtl", pad=12):
        f = self.font(family, size)
        tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        kw = {"font": f}
        if direction:
            kw["direction"] = direction
        bbox = tmp.textbbox((0, 0), s, **kw)
        w = max(1, bbox[2] - bbox[0])
        h = max(1, bbox[3] - bbox[1])
        img = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        kw["fill"] = color
        ImageDraw.Draw(img).text((pad - bbox[0], pad - bbox[1]), s, **kw)
        return img

    def dot(self, d=9):
        key = ("dot", d)
        if key not in self._cache:
            im = Image.new("RGBA", (d * 4, d * 4), (0, 0, 0, 0))
            ImageDraw.Draw(im).ellipse([d, d, 3 * d, 3 * d], fill=self.gold)
            self._cache[key] = im.filter(ImageFilter.GaussianBlur(0.6))
        return self._cache[key]

    def paste(self, base, img, xy, anchor="mm", alpha=1.0):
        img = with_alpha(img, alpha)
        if anchor == "mm":
            xy = (int(xy[0] - img.width / 2), int(xy[1] - img.height / 2))
        elif anchor == "lt":
            xy = (int(xy[0]), int(xy[1]))
        elif anchor == "rt":
            xy = (int(xy[0] - img.width), int(xy[1]))
        elif anchor == "rm":
            xy = (int(xy[0] - img.width), int(xy[1] - img.height / 2))
        base.alpha_composite(img, xy)

    def load(self, rel):
        p = rel if os.path.isabs(rel) else os.path.join(self.assets_root, rel)
        if not os.path.exists(p):
            raise SystemExit("missing asset: %s" % p)
        return Image.open(p).convert("RGB")

    # ---------------------------------------------------------------- build
    def _build(self):
        W, H = self.W, self.H
        self.bg = bg_gradient(W, H, (14, 14, 16), (6, 6, 7)).convert("RGBA")
        self.cream_bg = Image.new("RGBA", (W, H), self.cream)
        self.vig = vignette_mask(W, H, 0.5, 0.42, 1.2)
        rng = np.random.default_rng(7)
        self.grain = []
        for _ in range(8):
            n = np.clip(rng.normal(0, 1, (H, W)).astype(np.float32) * 26 + 128, 0, 255).astype(np.uint8)
            g = Image.fromarray(n, "L").convert("RGBA")
            g.putalpha(16)
            self.grain.append(g)
        if self.sb.get("shots"):
            self.stages, self.portrait_card, self.turn_img = [], None, None
            return
        p = self.sb["portrait"]
        img = self.load(p["image"]).convert("RGB")
        self.portrait_card = shadowed(rounded(self._grade_portrait(img, p.get("card", [820, 1025])), 4),
                                      blur=40, op=170, off=(0, 24))
        if self.sb.get("turn", {}).get("image"):
            tb = self.sb["turn"]
            src = self.load(tb["image"])
            z = float(tb.get("zoom", 1.0))
            fx, fy = tb.get("focus", [0.5, 0.5])
            if z > 1.0:
                cw, chh = int(src.width / z), int(src.height / z)
                x0 = int(min(max(fx * src.width - cw / 2, 0), src.width - cw))
                y0 = int(min(max(fy * src.height - chh / 2, 0), src.height - chh))
                src = src.crop((x0, y0, x0 + cw, y0 + chh))
            tim = cover(src, (W, H)).convert("RGB")
            arr = np.asarray(tim).astype(np.float32) / 255 * 0.92
            tim = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
            grad = Image.new("L", (1, H))
            for y in range(H):
                t = y / (H - 1)
                grad.putpixel((0, y), int(255 * min(1, max(0, (t - 0.12) / 0.88) ** 1.7) * 0.93))
            self.turn_img = Image.composite(Image.new("RGB", (W, H), (4, 4, 5)), tim,
                                            grad.resize((W, H))).convert("RGBA")
        self.stages = [self._stage(s) for s in self.sb["sections"]]

    def _grade_portrait(self, img, card_size):
        w0, h0 = img.size
        a = np.asarray(img).astype(np.float32) / 255
        L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
        L2 = np.clip((L - 0.06) / 0.94, 0, 1) ** 1.55
        ratio = np.clip((L2 + 1e-6) / (L + 1e-6), 0, 3)
        out = a * ratio[..., None]
        lum = out.mean(axis=2, keepdims=True)
        out = out * 0.85 + lum * 0.15
        out = out + np.array([0.05, 0.022, -0.02]) * out[..., 2:3]
        yy, xx = np.mgrid[0:h0, 0:w0]
        ex = (xx / w0 - 0.5) / 0.36
        ey = (yy / h0 - 0.52) / 0.52
        m = np.clip((1.22 - np.sqrt(ex * ex + ey * ey)) / 0.42, 0, 1)
        out = out * (0.10 + 0.90 * m)[..., None]
        ex2 = (xx / w0 - 0.5) / 0.34
        ey2 = (yy / h0 - 0.30) / 0.34
        rad = 0.45 + 0.55 * np.clip(np.sqrt(ex2 * ex2 + ey2 * ey2), 0, 1) ** 0.8
        out = out * rad[..., None]
        mimg = Image.fromarray((m * 255).astype(np.uint8), "L")
        band = np.clip(m - np.asarray(mimg.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255, 0, 1)
        out = out + np.array([0.85, 0.62, 0.24]) * band[..., None] * 0.75
        img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
        img = Image.composite(img, Image.new("RGB", img.size, (6, 6, 7)),
                              vignette_mask(img.width, img.height, 0.55, 0.35, 1.05, 0.5, 0.45).convert("L"))
        return img.resize(tuple(card_size), Image.LANCZOS).convert("RGBA")

    def _element(self, el):
        kind = el.get("type", "plain")
        img = self.load(el["image"])
        if kind == "browser":
            w = int(el.get("w", 700))
            chrome = int(el.get("chrome", 44))
            ch = int(w * img.height / img.width)
            card = Image.new("RGBA", (w, ch + chrome), (0, 0, 0, 0))
            card.paste(Image.new("RGBA", (w, chrome), (23, 23, 25, 255)), (0, 0))
            card.paste(img.resize((w, ch), Image.LANCZOS).convert("RGBA"), (0, chrome))
            d = ImageDraw.Draw(card)
            for i, c in enumerate([(70, 70, 74, 255), (70, 70, 74, 255), self.gold]):
                cx = 24 + i * 20
                d.ellipse([cx - 4, chrome // 2 - 4, cx + 4, chrome // 2 + 4], fill=c)
            d.line([0, chrome, w, chrome], fill=self.gold[:3] + (70,), width=1)
            d.rectangle([0, 0, w - 1, ch + chrome - 1], outline=self.gold_l[:3] + (80,), width=1)
            out = rounded(card, int(el.get("radius", 20)))
        elif kind == "phone":
            w = int(el.get("w", 300))
            bezel = int(el.get("bezel", 11))
            sw = w - 2 * bezel
            sh = int(sw * 19.5 / 9)
            card = Image.new("RGBA", (w, sh + 2 * bezel), (10, 10, 11, 255))
            card.paste(cover(img, (sw, sh)).convert("RGBA"), (bezel, bezel))
            ImageDraw.Draw(card).rectangle([0, 0, w - 1, sh + 2 * bezel - 1],
                                           outline=self.gold_l[:3] + (110,), width=1)
            out = rounded(card, int(el.get("radius", 46)))
        elif kind == "sheet":
            h = int(el.get("h", 900))
            w = int(h * img.width / img.height)
            out = img.resize((w, h), Image.LANCZOS).convert("RGBA")
            ImageDraw.Draw(out).rectangle([0, 0, w - 1, h - 1], outline=self.gold_l[:3] + (90,), width=1)
        elif kind == "frame":
            w = int(el.get("w", 300))
            h = int(el.get("h", int(w * 16 / 9)))
            out = rounded(cover(img, (w, h)).convert("RGBA"), int(el.get("radius", 6)))
        else:
            w = int(el.get("w", 600))
            h = int(el.get("h", int(w * img.height / img.width)))
            out = img.resize((w, h), Image.LANCZOS).convert("RGBA")
        if el.get("rot"):
            out = out.rotate(float(el["rot"]), resample=Image.BICUBIC, expand=True)
        if el.get("shadow", True):
            out = shadowed(out, blur=int(el.get("blur", 28)), op=int(el.get("shadow_opacity", 130)),
                           off=tuple(el.get("shadow_offset", (0, 18))))
        return out

    def _stage(self, sec):
        c = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        for el in sec.get("elements", []):
            im = self._element(el)
            self.paste(c, im, (el.get("x", self.W // 2), el.get("y", self.H // 2)), "mm")
        return c

    # ---------------------------------------------------------------- beats
    def beat_opening(self, t, img):
        b = self.sb["opening"]
        img.alpha_composite(self.bg)
        t0 = b.get("start", 0.0)
        t1 = b.get("end", 3.0)
        p = prog(t, t0 + 0.2, t0 + 0.75)
        if p > 0:
            w = int(b.get("rule_width", 520) * ease_out(p))
            a = 1 - prog(t, t1 - 0.45, t1 - 0.05)
            if w > 2 and a > 0:
                self.paste(img, Image.new("RGBA", (w, 2), self.gold[:3] + (int(220 * a),)),
                           (self.W // 2, int(b.get("rule_y", 880))), "mm")
        lines = b["lines"]
        span = (t1 - t0 - 0.4) / len(lines)
        for i, line in enumerate(lines):
            a0 = t0 + 0.7 + i * span
            a1 = a0 + 0.28
            out0 = a1 + span * 0.55
            alpha = prog(t, a0, a1) * (1 - prog(t, out0, out0 + 0.26))
            if alpha > 0:
                ti = self.text(line, "body", int(b.get("size", 78)), self.cream)
                self.paste(img, with_alpha(ti, alpha),
                           (self.W // 2, int(b.get("text_y", 990)) - 14 * ease_out(prog(t, a0, a1))), "mm")
        return img

    def beat_manifesto(self, t, img):
        b = self.sb["manifesto"]
        img.alpha_composite(self.cream_bg)
        words = b["words"]
        start = b.get("start", 3.0)
        end = b.get("end", 7.0)
        step = (end - start - (0.9 if b.get("line") else 0.2)) / len(words)
        ys = b.get("ys") or [int(b.get("y0", 600)) + i * int(b.get("gap", 250)) for i in range(len(words))]
        size = int(b.get("size", 225))
        x = int(b.get("x", 984))
        for i, wd in enumerate(words):
            t0 = start + 0.05 + i * step
            if t < t0 - 0.05:
                continue
            alpha = 1.0 if (i + 1 == len(words) or t < start + 0.05 + (i + 1) * step) else float(b.get("dim", 0.18))
            ti = reveal(self.text(wd, "display", size, self.ink), ease_out(prog(t, t0, t0 + 0.5)))
            self.paste(img, with_alpha(ti, alpha), (x, ys[i]), "rm")
        if b.get("line"):
            lt = end - 0.95
            a = prog(t, lt, lt + 0.3)
            if a > 0:
                self.paste(img, with_alpha(self.dot(), a), (x, ys[-1] + 230 - 10 * ease_out(a)), "rm")
                sm = self.text(b["line"], "body", int(b.get("line_size", 56)), self.ink)
                self.paste(img, with_alpha(sm, a), (x, ys[-1] + 310 - 10 * ease_out(a)), "rm")
        return img

    def beat_portrait(self, t, img):
        b = self.sb["portrait"]
        t0 = b.get("start", 7.0)
        img.alpha_composite(self.bg)
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        r = np.sqrt((xx / self.W - 0.5) ** 2 + (yy / self.H - 0.36) ** 2) / 0.7
        al = np.clip((0.75 - r) / 0.75, 0, 1) ** 2 * 46
        glow = np.zeros((self.H, self.W, 4), dtype=np.uint8)
        glow[..., 0], glow[..., 1], glow[..., 2] = self.gold[0], self.gold[1], self.gold[2]
        glow[..., 3] = al.astype(np.uint8)
        img.alpha_composite(Image.fromarray(glow, "RGBA"))
        p = prog(t, t0, t0 + 0.45)
        cy = int(b.get("y", 760))
        if p > 0:
            self.paste(img, self.portrait_card, (self.W // 2, cy), "mm", ease_out(p))
        ny = int(b.get("name_y", 1450))
        nm = self.text(b["name"], "display", int(b.get("name_size", 96)), self.cream)
        pt = prog(t, t0 + 0.5, t0 + 1.3)
        if pt > 0:
            self.paste(img, reveal(nm, ease_io(pt)), (self.W // 2, ny), "mm")
            if pt < 1 or (t * 2) % 1 < 0.5:
                x0 = self.W // 2 - nm.width / 2 + nm.width * (1 - ease_io(pt))
                self.paste(img, Image.new("RGBA", (7, 84), self.gold[:3] + (235,)), (x0, ny), "mm")
        a = prog(t, t0 + 1.42, t0 + 1.78)
        if a > 0 and b.get("role"):
            self.paste(img, with_alpha(self.text(b["role"], "body", int(b.get("role_size", 48)), self.gold_l),
                                       a), (self.W // 2, ny + 100), "mm")
        a2 = prog(t, t0 + 1.95, t0 + 2.35)
        if a2 > 0 and b.get("caps"):
            cap = self.text(b["caps"], "latin", int(b.get("caps_size", 23)), self.cream, direction="ltr")
            self.paste(img, with_alpha(cap, 0.62 * a2), (self.W // 2, ny + 180), "mm")
        return img

    def beat_section(self, t, i, img):
        sec = self.sb["sections"][i]
        light = sec.get("ground", "dark") == "cream"
        img.alpha_composite(self.cream_bg if light else self.bg)
        ink = self.ink if light else self.cream
        gold = hexc(sec.get("gold_on_cream", "#96741e")) if light else self.gold
        tt = t - sec["start"]
        nimg = self.text(sec["n"], "latin", int(sec.get("n_size", 150)), gold, direction="ltr")
        self.paste(img, with_alpha(nimg, ease_out(prog(tt, 0, 0.30))), (96, 110), "lt")
        size = int(sec.get("ar_size", 74))
        while size > 40 and self.text(sec["ar"], "display", size, ink).width > 720:
            size -= 4
        an = reveal(self.text(sec["ar"], "display", size, ink), ease_out(prog(tt, 0.06, 0.46)))
        self.paste(img, an, (984, 140), "rt")
        if sec.get("en"):
            eni = self.text(sec["en"], "latin", int(sec.get("en_size", 22)), gold, direction="ltr")
            self.paste(img, with_alpha(eni, ease_out(prog(tt, 0.18, 0.52))), (984, 140 + an.height + 4), "rt")
        la = int(70 * prog(tt, 0.10, 0.45))
        if la > 0:
            ImageDraw.Draw(img).line([96, 368, 984, 368], fill=gold[:3] + (la,), width=1)
        ps = prog(tt, 0.10, 0.55)
        if ps > 0:
            st = self.stages[i]
            s = float(sec.get("zoom", 1.25)) * (1.0 + 0.018 * clamp((tt - 0.5) / 2.5))
            im = st.resize((int(self.W * s), int(self.H * s)), Image.LANCZOS)
            ox = (im.width - self.W) // 2
            oy = (im.height - self.H) // 2 - int(sec.get("shift", 140))
            im = im.crop((ox, oy, ox + self.W, oy + self.H))
            self.paste(img, with_alpha(im, ease_out(ps)), (0, int(50 * (1 - ease_out(ps)))), "lt")
        return img

    def beat_turn(self, t, img):
        b = self.sb["turn"]
        t0, t1 = b["start"], b["end"]
        s = 1.06 - 0.06 * ease_out(prog(t, t0, t1))
        im = self.turn_img.resize((int(self.W * s), int(self.H * s)), Image.LANCZOS)
        ox = (im.width - self.W) // 2
        oy = (im.height - self.H) // 2
        img.alpha_composite(im.crop((ox, oy, ox + self.W, oy + self.H)))
        ys = b.get("ys") or [1500, 1620]
        size = int(b.get("size", 88))
        for i, line in enumerate(b["lines"]):
            a = prog(t, t0 + 0.22 + i * 0.33, t0 + 0.55 + i * 0.33)
            ti = self.text(line, "display", size, self.cream)
            self.paste(img, with_alpha(ti, ease_out(a)), (self.W // 2, ys[i] - 16 * ease_out(a)), "mm")
        ad = prog(t, t0 + 0.85, t0 + 1.15)
        self.paste(img, with_alpha(self.dot(), ad), (self.W // 2, int(b.get("dot_y", 1420))), "mm")
        return img

    def beat_card(self, t, img):
        b = self.sb["card"]
        t0, t1 = b["start"], b["end"]
        img.alpha_composite(self.bg)
        a = prog(t, t0, t0 + 0.40)
        if a > 0:
            fr = Image.new("RGBA", (self.W - 128, self.H - 128), (0, 0, 0, 0))
            ImageDraw.Draw(fr).rectangle([0, 0, fr.width - 1, fr.height - 1],
                                         outline=self.gold[:3] + (int(70 * ease_out(a)),), width=1)
            self.paste(img, fr, (64, 64), "lt")
        self.paste(img, with_alpha(self.dot(), prog(t, t0 + 0.15, t0 + 0.5)), (self.W // 2, 620), "mm")
        an = self.text(b["name"], "display", int(b.get("name_size", 100)), self.cream)
        self.paste(img, with_alpha(an, ease_out(prog(t, t0 + 0.25, t0 + 0.65))), (self.W // 2, 760), "mm")
        la = prog(t, t0 + 0.45, t0 + 0.75)
        if la > 0:
            ImageDraw.Draw(img).line([440, 860, 640, 860], fill=self.gold[:3] + (int(200 * la),), width=1)
        if b.get("role"):
            self.paste(img, with_alpha(self.text(b["role"], "body", int(b.get("role_size", 44)), self.gold_l),
                                       prog(t, t0 + 0.55, t0 + 0.9)), (self.W // 2, 920), "mm")
        y = int(b.get("numbers_y", 1090))
        for i, line in enumerate(b.get("lines", [])):
            ti = self.text(line, "latin", int(b.get("number_size", 58)), self.cream, direction="ltr")
            self.paste(img, with_alpha(ti, prog(t, t0 + 0.70 + i * 0.15, t0 + 1.05 + i * 0.15)),
                       (self.W // 2, y + i * 90), "mm")
        fo = prog(t, t1 - 1.1, t1)
        if fo > 0:
            img.alpha_composite(Image.new("RGBA", (self.W, self.H), (0, 0, 0, int(255 * fo))))
        return img


    # ---------------------------------------------------------------- held shots
    def _shot_stage(self, shot):
        key = ("shot", id(shot))
        if key in self._cache:
            return self._cache[key]
        c = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        kind = shot.get("treatment", "sheet")
        if kind == "full":
            src = self.load(shot["image"])
            if shot.get("grade") == "portrait":
                src = self._grade_full(src)
            f = shot.get("focus", [0.5, 0.5])
            sc = max(self.W / src.width, self.H / src.height)
            sw, shh = int(src.width * sc + .5), int(src.height * sc + .5)
            src = src.resize((sw, shh), Image.LANCZOS)
            x0 = int(min(max(f[0] * sw - self.W / 2, 0), sw - self.W))
            y0 = int(min(max(f[1] * shh - self.H / 2, 0), shh - self.H))
            im = src.crop((x0, y0, x0 + self.W, y0 + self.H)).convert("RGBA")
            g = Image.new("L", (1, self.H))
            for y in range(self.H):
                tt = y / (self.H - 1)
                g.putpixel((0, y), int(255 * min(1, max(0, (tt - 0.55) / 0.45) ** 1.7) * 0.42))
            im = Image.composite(im, Image.new("RGBA", im.size, (5, 5, 6, 255)), g.resize((self.W, self.H)))
            self._cache[key] = im
            return im
        el = {"type": kind, "image": shot["image"]}
        for k in ("w", "h", "rot", "radius", "chrome", "bezel"):
            if k in shot:
                el[k] = shot[k]
        if kind in ("sheet", "plain") and "h" not in el and "w" not in el:
            el["h"] = int(shot.get("h", 1120))
        if kind in ("browser", "phone", "frame") and "w" not in el:
            el["w"] = int(shot.get("w", 820))
        el["shadow"] = True
        el["blur"] = int(shot.get("blur", 44))
        el["shadow_opacity"] = int(shot.get("shadow_opacity", 170))
        el["shadow_offset"] = (0, 26)
        im = self._element(el)
        # nothing may bleed off the frame: clamp to 86% of the width, keep aspect
        mx = int(self.W * 0.86)
        if im.width > mx:
            im = im.resize((mx, int(im.height * mx / im.width)), Image.LANCZOS)
        mh = int(self.H * 0.82)
        if im.height > mh:
            im = im.resize((int(im.width * mh / im.height), mh), Image.LANCZOS)
        self.paste(c, im, (shot.get("x", self.W // 2), shot.get("y", 960)), "mm")
        self._cache[key] = c
        return c

    def _grade_full(self, img):
        # one lighting decision: lift the print, warm it a touch, vignette from the same key
        a = np.asarray(img.convert("RGB")).astype(np.float32) / 255
        a = np.clip((np.clip(a, 0, 1) ** 0.72) * 1.55, 0, 1)
        a = a + np.array([0.030, 0.014, -0.012]) * a[..., 2:3]
        out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        return Image.composite(out, Image.new("RGB", out.size, (10, 9, 8)),
                               vignette_mask(out.width, out.height, 0.45, 0.48, 1.35, 0.5, 0.44).convert("L"))

    def beat_shot(self, t, i, img):
        shot = self.sb["shots"][i]
        cream = shot.get("ground", "dark") == "cream"
        img.alpha_composite(self.cream_bg if cream else self.bg)
        # one lighting decision for the whole film: warm key from the top right, gold rim
        if not cream:
            if self._keylight is None:
                yy, xx = np.mgrid[0:self.H, 0:self.W]
                r = np.sqrt(((xx / self.W - 0.72) * 1.15) ** 2 + ((yy / self.H - 0.18) * 1.0) ** 2)
                key = np.clip((1.0 - r) / 1.0, 0, 1) ** 2 * 34
                glow = np.zeros((self.H, self.W, 4), dtype=np.uint8)
                glow[..., 0], glow[..., 1], glow[..., 2] = self.gold[0], self.gold[1], self.gold[2]
                glow[..., 3] = key.astype(np.uint8)
                self._keylight = Image.fromarray(glow, "RGBA")
            img.alpha_composite(self._keylight)
        span = shot["end"] - shot["start"]
        # a hold is a hold: the frame does not move. Only the entrance settles.
        im = self._shot_stage(shot)
        # entrance: a 0.35s settle from black, never a slide
        a = prog(t, shot["start"], shot["start"] + min(0.35, span * 0.25))
        self.paste(img, with_alpha(im, ease_out(a)), (0, 0), "lt")
        if shot.get("text"):
            tp = shot.get("text_pos", "bl")
            alpha = prog(t, shot["start"] + span * 0.18, shot["start"] + span * 0.45)
            if alpha > 0:
                ti = self.text(shot["text"], "display", int(shot.get("text_size", 40)),
                               self.ink if cream else self.cream)
                pos = {"bl": (96, self.H - 150), "br": (self.W - 96, self.H - 150),
                       "tl": (96, 150), "tr": (self.W - 96, 150)}[tp]
                anchor = "lt" if tp[1] == "l" else "rt"
                if tp[1] == "r":
                    pos = (pos[0], pos[1] - ti.height)
                self.paste(img, with_alpha(ti, alpha), pos, anchor)
        return img

    # ---------------------------------------------------------------- frame
    def frame(self, t):
        img = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 255))
        sb = self.sb
        if sb.get("shots"):
            for i, shot in enumerate(sb["shots"]):
                if shot["start"] <= t < shot["end"]:
                    self.beat_shot(t, i, img)
                    if shot.get("ground", "dark") != "cream":
                        img.alpha_composite(self.grain[int(t * self.fps) % 8])
                        img = Image.composite(img, Image.new("RGBA", (self.W, self.H), (0, 0, 0, 255)),
                                              self.vig.convert("L"))
                    return img.convert("RGB")
            return img.convert("RGB")
        if t < sb["opening"]["end"]:
            self.beat_opening(t, img)
        elif t < sb["manifesto"]["end"]:
            self.beat_manifesto(t, img)
        elif t < sb["portrait"]["end"]:
            self.beat_portrait(t, img)
        elif t < sb["turn"]["start"]:
            for i, sec in enumerate(sb["sections"]):
                if sec["start"] <= t < sec["end"]:
                    self.beat_section(t, i, img)
                    break
        elif t < sb["turn"]["end"]:
            self.beat_turn(t, img)
        else:
            self.beat_card(t, img)
        dark = (t < sb["opening"]["end"]) or (sb["portrait"]["start"] <= t < sb["portrait"]["end"]) \
            or (t >= sb["turn"]["start"]) \
            or any(sec["start"] <= t < sec["end"] and sec.get("ground", "dark") != "cream" for sec in sb["sections"])
        if dark:
            img.alpha_composite(self.grain[int(t * self.fps) % 8])
        if t < sb["opening"]["end"] or (sb["portrait"]["start"] <= t < sb["portrait"]["end"]) or t >= sb["turn"]["start"]:
            img = Image.composite(img, Image.new("RGBA", (self.W, self.H), (0, 0, 0, 255)), self.vig.convert("L"))
        return img.convert("RGB")
