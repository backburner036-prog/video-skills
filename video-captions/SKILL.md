---
name: video-captions
description: 'Add burned-in captions to a video by transcribing its speech locally (faster-whisper) and burning styled, accurately-timed subtitles into it (ffmpeg + libass). Use when the user wants to caption or subtitle a video file: "add captions", "caption this video", "TikTok-style captions", "3 words at a time", "captions on a rounded pill", "just give me an SRT". Fully offline after a one-time model download; no API key, no cloud. Companion: whisper-transcribe (transcript text only), ffmpeg-skill (general ffmpeg), remotion-captions (captions inside Remotion/React video), viral-captions-and-ctas (caption copy/CTA wording, not burn-in).'
license: MIT
metadata:
  category: video-editing
  level: Menengah
  adapted_from:
    - katareayush/video-captions (MIT, 9 stars, 2026-09-15) — workflow + style flags + pill preset
  adaptation_note: 'SKILL.md sumber bergantung pada folder scripts/ repo (caption.py, transcribe.py, build_captions.py); sesuai aturan instalasi (hanya file SKILL.md root yang disalin), skill ini ditulis ulang mandiri: transkrip via faster-whisper Python yang sudah terpasang di VM, ASS dibangun dari SRT dengan skrip inline, burn via ffmpeg subtitles filter. Tidak ada pitch produk berbayar di sumber maupun di sini.'
---

# Video Captions — Caption Video, Lokal, Offline

Transkrip ucapan video secara lokal (faster-whisper, word-level timestamps) lalu burn
caption bergaya ke dalam video (ffmpeg + libass). Setelah unduh model sekali, semuanya
offline. Tanpa API key, tanpa cloud, tanpa watermark.

## Prasyarat (cek sekali)

```bash
ffmpeg -version | head -1            # butuh ffmpeg dengan libass
~/workspace/voice/stt-tts/venv/bin/python -c "import faster_whisper; print(faster_whisper.__version__)"
ffmpeg -filters 2>/dev/null | grep -c subtitles   # harus >= 1 (libass)
```

Bila `subtitles` filter tidak ada, install ffmpeg build dengan libass
(`sudo apt install ffmpeg` di Linux sudah termasuk libass).

## Alur — 3 langkah

### 1. Transkrip ke SRT (word-level)

```bash
cd ~/workspace/tmp   # kerja di scratch, jangan di folder skill
# JEBAKAN VM (faster-whisper 1.2.1 + av 19.0.2): transcribe(path) gagal dengan
# "TypeError: open() got an unexpected keyword argument 'metadata_errors'".
# Jalan pintas terverifikasi: decode ke raw PCM 16 kHz mono via ffmpeg, lalu
# oper ndarray ke transcribe() — JANGAN oper path file langsung.
ffmpeg -y -v error -i input.mp4 -ar 16000 -ac 1 -f f32le input.raw
~/workspace/voice/stt-tts/venv/bin/python - <<'EOF'
import numpy as np
from faster_whisper import WhisperModel
audio = np.fromfile("input.raw", dtype=np.float32)
model = WhisperModel("small", device="cpu", compute_type="int8")  # ganti "medium"/"large-v3-turbo" bila audio sulit
segments, _ = model.transcribe(audio, language="id", word_timestamps=True,
                               initial_prompt="GTA 6, Lucia, Shorts")  # initial_prompt = konteks nama/brand agar tidak salah dengar
def fmt(t):
    h, m, s = int(t//3600), int(t//60 % 60), t % 60
    return f"{h:02d}:{m:02d}:{s:05.2f}".replace(".", ",")
with open("input.srt", "w") as f:
    for i, seg in enumerate(segments, 1):
        f.write(f"{i}\n{fmt(seg.start)} --> {fmt(seg.end)}\n{seg.text.strip()}\n\n")
print("SRT ditulis")
EOF
```

- **Model:** default `small` sudah akurat. Audio sulit / aksen berat / minta sempurna →
  `medium` atau `large-v3-turbo` (model ada di `~/workspace/voice/stt-tts/models/`).
  Cepat/ringan → `base`.
- **Bahasa:** auto-detect default; paksa dengan `language="id"` / `"en"` bila deteksi meleset.
- **Konteks adalah tuas terbesar:** isi `initial_prompt` dengan nama orang, brand, produk,
  topik — kata-kata itu tidak akan salah dengar.
- **Terjemahan:** `task="translate"` menghasilkan caption Inggris dari bahasa apa pun.

### 2. SRT → ASS bergaya (skrip inline, tanpa dependensi baru)

```bash
~/workspace/voice/stt-tts/venv/bin/python - <<'EOF'
# srt_to_ass.py inline — ubah STYLE di bawah sesuai permintaan user.
# PENTING: baris Style WAJIB berisi SEMUA 23 field sesuai urutan Format
# (Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour,
# BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing,
# Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV,
# Encoding). Style yang field-nya tidak lengkap DITOLAK DIAM-DIAM oleh libass
# — video keluar tanpa caption sama sekali (terbukti di uji L1, 20 Nov 2026).
STYLE = "DejaVu Sans,28,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,2,10,10,40,1"
srt = open("input.srt").read().strip().split("\n\n")
out = ["[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n",
       "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
       f"Style: Default,{STYLE}\n",
       "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"]
def conv(t):  # SRT 00:00:01,234 -> ASS 0:00:01.23
    h, m, s = t.split(":")
    return f"{int(h)}:{m}:{s.replace(',', '.')[:-1]}"
for block in srt:
    lines = block.split("\n")
    start, end = lines[1].split(" --> ")
    text = " ".join(lines[2:]).replace("\n", " ")
    out.append(f"Dialogue: 0,{conv(start)},{conv(end)},Default,,0,0,0,,{text}\n")
open("input.ass", "w").write("".join(out))
print("ASS ditulis")
EOF
```

