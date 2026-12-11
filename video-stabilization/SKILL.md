---
name: video-stabilization
description: 'Stabilize shaky handheld footage locally with ffmpeg vidstab (two-pass: vidstabdetect then vidstabtransform) — no CapCut/Premiere/cloud upload. Use when the user wants to stabilize, deshake, or smooth a shaky video, fix handheld wobble, or lock a shot to tripod mode. Companion: ffmpeg-skill (general ffmpeg), video-qc (check the result), video-edit-teks (text overlays after stabilizing).'
license: MIT
metadata:
  category: video-editing
  level: Menengah
  built_from_scrap:
    - 'ffmpeg filters: vidstabdetect, vidstabtransform, unsharp — resep diverifikasi langsung di VM dengan video goyang sintetis (lihat laporan R5 SBY)'
    - 'Parameter preset dari dokumentasi ffmpeg (shakiness, smoothing, optzoom) + pola claude-video-edit (AgriciDaniel/claude-video, MIT) — skill luas itu TIDAK diadopsi utuh (duplikat ffmpeg-skill); hanya pola dua-pass vidstab-nya yang dipakai'
---

# Video Stabilization — Goyang HP Jadi Mulus, Lokal

Dua pass ffmpeg (`vidstabdetect` → `vidstabtransform`), tanpa aplikasi berbayar
dan tanpa unggah. Cocok untuk footage HP handheld, jalan sambil rekam, atau
vlog tanpa gimbal.

## Langkah 0 — Cek dukungan + ukur dulu

```bash
ffmpeg -filters 2>/dev/null | grep -E 'vidstab(detect|transform)'  # harus ada 2 baris
ffprobe -v error -show_entries stream=width,height,r_frame_rate -of csv=p=0 input.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 input.mp4
```

Bila filter vidstab tidak ada, ffmpeg build itu tidak dikompilasi dengan
`--enable-libvidstab` — pakai build lain (di VM ini: ada, ffmpeg 8.1.2).

## Langkah 1 — Pass 1: analisis gerakan

```bash
ffmpeg -y -i input.mp4 -vf vidstabdetect=shakiness=5:accuracy=15:result=transforms.trf -f null -
```

- `shakiness` 1–10: seberapa goyang sumber (1 = sedikit, 10 = sangat goyang).
- `accuracy` 1–15: ketelitian deteksi (15 = paling teliti, paling lambat).
- `result` = file transformasi per frame; JANGAN hapus sebelum pass 2 selesai.
- Output `-f null -`: pass 1 tidak menulis video, hanya menganalisis.

## Langkah 2 — Pass 2: terapkan stabilisasi

```bash
ffmpeg -y -i input.mp4 -vf "vidstabtransform=smoothing=10:input=transforms.trf,unsharp=5:5:0.8:5:5:0.3" stabilized.mp4
```

- `smoothing` (jumlah frame): semakin besar = kamera semakin halus, tapi tepi
  makin ter-crop. 10 = default aman.
- `unsharp` — vidstab sedikit melembutkan gambar; unsharp mengembalikan ketajaman.
- Selalu tulis ke file BARU — jangan timpa `input.mp4`.

## Preset — pilih sesuai goyangnya

| Preset | Pass 1 | Pass 2 | Kapan |
|---|---|---|---|
| Ringan (tangan stabil) | `shakiness=3:accuracy=10` | `smoothing=5` | Getar halus, vlog diam |
| Sedang (jalan kaki) | `shakiness=5:accuracy=15` | `smoothing=10` | Jalan sambil rekam |
| Berat (lari / kendaraan) | `shakiness=10:accuracy=15` | `smoothing=30` | Goyang besar; siap crop lebih |
| Tripod (kunci total) | `shakiness=5:accuracy=15` | `smoothing=10:tripod=1` | Kamera diam, hapus semua gerak |

## Langkah 3 — Verifikasi (jangan percaya begitu saja)

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 stabilized.mp4
# Bandingkan 2 frame (sebelum vs sesudah) di detik yang sama:
ffmpeg -y -v error -ss 1 -i input.mp4 -frames:v 1 before.png
ffmpeg -y -v error -ss 1 -i stabilized.mp4 -frames:v 1 after.png
# Cek tepi: stabilisasi memotong tepi (crop) — bila subjek terpotong, turunkan
# smoothing atau tambah zoom=0 (lihat § Tepi & zoom).
```

Tanda berhasil: gerakan kamera melompat-lompat hilang, subjek tetap di tempat,
durasi sama. Tanda gagal: gambar "berenang" (wobble) — smoothing terlalu besar
atau sumber terlalu goyang untuk vidstab.

## Tepi & zoom — tradeoff yang harus dipilih

Stabilisasi menggeser frame untuk melawan goyang → tepi kosong muncul. Pilihan:

- `optzoom=1` (di `vidstabtransform`): zoom otomatis secukupnya supaya tidak ada
  tepi kosong. Paling mudah, tapi gambar sedikit membesar (kualitas turun sedikit).
- `zoom=5` + `optzoom=0`: zoom tetap 5% — hasil konsisten antar frame.
- `crop=keep` (default): pertahankan ukuran, tepi kosong ditutup dengan hitam bila
  perlu — JANGAN untuk video publish.
- Bila subjek terpotong di tepi: turunkan `smoothing` dulu sebelum menaikkan zoom.

Contoh dengan optzoom:

```bash
ffmpeg -y -i input.mp4 -vf "vidstabtransform=smoothing=10:input=transforms.trf:optzoom=1:zoom=0,unsharp=5:5:0.8:5:5:0.3" stabilized.mp4
```

## Checklist sebelum publish

- [ ] Durasi output = durasi input
- [ ] Tidak ada tepi hitam / subjek tidak terpotong
- [ ] Gerakan melompat hilang; tidak ada efek "berenang"
- [ ] Audio tetap sinkron (`ffprobe` tunjukkan stream audio, durasi sama)

## Batas jujur

- Vidstab TIDAK memperbaiki rolling shutter (garis miring saat gerak cepat),
  motion blur, atau goyang yang lebih besar dari ~10% frame — footage seperti itu
  butuh rekam ulang atau stabilizer AI (di luar skill ini).
- Jangan stabilisasi dua kali — pass kedua di atas hasil stabilisasi membuat
  gambar makin lembut dan "berenang".
- Stabilisasi + `unsharp` tidak mengembalikan detail yang hilang karena blur gerak.
- Selalu verifikasi frame sebelum/sesudah (langkah 3) — angka parameter tidak
  menjamin hasil di semua footage.
- Jangan stabilisasi video final make.fun tanpa persetujuan IDR (aturan lane).
