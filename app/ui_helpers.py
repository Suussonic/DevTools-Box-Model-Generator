"""
UIHelpersMixin
Mixin fournissant les widgets réutilisables de l'interface :
_section, _row, _spin, _color_btn, _uniformiser_row.

La classe hôte doit exposer :
  - self.root          (tk.Tk)
  - self._schedule_redraw()
  - tous les attributs de couleur (via setattr/getattr)
  - les constantes C_* (héritées de BoxModelApp)
"""

import tkinter as tk
from tkinter import colorchooser

from app.constants import C_SECTION, C_HEADER, C_FG, C_DIM, C_BTN


class UIHelpersMixin:

    # ── Section container ─────────────────────────────────────────────────────

    def _section(self, parent, title: str, builder):
        wrap = tk.Frame(parent, bg=self.C_PANEL)
        wrap.pack(fill="x", padx=4, pady=(4, 0))

        tk.Label(
            wrap, text=f"  {title}",
            bg=C_HEADER, fg=C_FG,
            font=("Segoe UI", 9, "bold"), anchor="w", pady=5,
        ).pack(fill="x")

        body = tk.Frame(wrap, bg=C_SECTION, pady=6)
        body.pack(fill="x")
        builder(body)

    # ── Ligne label + contenu ─────────────────────────────────────────────────

    def _row(self, parent, label: str) -> tk.Frame:
        f = tk.Frame(parent, bg=C_SECTION)
        f.pack(fill="x", padx=10, pady=2)
        tk.Label(
            f, text=label,
            bg=C_SECTION, fg=C_DIM,
            font=("Segoe UI", 9), width=20, anchor="w",
        ).pack(side="left")
        return f

    # ── Spinbox ───────────────────────────────────────────────────────────────

    def _spin(self, parent, var, lo: int = 0, hi: int = 2000) -> tk.Spinbox:
        sp = tk.Spinbox(
            parent, textvariable=var, from_=lo, to=hi,
            width=7, bg="#3e3e3e", fg=C_FG,
            insertbackground=C_FG, relief="flat",
            buttonbackground="#4a4a4a",
            command=self._schedule_redraw,
        )
        sp.pack(side="left", padx=(2, 6))
        sp.bind("<Return>",   lambda _: self._schedule_redraw())
        sp.bind("<FocusOut>", lambda _: self._schedule_redraw())
        return sp

    # ── Bouton couleur ────────────────────────────────────────────────────────

    def _color_btn(self, parent, attr: str) -> tk.Button:
        color = getattr(self, attr)
        btn = tk.Button(
            parent, bg=color, width=5, bd=1,
            relief="groove", cursor="hand2",
            activebackground=color,
        )
        btn.pack(side="left", padx=(2, 6), ipady=4)

        def pick():
            result = colorchooser.askcolor(
                color=getattr(self, attr),
                title="Choisir une couleur",
                parent=self.root,
            )
            if result[1]:
                setattr(self, attr, result[1])
                btn.configure(bg=result[1], activebackground=result[1])
                self._schedule_redraw()

        btn.configure(command=pick)
        return btn

    # ── Uniformiser les 4 côtés ───────────────────────────────────────────────

    def _uniformiser_row(self, parent, *targets):
        f = tk.Frame(parent, bg=C_SECTION)
        f.pack(fill="x", padx=10, pady=(4, 2))
        tk.Label(
            f, text="Uniformiser :",
            bg=C_SECTION, fg=C_DIM,
            font=("Segoe UI", 9), width=20, anchor="w",
        ).pack(side="left")

        v = tk.IntVar(value=targets[0].get())
        self._spin(f, v, 0, 1000)

        def apply_all():
            val = v.get()
            for t in targets:
                t.set(val)
            self._schedule_redraw()

        tk.Button(
            f, text="Appliquer",
            bg=C_BTN, fg=C_FG,
            font=("Segoe UI", 8), relief="flat",
            padx=8, pady=2, cursor="hand2",
            command=apply_all,
        ).pack(side="left", padx=4)
