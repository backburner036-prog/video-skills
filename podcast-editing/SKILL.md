---
name: podcast-editing
description: 'Edit podcast dari rekaman mentah sampai episode siap publish — semuanya lokal dengan ffmpeg + faster-whisper, tanpa Descript/Riverside/akun berbayar: potong jeda sunyi, hapus filler berbasis transkrip, denoise, EQ suara, loudness -16 LUFS (standar Apple/Spotify), musik intro/outro yang di-duck di bawah suara, chapter marker, dan export MP3. Use when the user asks to edit a podcast episode, clean up an interview recording, remove um/uh/silence, set podcast loudness, or add intro/outro music. Companion: whisper-transcribe (transkrip), video-captions (caption video dari transkrip yang sama), ffmpeg-skill (referensi ffmpeg umum).'
license: MIT
metadata:
  category: audio-editing
  level: Menengah
  built_from_scrap:
    - 'ffmpeg filters: silenceremove, afftdn, highpass, loudnorm (two-pass), sidechaincompress, amix — resep diverifikasi langsung di VM (lihat laporan R4 SBY)'
    - 'Descript podcast-edit skill (DITOLAK adopsi: butuh akun + API Descript berbayar; hanya pola workflow-nya yang dipakai: potong dari transkrip, filler di-mute dulu sebelum dihapus, tunjukkan konteks sebelum cut destruktif)'
    - 'Standar loudness podcast: -16 LUFS integrated, peak <= -1 dBTP (Apple Podcasts / Spotify)'
---

# Podcast Editing — Rekaman Mentah → Episode Siap Publish

Semua lokal, gratis, tanpa akun: **ffmpeg + faster-whisper**. Tidak ada Descript,
Riverside, atau layanan berbayar di alur ini — skill Descript resmi sengaja TIDAK
diadopsi karena butuh akun/API berbayar.

## Struktur episode target

```
intro music (ducked) + host greeting
  → segmen isi (jeda sunyi + filler dibersihkan)
    → sponsor read / jeda musik (opsional)
      → outro music fade-in + host goodbye
```

Format akhir: **MP3 192 kbps stereo, 48 kHz, -16 LUFS integrated, peak ≤ -1 dBTP**,
plus chapter marker (lihat § Chapters).

