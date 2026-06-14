import math
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    import subprocess
    print("Installation de Pillow en cours...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
    from PIL import Image, ImageDraw, ImageFont


def _parse_color(hex_color: str, alpha_pct: int = 100) -> tuple:
    """Convertit '#RRGGBB' + opacité 0-100 en tuple RGBA (0-255)."""
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = h[0]*2 + h[1]*2 + h[2]*2
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    a = int(max(0, min(100, alpha_pct)) * 2.55)
    return (r, g, b, a)


def _alpha_fill(base: Image.Image, box, color_rgba: tuple) -> Image.Image:
    """Rempli un rectangle avec une couleur RGBA sur `base` (Image RGBA)."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rectangle(box, fill=color_rgba)
    return Image.alpha_composite(base, layer)


def _make_checkerboard(W: int, H: int, tile: int = 16) -> Image.Image:
    """Retourne une image RGBA avec un damier gris/blanc (fond 'transparent')."""
    light = (204, 204, 204, 255)
    dark  = (153, 153, 153, 255)
    img = Image.new("RGBA", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            px[x, y] = light if ((x // tile) + (y // tile)) % 2 == 0 else dark
    return img


class BoxModelRenderer:
    """Génère l'image PIL du box model à partir d'un objet état."""

    # ── Fonts ────────────────────────────────────────────────────────────────

    def get_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        candidates = (
            [
                "arialbd.ttf",
                r"C:\Windows\Fonts\arialbd.ttf",
                r"C:\Windows\Fonts\calibrib.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            ]
            if bold
            else [
                "arial.ttf",
                r"C:\Windows\Fonts\arial.ttf",
                r"C:\Windows\Fonts\calibri.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            ]
        )
        for path in candidates:
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()

    # ── Tirets ───────────────────────────────────────────────────────────────

    def dashed_line(self, draw, x1, y1, x2, y2, color, lw, dash, gap):
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 1:
            return
        ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
        pos, on = 0.0, True
        while pos < dist:
            end = min(pos + (dash if on else gap), dist)
            if on:
                p1 = (x1 + ux * pos, y1 + uy * pos)
                p2 = (x1 + ux * end, y1 + uy * end)
                draw.line([p1, p2], fill=color, width=lw)
            pos, on = end, not on

    def dashed_rect(self, draw, x1, y1, x2, y2, color, lw, dash, gap):
        x1, x2 = min(x1, x2), max(x1, x2)
        y1, y2 = min(y1, y2), max(y1, y2)
        self.dashed_line(draw, x1, y1, x2, y1, color, lw, dash, gap)  # haut
        self.dashed_line(draw, x2, y1, x2, y2, color, lw, dash, gap)  # droite
        self.dashed_line(draw, x2, y2, x1, y2, color, lw, dash, gap)  # bas
        self.dashed_line(draw, x1, y2, x1, y1, color, lw, dash, gap)  # gauche

    # ── Rendu principal ──────────────────────────────────────────────────────

    def render(self, state, W: int, H: int) -> Image.Image:
        """Construit et retourne l'image PIL complète du box model.

        `state` peut être n'importe quel objet ayant les attributs de BoxModelState.
        """
        # Fond : transparent (alpha=0) ou couleur pleine
        transparent = getattr(state, "bg_transparent", None)
        if transparent is not None and transparent.get():
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        else:
            bg = _parse_color(state.bg_color)[:3] + (255,)
            img = Image.new("RGBA", (W, H), bg)
        draw = ImageDraw.Draw(img)

        # Facteur d'échelle global (scale = 100 → ×1.0)
        sc = getattr(state, "scale", None)
        factor = (sc.get() / 100.0) if sc is not None else 1.0

        def s(v: int) -> int:
            """Applique le facteur d'échelle à une valeur entière."""
            return max(1, round(v * factor))

        # Récupération des valeurs (avec mise à l'échelle)
        cw = s(state.content_w.get())
        ch = s(state.content_h.get())
        mt, mr, mb, ml = (s(state.margin_t.get()),  s(state.margin_r.get()),
                          s(state.margin_b.get()),  s(state.margin_l.get()))
        bt, br, bb, bl = (s(state.border_t.get()),  s(state.border_r.get()),
                          s(state.border_b.get()),  s(state.border_l.get()))
        pt, pr, pb, pl = (s(state.padding_t.get()), s(state.padding_r.get()),
                          s(state.padding_b.get()), s(state.padding_l.get()))

        cx, cy = W // 2, H // 2

        # Coordonnées des 4 boîtes
        cx1, cy1 = cx - cw // 2, cy - ch // 2
        cx2, cy2 = cx1 + cw,     cy1 + ch

        px1, py1 = cx1 - pl, cy1 - pt
        px2, py2 = cx2 + pr, cy2 + pb

        bx1, by1 = px1 - bl, py1 - bt
        bx2, by2 = px2 + br, py2 + bb

        mx1, my1 = bx1 - ml, by1 - mt
        mx2, my2 = bx2 + mr, by2 + mb

        # ── Zones remplies avec alpha correct (de l'extérieur vers l'intérieur) ──
        def _alpha(attr: str) -> int:
            v = getattr(state, attr, None)
            return v.get() if v is not None else 100

        img = _alpha_fill(img, [mx1, my1, mx2, my2],
                          _parse_color(state.margin_color,  _alpha("margin_alpha")))
        img = _alpha_fill(img, [bx1, by1, bx2, by2],
                          _parse_color(state.border_color,  _alpha("border_alpha")))
        img = _alpha_fill(img, [px1, py1, px2, py2],
                          _parse_color(state.padding_color, _alpha("padding_alpha")))
        img = _alpha_fill(img, [cx1, cy1, cx2, cy2],
                          _parse_color(state.content_color, _alpha("content_alpha")))

        # ── Contours en tirets sur une couche séparée ──
        draw = ImageDraw.Draw(img)
        dc = state.dash_color
        dw = state.dash_width.get()
        dl = state.dash_len.get()
        dg = state.dash_gap.get()
        for rect in [
            (mx1, my1, mx2, my2),
            (bx1, by1, bx2, by2),
            (px1, py1, px2, py2),
            (cx1, cy1, cx2, cy2),
        ]:
            self.dashed_rect(draw, *rect, dc, dw, dl, dg)

        # Labels texte
        if state.show_values.get() or state.show_names.get():
            self._draw_labels(
                draw, state,
                cx, cy,
                cw, ch,
                mx1, my1, mx2, my2,
                bx1, by1, bx2, by2,
                px1, py1, px2, py2,
                cx1, cy1, cx2, cy2,
                mt, mr, mb, ml,
                bt, br, bb, bl,
                pt, pr, pb, pl,
            )

        # Convertir RGBA → RGB pour la compatibilité PNG/JPEG
        return img.convert("RGB")

    def _draw_labels(
        self, draw, state,
        cx, cy, cw, ch,
        mx1, my1, mx2, my2,
        bx1, by1, bx2, by2,
        px1, py1, px2, py2,
        cx1, cy1, cx2, cy2,
        mt, mr, mb, ml,
        bt, br, bb, bl,
        pt, pr, pb, pl,
    ):
        fs    = state.font_size.get()
        fnt   = self.get_font(fs)
        fnt_b = self.get_font(fs, bold=True)
        fnt_s = self.get_font(max(8, fs - 2))
        tc    = state.text_color

        def center_text(text, x, y, font=None):
            f = font or fnt
            bbox = draw.textbbox((0, 0), text, font=f)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.text((x - w // 2, y - h // 2), text, fill=tc, font=f)

        if state.show_values.get():
            # Margin
            tx = (mx1 + mx2) // 2
            ty = (my1 + my2) // 2
            center_text(str(mt), tx,            (my1 + by1) // 2)
            center_text(str(mb), tx,            (by2 + my2) // 2)
            center_text(str(ml), (mx1 + bx1) // 2, ty)
            center_text(str(mr), (bx2 + mx2) // 2, ty)

            # Border
            tx = (bx1 + bx2) // 2
            ty = (by1 + by2) // 2
            center_text(str(bt), tx,            (by1 + py1) // 2)
            center_text(str(bb), tx,            (py2 + by2) // 2)
            center_text(str(bl), (bx1 + px1) // 2, ty)
            center_text(str(br), (px2 + bx2) // 2, ty)

            # Padding
            tx = (px1 + px2) // 2
            ty = (py1 + py2) // 2
            center_text(str(pt), tx,            (py1 + cy1) // 2)
            center_text(str(pb), tx,            (cy2 + py2) // 2)
            center_text(str(pl), (px1 + cx1) // 2, ty)
            center_text(str(pr), (cx2 + px2) // 2, ty)

            # Dimensions du contenu
            center_text(f"{cw} × {ch}", cx, cy, font=fnt_b)

        if state.show_names.get():
            pad = 4
            for name, x, y in [
                ("margin",  mx1 + pad, my1 + pad),
                ("border",  bx1 + pad, by1 + pad),
                ("padding", px1 + pad, py1 + pad),
            ]:
                draw.text((x, y), name, fill=tc, font=fnt_s)
