---
name: video-qc
description: >-
  QC gate deterministik untuk video/audio/subtitle/thumbnail sebelum
  diserahkan: ukur fakta dengan ffprobe + ffmpeg analysis filter
  (blackdetect, freezedetect, blurdetect, silencedetect, ebur128,
  signalstats, SSIM/PSNR), lalu putuskan PASS/WARN/FAIL/UNKNOWN lawan
  spesifikasi yang disebut eksplisit. Untuk output SBY (Shorts/edit
  video), cover art, dan paket delivery make.fun/bounty. Alat gratis
  dan lokal saja; tanpa akun, tanpa cloud, tanpa kredensial.
metadata:
  author: Megawati (Mission Control visual QC)
  version: 1.0.0
  created: 2026-11-20
  updated: 2026-11-20
  origin: local
  tags:
    - video-qc
    - media-qc
    - ffmpeg
    - blackdetect
    - freezedetect
    - loudness
    - ssim
    - delivery-package
    - qc-gate
    - shorts
  sources:
    - https://github.com/kajisho5/qc-skill/blob/HEAD/SKILL.md (MIT; dibaca penuh 293 baris, 20 Nov 2026 — model PASS/WARN/FAIL/UNKNOWN, inspect vs check vs validate, aturan "jangan tebak", VMAF/SSIM/PSNR, ebur128, subtitle rule, delivery_package)
    - https://github.com/kajisho5/qc-skill/blob/HEAD/docs/checks.md (MIT; dibaca 20 Nov 2026 — katalog measurement + check id, black/freeze/luminance via signalstats)
    - https://github.com/damionrashford/media-os/blob/HEAD/skills/ffmpeg-detect/SKILL.md (MIT; diadopsi jadi skill ffmpeg-detect 20 Nov 2026 — perintah detector + regex parse + gotcha)
    - https://github.com/josiahsiegel/claude-plugin-marketplace/blob/HEAD/plugins/ffmpeg-core/skills/ffmpeg-video-analysis/SKILL.md (dibaca ringkasan pencarian 20 Nov 2026 — tabel filter + ambang blackdetect/freezedetect/blurdetect)
    - https://github.com/shreshthsaini/Awesome-Perceptual-Quality/blob/HEAD/README.md (katalog 20 Nov 2026 — taksonomi FR/NR, VMAF/pyiqa/PIQ; dipakai untuk § metrik perseptual)
    - https://github.com/windcoreai/betterworld/blob/HEAD/docs/challenges/T2-evidence-verification-pipeline.md (dibaca ringkasan 20 Nov 2026 — pHash murah <0,1 ms, EXIF hanya 15–35% bertahan, deteksi AI-generated adalah arms race)
---

# video-qc (local skill — Megawati, Mahir)

## Overview

QC yang baik mengukur dulu, memutuskan kemudian — dan tidak pernah
menebak. Skill ini adalah **juri**, bukan alat ukur: alat ukurnya ada
di `ffmpeg-detect` (perintah detector) dan `visual-qc` (screenshot).
`video-qc` menambahkan yang tidak dimiliki keduanya: **spesifikasi
eksplisit + ambang batas + putusan terstruktur** atas satu file atau
satu paket delivery (video + subtitle + thumbnail + metadata).

Dua mode, jangan dicampur:

- **`inspect`** — ukur saja, tanpa putusan. Dipakai saat spesifikasi
  belum ada (file baru, belum tahu targetnya). Output = angka mentah.
- **`check` / `validate`** — ukur + bandingkan dengan `rules` yang
  disebut eksplisit oleh pemanggil. Output = PASS / WARN / FAIL /
  UNKNOWN per check + satu putusan keseluruhan.

**Aturan emas (dari qc-skill, diadopsi verbatim):** nilai yang tidak
bisa diukur adalah `null` dengan catatan, atau check-nya UNKNOWN
dengan alasan — **tidak pernah ditebak**. Check yang aturannya tidak
disebut pemanggil **tidak dijalankan**; skill ini tidak mengarang
target sendiri.

