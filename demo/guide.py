#!/usr/bin/env python3
"""guide.py: the pictures of docs/user-guide.md, and the README's.

    python3 demo/guide.py NEWTON-RE

NEWTON-RE is a built checkout of that project.  Builds the package, goes
through the app with demo/guide.ns (320 x 480, a MessagePad 2x00's screen),
takes the small screen's first page with demo/sizes.ns (240 x 320), and writes
docs/guide/*.png and docs/writing-collector.png.  About a minute.  Needs Pillow.
"""
import os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELPERS = ("common.ns", "walkhelpers.ns", "apphelpers.ns", "penhelpers.ns")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = os.path.abspath(sys.argv[1])
    newton = os.path.join(root, "build", "host", "host", "newton")
    out = os.path.join(HERE, "docs", "guide")
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name in HELPERS:
            shutil.copy(os.path.join(root, "src", "host", "demo", name), tmp)
        for name in ("guide.ns", "sizes.ns"):
            shutil.copy(os.path.join(HERE, "demo", name), tmp)
        pkg, store = os.path.join(tmp, "HWCollect.pkg"), os.path.join(tmp, "guide.store")
        subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "-o", pkg], check=True)
        small = os.path.join(tmp, "small")
        os.mkdir(small)
        env = dict(os.environ, NEWTON_SILENT="1", GUIDE_OUT=tmp, SIZES_OUT=small)
        env.pop("DISPLAY", None)            # (newton without a window)

        def run(script, done, *args):
            r = subprocess.run([newton, *args, "--store", store, "--script", os.path.join(tmp, script)],
                               env=env, cwd=root, timeout=130, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            text = r.stdout.decode("utf-8", "replace")
            if done not in text or "FAILED" in text or "waited in vain" in text:
                sys.exit(text[-3000:] + "\nguide.py: %s did not finish" % script)

        run("guide.ns", "guide: done, 0 failed", "--display", "320x480", "--erase", "--headless", "120", "--package", pkg)
        run("sizes.ns", "sizes: done, 0 failed", "--display", "240x320", "--headless", "80")

        def picture(path):
            return ImageOps.expand(Image.open(path).convert("L"), 1, 90)

        def save(image, path):
            image.quantize(16).save(path, optimize=True)

        for name in sorted(os.listdir(tmp)):
            if name.endswith(".pgm"):
                save(picture(os.path.join(tmp, name)), os.path.join(out, name[:-4] + ".png"))
        save(picture(os.path.join(small, "agree-0.pgm")), os.path.join(out, "small-screen.png"))
        three = [picture(os.path.join(tmp, n + ".pgm")) for n in ("agree", "choices", "written")]
        w, h = three[0].size
        row = Image.new("L", (3 * w + 32, h), 255)
        for i, image in enumerate(three):
            row.paste(image, (i * (w + 16), 0))
        save(row, os.path.join(HERE, "docs", "writing-collector.png"))
    print("guide.py: %d pictures in docs/guide" % len(os.listdir(out)))


if __name__ == "__main__":
    main()
