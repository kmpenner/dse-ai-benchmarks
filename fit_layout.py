"""
Fit fragment positions to DJD Planche II by silhouette correlation.

The QC overlay shows the composite blended over the planche reproduction, so
misplacement is visible -- but reading an offset off it by eye is slow and
imprecise. The planche itself carries the answer: each fragment appears there
as a dark shape on white paper. This script cuts each photograph to its
silhouette, then slides it over the planche's ink map to find the offset (and
optionally the scale) where the two agree best.

Score is reward for landing on planche ink minus a penalty for spilling onto
bare paper, so a fragment cannot win by simply covering everything. The
correlation is done with an FFT, so the whole search space is one transform
per scale rather than a loop over offsets.

Usage:
    python fit_layout.py                      # report only, writes nothing
    python fit_layout.py --apply f16,f18,...  # write these fragments' x/y
    python fit_layout.py --fit_scale          # also search scale
"""

import argparse, json, os, collections
import numpy as np
from PIL import Image

from build_composite import cutout


def planche_ink(path, pw, ph):
    """Dark-on-white map of the plate, normalised to planche coordinates."""
    g = np.asarray(Image.open(path).convert('L').resize((pw, ph), Image.LANCZOS))
    g = g.astype(np.float32)
    paper = np.percentile(g, 98)
    return np.clip((paper - g) / max(1.0, paper - g.min()), 0, 1)


def best_offset(ink, mask, penalty, ring_cost, ring_r,
                centre=None, window=None):
    """Offset where the fragment's silhouette best matches the plate's ink.

    Two per-pixel quantities, each one FFT correlation:
      a = mean plate ink under the fragment          -- want high
      c = mean plate ink in a ring just outside it   -- want low

    The ring is the part that matters. An earlier version scored only ink
    covered versus bare paper covered, and small fragments simply parked on
    the darkest blob on the plate: sitting wholly inside a larger piece
    scores perfectly by that measure. On the plate every fragment is set off
    by white paper, so a correct placement is one whose own footprint is dark
    and whose immediate surroundings are not. Being per-pixel means, the two
    are comparable across fragment sizes and across trial scales.
    """
    target = np.asarray(ink, np.float32)
    h, w = mask.shape
    if h > target.shape[0] + 2 * ring_r or w > target.shape[1] + 2 * ring_r:
        return None
    pad = ring_r
    big = np.zeros((target.shape[0] + 2 * pad, target.shape[1] + 2 * pad), np.float32)
    big[pad:pad + target.shape[0], pad:pad + target.shape[1]] = target
    target = big
    H, W = target.shape
    if h > H or w > W:
        return None

    ring = _dilate(mask.astype(bool), ring_r) & ~mask.astype(bool)
    area, ring_area = float(mask.sum()), float(ring.sum())
    if area < 1 or ring_area < 1:
        return None

    F = np.fft.rfft2(target, s=(H, W))
    def corr(k):
        return np.fft.irfft2(F * np.fft.rfft2(k[::-1, ::-1].astype(np.float32),
                                              s=(H, W)), s=(H, W))
    A = corr(mask.astype(np.float32))[h - 1:H, w - 1:W] / area
    C = corr(ring.astype(np.float32))[h - 1:H, w - 1:W] / ring_area
    valid = (1.0 + penalty) * A - penalty - ring_cost * C

    if centre is not None and window:
        # Restrict to a neighbourhood of the fragment's current position: the
        # layout already knows roughly where each piece belongs, and the job
        # here is to refine that, not to re-solve the jigsaw.
        cx, cy = centre[0] + pad, centre[1] + pad
        keep = np.full(valid.shape, -np.inf, np.float32)
        x0, x1 = max(0, cx - window), min(valid.shape[1], cx + window + 1)
        y0, y1 = max(0, cy - window), min(valid.shape[0], cy + window + 1)
        if x1 <= x0 or y1 <= y0:
            return None
        keep[y0:y1, x0:x1] = valid[y0:y1, x0:x1]
        valid = keep
    i = int(np.argmax(valid))
    y, x = divmod(i, valid.shape[1])
    return x - pad, y - pad, float(valid[y, x])