## Kapan pakai skill ini

- Video hasil edit SBY / Shorts / klip kompetisi harus lolos QC
  sebelum upload atau submit.
- Perlu jawaban "layak kirim atau tidak" dengan bukti angka, bukan
  kesan ("kayaknya bagus").
- Satu paket delivery (video + subtitle + thumbnail + metadata)
  harus divalidasi bersamaan — termasuk konsistensi antar artefak
  (mis. durasi video vs subtitle, thumbnail cocok dengan frame).
- Ada video referensi (master) dan hasil encode harus dibuktikan
  tidak rusak (SSIM/PSNR).

## Jangan pakai skill ini untuk

- **Memutuskan boleh tayang / boleh submit atau tidak** — itu
  keputusan manusia (Megawati / IDR). Skill ini memberi putusan QC;
  keputusan rilis tetap di tangan manusia.
- Mengedit / re-encode / memperbaiki media — itu kerja
  `ffmpeg-shorts` dan SBY. QC tidak pernah mengubah file yang
  diperiksa.
- Menilai isi / makna / selera (apakah hook-nya bagus, apakah
  lucu) — QC mengukur sinyal, bukan semantik.
- Screenshot / layout halaman web — itu `visual-qc`.
- Deteksi "apakah gambar ini AI-generated" sebagai vonis — tidak ada
  detector lokal yang bisa diandalkan (arms race; lihat § deteksi
  AI). Yang bisa dilakukan hanya cek sinyal pendukung (EXIF, pHash
  duplikat, C2PA bila ada).

## Konsep inti

| Istilah | Arti |
|---|---|
| `PASS` | Semua check lolos ambang. |
| `WARN` | Ada temuan di bawah ambang FAIL tapi patut dicatat (mis. 1 cue subtitle 45 karakter). |
| `FAIL` | Ada check melanggar ambang — paket TIDAK layak kirim apa adanya. |
| `UNKNOWN` | Tidak bisa diukur (filter tidak ada, file rusak, format tak didukung) + alasan. Bukan PASS. |
| Baseline | File referensi yang sudah disetujui manusia. Baseline yang belum dilihat manusia TIDAK BOLEH dipakai. |
| Delivery package | Satu kiriman = N artefak bernama (video + subtitle + thumbnail + metadata) yang divalidasi bersama. |

## Spesifikasi default (titik awal — pemanggil boleh override)

Ambang di bawah ini adalah **rekomendasi awal lokal**, bukan standar
industri. Bila kompetisi / platform menyebut angka sendiri, angka
platform yang menang. Bila pemanggil tidak menyebut angka, check itu
tidak dijalankan.

| Check | Ambang default | Perintah |
|---|---|---|
| Resolusi Shorts | 1080×1920 (9:16) | ffprobe |
| Frame rate | sama dengan sumber (±0,01 fps); curigai VFR bila `r_frame_rate ≠ avg_frame_rate` > 0,01 | ffprobe |
| Segmen hitam tunggal | maks 0,5 dtk | blackdetect |
| Total segmen hitam | maks 1,0 dtk | blackdetect |
| Freeze tunggal | maks 0,5 dtk | freezedetect |
| Total freeze | maks 1,0 dtk | freezedetect |
| Silence di tengah audio | maks 2,0 dtk (awal/akhir maks 0,5 dtk) | silencedetect |
| Loudness terpadu | −14 LUFS ±1 (YouTube/Shorts); podcast −16 LUFS ±1 | ebur128 |
| True peak | maks −1,0 dBFS | ebur128 / volumedetect |
| Luminance legal (8-bit) | Y 16–235; flag bila ada frame di luar | signalstats |
| SSIM vs master | min 0,95 | ssim filter |
| PSNR vs master | min 31 dB | psnr filter |
| VMAF vs master | min 93 — **UNKNOWN di VM ini** (libvmaf tidak ada; lihat § gotcha) | libvmaf |
| Subtitle: maks karakter/cue | 42 karakter (2 baris × 21) | parser SRT |
| Subtitle: durasi cue | 1,0–7,0 dtk; gap antar cue ≥ 0,08 dtk | parser SRT |
| Teks di frame (hook/CTA) | kontras WCAG ≥ 4,5:1; tinggi huruf ≥ 28 px pada sisi pendek 1080 px | cek manual (§ teks) |

