---
name: video-edit-teks
description: 'Edit video talking-head / demo / launch dari raw takes tanpa NLE — editnya berupa teks: transkrip word-level, EDL JSON, LUT .cube, dan cue sheet. Gunakan saat ada beberapa take per scene yang harus dipilih, potongan harus jatuh di jeda sunyi, grade dari footage log, atau grafis harus mendarat tepat di kata yang diucapkan. Eksekusi oleh ffmpeg/Remotion, bukan timeline.'
license: MIT
metadata:
  category: video-editing
  level: Mahir
  built_from_scrap:
    - Quillwright editing-video-with-claude-code (TANPA file LICENSE di repo — TIDAK diadopsi utuh; hanya pola EDL/LUT/cue-sheet ditulis ulang dengan kata-kata sendiri)
    - blazerior videoediting-claude-skill ffmpeg-cookbook (resep grading eq/curves sebagai data rujukan)
    - agentic-ai-video-knowledgebase (aturan keras produksi: loudnorm dua-pass, subtitle terakhir di rantai filter)
  companions:
    - ffmpeg-skill (probe, cut, loudness, check)
    - clipwise (long video menjadi Shorts viral)
    - whisper-transcribe (transkrip word-level)
    - remotion-render (render akhir + grafis React)
    - video-hooks (hook 3 detik pertama)
---

# Video Edit Teks — Edit Tanpa Timeline

Prinsip: **setiap keputusan edit hidup di file teks** yang bisa dibaca, di-diff,
dan di-render ulang. Transkrip memberi timestamp kata; EDL JSON memberi
pilihan take + in/out + alasan; `.cube` memberi grade; cue sheet memberi
timing overlay. ffmpeg/Remotion hanya mengeksekusi file-file itu.

```
raw takes ──▶ 1 transkrip (Whisper, word timestamps)
          ──▶ 2 pilih take terbaik per scene (+ alasan tertulis)
          ──▶ 3 EDL: final-edit.json (pick + in/out + alasan)
          ──▶ 4 ffmpeg potong tiap pick, gabung → first cut
          ──▶ 5 grade: .cube hasil scripts/make_lut.py
          ──▶ 6 cue sheet: overlay mendarat di kata yang diucapkan
          ──▶ 7 render akhir + verifikasi mandiri
```

## Langkah 1 — Transkrip word-level

Transkrip adalah sumber kebenaran timing. Jangan cari titik potong dengan
menggeser timeline — grep kata di transkrip dan pakai timestamp-nya.

```bash
# faster-whisper (sudah terpasang via clipwise) atau skill whisper-transcribe
python3 -c "from faster_whisper import WhisperModel; m = WhisperModel('tiny'); segs, _ = m.transcribe('take1.mp4', word_timestamps=True)"
# simpan per kata: {word, start, end} ke transcripts/take1.json
```

Aturan: ejaan transkrip boleh salah (nama/jargon sering salah dengar) —
**timestamp-nya yang dipakai, bukan ejaannya**. Potong berdasarkan waktu,
bukan berdasarkan kecocokan teks persis.

## Langkah 2 — Pilih take terbaik per scene

Satu scene, beberapa take. Heuristik pemilihan (baca transkripnya, jangan tebak):

- Take terbaik biasanya take TERAKHIR (paling sedikit "um"/jeda) — tapi tidak
  selalu; baca dulu.
- Diskualifikasi take yang putus di tengah kalimat atau jeda mati panjang di
  tengah kalimat.
- **Setiap potongan harus jatuh di jeda sunyi**: cari celah antara kata
  sebelumnya berakhir (`end`) dan kata berikut mulai (`start`), letakkan titik
  potong di dalam celah itu (mis. kata berakhir 66,40 → potong di 66,45).
- Potong pemanasan ("hai guys", "eh…") yang pembicara pakai untuk pemanasan.
- Tulis `rationale` (alasan) untuk tiap pick ke dalam EDL — alasan adalah
  bagian dari artefak, supaya manusia bisa mengaudit pilihanmu.

## Langkah 3 — EDL: final-edit.json

```json
{
  "project": "launch-video",
  "fps": 30,
  "scenes": [
    {
      "id": "scene-1-pembuka",
      "takes": [
        {"file": "takes/A001.mp4", "start": 1.89, "end": 60.81}
      ],
      "pick": 0,
      "rationale": "Take 1: kalimat lengkap, tanpa um, jeda sunyi di 60,81-60,95 untuk potong."
    }
  ]
}
```

Skema: `scenes[].takes[]` = kandidat `{file, start, end}` (detik, 2 desimal);
`pick` = indeks take terpilih; `rationale` = string alasan (wajib).
Setelah ffmpeg membangun cut, **transkrip ulang hasil cut** dan konfirmasi
naskahnya (mis. "nol um") — agen memverifikasi editnya sendiri.

## Langkah 4 — Potong dan gabung (scripts/edl_cut.py)

```bash
python3 scripts/edl_cut.py final-edit.json --out work/final.mp4
```

Yang dilakukan script: satu potongan re-encode per pick (`-ss/-to` tanpa
`-c copy`, karena stream-copy hanya memotong di keyframe dan meleset sampai
satu GOP), lalu gabung potongan dengan concat demuxer (`-c copy`, karena
potongan sudah seformat). Hasil: first cut yang bisa ditonton dalam hitungan
menit — masih flat/belum di-grade; grade di langkah 5.

## Langkah 5 — Grade: LUT .cube dari script

Jangan pakai preset LUT pack. Grade adalah teks (file `.cube`) yang ditulis
oleh `scripts/make_lut.py` dari parameter look — jadi bisa di-diff dan
di-prompt ("terlalu pucat" = satu baris parameter berubah).

