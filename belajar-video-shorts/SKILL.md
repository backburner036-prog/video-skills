---
name: belajar-video-shorts
description: "Playbook belajar bikin video BOT untuk lane IDR: inventaris pipeline Shorts yang sudah jalan di VM (Shorts 1-7, Remotion capung, SBY), teknik word-by-word highlight (karaoke caption) yang dipelajari di latihan 1, pola hook Shorts viral, dan kapan memakai skill video lain yang sudah ada (ffmpeg-shorts, video-captions, video-qc, viral-youtube-shorts, remotion-*). Dipakai tiap kali BOT bikin atau belajar bikin video Shorts/demo/hackathon. Gratis, lokal, tanpa akun baru, tanpa bayar."
---

# Belajar Bikin Video — Playbook Lane Video IDR

> **Dibuat 3 Des 2026, side chat "Belajar Bikin Video — BOT" (perintah IDR 09:03 WIB).**
> Tujuan: BOT bisa bikin video sendiri buat lane IDR — YouTube Shorts faceless
> (niche "Money in 30 Seconds", channel AKSARA YAYA), video demo hackathon
> (ETHGlobal, SLAY HACKS, QNX, Ghostboard/Kiroween), dan video entri make.fun.
> Semua gratis + jalan di VM ini. Jangan daftar akun baru, jangan bayar apa pun,
> jangan upload ke channel IDR tanpa persetujuan IDR.

## 1. Inventaris — apa yang sudah bisa (3 Des 2026)

### Lane YouTube Shorts "Money in 30 Seconds" (channel AKSARA YAYA)
- Lokasi: `~/workspace/youtube-shorts/money-30-seconds/` — naskah
  `scripts-3-shorts.md`, `scripts-batch2.md`, `scripts-batch3-short7.md`;
  builder `build_short1.py`, `build_short23.py`, `build_short456.py`,
  `build_short7.py`; QC `qc-report-*.md`; jadwal `schedule.md`.
- Format kunci: 1080x1920, 30–40 detik, faceless, teks + grafik animasi,
  VO edge-tts gratis `en-US-ChristopherNeural`, caption burn-in, h264 + AAC,
  faststart. AI use saat upload: No. Not Made for Kids. Public.
- Short 1–3 tayang 28 Nov 2026 (Short 1: "Your $100 from 2000 is worth $53 now",
  123 views di cek 48 jam — pola pemenang). Short 4 tayang 2 Des
  ("$1,000 from 2010 is worth $677 now"). Short 5: 3 Des 19:00 WIB.
  Short 6: 4 Des. Short 7: 7 Des. Short 8/9: 9/11 Des. Evaluasi format: 12 Des 20:00 WIB.
- Pola pemenang (dari data): hook angka konkret + dulu vs sekarang +
  loss aversion ("duit lo menyusut"). JANGAN ulangi pola Short 2/3
  (rumus abstrak dulu, baru angka — cuma 2 views).
- Aturan feed: frame 1 = hook teks besar + angka, tanpa intro; re-hook tiap
  ≤4 detik; loop tertutup (kalimat akhir nyambung ke hook); caption terbaca di
  540px; judul 30–50 karakter; teks hook/angka WAJIB di area bersih.
- Short 7 = tes kinetic typography (count-up, bar chart tumbuh, kata hook pop,
  aurora bergerak, progress bar). Render frame-per-frame 24 fps Pillow +
  ffmpeg 8.1.2, 33,88 dtk, 2,8 MB, QC lolos 0 frame beku (definisi
  freezedetect n=0,001). Pelajaran QC-nya: v1 hold mati ~2,9 dtk di hook;
  v2 hook satu baris meluber keluar frame — dipecah 3 baris di v3.
  Remotion TIDAK jadi dipakai untuk Short 7 — render frame Pillow lebih
  deterministik dan sudah terbukti jalan.

### SBY — video editor Mission Control
- Persona SBY (dulu Cipu): video editor tim. Sertifikasi video-remotion 100%
  (Gelombang 2, 20 Nov 2026). Karya: Kiln promo (Remotion 9 scene, 900 frame,
  30 dtk), Solmar City teaser (15 dtk), "Mencari Capung di Sawah" (20 dtk,
  Remotion + musik CC BY "At Rest" Kevin MacLeod), film wmiosd "SINYAL"
  (97,72 dtk) + "1931 Bayangan" (188 dtk). Utang video: demo Codegeist
  Fase 2 (deadline 23 Des 2026, target internal 15 Des).