## Langkah 0 — Ukur dulu, jangan tebak

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 raw.wav
ffmpeg -i raw.wav -af loudnorm=I=-16:TP=-1:LRA=11:print_format=json -f null - 2>&1 | tail -12
ffmpeg -i raw.wav -af silencedetect=noise=-40dB:d=0.5 -f null - 2>&1 | grep -E 'silence_(start|end)'
```

Catat: durasi, loudness terukur, dan daftar jeda sunyi. Bila input stereo dua track
(host + guest terpisah), kerjakan per track lalu gabung di § Mix.

## Langkah 1 — Potong dari transkrip (bukan dari telinga)

Transkrip dulu dengan `whisper-transcribe` (word-level timestamps, `language="id"` bila
Indonesia). Aturan keras — dipinjam dari workflow Descript, tanpa Descript-nya:

1. **Filler (um, uh, anu, "ya kan", "gitu loh") di-MUTE dulu, jangan langsung dihapus.**
   Tandai segmen filler di EDL, render versi mute, dengarkan — baru hapus permanen
   bila tidak merusak kalimat.
2. **Tiap cut destruktif tunjukkan konteks 10–15 kata** di sekitar titik potong dan
   minta persetujuan user sebelum eksekusi.
3. **Potong di jeda sunyi** — titik potong harus jatuh di silence ≥ 0,3 dtk, bukan
   di tengah kata (cek `silencedetect` di langkah 0).
4. Jangan pernah ubah file mentah — semua cut ke file baru.

EDL potong (contoh, potong 00:12.5–00:18.0 dan 01:02.0–01:05.5):

```bash
ffmpeg -y -i raw.wav -af "aselect='not(between(t,12.5,18.0)+between(t,62.0,65.5))',asetpts=N/SR/TB" cut.wav
```

Untuk banyak potongan, tulis daftar segmen KEEP lalu `concat` (lebih aman daripada
rantai `aselect` panjang).

## Langkah 2 — Bersihkan jeda sunyi otomatis

```bash
# Hapus sunyi > 0,5 dtk, sisakan 0,2 dtk napas (jangan 0 — terdengar robotik)
ffmpeg -y -i cut.wav -af "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.3:stop_periods=-1:stop_threshold=-40dB:stop_silence=0.2" tight.wav
```

Batas: threshold -40 dB cocok untuk rekaman ruangan tenang; rekaman berisik (kipas,
jalan) pakai -35 dB dan denoise dulu (§ Langkah 3).

## Langkah 3 — Rantai suara (voice chain)

Urutan PENTING — jangan dibalik: **high-pass → denoise → EQ clarity → kompresor →
loudnorm**. Denoise sebelum kompresor (kompresor mengangkat noise bila dibalik).

```bash
ffmpeg -y -i tight.wav -af "\
highpass=f=80,\
afftdn=nr=12,\
equalizer=f=3000:t=q:w=2:g=2,\
acompressor=threshold=-21dB:ratio=3:attack=15:release=250:makeup=3" clean.wav
```

- `highpass=f=80` — buang dengung/gemuruh bawah.
- `afftdn=nr=12` — denoise ringan; `nr` > 20 mulai "berair"/artefak.
- EQ +3 dB di 3 kHz — clarity suara.
- `acompressor` 3:1 — ratakan pembicara pelan vs keras.

## Langkah 4 — Loudness -16 LUFS (two-pass, wajib)

```bash
# Pass 1 — ukur
ffmpeg -i clean.wav -af loudnorm=I=-16:TP=-1:LRA=11:print_format=json -f null - 2> pass1.log
# Baca input_i, input_tp, input_lra, input_thresh, target_offset dari pass1.log, lalu:
ffmpeg -y -i clean.wav -af "loudnorm=I=-16:TP=-1:LRA=11:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:linear=true" norm.wav
# (ffmpeg 8.1.2 mencetak nilai ukur sebagai input_* — itulah yang dipakai sebagai measured_* di pass 2.)
# Verifikasi pass 2
ffmpeg -i norm.wav -af loudnorm=I=-16:TP=-1:LRA=11:print_format=json -f null - 2>&1 | grep -E 'input_i|input_tp'
```

Target lolos: `input_i` ≈ -16 (±0,5 LUFS), `input_tp` ≤ -1 dBTP.

## Langkah 5 — Musik intro/outro + ducking

Musik TIDAK BOLEH menenggelamkan suara. Level: intro -22 LUFS di bawah suara,
outro fade-in di 3 detik terakhir.

```bash
# Intro 10 dtk + episode, musik di-duck saat host bicara (sidechaincompress)
ffmpeg -y -i norm.wav -i intro.mp3 -filter_complex "\
[1:a]atrim=0:10,volume=-22dB,afade=t=out:st=7:d=3[intro];\
[intro][0:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[ducked];\
[0:a][ducked]amix=inputs=2:duration=first:normalize=0[mix]" -map "[mix]" mixed.wav
# Fade-out akhir 3 dtk
ffmpeg -y -i mixed.wav -af "afade=t=out:st=$(ffprobe -v error -show_entries format=duration -of csv=p=0 mixed.wav | awk '{print $1-3}'):d=3" final.wav
```

Parameter ducking: `threshold=0.03` (suara di atas itu memicu duck), `ratio=8`,
`attack=20ms` (cepat turun), `release=300ms` (halus naik kembali).

## Langkah 6 — Export + chapters

```bash
ffmpeg -y -i final.wav -b:a 192k -ar 48000 episode.mp3
# Chapters (FFMetadata): tulis chapters.txt format ffmetadata, lalu:
ffmpeg -y -i episode.mp3 -i chapters.txt -map_metadata 1 -codec copy episode_ch.mp3
```

Format `chapters.txt`:

```
;FFMETADATA1
[CHAPTER]
TIMEBASE=1/1000
START=0
END=60000
title=Intro
```

## Checklist sebelum publish

- [ ] Durasi akhir vs target (±2 menit dari brief)
- [ ] Loudness -16 LUFS ±0,5, peak ≤ -1 dBTP (ukur ulang, § Langkah 4)
- [ ] Tidak ada sunyi > 1,5 dtk tersisa, tidak ada napas terpotong
- [ ] Filler yang dihapus tidak merusak kalimat (dengarkan 3 sambungan acak)
- [ ] Intro/outro tidak menenggelamkan suara
- [ ] MP3 192k + chapters bila episode > 10 menit

## Batas jujur

- `silenceremove` tidak bisa membedakan jeda dramatis vs jeda mati — review manual
  untuk podcast naratif.
- Filler removal otomatis penuh (tanpa review) berisiko memotong kata — selalu ada
  tahap mute-dulu (§ Langkah 1).
- Skill ini tidak menggantikan Descript Studio Sound / iZotope RX untuk rekaman
  sangat rusak (gema ruangan besar, clipping) — bila `afftdn` tidak cukup, minta
  rekaman ulang, jangan kejar dengan filter berlapis.
