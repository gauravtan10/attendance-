import os
import glob
from PIL import Image, ImageDraw

RES = "android/app/src/main/res"
SRC = "assets/icon.png"

# Remove any default Capacitor launcher icons so none can override ours
for pattern in [
    f"{RES}/mipmap-*/ic_launcher*",
    f"{RES}/drawable*/ic_launcher*",
]:
    for p in glob.glob(pattern):
        os.remove(p)

img = Image.open(SRC).convert("RGBA")

densities = {
    "mdpi": (48, 108),
    "hdpi": (72, 162),
    "xhdpi": (96, 216),
    "xxhdpi": (144, 324),
    "xxxhdpi": (192, 432),
}

for d, (legacy_sz, fg_sz) in densities.items():
    out_dir = f"{RES}/mipmap-{d}"
    os.makedirs(out_dir, exist_ok=True)

    # Legacy square icon
    legacy = img.resize((legacy_sz, legacy_sz), Image.Resampling.LANCZOS)
    legacy.save(f"{out_dir}/ic_launcher.png")

    # Legacy round icon
    mask = Image.new("L", (legacy_sz, legacy_sz), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, legacy_sz - 1, legacy_sz - 1), fill=255)
    round_img = Image.new("RGBA", (legacy_sz, legacy_sz), (0, 0, 0, 0))
    round_img.paste(legacy, (0, 0), mask)
    round_img.save(f"{out_dir}/ic_launcher_round.png")

    # Adaptive foreground (placed inside 108dp canvas with safe-zone padding)
    inner_sz = int(fg_sz * 0.72)
    inner = img.resize((inner_sz, inner_sz), Image.Resampling.LANCZOS)
    fg = Image.new("RGBA", (fg_sz, fg_sz), (46, 109, 238, 255))
    offset = (fg_sz - inner_sz) // 2
    fg.paste(inner, (offset, offset), inner)
    fg.save(f"{out_dir}/ic_launcher_foreground.png")

os.makedirs(f"{RES}/values", exist_ok=True)
with open(f"{RES}/values/ic_launcher_background.xml", "w") as f:
    f.write(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<resources>\n"
        '    <color name="ic_launcher_background">#2E6DEE</color>\n'
        "</resources>\n"
    )

os.makedirs(f"{RES}/mipmap-anydpi-v26", exist_ok=True)
adaptive_xml = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@color/ic_launcher_background"/>\n'
    '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
    "</adaptive-icon>\n"
)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    with open(f"{RES}/mipmap-anydpi-v26/{name}", "w") as f:
        f.write(adaptive_xml)

# Also replace default Capacitor splash screens so zero Capacitor branding remains
for splash_path in glob.glob(f"{RES}/drawable*/splash.png"):
    with Image.open(splash_path) as sp:
        w, h = sp.size
    canvas = Image.new("RGBA", (w, h), (46, 109, 238, 255))
    icon_sz = max(96, int(min(w, h) * 0.28))
    ic = img.resize((icon_sz, icon_sz), Image.Resampling.LANCZOS)
    canvas.paste(ic, ((w - icon_sz) // 2, (h - icon_sz) // 2), ic)
    canvas.convert("RGB").save(splash_path)

print("Generated all Android launcher icons and splash screens successfully.")