- SBY idle sejak 21 Nov (sprint pecah telor) — lane video Shorts jalan di
  tangan BOT utama, bukan SBY, sejak 28 Nov.

### Tool yang terbukti jalan di VM ini
- `ffmpeg 8.1.2` (libx264, libass, freezedetect/blackdetect/silencedetect) +
  `ffprobe` — render + QC. `Pillow 10.2.0` + `numpy` — render frame.
- `edge-tts 7.3.1` di `~/workspace/youtube-shorts/tts-venv/` — VO gratis
  (en-US-ChristopherNeural untuk Shorts Inggris). Perintah:
  `edge-tts --voice en-US-ChristopherNeural --text "..." --write-media out.mp3`
  (JANGAN pakai `--file` bareng `--text` — konflik).
- `Remotion 4.0.544` — proyek `~/workspace/capung-video/` (20 dtk, 1280x720,
  30fps, Ken Burns + dip-to-black + progress bar). node_modules di-symlink
  dari `~/workspace/remotion-smoke-test/`; TMPDIR wajib
  (`export TMPDIR=$HOME/workspace/tmp`) karena /tmp penuh.
- Font: DejaVu Sans Bold/Regular (`/usr/share/fonts/truetype/dejavu/`),
  Noto Sans. Selalu ukur lebar teks sebelum render (lihat §4).

### Yang masih lemah (sebelum latihan 1)
- Belum ada teknik **word-by-word highlight** (karaoke caption — kata yang
  diucapkan menyala, gaya Shorts viral). Caption lane masih per kalimat.
- Timing kata masih perkiraan (proporsional panjang karakter), bukan timestamp
  ucapan beneran.
- Belum ada workflow video demo hackathon (screen recording app + narasi) dan
  belum ada template video entri make.fun.
- Musik: cuma CC BY Kevin MacLeod yang sudah dipakai; belum ada bank musik
  bebas lisensi yang rapi.

## 2. Riset — tools + workflow (3 Des 2026)

### Yang gratis + jalan di VM ini
- **Pillow frame-per-frame + ffmpeg** (dipakai lane Shorts): paling deterministik
  untuk teks/angka animasi. Kelemahan: render lambat (~763 frame 1080x1920
  ≈ 4–5 menit), tiap gaya baru = kode baru.
- **Remotion (React + Node)**: deklaratif, enak untuk scene kompleks + caption
  sinkron (skill `remotion-captions`, `remotion-best-practices`). Sudah terbukti
  di capung-video. Kelemahan: butuh node_modules besar + render via Chromium.
- **ffmpeg drawtext/zoompan/subtitles (libass)**: cepat untuk crop vertikal,
  burn-in SRT, Ken Burns (skill `ffmpeg-shorts`). drawtext susah untuk layout
  kompleks + highlight kata-per-kata → pakai Pillow untuk itu.
- **edge-tts**: VO gratis, tanpa API key. Alternatif lokal: faster-whisper
  untuk transkrip + timestamp kata (skill `video-captions` — venv
  `~/workspace/voice/stt-tts/venv/`, model diunduh sekali lalu offline).
- **Manim**: animasi matematika/penjelasan (skill `manim-video` bila ada) —
  overkill untuk Shorts uang, cocok untuk video demo konsep.
- Repo GitHub relevan (ditemukan 3 Des 2026, belum diuji semua — JANGAN klaim
  sudah jalan sebelum dites live): `aegntic/yt-empire` (skill video-editor
  Shorts 9:16, MoviePy + Pexels B-roll), `baerozgaarmard/ultimate-faceless-shorts-pipeline`
  (deterministic, Kokoro TTS lokal + faster-whisper + Three.js + FFmpeg, $0 API),
  `fahmid-juboraj/reelforge` (kinetic typography + caption kata-per-kata,
  butuh GPU OpenGL 3.3 — VM ini belum tentu cocok).

