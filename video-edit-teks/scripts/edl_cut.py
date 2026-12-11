#!/usr/bin/env python3
"""edl_cut.py — eksekusi EDL (final-edit.json) menjadi first cut.

Baca EDL, potong tiap pick (re-encode, -ss/-to; BUKAN -c copy karena
stream-copy hanya memotong di keyframe), lalu gabung dengan concat
demuxer (-c copy, potongan sudah seformat).

Penggunaan:
    python3 scripts/edl_cut.py final-edit.json --out work/final.mp4
    python3 scripts/edl_cut.py final-edit.json --out work/final.mp4 --keep-segs
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run(cmd):
    print("+ " + " ".join(str(c) for c in cmd))
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
        raise SystemExit(f"gagal: {' '.join(str(c) for c in cmd[:4])} (exit {r.returncode})")
    return r


def main():
    ap = argparse.ArgumentParser(description="Eksekusi EDL menjadi first cut")
    ap.add_argument("edl", help="file final-edit.json")
    ap.add_argument("--out", required=True, help="file mp4 hasil")
    ap.add_argument("--keep-segs", action="store_true", help="jangan hapus segmen per-scene")
    ap.add_argument("--crf", default="20", help="CRF re-encode potongan (default 20)")
    args = ap.parse_args()

    edl = json.loads(Path(args.edl).read_text())
    scenes = edl.get("scenes", [])
    if not scenes:
        raise SystemExit("EDL kosong: tidak ada scenes")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="edl_cut_"))
    seg_files = []
    try:
        for i, sc in enumerate(scenes):
            pick = sc["takes"][sc["pick"]]
            seg = tmp / f"seg{i:02d}.mp4"
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                 "-ss", str(pick["start"]), "-to", str(pick["end"]),
                 "-i", pick["file"],
                 "-c:v", "libx264", "-crf", args.crf, "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-movflags", "+faststart", str(seg)])
            seg_files.append(seg)
            print(f"scene {sc.get('id', i)}: {pick['file']} {pick['start']}-{pick['end']} -> {seg.name}")
        concat = tmp / "concat.txt"
        concat.write_text("".join(f"file '{s}'\n" for s in seg_files))
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
             "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", str(out)])
        print(f"OK: {out} dari {len(seg_files)} scene")
    finally:
        if not args.keep_segs:
            for s in seg_files:
                s.unlink(missing_ok=True)
            (tmp / "concat.txt").unlink(missing_ok=True)
            tmp.rmdir()


if __name__ == "__main__":
    main()
