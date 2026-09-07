"""
Render benchmark images scoped to the ground truth's units, not to photographs.

4Q530's transcription is segmented by reconstructed scroll column, not by
physical fragment: 4Q530.txt's largest unit is `f2ii+6_12(?)`, 24 lines built
from fragment 2's second column plus fragments 6 and 10-12. DJD 31 states the
reconstruction explicitly -- "cette disposition est certainement a retenir
donnant 24 lignes dans cette colonne (col. ii)". Benchmarking that text against
any single fragment photograph is a category error, which is why those entries
sat quarantined as NOT_FRAGMENT_SCOPED.

With the fragments composited into their Planche II positions, the column can
be rendered as an image: paste only the pieces the unit covers, leave the rest
of the plate empty, and crop to what remains. Where a unit takes only one
column of a two-column fragment, the photograph is split at its
intercolumnium -- DJD 31: "Intercolonnements: fragments 2 i-ii, 7 i-ii et 13
(?): de 1,5 a 2 cm environ" -- located as the widest low-ink band across the
leather.

Usage:
    python build_column_images.py --spec column_units.json
"""

import argparse, json, os
import numpy as np
from PIL import Image

from build_composite import cutout, _fragment_mask, _keep_significant


def gutter(photo_path):
    """Column x of the widest blank vertical band across the leather."""
    im = Image.open(photo_path).convert("RGB")
    m = _keep_significant(_fragment_mask(np.asarray(im)))
    g = np.asarray(im.convert("L")).astype(float)
    ink = (g < np.percentile(g[m], 22)) & m
    cols = m.sum(0)
    valid = cols > 0.25 * cols.max()
    dens = np.where(valid, ink.sum(0) / np.maximum(cols, 1), np.nan)
    lo = np.nanpercentile(dens, 15) * 1.25
    best, start = (0, 0, 0), None
    for x in range(len(dens)):
        good = valid[x] and dens[x] <= lo
        if good and start is None:
            start = x
        if (not good or x == len(dens) - 1) and start is not None:
            if x - start > best[0]:
                best = (x - start, start, x)
            start = None
    return best[1], best[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", default="composite_layout.json")
    ap.add_argument("--spec", default="column_units.json")
    ap.add_argument("--src", default="transcription/4Q530_thumbs")
    ap.add_argument("--out", default="transcription/4Q530_columns")
    ap.add_argument("--pad", type=int, default=12, help="white margin, planche px")
    ap.add_argument("--inv", type=float, default=3.0,
                    help="render scale: canvas px per planche px")
    args = ap.parse_args()

    L = json.load(open(args.layout, encoding="utf-8"))
    F = {f["frag"]: f for f in L["fragments"]}
    spec = json.load(open(args.spec, encoding="utf-8"))
    os.makedirs(args.out, exist_ok=True)
    pw, ph = L["_planche"]["width"], L["_planche"]["height"]
    W, H = int(pw * args.inv), int(ph * args.inv)

    for unit in spec["units"]:
        canvas = Image.new("RGB", (W, H), (255, 255, 255))
        acc = Image.new("L", (W, H), 0)
        used = []
        for member in unit["members"]:
            f = F[member["frag"]]
            path = os.path.join(args.src, f["photo"] + ".jpg")
            rgba = cutout(path)
            part = member.get("part")
            if part:
                # Keep one column of a two-column fragment. The split is at the
                # intercolumnium, found in the photograph rather than guessed.
                a, b = gutter(path)
                mid = (a + b) // 2
                box = (0, 0, mid, rgba.height) if part == "left" \
                    else (mid, 0, rgba.width, rgba.height)
                dx = 0 if part == "left" else mid
                rgba = rgba.crop(box)
                used.append(f"{member['frag']}[{part} of gutter at {a}-{b}]")
            else:
                dx = 0
                used.append(member["frag"])
            s = f["scale"] * args.inv
            rgba = rgba.resize((max(1, int(rgba.width * s)),
                                max(1, int(rgba.height * s))), Image.LANCZOS)
            if f.get("rotation"):
                rgba = rgba.rotate(-f["rotation"], expand=True, resample=Image.BICUBIC)
            x = int((f["x"] + dx * f["scale"]) * args.inv)
            y = int(f["y"] * args.inv)
            canvas.paste(rgba, (x, y), rgba)
            acc.paste(rgba.split()[-1], (x, y), rgba)

        bb = acc.getbbox()
        if not bb:
            print(f"  {unit['id']}: nothing rendered"); continue
        p = int(args.pad * args.inv)
        bb = (max(0, bb[0] - p), max(0, bb[1] - p),
              min(W, bb[2] + p), min(H, bb[3] + p))
        out = os.path.join(args.out, unit["id"] + ".jpg")
        canvas.crop(bb).save(out, quality=94)
        print(f"  {unit['id']:<22} {bb[2]-bb[0]}x{bb[3]-bb[1]}  <- {', '.join(used)}")
        print(f"  {'':22} -> {out}")


if __name__ == "__main__":
    main()
