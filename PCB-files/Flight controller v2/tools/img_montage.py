"""Capture many regions of a large drawing and combine them into one labelled sheet.

pandas carries the capture table (source path, tile index, pixel box, label); PIL does the
compositing.  Used to actually *look* at a whole schematic or PCB at readable resolution
instead of squinting at one downscaled overview.

Run with /usr/bin/python3 (it has pandas).
"""
import os, sys
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


def tile(src, out_dir, cols=4, rows=3, overlap=0.08, upscale=1.0):
    """Cut src into an overlapping cols x rows grid; return a DataFrame of the captures."""
    os.makedirs(out_dir, exist_ok=True)
    im = Image.open(src).convert("RGB")
    W, H = im.size
    tw, th = W / cols, H / rows
    ox, oy = int(tw * overlap), int(th * overlap)
    recs = []
    for r in range(rows):
        for c in range(cols):
            x0 = max(0, int(c * tw) - ox); y0 = max(0, int(r * th) - oy)
            x1 = min(W, int((c + 1) * tw) + ox); y1 = min(H, int((r + 1) * th) + oy)
            t = im.crop((x0, y0, x1, y1))
            if upscale != 1.0:
                t = t.resize((int(t.width * upscale), int(t.height * upscale)), Image.LANCZOS)
            p = os.path.join(out_dir, f"r{r}c{c}.png")
            t.save(p)
            recs.append(dict(path=p, row=r, col=c, x0=x0, y0=y0, x1=x1, y1=y1,
                             w=t.width, h=t.height, label=f"r{r}c{c}"))
    return pd.DataFrame(recs)


def _font(size):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def montage(df, out, cols, tile_w, title=None, label_h=26, gap=8, bg=(24, 24, 28)):
    """Compose the captured tiles into one labelled contact sheet, in grid order."""
    order = df.sort_values(["row", "col"])
    cells = []
    for _, r in order.iterrows():
        im = Image.open(r["path"]).convert("RGB")
        h = int(im.height * tile_w / im.width)
        im = im.resize((tile_w, h), Image.LANCZOS)
        cells.append((r["label"], im, h))
    row_h = max(h for _, _, h in cells) + label_h + gap
    rows = (len(cells) + cols - 1) // cols
    top = 44 if title else 0
    sheet = Image.new("RGB", (cols * (tile_w + gap) + gap, top + rows * row_h + gap), bg)
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((gap + 4, 12), title, fill=(255, 255, 255), font=_font(26))
    f = _font(18)
    for i, (lab, im, h) in enumerate(cells):
        rr, cc = divmod(i, cols)
        x = gap + cc * (tile_w + gap)
        y = top + gap + rr * row_h
        d.rectangle([x - 2, y - 2, x + tile_w + 1, y + h + 1], outline=(90, 90, 100))
        d.text((x + 2, y + h + 4), lab, fill=(255, 220, 120), font=f)
        sheet.paste(im, (x, y))
    sheet.save(out)
    return out, sheet.size


if __name__ == "__main__":
    src, outdir, outfile = sys.argv[1], sys.argv[2], sys.argv[3]
    cols, rows = int(sys.argv[4]), int(sys.argv[5])
    tw = int(sys.argv[6]) if len(sys.argv) > 6 else 1000
    df = tile(src, outdir, cols, rows)
    print(df[["label", "x0", "y0", "x1", "y1", "w", "h"]].to_string(index=False))
    p, size = montage(df, outfile, cols, tw, title=os.path.basename(src))
    print("montage:", p, size, os.path.getsize(p), "bytes")