def _dilate(m, r):
    out = m.copy()
    for axis in (0, 1):
        acc = out.copy()
        for k in range(1, r + 1):
            acc |= np.roll(out, k, axis)
            acc |= np.roll(out, -k, axis)
        out = acc
    return out


def joint_fit(ink, pieces, penalty, ring, ring_r, window, mults, passes=3):
    """Fit fragments that share one plate blob, by competition for ink.

    Where several fragments are printed touching -- f7/f8/f9 are the three
    surviving stretches of column ii, set one below the next -- the plate
    shows a single connected shape, and no bounding box can say where one
    piece ends and the next begins. What can say it is exclusion: two pieces
    of leather cannot occupy the same spot. So fit them in turn, each against
    the ink its neighbours have not already claimed, and repeat until the
    assignment stops moving. A piece that tries to sit on top of another finds
    no reward there and slides off to the ink that is still free.
    """
    state = {p["frag"]: (p["x"], p["y"], p["scale"]) for p in pieces}
    for pass_i in range(passes):
        moved = 0
        for p in pieces:
            claimed = np.zeros(ink.shape, bool)
            for q in pieces:
                if q["frag"] == p["frag"]:
                    continue
                qx, qy, qs = state[q["frag"]]
                a = _alpha(q, qs)
                h, w = a.shape
                y0, x0 = max(0, qy), max(0, qx)
                y1, x1 = min(ink.shape[0], qy + h), min(ink.shape[1], qx + w)
                if y1 > y0 and x1 > x0:
                    claimed[y0:y1, x0:x1] |= a[y0 - qy:y1 - qy, x0 - qx:x1 - qx]
            residual = ink * np.where(claimed, 0.0, 1.0).astype(np.float32)
            px, py, ps = state[p["frag"]]
            best = None
            for m in mults:
                s2 = p["scale"] * m
                a = _alpha(p, s2).astype(np.float32)
                r = best_offset(residual, a, penalty, ring, ring_r,
                                centre=(px, py), window=window)
                if r and (best is None or r[2] > best[2]):
                    best = (r[0], r[1], r[2], s2)
            if best:
                if (best[0], best[1]) != (px, py) or best[3] != ps:
                    moved += 1
                state[p["frag"]] = (best[0], best[1], best[3])
        if not moved:
            break
    return state


_ALPHA_CACHE = {}


def _alpha(f, scale):
    """Fragment silhouette at a given scale, rotated as the layout specifies.

    The rotation matters here, not just at render time: f13 is photographed
    upside down relative to the plate, and fitting its unrotated silhouette
    would match it to a shape it does not have.
    """
    rot = f.get("rotation") or 0
    key = (f["photo"], round(scale, 4), rot)
    if key not in _ALPHA_CACHE:
        rgba = cutout(os.path.join(_SRC, f["photo"] + ".jpg"))
        tw = max(1, int(rgba.width * scale)); th = max(1, int(rgba.height * scale))
        rgba = rgba.resize((tw, th), Image.LANCZOS)
        if rot:
            rgba = rgba.rotate(-rot, expand=True, resample=Image.BICUBIC)
        _ALPHA_CACHE[key] = np.asarray(rgba.split()[-1]) > 128
    return _ALPHA_CACHE[key]


