"""
SectionsMixin
Mixin fournissant les constructeurs de sections du panneau de paramètres.

La classe hôte doit exposer :
  - tous les attributs de BoxModelState (canvas_w, margin_t, etc.)
  - self._row(), self._spin(), self._color_btn(), self._uniformiser_row()
  - self._schedule_redraw()
"""

import tkinter as tk

from app.constants import C_SECTION, C_DIM, C_BTN, C_FG, C_BG


class SectionsMixin:

    # ── Canvas / Format ───────────────────────────────────────────────────────

    def _s_canvas(self, p):
        r = self._row(p, "Largeur (px) :")
        self._spin(r, self.canvas_w, 100, 7680)

        r = self._row(p, "Hauteur (px) :")
        self._spin(r, self.canvas_h, 100, 4320)

        # ── Échelle globale ──────────────────────────────────────────────────
        r = self._row(p, "Échelle globale :")
        self._spin(r, self.scale, 10, 500)
        tk.Label(r, text="%", bg=C_SECTION, fg=C_DIM,
                 font=("Segoe UI", 9)).pack(side="left")

        scale_bar = tk.Scale(
            p, variable=self.scale,
            from_=10, to=500, orient="horizontal",
            tickinterval=0, showvalue=False,
            resolution=1, length=200,
            bg=C_SECTION, fg=C_DIM,
            troughcolor="#3e3e3e", highlightthickness=0,
            command=lambda _: self._schedule_redraw(),
        )
        scale_bar.pack(padx=10, pady=(0, 4), fill="x")

        # Boutons rapides d'échelle
        r = self._row(p, "Rapide :")
        for label, val in [("50%", 50), ("75%", 75), ("100%", 100),
                           ("150%", 150), ("200%", 200)]:
            tk.Button(
                r, text=label,
                bg=C_BTN, fg=C_FG,
                font=("Segoe UI", 8), relief="flat",
                padx=4, pady=2, cursor="hand2",
                command=lambda v=val: (self.scale.set(v), self._schedule_redraw()),
            ).pack(side="left", padx=1)

        r = self._row(p, "Présets :")
        for name, w, h in [
            ("16:9 720p",  1280,  720),
            ("16:9 1080p", 1920, 1080),
            ("4K",         3840, 2160),
            ("Carré",      1080, 1080),
        ]:
            tk.Button(
                r, text=name,
                bg=C_BTN, fg=C_FG,
                font=("Segoe UI", 8), relief="flat",
                padx=5, pady=2, cursor="hand2",
                command=lambda _w=w, _h=h: self._set_format(_w, _h),
            ).pack(side="left", padx=1)

        r = self._row(p, "Couleur de fond :")
        self._color_btn(r, "bg_color")

        f = tk.Frame(p, bg=C_SECTION)
        f.pack(fill="x", padx=10, pady=(2, 4))
        tk.Checkbutton(
            f, text="Fond transparent (damier)",
            bg=C_SECTION, fg=C_DIM,
            selectcolor=C_BG,
            activebackground=C_SECTION,
            variable=self.bg_transparent,
            command=self._schedule_redraw,
            font=("Segoe UI", 9),
        ).pack(anchor="w")

    def _set_format(self, w: int, h: int):
        self.canvas_w.set(w)
        self.canvas_h.set(h)
        self._schedule_redraw()

    # ── Marge ─────────────────────────────────────────────────────────────────

    def _s_margin(self, p):
        self._color_btn(self._row(p, "Couleur :"), "margin_color")
        self._spin(self._row(p, "Opacité (%) :"), self.margin_alpha, 0, 100)
        for lbl, var in [
            ("Haut (px) :",    self.margin_t),
            ("Droite (px) :",  self.margin_r),
            ("Bas (px) :",     self.margin_b),
            ("Gauche (px) :",  self.margin_l),
        ]:
            self._spin(self._row(p, lbl), var)
        self._uniformiser_row(p, self.margin_t, self.margin_r,
                              self.margin_b, self.margin_l)

    # ── Bordure ───────────────────────────────────────────────────────────────

    def _s_border(self, p):
        self._color_btn(self._row(p, "Couleur :"), "border_color")
        self._spin(self._row(p, "Opacité (%) :"), self.border_alpha, 0, 100)
        for lbl, var in [
            ("Haut (px) :",    self.border_t),
            ("Droite (px) :",  self.border_r),
            ("Bas (px) :",     self.border_b),
            ("Gauche (px) :",  self.border_l),
        ]:
            self._spin(self._row(p, lbl), var)
        self._uniformiser_row(p, self.border_t, self.border_r,
                              self.border_b, self.border_l)

    # ── Padding ───────────────────────────────────────────────────────────────

    def _s_padding(self, p):
        self._color_btn(self._row(p, "Couleur :"), "padding_color")
        self._spin(self._row(p, "Opacité (%) :"), self.padding_alpha, 0, 100)
        for lbl, var in [
            ("Haut (px) :",    self.padding_t),
            ("Droite (px) :",  self.padding_r),
            ("Bas (px) :",     self.padding_b),
            ("Gauche (px) :",  self.padding_l),
        ]:
            self._spin(self._row(p, lbl), var)
        self._uniformiser_row(p, self.padding_t, self.padding_r,
                              self.padding_b, self.padding_l)

    # ── Contenu ───────────────────────────────────────────────────────────────

    def _s_content(self, p):
        self._color_btn(self._row(p, "Couleur :"), "content_color")
        self._spin(self._row(p, "Opacité (%) :"), self.content_alpha, 0, 100)
        self._spin(self._row(p, "Largeur (px) :"), self.content_w, 10, 3000)
        self._spin(self._row(p, "Hauteur (px) :"), self.content_h, 10, 3000)

    # ── Tirets ────────────────────────────────────────────────────────────────

    def _s_dashes(self, p):
        self._color_btn(self._row(p, "Couleur tirets :"), "dash_color")
        self._spin(self._row(p, "Epaisseur (px) :"),     self.dash_width, 1, 30)
        self._spin(self._row(p, "Longueur tiret :"),      self.dash_len,   1, 200)
        self._spin(self._row(p, "Espace entre tirets :"), self.dash_gap,   1, 200)

    # ── Texte / Labels ────────────────────────────────────────────────────────

    def _s_text(self, p):
        for var, text in [
            (self.show_values, "Afficher les valeurs numériques"),
            (self.show_names,  "Afficher les noms des zones"),
        ]:
            f = tk.Frame(p, bg=C_SECTION)
            f.pack(fill="x", padx=10, pady=3)
            tk.Checkbutton(
                f, text=text,
                bg=C_SECTION, fg=C_DIM,
                selectcolor=C_BG,
                activebackground=C_SECTION,
                variable=var,
                command=self._schedule_redraw,
                font=("Segoe UI", 9),
            ).pack(anchor="w")

        self._color_btn(self._row(p, "Couleur du texte :"), "text_color")
        self._spin(self._row(p, "Taille police :"), self.font_size, 6, 120)