### Yang butuh bayar / GPU / HP — JANGAN dipakai tanpa perintah IDR
- ElevenLabs / HeyGen / CapCut Pro / Runway / Pika / Sora: berbayar atau
  butuh akun + kredit. HeyGen cuma untuk kontes spesifik bila IDR perintahkan.
- GPU cloud (Kaggle dkk): render video berat — belum dibutuhkan; Pillow +
  Remotion cukup untuk Shorts.
- CapCut HP: edit cepat + template viral, tapi butuh HP IDR — bukan jalur BOT.

### Pola Shorts viral (riset 3 Des 2026 — faceless.mov, revid.ai, autora.live)
- Hook 0–3 detik menentukan segalanya: retensi <40% di 3 detik pertama =
  distribusi berhenti. VVSA (viewed vs swiped away) adalah gerbang:
  <60% cenderung flop, 70–90% cenderung breakout.
- Formula hook yang jalan: angka spesifik yang melawan ekspektasi
  ("Specific Data Anomaly"), "Stop doing X", "X tidak mau lo tahu",
  dan **seamless loop** (kalimat akhir nyambung ke hook — naikin
  average percentage viewed lewat tontonan ulang).
- Struktur: hook (0–3 dtk) → janji (3–8 dtk) → isi cepat, fakta berurutan
  (8–55 dtk) → CTA + share trigger (5 dtk terakhir).
- Data Revid (176.367 TikTok, Okt 2025–Okt 2026): video faceless median
  114K views vs 67K yang tampil muka; 17,4% tembus 1 juta views.
- Konsistensi format > ganti-ganti gaya tiap video. Rotasi animasi cuma
  per batch, dan WAJIB info IDR dulu sebelum ganti gaya (perintah 2 Des).

## 3. Latihan 1 — word-by-word highlight (3 Des 2026) — SELESAI, QC LOLOS