### 3. Burn ke video

```bash
ffmpeg -y -i input.mp4 -vf "ass=input.ass" -c:a copy input_captioned.mp4
```

Verifikasi: `ffprobe -v error -show_entries format=duration -of csv=p=0 input_captioned.mp4`
dan tonton 5 detik pertama (`ffmpeg -ss 0 -t 5 -i input_captioned.mp4 -c copy cek.mp4`).

## Gaya — terjemahkan kata user ke STYLE

STYLE adalah 23 field posisi (lihat § langkah 2). Yang paling sering diubah:
field 2 = Fontname, field 3 = Fontsize, field 4 = PrimaryColour (BGR `&HBBGGRR&`,
kuning = `&H00FFFF&`), field 6 = OutlineColour, field 9 = Bold (`-1` = tebal),
field 17 = Outline (ketebalan), field 18 = Shadow, field 19 = Alignment
(2 = bawah-tengah, 5 = tengah, 8 = atas-tengah), field 22 = MarginV.

| Permintaan user | Ubah di STYLE |
|---|---|
| "big bold yellow captions at the top" | Fontsize=36, Bold=-1, PrimaryColour=`&H00FFFF&`, Alignment=8 |
| "clean minimal, no shadow" | Shadow=0, Outline=1 |
| "white text, thick black outline" | PrimaryColour=`&HFFFFFF&`, OutlineColour=`&H000000&`, Outline=4 |
| "put them in the middle, nice and small" | Alignment=5, Fontsize=20 |
| "TikTok / karaoke / word by word" | Word-by-word butuh ASS per-kata: pecah segmen jadi event per kata dari `word_timestamps` (lihat § Word-by-word) |
| "just give me an SRT file" | Berhenti di langkah 1 — jangan burn |
| "caption all videos in this folder" | Loop langkah 1–3 per file |
| "it's in Hindi, give me English subtitles" | `task="translate"` di langkah 1 |
| "fix wrong words, then burn" | User koreksi `input.srt` dulu, lalu lanjut langkah 2–3 (tanpa transkrip ulang) |

Posisi (`Alignment`): 1=kiri-bawah, 2=tengah-bawah, 3=kanan-bawah, 5=tengah, 8=atas-tengah.
Warna ASS adalah BGR hex `&HBBGGRR&` (kuning = `&H00FFFF&`, bukan `FFFF00`).

## Preset `pill` — caption editorial di atas piringan bulat

Tiga kata lowercase per kartu di atas piringan gelap membulat, satu kata aksen tiap kartu
kelima. Untuk footage terang (piringan pucat akan larut). Implementasi: di langkah 2,
pecah teks jadi kartu 3 kata, dan set STYLE: BorderStyle=4 (kotak latar),
BackColour=`&HCC000000&` (hitam ~80% opak), Fontsize=46, PrimaryColour=`&HFFF5E6&`
(krem). Radius membulat penuh tidak didukung ASS — piringan "membulat" didekati
dengan padding + BackColour; bila butuh pill pixel-perfect, render overlay PNG
via Pillow lalu `ffmpeg -i video -i pill.png -filter_complex overlay`.

## Word-by-word (gaya TikTok)

Ganti langkah 1–2: simpan `word_timestamps` dari faster-whisper, tulis satu event ASS
per kata (start/end per kata), kata aktif diberi warna aksen via override
`{\c&H00FFFF&}kata{\c}`. Efek "pop" kata aktif: tambahkan `{\fs40}` pada kata aktif
dan `{\fs28}` pada sisanya.

## Batas jujur

- ASS tidak bisa menggambar piringan benar-benar membulat — lihat § pill.
- Font default skill ini `DejaVu Sans` (terpasang di VM). Font harus tersedia di sistem
  (`fc-list | grep -i <nama>`); bila tidak ada, pasang `.ttf` lalu `fc-cache -f`,
  atau set field Fontname ke font yang ada. Jangan pakai `Arial` di Linux — tidak
  terpasang dan libass fallback-nya tidak bisa diandalkan untuk ASS (terbukti di uji L1).
- Jalan pintas bila ASS bermasalah: burn langsung dari SRT tanpa ASS —
  `ffmpeg -y -i input.mp4 -vf "subtitles=input.srt:force_style='FontName=DejaVu Sans,FontSize=28,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,Outline=2,Shadow=1,Bold=1'" -c:a copy out.mp4`
  (terverifikasi di uji L1). Kehilangan kontrol pill/word-by-word, tapi selalu jalan.
- Transkrip tetap bisa salah dengar nama/istilah — selalu tawarkan koreksi SRT
  sebelum burn untuk video yang dipublish.
- Jangan burn caption ke video final make.fun tanpa persetujuan IDR (aturan lane).
