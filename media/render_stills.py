"""Render standalone PNG stills + logo for the README, reusing scene functions."""
import os
from PIL import Image, ImageDraw
import make_frames as mf

ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets")
SHOTS = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(SHOTS, exist_ok=True)


def full_frame(fn, t):
    img = Image.new("RGBA", (mf.W, mf.H), mf.NAVY + (255,))
    d = ImageDraw.Draw(img)
    mf.bg(d)
    fn(d, img, t)
    return img.convert("RGB")


def logo(size=512):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx = cy = size // 2
    mf.glow(img.convert("RGBA") if False else img, cx, cy, size // 2, mf.AZURE_L, 90) \
        if False else None
    d = ImageDraw.Draw(img)
    s = size * 0.40
    mf.shield(d, cx, cy, s, mf.AZURE)
    mf.shield(d, cx, cy, s * 0.62, mf.NAVY)
    d.text((cx, cy - size * 0.02), "A", font=mf.f(mf.FONTB, int(size * 0.34)),
           fill=mf.WHITE, anchor="mm")
    img.save(os.path.join(ASSETS, "logo.png"))


if __name__ == "__main__":
    logo()
    full_frame(mf.scene_title, 2.0).save(os.path.join(SHOTS, "01-hero.png"))
    full_frame(mf.scene_pipeline, 3.0).save(os.path.join(SHOTS, "02-pipeline.png"))
    full_frame(mf.scene_demo_pwa, 7.6).save(os.path.join(SHOTS, "03-demo.png"))
    full_frame(mf.scene_terminal, 4.6).save(os.path.join(SHOTS, "04-proof.png"))
    full_frame(mf.scene_stack, 2.8).save(os.path.join(SHOTS, "05-tracks.png"))
    print("stills + logo rendered")