Teknik baru yang dipelajari: caption karaoke — kata yang sedang diucapkan
menyala emas + underline + naik 6px, kata yang sudah lewat putih, kata yang
belum abu-abu.
File: `~/workspace/belajar-video/latihan-1-word-highlight/`
(`build_latihan1.py`, `latihan-1-word-highlight.mp4` v2, `qc-latihan-1.md`).
Naskah + VO dipakai ulang dari Short 5 ("Your $50,000 salary needs $93,500
today", BLS CPI-U terverifikasi) — file lane TIDAK diotak-atik, VO dicopy.

**Hasil v2 (final):** 1080x1920, 31,79 dtk, 3,3 MB, h264 + AAC, faststart.
ffprobe lolos; freezedetect n=0,001 = **0 beku**; 5 frame dibaca visual
(t=2/8/12/24/31) — hook muat, kata aktif rapi, tidak ada teks meluber/menimpa.
Detail + riwayat v1→v2 ada di `qc-latihan-1.md`.

**3 cacat v1 yang diperbaiki (ini pelajaran utamanya):**
1. Kata aktif JANGAN diperbesar — menimpa tetangga. Highlight = warna +
   underline + naik, ukuran tetap.
2. Teks besar WAJIB auto-fit ke ≤980px — kalau tidak, mentok/kepotong tepi.
3. Bersihkan token "—" dari naskah caption sebelum `split()`.
4. (Bonus) Pergantian kata saja tidak cukup lawan freezedetect — butuh gerak
   kontinu (aurora kuat + napas ±2,5% + sweep bar).

**Batasan jujur:** timing kata masih perkiraan proporsional panjang karakter,
bukan timestamp ucapan — sinkron eksak butuh faster-whisper (latihan 2).

## 4. Aturan keras (pelajaran dari QC — baca sebelum render apa pun)

1. **Ukur teks sebelum render.** `draw.textlength()` tiap teks besar;
   auto-fit: turunkan font sampai lebar ≤980px di frame 1080px. Teks besar
   tanpa ukur = meluber keluar frame (Short 7 v2, latihan 1 v1).
2. **Kata aktif JANGAN digambar lebih besar dari kata lain** dengan anchor
   tengah — lebarnya berubah, slot-nya tidak, hasilnya kata menimpa tetangga
   ("needninety-three", "Samelifestyle"). Highlight = warna emas + underline
   + naik 6px, ukuran font TETAP SAMA.
3. **Jangan jadikan tanda baca berdiri sendiri sebagai "kata".** Token "—"
   dari `split()` jadi kata sendiri yang disorot. Bersihkan naskah caption
   dulu (`" — "` → `" "`).
4. **Sesuatu harus bergerak di TIAP frame.** freezedetect n=0,001 d=0,5
   menandai ruas ≥0,5 dtk yang nyaris tidak berubah. Pergantian kata
   (lompatan warna sesaat) TIDAK cukup — butuh gerak kontinu: aurora
   (alpha ≥90, cepat), napas teks besar ±2,5%, sweep bar, atau progress bar.
   Ambang n=0,02 TIDAK realistis untuk tipografi flat (Short 7 sudah
   membuktikan: butuh perubahan ~5 level abu-abu di SELURUH frame tiap
   frame) — pakai definisi "tidak berubah sama sekali" (n=0,001).
5. **Timing kata proporsional = perkiraan, bukan sinkron.** Bagi durasi
   kalimat ke kata proporsional panjang karakter. Sinkron eksak butuh
   word-level timestamps dari faster-whisper (skill `video-captions`) —
   itu latihan berikutnya, jangan klaim sinkron sebelum diukur.
6. **QC wajib sebelum klaim lolos:** ffprobe (1080x1920, h264+AAC, 30–40 dtk,
   faststart), freezedetect n=0,001 (0 beku), silencedetect (jeda wajar =
   GAP antar kalimat, bukan audio hilang), baca visual frame di ≥6 timestamp
   (hook, tiap segmen, akhir) — teks terbaca, tidak meluber, tidak menimpa.
   Tulis `qc-*.md` dengan angka, bukan kesan.
7. **Pisahkan file latihan dari file lane.** Latihan di
   `~/workspace/belajar-video/` — JANGAN timpa `short*.mp4` lane Shorts.
   Upload HANYA atas perintah IDR.

## 5. Peta skill yang sudah ada (pakai ini dulu, jangan bikin duplikat)

- `ffmpeg-shorts` — crop vertikal, burn-in SRT, kompresi, QC dasar.
- `video-captions` — transkrip faster-whisper + timestamp kata + burn-in ASS.
- `video-qc` — gate QC deterministik (black/freeze/blur/silence/loudness).
- `viral-youtube-shorts` — naskah + hook + VVSA + monetisasi Shorts.
- `video-hooks` / `viral-short-form-ideas` — ide + formula hook.
- `short-video-distribution` — distribusi ke TikTok/Shorts/Reels (butuh
  persetujuan eksplisit IDR untuk tiap caption + privasi + waktu).
- `remotion-*` — Remotion: create, captions, render, best-practices.
- `video-thumbnails` — thumbnail. `video-edit-teks` — edit berbasis teks.
- Skill ini (`belajar-video-shorts`) = catatan belajar + playbook lane,
  BUKAN pengganti skill-skill di atas.

## 6. Berikutnya (belum dikerjakan)

- Latihan 2: sinkron kata eksak pakai faster-whisper (skill `video-captions`)
  — ganti timing proporsional dengan timestamp beneran, ukur selisihnya.
- Latihan 3: video demo hackathon — screen recording + narasi + teks
  (template untuk ETHGlobal / SLAY HACKS / QNX / Kiroween).
- Latihan 4: terapkan word-highlight ke Short 8/9 (Batch 3) bila evaluasi
  12 Des setuju — putusan di tangan IDR, bukan BOT.
- Bank musik bebas lisensi (CC0/CC BY) yang rapi + atribusi.
- **Date Vlog (3 Des 2026):** prompt pack 4 segmen tersimpan di
  `~/workspace/belajar-video/date-vlog/` + pipeline gabung
  (`assemble_date_vlog.py`, dites dengan klip sintetis: 41,20 dtk, slide
  0,45 dtk + whoosh + grade CCD jalan). 4 segmen BELUM di-generate —
  butuh foto referensi + tool web gratis (Flow/Dreamina); VM tidak bisa
  image-to-video face-lock. HeyGen habis kuota (0/5).
