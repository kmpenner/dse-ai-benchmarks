"""
Assemble the individual 4Q530 fragment photographs into a single composite
matching the arrangement of DJD 31 Planche II.

The ground truth for 4Q530 is segmented by reconstructed scroll column
(4Q530.txt / 4Q530-MSD.csv label the largest unit f2ii+6_12(?), 24 lines =
col. ii), but the Leon Levy photographs are per physical fragment. Benchmarking
a column-level transcription against a fragment-level image is a category
error; this script closes the gap by rebuilding the plate.

Positions come from composite_layout.json, which is meant to be hand-corrected.
Run with --overlay to emit a QC image showing the composite against the
planche reproduction, so misplacement is visible at a glance.

Usage:
    python build_composite.py [--layout composite_layout.json]
                              [--out transcription/4Q530_planche2_composite.jpg]
                              [--overlay PATH] [--background white|black]
"""

import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _box_dilate(m, r):
    """Square-structuring-element dilation, separable, pure numpy."""
    if r <= 0:
        return m
    out = m.copy()
    for axis in (0, 1):
        acc = out.copy()
        for k in range(1, r + 1):
            acc |= np.roll(out, k, axis)
            acc |= np.roll(out, -k, axis)
        out = acc
    return out


def _box_close(m, r):
    """Dilate then erode: bridges the rim without inflating the silhouette."""
    if r <= 0:
        return m
    pad = r + 1
    p = np.pad(m, pad, constant_values=False)
    return (~_box_dilate(~_box_dilate(p, r), r))[pad:-pad, pad:-pad]


def _fragment_mask(rgb, chroma_k=4.0, luma_k=25.0, close_r=4):
    """Boolean mask of the parchment, ink included.

    Brightness alone cannot separate dark browned leather from the backdrop:
    on these plates the board sits at L~56 with noise to ~71, and the darkest
    rim of the skin is barely above it, so any luminance cut that excludes the
    board also shaves the fragment's edge. Colour separates them cleanly. The
    photographic backdrop is neutral (R-B ~= 3, never above ~6); the leather is
    brown, R-B ~= 33 even in its dimmest band and 55 in the body. So the
    fragment is anything with chroma, plus anything plainly brighter than the
    board.

    Ink is neutral and dark, so it fails both tests -- it is recovered
    afterwards by flooding the NON-fragment region inward from the image
    border: whatever the flood cannot reach is enclosed by leather and belongs
    to the fragment. A closing pass first bridges hairline gaps at the rim, so
    the flood cannot leak in through them and hollow the piece out.
    """
    from collections import deque

    a = rgb.astype(np.float32)
    lum = a.mean(2)
    chroma = a[..., 0] - a[..., 2]

    border = np.zeros(lum.shape, bool)
    border[0] = border[-1] = True
    border[:, 0] = border[:, -1] = True
    bg_chroma = np.percentile(chroma[border], 99)
    bg_lum = np.percentile(lum[border], 99)

    m = (chroma > bg_chroma + chroma_k) | (lum > bg_lum + luma_k)
    m = _box_close(m, close_r)

    h, w = m.shape
    outside = ~m
    reached = np.zeros((h, w), bool)
    dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if outside[y, x] and not reached[y, x]:
                reached[y, x] = True; dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if outside[y, x] and not reached[y, x]:
                reached[y, x] = True; dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and outside[ny, nx] and not reached[ny, nx]:
                reached[ny, nx] = True; dq.append((ny, nx))
    return ~reached


def _keep_significant(mask, min_frac=0.02):
    """Drop specks on the backdrop, keep every real piece.

    Several plates hold a fragment that has broken into a main body plus one or
    more detached chips, all of them inscribed. Keeping only the largest
    component throws that leather away, so keep any component at least
    ``min_frac`` of the largest one.
    """
    from collections import deque
    h, w = mask.shape
    seen = np.zeros((h, w), bool)
    comps = []
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or seen[sy, sx]:
                continue
            comp, dq = [], deque([(sy, sx)])
            seen[sy, sx] = True
            while dq:
                y, x = dq.popleft(); comp.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; dq.append((ny, nx))
            comps.append(comp)
    out = np.zeros((h, w), bool)
    if not comps:
        return out
    biggest = max(len(c) for c in comps)
    for c in comps:
        if len(c) >= max(64, biggest * min_frac):
            ys, xs = zip(*c); out[list(ys), list(xs)] = True
    return out


