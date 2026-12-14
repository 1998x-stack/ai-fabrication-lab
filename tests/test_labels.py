"""Deterministic label geometry."""
import pytest
from build123d import Rectangle

from scripts.labels import DIGIT_SEGMENTS, digit_rects, label_sketch, text_width


def test_seven_segment_digit_count():
    assert set(DIGIT_SEGMENTS) == set("0123456789")
    assert DIGIT_SEGMENTS["1"] == "bc"
    assert set(DIGIT_SEGMENTS["8"]) == set("abcdefg")


def test_digit_eight_has_seven_rectangles():
    rects = digit_rects("8", 5.0, 0.7)
    assert len(rects) == 7
    # every rectangle is inside the nominal digit box plus half a stroke
    for x, y, w, h in rects:
        assert -0.35 <= x <= 3.10
        assert -0.35 <= y <= 4.65


def test_label_bounding_box_matches_advance():
    sketch = label_sketch("8", height_mm=5.0, stroke_mm=0.7)
    box = sketch.bounding_box()
    assert box.size.X == pytest.approx(3.8, abs=1e-6)
    assert box.size.Y == pytest.approx(5.7, abs=1e-6)
    two = label_sketch("88", height_mm=5.0, stroke_mm=0.7).bounding_box()
    assert two.size.X == pytest.approx(text_width("88", 5.0, 0.7), abs=1e-6)


def test_two_digits_are_separated():
    sketch = label_sketch("08", height_mm=5.0, stroke_mm=0.7)
    box = sketch.bounding_box()
    assert box.size.X == pytest.approx(7.88, abs=1e-6)
    assert sketch.area < label_sketch("8", 5.0, 0.7).area + label_sketch("0", 5.0, 0.7).area


def test_rejects_bad_parameters():
    with pytest.raises(ValueError):
        label_sketch("5", height_mm=0.0)
    with pytest.raises(ValueError):
        digit_rects("5", 5.0, 2.0)  # stroke >= height / 4
    with pytest.raises(ValueError):
        label_sketch("A")
    with pytest.raises(ValueError):
        label_sketch("")


def test_unknown_glyph_message_names_the_character():
    with pytest.raises(ValueError, match="no glyph"):
        digit_rects("x", 5.0, 0.7)
