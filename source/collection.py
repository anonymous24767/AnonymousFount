"""Typeface recipes and the matching specimen color themes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Face:
    name: str
    category: str
    description: str
    theme: str
    colors: tuple[str, str, str, str]  # base, surface, ink, accent
    width: float = 1
    vertical: float = 10
    horizontal: float = 10
    slant: float = 0
    join: str = "round"
    form: str = "standard"
    finish: str = "solid"
    tracking: float = 7
    weight: int = 400
    monospace: bool = False

    @property
    def slug(self):
        return self.name.lower().replace(" ", "-")


FACES = (
    Face("Vesperrift", "Chiseled display", "Wide forms with diagonal shoulders and sharply clipped curves.",
         "Ultraviolet", ("#151124", "#272039", "#f4ebff", "#cfadff"),
         1.13, 13, 10, join="bevel", form="octagonal", tracking=7, weight=650),
    Face("Serequill", "High-contrast serif", "Hairline crossbars and broad, wedge-shaped feet.",
         "Mulberry Ink", ("#2b1421", "#462538", "#ffedf2", "#ffb4ca"),
         .96, 14, 3.5, finish="serif", tracking=6, weight=500),
    Face("Cindervane", "Stencil display", "Heavy metal lettering with angled breaks through the counters.",
         "Foundry Heat", ("#271712", "#443024", "#fff1e7", "#ffae77"),
         1.03, 17, 14, join="bevel", form="octagonal", finish="stencil", weight=800),
    Face("Nacreloop", "Soft geometric", "Generous circles, round terminals and a single-storey a.",
         "Opal Lagoon", ("#112422", "#1a3934", "#e9fff5", "#a2f4cf"),
         1.12, 12, 12, form="circular", weight=550),
    Face("Tensilark", "Condensed display", "Tall, close-set forms with flat-sided bowls.",
         "Acid Relay", ("#222414", "#34381b", "#f7f9de", "#d9ee78"),
         .62, 13, 9, join="flat", form="square", tracking=4, weight=650),
    Face("Miretrace", "Pixel display", "Individual square pixels trace a stepped character grid.",
         "Bog Phosphor", ("#132019", "#233629", "#e6f8e8", "#a9db83"),
         1, 12, 11, form="square", finish="pixel", tracking=8, weight=600),
    Face("Orivane", "Outline display", "Hollow strokes with broad proportions and cut corners.",
         "Solar Flare", ("#252012", "#40351b", "#fff7dc", "#f9cb69"),
         1.14, 20, 17, join="bevel", form="octagonal", finish="outline", tracking=8, weight=750),
    Face("Halcyforge", "Slab serif", "Sturdy strokes sit on blunt, rectangular serifs.",
         "Workshop Blue", ("#152735", "#243e51", "#eaf8ff", "#94d6ff"),
         .96, 13, 12, join="flat", finish="slab", tracking=6, weight=700),
    Face("Nyxeloom", "Racing oblique", "Forward-leaning forms with long terminals and angular bowls.",
         "Midnight Lilac", ("#1a1732", "#2e2650", "#f2efff", "#c9b2ff"),
         1.08, 14, 9, .26, "bevel", "octagonal", "solid", 7, 700),
    Face("Aurelstitch", "Inline display", "A narrow incision runs through the center of broad letter strokes.",
         "Copper Foil", ("#2a1a12", "#463021", "#fff0de", "#ffc58a"),
         1.14, 19, 16, join="flat", form="square", finish="inline", tracking=9, weight=800),
    Face("Penumwire", "Monoline display", "Fine open forms with spaced-out letters and extended terminals.",
         "Lunar Ice", ("#16202d", "#29384c", "#edf7ff", "#afdbff"),
         1.04, 4, 4, form="circular", tracking=12, weight=200),
    Face("Brumacode", "Terminal mono", "Fixed-width cells, a slashed zero and flat-sided bowls.",
         "Deep Terminal", ("#102329", "#1a373e", "#e8fcff", "#81ecf4"),
         .88, 8, 7, join="bevel", form="terminal", tracking=6, monospace=True),
    Face("Fablefen", "Calligraphic oblique", "Rounded forms with a broad-nib axis and flared serif feet.",
         "Rosewood Paper", ("#31191c", "#49282d", "#fff0ec", "#ffafa7"),
         .96, 7, 15, .15, "round", "circular", "serif", 8, 500),
    Face("Chromaquet", "Black display", "Low counters and extra-heavy strokes in wide circular forms.",
         "Magenta Flash", ("#2f1431", "#4c2350", "#fff0ff", "#f3a2ee"),
         1.15, 23, 19, form="circular", tracking=5, weight=900),
    Face("Kiteweld", "Faceted display", "Peaked bowls and pointed joins give the alphabet a folded profile.",
         "Storm Glass", ("#161d2e", "#28344d", "#edf2ff", "#a9c0ff"),
         .91, 11, 10, join="flat", form="diamond", tracking=8, weight=600),
)