def cutout(path, chroma_k=4.0, luma_k=25.0, close_r=4, min_frac=0.02):
    """Fragment cropped to its silhouette, backdrop transparent, ink intact."""
    im = Image.open(path).convert('RGB')
    rgb = np.asarray(im)
    m = _keep_significant(_fragment_mask(rgb, chroma_k, luma_k, close_r), min_frac)
    ys, xs = np.where(m)
    if not len(ys):
        return im.convert('RGBA')
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    rgba = im.crop(box).convert('RGBA')
    alpha = Image.fromarray((m[box[1]:box[3], box[0]:box[2]] * 255).astype('uint8'), 'L')
    rgba.putalpha(alpha)
    return rgba


def mask_qc(path, out_path, **kw):
    """Original photograph with the cut edge drawn on it, for judging the mask.

    Everything the mask discards is dimmed and tinted blue; the boundary is
    drawn in red. If the mask is eating leather it is obvious here, which it is
    not in the finished composite.
    """
    im = Image.open(path).convert('RGB')
    rgb = np.asarray(im)
    m = _keep_significant(_fragment_mask(rgb, kw.get('chroma_k', 4.0),
                                         kw.get('luma_k', 25.0),
                                         kw.get('close_r', 4)),
                          kw.get('min_frac', 0.02))
    vis = rgb.astype(np.float32).copy()
    vis[~m] = vis[~m] * 0.45 + np.array([0, 40, 90], np.float32)
    edge = m ^ _box_dilate(m, 1)
    vis[edge] = np.array([255, 0, 0], np.float32)
    Image.fromarray(vis.clip(0, 255).astype('uint8')).save(out_path, quality=92)
    return float(m.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", default="composite_layout.json")
    ap.add_argument("--out", default="transcription/4Q530_planche2_composite.jpg")
    ap.add_argument("--overlay", default=None,
                    help="write a QC image of the composite over the planche")
    ap.add_argument("--planche", default=None,
                    help="planche reproduction, required for --overlay")
    ap.add_argument("--src", default="transcription/4Q530_thumbs")
    ap.add_argument("--background", default="white", choices=["white", "black"])
    ap.add_argument("--max_dim", type=int, default=4000,
                    help="cap on the long edge of the composite")
    ap.add_argument("--chroma_k", type=float, default=4.0,
                    help="how far above the backdrop's R-B a pixel must sit to "
                         "count as leather; lower keeps more of the dark rim")
    ap.add_argument("--luma_k", type=float, default=25.0,
                    help="how far above the backdrop's brightness a neutral "
                         "pixel must sit to count as leather")
    ap.add_argument("--close_r", type=int, default=4,
                    help="closing radius, in photo px, used to bridge the rim")
    ap.add_argument("--min_frac", type=float, default=0.02,
                    help="keep components at least this fraction of the largest")
    ap.add_argument("--mask_qc", default=None, metavar="DIR",
                    help="write per-fragment mask-inspection images here and stop")
    args = ap.parse_args()
    mk = dict(chroma_k=args.chroma_k, luma_k=args.luma_k,
              close_r=args.close_r, min_frac=args.min_frac)

    L = json.load(open(args.layout, encoding="utf-8"))
    pw, ph = L["_planche"]["width"], L["_planche"]["height"]
    frags = [f for f in L["fragments"] if f.get("photo") and f.get("x") is not None]

    if args.mask_qc:
        os.makedirs(args.mask_qc, exist_ok=True)
        for f in frags:
            p = os.path.join(args.src, f"{f['photo']}.jpg")
            if not os.path.exists(p):
                continue
            out = os.path.join(args.mask_qc, f"{f['frag'].replace('+','_')}.jpg")
            cov = mask_qc(p, out, **mk)
            print(f"  {f['frag']:<14} {f['photo']}  kept {cov:.1%} of the frame -> {out}")
        return

    # Work at photograph resolution rather than planche resolution: upscale the
    # canvas by 1/scale so no fragment is downsampled.
    # Scale is per fragment, so 1/min(scale) renders the most finely photographed
    # fragment at native resolution but upsamples the coarsest ones several times
    # over. Cap the canvas so the big fragments are not blown up for nothing.
    inv = 1.0 / min(f["scale"] for f in frags)
    if max(pw, ph) * inv > args.max_dim:
        inv = args.max_dim / max(pw, ph)
    W, H = int(pw * inv), int(ph * inv)
    bg = (255, 255, 255) if args.background == "white" else (18, 18, 18)
    canvas = Image.new("RGB", (W, H), bg)

    placed, missing, boxes, masks = [], [], [], []
    for f in frags:
        p = os.path.join(args.src, f"{f['photo']}.jpg")
        if not os.path.exists(p):
            missing.append(f["frag"]); continue
        frag = cutout(p, **mk)
        # planche px -> canvas px, then photo px -> planche px
        target_w = max(1, int(frag.width * f["scale"] * inv))
        target_h = max(1, int(frag.height * f["scale"] * inv))
        frag = frag.resize((target_w, target_h), Image.LANCZOS)
        if f.get("rotation"):
            frag = frag.rotate(-f["rotation"], expand=True, resample=Image.BICUBIC)
        x, y = int(f["x"] * inv), int(f["y"] * inv)
        canvas.paste(frag, (x, y), frag)
        boxes.append((f["frag"], x, y, frag.width, frag.height))
        masks.append((f["frag"], x, y, np.asarray(frag.split()[-1]) > 128))
        placed.append(f"{f['frag']}({f['confidence'][0]})")

    # Report silhouette collisions: two fragments claiming the same parchment.
    collisions = []
    for i in range(len(masks)):
        n1, x1, y1, m1 = masks[i]
        for j in range(i + 1, len(masks)):
            n2, x2, y2, m2 = masks[j]
            ax0, ay0 = max(x1, x2), max(y1, y2)
            ax1 = min(x1 + m1.shape[1], x2 + m2.shape[1])
            ay1 = min(y1 + m1.shape[0], y2 + m2.shape[0])
            if ax1 <= ax0 or ay1 <= ay0:
                continue
            s1 = m1[ay0 - y1:ay1 - y1, ax0 - x1:ax1 - x1]
            s2 = m2[ay0 - y2:ay1 - y2, ax0 - x2:ax1 - x2]
            n = int((s1 & s2).sum())
            if n > 0:
                frac = n / min(m1.sum(), m2.sum())
                collisions.append((frac, n, n1, n2))
    collisions.sort(reverse=True)

    canvas.save(args.out, quality=92)
    print(f"composite {W}x{H} -> {args.out}")
    print(f"  placed {len(placed)}: {', '.join(placed)}")
    for f in L["fragments"]:
        if not f.get("photo"):
            print(f"  omitted {f['frag']}: {f.get('note','no photograph')}")
    if missing:
        print(f"  MISSING source images: {', '.join(missing)}")
    if collisions:
        print("  silhouette collisions (two fragments on the same parchment):")
        for frac, n, n1, n2 in collisions:
            print(f"    {n1} / {n2}: {n} px, {frac:.1%} of the smaller")
    else:
        print("  no silhouette collisions")

    if args.overlay:
        if not args.planche or not os.path.exists(args.planche):
            print("  --overlay needs --planche PATH"); return
        ref = Image.open(args.planche).convert("RGB").resize((W, H), Image.LANCZOS)
        qc = Image.blend(ref, canvas, 0.55)
        # Label each placed fragment and outline its footprint, so the editor can
        # tell which piece is which and see exactly what the layout claims.
        d = ImageDraw.Draw(qc)
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)
        except Exception:
            font = ImageFont.load_default()
        for name, x, y, w, h in boxes:
            d.rectangle([x, y, x + w, y + h], outline=(220, 30, 30), width=4)
            tw = int(d.textlength(name, font=font))
            d.rectangle([x, max(0, y - 54), x + tw + 16, max(0, y - 54) + 52],
                        fill=(220, 30, 30))
            d.text((x + 8, max(0, y - 50)), name, fill=(255, 255, 255), font=font)
        qc.save(args.overlay, quality=90)
        print(f"  QC overlay -> {args.overlay}")


if __name__ == "__main__":
    main()