## Alur kerja

### 1. Inspect dulu (selalu)

```bash
# Struktur file — codec, resolusi, fps, durasi, stream audio
ffprobe -v error -show_format -show_streams -of json IN.mp4

# Hitung cepat: durasi, ada audio atau tidak, VFR atau tidak
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,avg_frame_rate,codec_name \
  -of default=noprint_wrappers=1 IN.mp4
```

### 2. Jalankan detector (semua read-only, `-f null -`, file tidak berubah)

```bash
# Segmen hitam (d = durasi minimum, detik)
ffmpeg -hide_banner -i IN.mp4 -vf blackdetect=d=0.5:pix_th=0.1 -f null - 2>&1 \
  | grep black_
# → black_start:12.3 black_end:12.9 black_duration:0.6  (FAIL bila > ambang)

# Freeze frame
ffmpeg -hide_banner -i IN.mp4 -vf freezedetect=n=0.001:d=0.5 -f null - 2>&1 \
  | grep freeze_
# → freeze_start / freeze_duration / freeze_end

# Blur / blocking (skor per frame; sampling: ambil 1 frame per detik dulu)
ffmpeg -hide_banner -i IN.mp4 -vf "fps=1,blurdetect" -f null - 2>&1 \
  | grep -i blur

# Scene cut (untuk cek cut sesuai daftar potongan yang diharapkan)
ffmpeg -hide_banner -i IN.mp4 -vf "scdet=s=1:t=10" -f null - 2>&1 \
  | grep scd

# Silence audio (noise = ambang, d = durasi minimum)
ffmpeg -hide_banner -i IN.mp4 -af silencedetect=noise=-30dB:d=0.5 -f null - 2>&1 \
  | grep silence_
# silence_start selalu berpasangan dengan silence_end; file yang
# berakhir dalam silence tidak punya silence_end — pakai durasi file
# sebagai akhir sintetis, dan catat itu di laporan.

# Loudness EBU R128 + true peak
ffmpeg -hide_banner -i IN.mp4 -af ebur128=framelog=verbose -f null - 2>&1 \
  | grep -A6 'Summary:'
# Integrated loudness (I), Loudness range (LRA), True Peak

# Luminance legal range (flag frame YMIN<16 atau YMAX>235)
ffmpeg -hide_banner -i IN.mp4 \
  -vf "signalstats,metadata=mode=print:key=lavfi.signalstats.YMAX:file=ymax.log" \
  -f null -
awk -F= '$2+0 > 235 {print}' ymax.log
```

### 3. Perbandingan referensi (bila ada master)

```bash
# SSIM + PSNR sekaligus (file input di-upscale ke ukuran referensi bila lebih kecil;
# tolak bila fps berbeda atau durasi selisih > 1 frame — hasilnya UNKNOWN, bukan angka)
ffmpeg -hide_banner -i REF.mp4 -i IN.mp4 \
  -lavfi "[0:v][1:v]ssim;[0:v][1:v]psnr" -f null - 2>&1 \
  | grep -E 'SSIM|PSNR' | tail -2
# SSIM All:1.000000 = identik; PSNR average:inf = identik.
```

### 4. Subtitle (SRT)

- Parse SRT: cue harus punya `start --> end` valid, `end > start`,
  teks tidak kosong, tidak ada cue tumpang tindih.
- Cek karakter/cue dan durasi cue lawan tabel ambang.
- Cek sinkron kasar: cue pertama tidak mulai sebelum 0,2 dtk,
  cue terakhir tidak melewati durasi video + 0,5 dtk.
