# Box Model Generator

Outil de visualisation du modèle de boîte CSS (style Chrome DevTools), exportable en PNG haute résolution.

---

## Aperçu

L'application génère une image fidèle au panneau **Computed > Box Model** de Chrome DevTools, avec les couleurs officielles extraites du code source Chromium.

| Zone      | Couleur officielle            |
|-----------|-------------------------------|
| Margin    | `rgba(246, 178, 107, 66%)`    |
| Border    | `rgba(255, 229, 153, 66%)`    |
| Padding   | `rgba(147, 196, 125, 55%)`    |
| Content   | `rgba(111, 168, 220, 66%)`    |
| Tirets    | `#000000` — 1 px              |

---

## Prérequis

- Python 3.9 ou supérieur
- Pillow (installé automatiquement au premier lancement si absent)

```bash
pip install Pillow
```

---

## Lancement

```bash
python main.py
```

---

## Structure du projet

```
DevTools-Box-Model-Generator/
│
├── main.py               # Point d'entrée
│
└── app/
    ├── __init__.py
    ├── constants.py      # Palette de couleurs de l'interface (thème sombre)
    ├── state.py          # BoxModelState — toutes les variables tk.Var
    ├── renderer.py       # BoxModelRenderer — rendu PIL avec alpha compositing
    ├── scrolled_frame.py # Widget ScrolledFrame (panneau de paramètres défilable)
    ├── ui_helpers.py     # UIHelpersMixin — widgets réutilisables (_row, _spin…)
    ├── sections.py       # SectionsMixin — constructeurs des sections de paramètres
    └── app.py            # BoxModelApp — fenêtre principale, aperçu, export
```

---

## Paramètres disponibles

### Canvas / Format
- Largeur et hauteur en pixels
- **Échelle globale (%)** — agrandit ou réduit proportionnellement toutes les dimensions (10 % à 500 %)
- Présets : 16:9 720p, 16:9 1080p, 4K, Carré
- Couleur de fond

### Margin / Border / Padding / Content
- Couleur (sélecteur de couleur)
- Opacité (0 – 100 %)
- Taille de chaque côté indépendamment (haut, droite, bas, gauche)
- Bouton « Uniformiser » pour appliquer la même valeur aux quatre côtés

### Tirets (Dashed Lines)
- Couleur, épaisseur, longueur et espacement des tirets

### Texte / Labels
- Afficher / masquer les valeurs numériques
- Afficher / masquer les noms des zones (margin, border, padding)
- Couleur et taille de la police

---

## Export PNG

Cliquer sur le bouton **Exporter en PNG** pour sauvegarder l'image à la résolution native du canvas (sans mise à l'échelle de l'aperçu).

---

## Sources

Couleurs extraites du code source officiel de Chromium :  
`front_end/core/common/Color.ts` — objet `PageHighlight`
