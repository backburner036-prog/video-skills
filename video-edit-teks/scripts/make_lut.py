#!/usr/bin/env python3
"""make_lut.py — hasilkan LUT .cube dari parameter look (stdlib saja).

Grade sebagai teks: parameter look -> grid 3D -> file .cube yang bisa
di-diff dan di-prompt. Bukan preset pack.

Transform per grid point (urutan):
  1. (opsional --from-log slog3) S-Log3 -> linear (invers EOTF Sony, aproksimasi)
  2. look kreatif: lift bayangan, contrast (pivot 0.5), saturation, warmth (geser R/B)
  3. (bila --from-log) linear -> Rec.709 OETF (gamma ~2.4 aproksimasi)
Tanpa --from-log, langkah 1+3 dilewati: look diterapkan langsung di Rec.709.

Penggunaan:
    python3 scripts/make_lut.py --look hangat --size 33 --out luts/hangat.cube
    python3 scripts/make_lut.py --saturation 1.07 --contrast 1.13 --warmth 0.02 --lift 0.02 --out luts/custom.cube
    ffmpeg -i in.mp4 -vf "lut3d=luts/hangat.cube" out.mp4
"""
import argparse
import math

LOOKS = {
    # nilai dari cookbook rujukan (eq/curves) yang dipetakan ke parameter;
    # "netral" = punch ringan, "hangat" = sinematik hangat, "pastel" = film fade
    "netral":  dict(saturation=1.06, contrast=1.12, warmth=0.005, lift=0.02),
    "hangat":  dict(saturation=1.10, contrast=1.14, warmth=0.035, lift=0.00),
    "pastel":  dict(saturation=0.90, contrast=1.00, warmth=0.01, lift=0.055),
}


def slog3_to_linear(v):
    # Invers S-Log3 (Sony): V = 0.0112505 + 0.0117083*log10(L*55 + 0.037584)
    # dibalik -> L = (10^((V-0.0112505)/0.0117083) - 0.037584)/55
    # Di bawah lutut, pakai pendekatan linear kecil.
    if v >= 0.0112505:
        return (10 ** ((v - 0.0112505) / 0.0117083) - 0.037584) / 55.0
    return v * 0.0027


def linear_to_rec709(v):
    v = max(v, 0.0)
    if v < 0.018:
        return v * 4.5
    return 1.099 * (v ** 0.45) - 0.099


def apply_look(r, g, b, p):
    # 1. lift bayangan (angkat hitam sedikit)
    lift = p["lift"]
    r, g, b = r + lift * (1 - r), g + lift * (1 - g), b + lift * (1 - b)
    # 2. contrast pivot 0.5
    c = p["contrast"]
    r, g, b = 0.5 + (r - 0.5) * c, 0.5 + (g - 0.5) * c, 0.5 + (b - 0.5) * c
    # 3. saturation terhadap luma Rec.709
    s = p["saturation"]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    r, g, b = luma + (r - luma) * s, luma + (g - luma) * s, luma + (b - luma) * s
    # 4. warmth: merah naik, biru turun
    w = p["warmth"]
    r, b = r + w, b - w
    return (max(0.0, min(1.0, r)), max(0.0, min(1.0, g)), max(0.0, min(1.0, b)))


def main():
    ap = argparse.ArgumentParser(description="Hasilkan LUT .cube dari parameter look")
    ap.add_argument("--look", choices=sorted(LOOKS), default="netral")
    ap.add_argument("--saturation", type=float)
    ap.add_argument("--contrast", type=float)
    ap.add_argument("--warmth", type=float)
    ap.add_argument("--lift", type=float)
    ap.add_argument("--from-log", choices=["slog3"], default=None)
    ap.add_argument("--size", type=int, default=33)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    p = dict(LOOKS[args.look])
    for k in ("saturation", "contrast", "warmth", "lift"):
        v = getattr(args, k)
        if v is not None:
            p[k] = v
    n = args.size
    lines = [f"# make_lut.py look={args.look} sat={p['saturation']} con={p['contrast']} warm={p['warmth']} lift={p['lift']} from_log={args.from_log}",
             f"LUT_3D_SIZE {n}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0", ""]
    for b in range(n):
        for g in range(n):
            for r in range(n):
                rv, gv, bv = r / (n - 1), g / (n - 1), b / (n - 1)
                if args.from_log == "slog3":
                    rv, gv, bv = (slog3_to_linear(x) for x in (rv, gv, bv))
                rv, gv, bv = apply_look(rv, gv, bv, p)
                if args.from_log == "slog3":
                    rv, gv, bv = (linear_to_rec709(x) for x in (rv, gv, bv))
                lines.append(f"{rv:.6f} {gv:.6f} {bv:.6f}")
    with open(args.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"OK: {args.out} ({n}^3 = {n**3} titik, look={args.look})")


if __name__ == "__main__":
    main()