_SRC = "transcription/4Q530_thumbs"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", default="composite_layout.json")
    ap.add_argument("--planche",
                    default="transcription/DJD31_planches/DJD31_Planche_II_400dpi_content_upright.png")
    ap.add_argument("--src", default="transcription/4Q530_thumbs")
    ap.add_argument("--penalty", type=float, default=0.6,
                    help="cost of covering bare paper, relative to ink reward")
    ap.add_argument("--ring", type=float, default=2.0,
                    help="cost of plate ink in the ring just outside the "
                         "fragment; this is what forces a shape match "
                         "instead of a hunt for dark pixels")
    ap.add_argument("--ring_r", type=int, default=10,
                    help="ring width in planche px")
    ap.add_argument("--window", type=int, default=70,
                    help="search radius in planche px around the current x,y")
    ap.add_argument("--fit_scale", action="store_true")
    ap.add_argument("--scales", default="0.85,0.9,0.95,1.0,1.05,1.1,1.15",
                    help="multipliers on each fragment's current scale")
    ap.add_argument("--joint", default="",
                    help="comma-separated fragments printed as one plate blob; "
                         "fit them against each other rather than one at a time")
    ap.add_argument("--apply", default="",
                    help="comma-separated fragments to write back (or 'all')")
    args = ap.parse_args()

    global _SRC
    _SRC = args.src

    L = json.load(open(args.layout, encoding="utf-8"), object_pairs_hook=collections.OrderedDict)
    pw, ph = L["_planche"]["width"], L["_planche"]["height"]
    ink = planche_ink(args.planche, pw, ph)
    mults = [float(s) for s in args.scales.split(",")] if args.fit_scale else [1.0]
    apply_to = set(x.strip() for x in args.apply.split(",") if x.strip())

    if args.joint:
        want = [x.strip() for x in args.joint.split(",") if x.strip()]
        pieces = [f for f in L["fragments"] if f["frag"] in want]
        st = joint_fit(ink, pieces, args.penalty, args.ring, args.ring_r,
                       args.window, mults)
        print(f"{'frag':<14}{'now':>14}{'fit':>14}{'scale':>18}")
        for p in pieces:
            x, y, s2 = st[p["frag"]]
            print(f"{p['frag']:<14}{f'{p['x']},{p['y']}':>14}{f'{x},{y}':>14}"
                  f"{f'{p['scale']} -> {s2:.3f}':>18}")
            if p["frag"] in apply_to or "all" in apply_to:
                p["x"], p["y"], p["scale"] = int(x), int(y), round(s2, 3)
        if apply_to:
            json.dump(L, open(args.layout, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            open(args.layout, "a").write("\n")
            print(f"\nwrote {args.layout}")
        return

    print(f"{'frag':<14}{'now':>12}{'fit':>12}{'move':>12}{'scale':>16}")
    for f in L["fragments"]:
        if not f.get("photo") or f.get("x") is None:
            continue
        best = None
        for m in mults:
            s = f["scale"] * m
            a = _alpha(f, s)
            r = best_offset(ink, a.astype(np.float32), args.penalty,
                            args.ring, args.ring_r,
                            centre=(f["x"], f["y"]), window=args.window)
            if r is None:
                continue
            x, y, sc = r
            if best is None or sc > best[2]:
                best = (x, y, sc, s, m)
        if best is None:
            print(f"{f['frag']:<14}  photograph larger than the plate; skipped")
            continue
        x, y, _, s, m = best
        dx, dy = x - f["x"], y - f["y"]
        note = f"{f['scale']:.3f}" + (f" -> {s:.3f} (x{m})" if m != 1.0 else "")
        star = "  <-- applied" if (f["frag"] in apply_to or "all" in apply_to) else ""
        print(f"{f['frag']:<14}{f'{f['x']},{f['y']}':>12}{f'{x},{y}':>12}"
              f"{f'{dx:+d},{dy:+d}':>12}{note:>16}{star}")
        if f["frag"] in apply_to or "all" in apply_to:
            f["x"], f["y"] = int(x), int(y)
            if args.fit_scale:
                f["scale"] = round(s, 3)

    if apply_to:
        json.dump(L, open(args.layout, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        open(args.layout, "a").write("\n")
        print(f"\nwrote {args.layout}")


if __name__ == "__main__":
    main()