- Bila ada transkrip ber-waktu kata: cue tidak boleh memotong di
  tengah kata (batas cue harus di batas kata, toleransi 0,1 dtk).

### 5. Teks di frame (hook / CTA / caption)

Tidak ada OCR di skill ini — cek manual dengan cara:

1. Ekstrak frame pada detik teks muncul:
   `ffmpeg -ss T -i IN.mp4 -frames:v 1 frame.png`
2. Baca teks di frame; ukur tinggi huruf (px) dan kontras lawan
   background dengan rumus WCAG:
   `L = 0.2126R + 0.7152G + 0.0722B` (kanal dinormalisasi 0–1,
   linearisasi sRGB dulu), rasio = `(L1+0.05)/(L2+0.05)`.
3. FAIL bila rasio < 4,5:1 atau tinggi huruf < ambang peran
   (hook ≥ 48 px, CTA ≥ 36 px, caption ≥ 28 px pada sisi pendek
   1080 px).

### 6. Paket delivery — check lintas artefak

| Check lintas artefak | FAIL bila |
|---|---|
| Durasi konsisten | durasi video vs subtitle vs metadata selisih > 0,5 dtk |
| Dependensi | ada video tapi thumbnail tidak ada (bila thumbnail wajib) |
| Thumbnail cocok | thumbnail bukan frame dari video (bandingkan pHash — lihat § pHash) |
| Nama/ID cocok | play code / claim code / judul di metadata ≠ yang di brief (baca balik karakter-per-karakter) |

### 7. Tulis laporan putusan

Format laporan (satu file Markdown per QC run):

```markdown
# QC <nama-file> — <PASS|WARN|FAIL|UNKNOWN> — <tanggal WIB>
- Spec: <apa yang dicek + ambang yang dipakai>
- Measurements: <angka mentah per detector + perintah yang dijalankan>
- Findings: <kode temuan + time_sec + bukti, satu baris per temuan>
- Verdict: <putusan> — <alasan satu kalimat>
- Tindakan: <perbaiki / kirim / tanya manusia>
```

Satu FAIL = keseluruhan FAIL. UNKNOWN pada check wajib
(black/freeze/silence/loudness) = keseluruhan UNKNOWN, bukan PASS.
FAIL adalah informasi, bukan kegagalan run QC itu sendiri.

## Metrik perseptual — kapan pakai yang mana

| Metrik | Jenis | Pakai saat | Catatan lokal |
|---|---|---|---|
| pixelmatch / Playwright | piksel | regresi screenshot UI | lihat `visual-qc` |
| SSIM | full-reference | encode vs master | jalan di VM ini (filter `ssim`) |
| PSNR | full-reference | encode vs master | jalan di VM ini (filter `psnr`) |
| VMAF | full-reference | encode vs master, skor perseptual | **TIDAK jalan di VM ini** — libvmaf tidak ada |
| pHash | sidik jari | duplikat / thumbnail cocok / near-dup | hitung <0,1 ms/gambar; butuh tool kecil (ImageMagick `convert -resize 32x32 -grayscale` + DCT, atau Python `imagehash`) |
| Blur/block detect | no-reference | curiga kompresi / blur | filter ffmpeg, skor relatif — bandingkan antar file, bukan angka absolut |
| Model no-reference (pyiqa, CLIP-IQA) | no-reference | skor kualitas absolut tanpa referensi | TIDAK dipasang — butuh download bobot model; parkir sampai ada kebutuhan nyata |

## Deteksi AI / artefak gambar — batas jujur

- **Tidak ada detector lokal yang bisa memvonis "ini AI-generated".**
  Generator 2025–2026 sudah nyaris tak terbedakan dari foto; deteksi
  adalah arms race tanpa pemenang permanen.
- Sinyal pendukung yang BOLEH dilaporkan (sebagai petunjuk, bukan
  vonis): EXIF kosong / hilang (tapi 15–35% foto HP asli juga
  kehilangan EXIF penuh — jadi ini sinyal lemah), C2PA / Content
  Credentials bila ada, pHash cocok dengan gambar yang sudah dikenal,
  artefak anatomi kasat mata (jari, teks gibberish, simetri aneh).
