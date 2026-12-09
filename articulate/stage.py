"""Where things sit in a 1920 x 1080 video frame.

Two layouts (scenes.yaml -> video: layout:):
  stage    (default) like a slide: title above, picture in the middle, caption below.
           Text never covers the picture, and the video looks like the deck.
  overlay  the picture fills the frame; title and caption sit on white panels
           (85 % opacity) at the top and in the lower third.
"""
W, H = 1920, 1080
FPS = 30


def fit(aspect, x, y, w, h):
    """Largest box with this aspect ratio, centred in (x, y, w, h)."""
    if w / h > aspect:
        pw, ph = h * aspect, h
    else:
        pw, ph = w, w / aspect
    return (round(x + (w - pw) / 2), round(y + (h - ph) / 2), round(pw), round(ph))


def show_caption(layout):
    return layout in ("title", "picture")


def geometry(layout, aspect, mode="stage"):
    """Returns {"pic": (x, y, w, h), "title": (cy, size), "caption": (cy, size) or None}."""
    cap = show_caption(layout)
    if mode == "overlay":
        return {"pic": fit(aspect, 0, 0, W, H),
                "title": (78, 64 if layout == "title" else 48),
                "caption": (930, 40) if cap else None}
    if layout == "title":
        return {"pic": fit(aspect, 80, 168, W - 160, 742), "title": (92, 64), "caption": (978, 40)}
    if cap:
        return {"pic": fit(aspect, 80, 128, W - 160, 822), "title": (70, 50), "caption": (1008, 38)}
    return {"pic": fit(aspect, 80, 132, W - 160, 908), "title": (70, 50), "caption": None}
