"""Seven-segment engraved labels built from rectangles.

No font files, no text shaping, no platform font lookup: every glyph is a
fixed set of rectangles in millimetres, so the same label geometry is produced
on any machine that can run build123d. That determinism is the reason this
module exists instead of `build123d.Text`.

Digits are drawn in a box of width ``0.62 * height`` with stroke width
``stroke``; segments are centred on the nominal grid lines, so the real
bounding box is ``(width + stroke) x (height + stroke)``.
"""
from __future__ import annotations

from build123d import Pos, Rectangle, Sketch

# Segment layout inside the digit box (0..W, 0..H):
#   a top, g middle, d bottom, f upper-left, b upper-right, e lower-left,
#   c lower-right.
DIGIT_SEGMENTS: dict[str, str] = {
    "0": "abcdef",
    "1": "bc",
    "2": "abged",
    "3": "abgcd",
    "4": "fgbc",
    "5": "afgcd",
    "6": "afgecd",
    "7": "abc",
    "8": "abcdefg",
    "9": "abcdfg",
}
DIGIT_ASPECT = 0.62
DIGIT_GAP = 1.4  # gap between digits as a fraction of stroke width


def digit_rects(char: str, height_mm: float, stroke_mm: float) -> list[tuple[float, float, float, float]]:
    """Rectangles ``(x, y, w, h)`` for one digit, origin at its bottom-left."""
    if char not in DIGIT_SEGMENTS:
        if char == ".":
            s = stroke_mm * 1.6
            return [(0.0, 0.0, s, s)]
        if char == " ":
            return []
        raise ValueError(f"no glyph for {char!r}")
    h = float(height_mm)
    s = float(stroke_mm)
    if h <= 0 or s <= 0 or s >= h / 4:
        raise ValueError("need height > 0 and 0 < stroke < height / 4")
    w = h * DIGIT_ASPECT
    half = h / 2.0
    bars = {
        "a": (0.0, h - s / 2, w, s),
        "g": (0.0, half - s / 2, w, s),
        "d": (0.0, -s / 2, w, s),
        "f": (-s / 2, half, s, half),
        "b": (w - s / 2, half, s, half),
        "e": (-s / 2, 0.0, s, half),
        "c": (w - s / 2, 0.0, s, half),
    }
    return [bars[seg] for seg in DIGIT_SEGMENTS[char]]


def text_width(text: str, height_mm: float, stroke_mm: float) -> float:
    if not text:
        raise ValueError("text must not be empty")
    w = height_mm * DIGIT_ASPECT
    gap = stroke_mm * DIGIT_GAP
    return len(text) * w + (len(text) - 1) * gap + stroke_mm


def label_sketch(
    text: str,
    height_mm: float = 5.0,
    stroke_mm: float = 0.7,
    origin: tuple[float, float] = (0.0, 0.0),
) -> Sketch:
    """Union of rectangle glyphs for ``text``, bottom-left at ``origin``."""
    x_cursor, y0 = float(origin[0]), float(origin[1])
    w = height_mm * DIGIT_ASPECT
    gap = stroke_mm * DIGIT_GAP
    sketch: Sketch | None = None
    for char in text:
        for x, y, rw, rh in digit_rects(char, height_mm, stroke_mm):
            # rectangle corners are stored bottom-left; Rectangle() is centred
            rect = Pos(x_cursor + x + rw / 2, y0 + y + rh / 2) * Rectangle(rw, rh)
            sketch = rect if sketch is None else sketch + rect
        x_cursor += w + gap
    if sketch is None:
        raise ValueError(f"text {text!r} produced no geometry")
    return sketch