```bash
# 3 look bawaan: netral | hangat | pastel — atau --saturation/--contrast/--warmth sendiri
python3 scripts/make_lut.py --look hangat --size 33 --out luts/hangat.cube
ffmpeg -i work/final.mp4 -vf "lut3d=luts/hangat.cube" work/graded.mp4
```

Parameter look (rentang aman untuk footage 8-bit): saturation 0,90–1,10;
contrast 1,00–1,14; warmth -0,03–+0,04 (geser kanal merah/biru); lift bayangan
+0,00–0,06. **Pilih grade dengan membandingkan, bukan dengan mata telanjang**:
tarik satu frame, jalankan tiap kandidat, tumpuk berdampingan, baru pilih.
Untuk footage log (S-Log3): tambah `--from-log slog3` (konversi log→linear→
Rec.709 di dalam generator sebelum look kreatif). Cek satu still (tone kulit +
netral) sebelum encode ulang seluruh cut.

Resep grading alternatif tanpa file LUT (filter langsung, dari cookbook
rujukan — teruji untuk backlight keras):

```
eq=contrast=1.13:brightness=0.012:saturation=1.07:gamma=1.07,
curves=all='0/0 0.22/0.285 0.75/0.795 1/1':r='0/0 0.5/0.515 1/1':b='0/0 0.5/0.492 1/1',
vignette=PI/9,unsharp=5:5:0.45
```

`vignette=PI/9` halus; `PI/5` kuat dan terlihat. Footage 8-bit tidak tahan
grade agresif — kurva ekstrem membuat banding di gradien (paling terlihat di
dinding belakang subjek).

## Langkah 6 — Cue sheet: overlay mendarat di kata

Satu file timing global (knob sedikit; "bikin lebih snappy" = satu baris):

```js
// anim.js — knob timing global (frame @ 30fps); ubah di sini dulu
export const TIMING = { reveal: 13, stagger: 4, overlayIn: 10, overlayOut: 8, emphasisDelay: 3 };
```

Cue sheet menempelkan tiap overlay **pada kata yang diucapkan** — grep
timestamp kata itu di transkrip, jangan scrub:

```json
{"cues": [
  {"id": "lower-third", "at": 1.2, "dur": 4.5},
  {"id": "keypoint", "at": 12.2, "dur": 25.6}
]}
```

Grafis (kartu, lower-third, overlay) dibangun ulang sebagai komponen
Remotion (React) supaya tiap kata, warna, dan beat jadi prop yang bisa
di-prompt — bukan PNG statis.

## Langkah 7 — Render akhir + verifikasi mandiri

```bash
npx remotion render   # headless, mis. 1920x1080 @ 30fps
# tarik still di timestamp cue/cut, baca hasilnya:
ffmpeg -i work/graded.mp4 -vf "select='eq(n,295)'" -vframes 1 stills/f295.png
ffmpeg -i work/graded.mp4 -vf fps=1 stills/every_%04d.png
# QC akhir (skill ffmpeg-skill):
python3 ../ffmpeg-skill/scripts/check.py --platform shorts work/graded.mp4
python3 ../ffmpeg-skill/scripts/loudness.py -I -14 --tp -1.5 work/graded.mp4
```

Lolos bila: jumlah frame = durasi × fps; tiap cue overlay hadir dan mendarat
di katanya; tidak ada potongan yang memenggal kata di tengah; loudness
-14 LUFS / true peak ≤ -1,5 dBTP (Shorts) atau -16 LUFS (long-form).

## Aturan keras produksi

1. **Loudness dua-pass, jangan satu-pass.** Satu-pass `loudnorm` menimbulkan
   pumping. Ukur dulu, lalu terapkan dengan `linear=true` dan `-ar 48000`.
2. **Subtitle PALING AKHIR di rantai filter** — setelah semua overlay, grade,
   dan efek.
3. **J-cut / L-cut:** audio potongan berikut masuk 0,5–1,5 detik lebih awal
   (dokumenter/wawancara) supaya transisi terasa natural.
4. **Ducking musik:** dialog normal -6 s.d. -10 dB; narasi VO saja -3 s.d. -5 dB.
5. **SFX benturan keras mendahului visual 1–2 frame** (pendengaran lebih
   lambat dari penglihatan; simultan terbaca telat).
6. **True-peak limiter setelah loudnorm** (`alimiter=limit=0.99`) — loudnorm
   saja tidak me-limit.
7. **Jangan scrub; jangan potong di batas kata; jangan `-c copy` untuk in/out
   arbitrer; jangan preset LUT pack; jangan sebar konstanta timing.**

## Kesalahan umum

- Scrubbing mencari titik potong/cue — grep transkrip.
- Potong di batas kata — potong di jeda sunyi antar kata.
- Percaya ejaan Whisper — potong pakai timestamp, bukan teks.
- `-c copy` untuk in/out arbitrer — hanya keyframe, meleset satu GOP.
- Grade agresif di footage 8-bit — banding di gradien.
- Melewatkan verifikasi mandiri — transkrip ulang cut + screenshot still.

## Batasan (jujur)

- Bukan NLE: tanpa object tracking, masked grading, keyframe motion, atau
  potong mengikuti beat musik (itu wilayah Premiere/DaVinci/After Effects).
- Footage wajah nyata untuk uji face-tracking tetap di luar skill ini
  (itu jalur `crop` clipwise — belum teruji, butuh footage wajah nyata).
- Figma MCP round-trip (langkah opsional di sumber) TIDAK tercakup: butuh
  login/token Figma — di luar batas lane ini.
