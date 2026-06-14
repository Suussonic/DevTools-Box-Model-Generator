import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    from PIL import Image, ImageTk
except ImportError:
    import subprocess
    print("Installation de Pillow en cours...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
    from PIL import Image, ImageTk

from app.constants import C_BG, C_PANEL, C_SECTION, C_HEADER, C_FG, C_DIM, C_ACCENT, C_BTN
from app.state import BoxModelState
from app.renderer import BoxModelRenderer, _make_checkerboard
from app.scrolled_frame import ScrolledFrame
from app.ui_helpers import UIHelpersMixin
from app.sections import SectionsMixin


class BoxModelApp(UIHelpersMixin, SectionsMixin):
    """Fenêtre principale : orchestre l'état, les mixins UI et le rendu."""

    # Exposées pour que les mixins les trouvent via self.C_*
    C_BG      = C_BG
    C_PANEL   = C_PANEL
    C_SECTION = C_SECTION
    C_HEADER  = C_HEADER
    C_FG      = C_FG
    C_DIM     = C_DIM
    C_ACCENT  = C_ACCENT
    C_BTN     = C_BTN

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Box Model Generator")
        self.root.geometry("1380x840")
        self.root.minsize(960, 620)
        self.root.configure(bg=C_BG)

        # Copie toutes les variables de BoxModelState sur self
        state = BoxModelState()
        for attr, val in vars(state).items():
            setattr(self, attr, val)

        self._renderer      = BoxModelRenderer()
        self._preview_photo = None   # évite le garbage-collect PhotoImage
        self._redraw_id     = None

        self._build_ui()
        self.root.after(150, self._draw_preview)
        self.root.mainloop()

    # ── Construction de l'interface ───────────────────────────────────────────

    def _build_ui(self):
        root_pane = tk.PanedWindow(
            self.root, orient="horizontal",
            bg=C_BG, sashwidth=5, sashrelief="flat",
        )
        root_pane.pack(fill="both", expand=True, padx=6, pady=6)

        self._build_left_panel(root_pane)
        self._build_right_panel(root_pane)

    def _build_left_panel(self, root_pane):
        left = tk.Frame(root_pane, bg=C_PANEL)
        root_pane.add(left, minsize=420, stretch="always")

        tk.Label(
            left, text="Aperçu en temps réel",
            bg=C_PANEL, fg=C_FG,
            font=("Segoe UI", 11, "bold"), pady=6,
        ).pack()

        canvas_holder = tk.Frame(left, bg="#0d0d0d", relief="sunken", bd=1)
        canvas_holder.pack(fill="both", expand=True, padx=8, pady=(0, 4))

        self.preview = tk.Canvas(
            canvas_holder, bg="#0d0d0d",
            cursor="crosshair", highlightthickness=0,
        )
        self.preview.pack(fill="both", expand=True)
        self.preview.bind("<Configure>", lambda _: self._schedule_redraw())

        self.info_lbl = tk.Label(
            left, text="1280 × 720 px",
            bg=C_PANEL, fg=C_DIM,
            font=("Segoe UI", 9),
        )
        self.info_lbl.pack(pady=2)

        tk.Button(
            left, text="  Exporter en PNG  ",
            command=self._export_png,
            bg=C_ACCENT, fg="#000000",
            font=("Segoe UI", 10, "bold"),
            relief="flat", padx=24, pady=8, cursor="hand2",
            activebackground="#81d4fa",
        ).pack(pady=(2, 10))

    def _build_right_panel(self, root_pane):
        right = tk.Frame(root_pane, bg=C_PANEL, width=390)
        root_pane.add(right, minsize=290, stretch="never")

        tk.Label(
            right, text="Paramètres",
            bg=C_PANEL, fg=C_FG,
            font=("Segoe UI", 11, "bold"), pady=6,
        ).pack()

        self._sf = ScrolledFrame(right, bg=C_PANEL)
        self._sf.pack(fill="both", expand=True, padx=4, pady=(0, 8))

        p = self._sf.inner
        self._section(p, "Canvas / Format",         self._s_canvas)
        self._section(p, "Marge  (Margin)",          self._s_margin)
        self._section(p, "Bordure  (Border)",        self._s_border)
        self._section(p, "Rembourrage  (Padding)",   self._s_padding)
        self._section(p, "Contenu  (Content)",       self._s_content)
        self._section(p, "Tirets  (Dashed Lines)",   self._s_dashes)
        self._section(p, "Texte / Labels",           self._s_text)

        self._sf.bind_mousewheel(p)

    # ── Planification du rendu ────────────────────────────────────────────────

    def _schedule_redraw(self):
        if self._redraw_id:
            self.root.after_cancel(self._redraw_id)
        self._redraw_id = self.root.after(30, self._draw_preview)

    # ── Aperçu temps réel ─────────────────────────────────────────────────────

    def _draw_preview(self):
        self._redraw_id = None
        try:
            pw = self.preview.winfo_width()
            ph = self.preview.winfo_height()
            if pw < 10 or ph < 10:
                return

            W = self.canvas_w.get()
            H = self.canvas_h.get()
            self.info_lbl.configure(text=f"{W} × {H} px")

            img   = self._renderer.render(self, W, H)

            # Si fond transparent : composer sur un damier pour la prévisualisation
            if self.bg_transparent.get():
                checker = _make_checkerboard(W, H)
                checker.paste(img, (0, 0), img)
                img = checker

            scale = min((pw - 2) / W, (ph - 2) / H)
            pw2   = max(1, int(W * scale))
            ph2   = max(1, int(H * scale))

            thumb = img.resize((pw2, ph2), Image.LANCZOS)
            self._preview_photo = ImageTk.PhotoImage(thumb)
            self.preview.delete("all")
            self.preview.create_image(
                pw // 2, ph // 2,
                anchor="center",
                image=self._preview_photo,
            )
        except Exception as exc:
            print(f"[Preview] {exc}")

    # ── Export PNG ────────────────────────────────────────────────────────────

    def _export_png(self):
        W = self.canvas_w.get()
        H = self.canvas_h.get()

        path = filedialog.asksaveasfilename(
            title="Exporter en PNG",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("Tous les fichiers", "*.*")],
            initialfile=f"box_model_{W}x{H}.png",
            parent=self.root,
        )
        if not path:
            return

        try:
            img = self._renderer.render(self, W, H)
            # Si fond opaque, convertir en RGB pour réduire la taille du fichier
            if not self.bg_transparent.get():
                img = img.convert("RGB")
            img.save(path, "PNG", optimize=True)
            messagebox.showinfo(
                "Export réussi",
                f"Image sauvegardée !\n\n{os.path.basename(path)}\n{W} × {H} px",
                parent=self.root,
            )
        except Exception as exc:
            messagebox.showerror(
                "Erreur d'export",
                f"Impossible de sauvegarder :\n{exc}",
                parent=self.root,
            )