- Bila platform / kompetisi mensyaratkan "bukan AI-generated",
  putusan akhir tetap manusia + bukti asal file (prompt, PSD/proyek,
  riwayat edit), bukan skor detector.

## Demo live — terverifikasi 20 Nov 2026 (ffmpeg 8.1.2, VM ini)

File uji dibuat lokal (`testsrc` + `sine`, 1280×720, 30 fps, 6 dtk):

| Uji | Perintah | Hasil |
|---|---|---|
| Video bersih | blackdetect + freezedetect + silencedetect | nol segmen hitam / freeze / silence (PASS) |
| Video hitam 3 dtk | blackdetect d=0.5 | `black_start:0 black_end:2.966667 black_duration:2.966667` (detector NYALA — kontrol positif) |
| Audio sine 1 dtk + hening 3 dtk | silencedetect −30 dB d=0.5 | `silence_start: 1`, `silence_end: 4.017052 \| silence_duration: 3.017052` (kontrol positif) |
| SSIM file vs dirinya | ssim filter | `SSIM All:1.000000 (inf)` |
| PSNR file vs dirinya | psnr filter | `PSNR average:inf` |
| Loudness gated sine | ebur128 | `Integrated loudness: I: -4.8 LUFS` (filter jalan; angka ini BUKAN target — file uji sengaja keras) |
| VMAF | `ffmpeg -filters \| grep libvmaf` | **0 hasil — libvmaf TIDAK ADA di build ini** → semua check VMAF = UNKNOWN |

## Gotcha

- **Output detector ada di stderr, bukan stdout.** Selalu `2>&1`
  sebelum `grep`. `-progress` tidak membawa output filter.
- **libvmaf tidak ada** di ffmpeg VM ini — jangan janjikan skor
  VMAF; SSIM/PSNR adalah pengganti lokal.
- **`silencedetect` di akhir file:** file yang berakhir dalam
  silence tidak mengeluarkan `silence_end` — sintetis dari durasi
  file dan catat.
- **Baseline dan compare harus satu lingkungan.** Font rendering
  dan sub-pixel antar OS berbeda; baseline macOS vs Linux = diff
  penuh. Sama untuk SSIM/PSNR: compare harus di mesin yang sama
  dengan encode.
- **Satu decode pass bisa memberi banyak measurement sekaligus**
  (black + freeze + luminance + integritas) — jangan decode ulang
  per check bila bisa digabung.
- **Jangan update baseline untuk menghilangkan merah.** Update
  baseline = "saya sudah lihat dan setuju ini benar", bukan
  "biar lolos".
- **QC tidak mengubah file.** Bila QC butuh file turunan (frame
  ekstrak, log), tulis ke direktori kerja terpisah, jangan timpa
  artefak asli.
- **Thumbnail Shorts:** 1080×1920; teks aman di zona tengah
  (hindari 10% tepi — terpotong UI YouTube); cek thumbnail di
  ukuran kecil (120 px) — bila tidak terbaca, FAIL.

## Aturan keras

1. Tidak ada angka tanpa perintah yang menjalankannya. UNKNOWN
   lebih baik dari angka karangan.
2. Tidak ada putusan tanpa spec eksplisit. Bila pemanggil tidak
   menyebut ambang, check itu tidak dijalankan.
3. Satu FAIL = keseluruhan FAIL. UNKNOWN pada check wajib =
   keseluruhan UNKNOWN.
4. Baseline yang belum dilihat manusia tidak boleh dipakai.
5. QC tidak mengedit, tidak re-encode, tidak memutuskan rilis.
6. Alat berbayar / cloud (Chromatic, Percy, Applitools, VMAF cloud)
   DIPARKIR — butuh akun/token; jangan dipakai tanpa perintah IDR.
7. Laporan QC selalu menyebut perintah + versi ffmpeg + tanggal,
   supaya bisa diulang siapa pun.
