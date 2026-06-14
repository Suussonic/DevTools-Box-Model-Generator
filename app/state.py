import tkinter as tk


class BoxModelState:
    """Contient toutes les variables éditables du box model."""

    def __init__(self):
        # ── Canvas ──────────────────────────────────────────────────────────
        self.canvas_w = tk.IntVar(value=1280)
        self.canvas_h = tk.IntVar(value=720)
        # Fond gris foncé style DevTools dark
        self.bg_color = "#242424"
        # Fond transparent (damier) — prévisualisation + export RGBA sans fond
        self.bg_transparent = tk.BooleanVar(value=False)
        # Facteur d'échelle global (100 = taille réelle, 50 = moitié, 200 = double)
        self.scale = tk.IntVar(value=100)

        # ── Marge (Margin) ───────────────────────────────────────────────────
        # Source Chromium : PageHighlight.Margin = rgba(246, 178, 107, .66)
        self.margin_color = "#f6b26b"
        self.margin_alpha = tk.IntVar(value=66)   # opacité 0-100 %
        self.margin_t = tk.IntVar(value=60)
        self.margin_r = tk.IntVar(value=60)
        self.margin_b = tk.IntVar(value=60)
        self.margin_l = tk.IntVar(value=60)

        # ── Bordure (Border) ─────────────────────────────────────────────────
        # Source Chromium : PageHighlight.Border = rgba(255, 229, 153, .66)
        self.border_color = "#ffe599"
        self.border_alpha = tk.IntVar(value=66)
        self.border_t = tk.IntVar(value=25)
        self.border_r = tk.IntVar(value=25)
        self.border_b = tk.IntVar(value=25)
        self.border_l = tk.IntVar(value=25)

        # ── Rembourrage (Padding) ────────────────────────────────────────────
        # Source Chromium : PageHighlight.Padding = rgba(147, 196, 125, .55)
        self.padding_color = "#93c47d"
        self.padding_alpha = tk.IntVar(value=55)
        self.padding_t = tk.IntVar(value=40)
        self.padding_r = tk.IntVar(value=40)
        self.padding_b = tk.IntVar(value=40)
        self.padding_l = tk.IntVar(value=40)

        # ── Contenu (Content) ────────────────────────────────────────────────
        # Source Chromium : PageHighlight.Content = rgba(111, 168, 220, .66)
        self.content_color = "#6fa8dc"
        self.content_alpha = tk.IntVar(value=66)
        self.content_w = tk.IntVar(value=180)
        self.content_h = tk.IntVar(value=90)

        # ── Tirets (Dashes) ──────────────────────────────────────────────────
        # Chrome DevTools : séparateur 1 px dashed ref-palette-neutral0 = #000000
        self.dash_color = "#000000"
        self.dash_width = tk.IntVar(value=1)
        self.dash_len   = tk.IntVar(value=6)
        self.dash_gap   = tk.IntVar(value=3)

        # ── Texte / Labels ───────────────────────────────────────────────────
        self.show_values = tk.BooleanVar(value=True)
        self.show_names  = tk.BooleanVar(value=True)
        # Texte sombre pour contraster avec les zones colorées claires
        self.text_color  = "#000000"
        self.font_size   = tk.IntVar(value=14)
