# AnonymousFount · Afterimage

Afterimage is the first AnonymousFount collection: 15 original display typefaces paired with 15 color themes. Each face ships as an installable TrueType font and a WOFF2 webfont. The original glyph drawings and design recipes are in [source/](source/).

![Afterimage specimen sheet showing all fifteen typefaces in their matching color themes](specimen/afterimage.webp)

## The collection

| Typeface | Design | Matched theme |
| --- | --- | --- |
| Vesperrift | Chiseled display | Ultraviolet |
| Serequill | High-contrast serif | Mulberry Ink |
| Cindervane | Stencil display | Foundry Heat |
| Nacreloop | Soft geometric | Opal Lagoon |
| Tensilark | Condensed display | Acid Relay |
| Miretrace | Pixel display | Bog Phosphor |
| Orivane | Outline display | Solar Flare |
| Halcyforge | Slab serif | Workshop Blue |
| Nyxeloom | Racing oblique | Midnight Lilac |
| Aurelstitch | Inline display | Copper Foil |
| Penumwire | Monoline display | Lunar Ice |
| Brumacode | Terminal mono | Deep Terminal |
| Fablefen | Calligraphic oblique | Rosewood Paper |
| Chromaquet | Black display | Magenta Flash |
| Kiteweld | Faceted display | Storm Glass |

## Use the fonts and themes

- **Desktop.** Install the `.ttf` for the typeface you want from [fonts/](fonts/).
- **Web.** Copy a `.woff2` file into your project and load it with `@font-face`. See [collection.css](specimen/collection.css) for declarations.
- **Themes.** [themes.json](themes.json) contains base, surface, text and accent colors for each palette.
- **Type tester.** Open [index.html](index.html) from a local checkout. Edit the sample, adjust the size or mix typefaces and themes. The preview runs offline.

Each face includes printable ASCII, precomposed Latin accents, and selected currency signs, arrows and typographic punctuation. These are single-style display faces for headlines, branding and specimens.

## Rebuild

With Python 3.12+ from the repository root:

```sh
python -m pip install -r requirements.txt
python source/build.py
```

[source/alphabet.py](source/alphabet.py) holds the letter skeletons. [source/collection.py](source/collection.py) defines the proportions, finishes and palettes. The builder writes both font formats and the generated assets used by the specimen.
