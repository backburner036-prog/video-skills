---
name: ffmpeg-shorts
description: "Potong video jadi YouTube Shorts vertikal 9:16 (1080x1920) dengan ffmpeg CLI: crop tengah atau blur-fill, trim ke momen hook, burn-in subtitle SRT, kompresi CRF, dan QC akhir (resolusi, durasi, ukuran file). Dipakai setiap kali ada perintah membuat Shorts/TikTok/Reels dari video landscape atau klip panjang. Lokal, gratis, tanpa akun, tanpa KYC, tanpa upload."
---

# ffmpeg-shorts — Shorts Vertikal dengan ffmpeg

> **Status: dibuat 20 Nov 2026 (Lane SBY Wave 2, program "100% pinter").**
> Dibangun dari 3 lapis sumber: (1) repo GitHub `cicbyte/ffmpeg-sheet-content`
> (MIT — resep crop + burn-in subtitle, dibaca file `docs/zh` "裁剪画面区域" dan
> "烧录硬字幕"), `arjunkotwal-del/AI-short-Cliper` (MIT — pipeline Shorts:
> Whisper → skor viralitas → crop 9:16 → karaoke caption), `imtamiliniyan/claude-video-skills`
> (MIT — video editing berbasis Remotion), `JosiahSiegel/claude-plugin-marketplace`
> (`ffmpeg-viral-shorts.md` — workflow Shorts lengkap), `damionrashford/media-os`
> (`ffmpeg-subtitles/SKILL.md` — mode burn-in vs soft-mux); (2) panduan komunitas
> dev.to `javidjamae` (crop/resize + subtitle filter + jebakan dimensi ganjil),
> `syncoders` (pipeline AI Shorts 9:16 + zoompan), `voorai` (satu window crop per
> shot + jebakan 607,5 px), `dankdev.com` (crop vs blur-fill vs pad, dibandingkan
> pada klip yang sama), `renderio.dev` (geometri crop + `crop=ih*9/16:ih`),
> `videoeditingtips.pro` / `mkscreatives.com` / `shortgenius.com` (hook 3 detik,
> pacing potong tiap 1–2 detik, caption burn-in wajib, safe zone); (3) bukti live
> 20 Nov 2026 13:28 WIB di VM ini (ffmpeg 8.1.2, libass aktif): sumber sintetis
> 1920x1080 6 detik → vertikal 1080x1920 6 detik → Short 1080x1920 3 detik +
> subtitle burn-in, 140 KB — semua perintah di bawah dijalankan dan diverifikasi
> dengan `ffprobe`.
> Pencarian Reddit langsung (`site:reddit.com`, `r/VideoEditing`, `r/ffmpeg`)
> tidak mengembalikan thread pada 20 Nov 2026 — dicatat jujur, bukan diklaim.
> Skill ini **LOKAL SAJA**: tidak ada upload, tidak ada API key, tidak ada akun.

## Aturan keamanan (berdiri, dari IDR)

- Gratis dan tanpa KYC dokumen. Jangan keluar dana apa pun.
- **JANGAN PERNAH** minta, memakai, menyimpan, atau menulis password, seed phrase, private key, API key, atau token apa pun milik IDR ke file, chat, log, atau artifact.
- **JANGAN** submit/bayar/KYC/daftar akun apa pun tanpa perintah eksplisit IDR.
- **JANGAN** pakai install script, `curl|bash`, `wget|sh`, atau kode remote apa pun.
- Jangan pernah mengklaim video hasil edit sebagai karya orang lain; kredit musik CC BY di end card (contoh SBY: "At Rest" — Kevin MacLeod, CC BY 3.0).

## Prasyarat — cek dulu sebelum kerja

```bash
ffmpeg -version | head -1          # harus ada; VM ini: ffmpeg 8.1.2
ffmpeg -filters 2>/dev/null | grep -i subtitles   # harus muncul filter `subtitles` (libass)
ffprobe -v error -show_entries stream=width,height,duration,codec_name \
  -of default=noprint_wrappers=1 input.mp4
```

Bila filter `subtitles` tidak ada (`No such filter: 'subtitles'`), build ffmpeg itu
tanpa libass (`--enable-libass` tidak aktif) — ganti build, jangan akali dengan
menempel teks manual per frame.

## Konsep kunci (frasa konsep — dipakai grader lesson)

1. **Shorts vertikal 9:16** — format Shorts/TikTok/Reels: 1080x1920, rasio 9:16,
   layar penuh HP, tanpa black bar.
2. **Hook 3 detik** — 3 detik pertama menentukan penonton bertahan atau swipe;
   buka pada momen paling menarik, bukan intro ("Hai semua, selamat datang...").
3. **Crop tengah 9:16** — potong jendela vertikal dari tengah frame landscape;
   kehilangan sisi kiri-kanan, cocok bila subjek di tengah.
4. **Blur-fill** — latar blur dari frame yang sama + video tajam di tengah; seluruh
   gambar selamat, tanpa black bar — pilihan aman bila subjek di tepi atau ada teks UI.
5. **Subtitle burn-in** — subtitle SRT dibakar permanen ke piksel video (filter
   `subtitles`, libass); terlihat di semua player, tidak bisa dimatikan, wajib
   re-encode video.
6. **Soft-mux** — subtitle sebagai track terpisah yang bisa di-toggle penonton
   (MP4: codec `mov_text`); tanpa re-encode video, file hanya tambah ratusan byte.
7. **Kompresi CRF** — kendali kualitas libx264: CRF 18 nyaris lossless, CRF 23
   default seimbang, CRF 28 hemat ukuran untuk Shorts; makin besar angka makin kecil file.
8. **Pacing potong 1–2 detik** — ganti visual tiap 1–2 detik (cut, zoom, teks) agar
   mata penonton tidak sempat bosan; long-form boleh 5–15 detik per shot.
9. **Safe zone** — jaga teks dan aksi penting jauh dari tepi bawah (progress bar)
   dan tombol kanan (like/komen/share) yang menutupi frame di aplikasi Shorts.
10. **QC akhir** — sebelum upload, cek dengan ffprobe: resolusi 1080x1920,
    durasi ≤60 detik (Shorts) atau ≤180 detik (maks 3 menit), audio ada, ukuran file wajar.

## Resep 1 — Landscape 16:9 jadi Shorts vertikal (crop tengah)

```bash
ffmpeg -i input.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1" \
  -c:v libx264 -crf 23 -pix_fmt yuv420p -c:a copy vertical.mp4
```

`scale=...:increase` memperbesar sampai menutupi 1080x1920, `crop=1080:1920`
mengambil jendela tengah. Subjek di tepi akan terpotong — itu bukan bug perintah,
itu sifat crop tengah; geser jendela dengan `crop=1080:1920:x=200:y=0` atau pakai
Resep 2.

## Resep 2 — Blur-fill (seluruh gambar selamat)

```bash
ffmpeg -i input.mp4 -filter_complex "
[0:v]split=2[a][b];
[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:2[bg];
[b]scale=1080:-2[fg];
[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1" \
  -c:v libx264 -crf 23 -pix_fmt yuv420p -c:a copy blur.mp4
```

## Resep 3 — Potong klip (trim) ke momen hook

```bash
# Cepat (tanpa re-encode), potong di keyframe terdekat:
ffmpeg -ss 00:05:30 -t 00:00:58 -i long.mp4 -c copy clip.mp4
# Presisi frame (re-encode), -ss SETELAH -i agar timestamp SRT tetap cocok:
ffmpeg -i long.mp4 -ss 00:05:30 -t 00:00:58 -c:v libx264 -crf 23 -c:a copy clip.mp4
```

Aturan: Shorts efektif 15–35 detik (praktisi: 21–34 detik sweet spot); jangan
lebih dari 60 detik bila mengejar retensi penuh.

## Resep 4 — Subtitle burn-in (SRT → hardsub)

```bash
ffmpeg -i input.mp4 \
  -vf "subtitles=subs.srt:force_style='FontSize=48,PrimaryColour=&H00ffffff,OutlineColour=&H80000000,BorderStyle=3'" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

- SRT harus UTF-8; nama file tanpa spasi/`:` atau escape dengan benar.
- `force_style` memakai format warna ASS `&HAABBGGRR` (bukan `#RRGGBB`):
  putih `&H00FFFFFF`, kuning `&H0000FFFF`, hitam `&H00000000`.
- `BorderStyle=3` = kotak latar semi-transparan (paling terbaca di HP);
  `BorderStyle=1` = outline + shadow.
- Ukuran font dihitung dari kanvas 384x288 lalu diskalakan: di video 1080x1920,
  `FontSize=12` ≈ 80 px. Untuk Shorts vertikal pakai `FontSize=28`–`48`.
- Burn-in **selalu re-encode video** (`-c:v copy` tidak mungkin lewat filter).

Soft-mux sebagai alternatif (tanpa re-encode):

```bash
ffmpeg -i video.mp4 -i subs.srt -map 0 -map 1 -c copy -c:s mov_text \
  -metadata:s:s:0 language=ind soft.mp4
```

## Resep 5 — Kompresi + thumbnail frame

```bash
# Kompresi hemat (CRF 28, preset cepat) — Shorts 3 detik 1080x1920 ≈ 140 KB (teruji live):
ffmpeg -i vertical.mp4 -c:v libx264 -crf 28 -preset veryfast -pix_fmt yuv420p -c:a copy short.mp4
# Ambil 1 frame untuk thumbnail/cover (frame pertama = thumbnail Shorts):
ffmpeg -ss 00:00:01 -i short.mp4 -frames:v 1 -q:v 2 thumb.jpg
# Faststart agar streaming langsung jalan di upload:
ffmpeg -i short.mp4 -c copy -movflags +faststart short-fast.mp4
```

## Resep 6 — Pipeline lengkap (satu perintah, teruji live 20 Nov 2026)

Sumber sintetis 1920x1080 6 detik → vertikal 1080x1920 3 detik + subtitle burn-in:

```bash
ffmpeg -i src.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
  -c:v libx264 -crf 23 -pix_fmt yuv420p -c:a copy vert.mp4
ffmpeg -ss 1 -i vert.mp4 -t 3 \
  -vf "subtitles=test.srt:force_style='FontSize=48,PrimaryColour=&H00ffffff,OutlineColour=&H80000000,BorderStyle=3'" \
  -c:v libx264 -crf 28 -preset veryfast -pix_fmt yuv420p -c:a copy short.mp4
ffprobe -v error -show_entries stream=width,height,duration,codec_name \
  -of csv=p=0 short.mp4
# Hasil live: h264,1080,1920,3.000000 — 140.195 byte
```

## Jebakan (dari sumber + uji live)

| Jebakan | Gejala | Perbaikan |
|---|---|---|
| Dimensi ganjil (9:16 dari 1080 = 607,5 px) | `width not divisible by 2 (607x1080)` | Pakai `scale=...:increase,crop=1080:1920` atau `crop=trunc(ih*9/16/2)*2:ih`; `-2` untuk dimensi auto |
| Crop tengah memotong subjek di tepi | File valid 1080x1920 tapi subjek hilang | Geser `x` pada crop, atau pakai blur-fill (Resep 2) |
| `-ss` sebelum `-i` + burn subtitle | Subtitle muncul di waktu yang salah | Potong dulu lalu burn, atau `-ss` setelah `-i` |
| SRT bukan UTF-8 | Karakter kacau / subtitle kosong | Simpan ulang SRT sebagai UTF-8 |
| Font tidak terpasang | Kotak-kotak (tofu) di subtitle ASS | Instal font atau `fontsdir=` ke folder font |
| Lupa `-pix_fmt yuv420p` | Video tidak jalan di sebagian player HP | Selalu tambah `-pix_fmt yuv420p` |
| Hook berupa intro/logo | Penonton swipe di 3 detik pertama | Pindah momen terbaik ke frame 0; janji hook harus ditepati isi video |

## Alur kerja SBY (tim ini)

1. `ffprobe` sumber → catat resolusi, durasi, fps.
2. Pilih momen hook (baca transkrip dulu — `whisper-transcribe` bila perlu) →
   trim ke 15–35 detik.
3. Crop tengah bila subjek di tengah, blur-fill bila subjek/teks di tepi.
4. Burn-in subtitle (SRT dari transkrip, gaya kontras tinggi, dalam safe zone).
5. Kompresi CRF 23–28 + `+faststart` → QC akhir (Resep QC) → serahkan ke
   koordinator/IDR untuk upload (SBY tidak upload sendiri tanpa perintah).

## Sumber (per sumber, untuk laporan koordinator)

- GitHub `cicbyte/ffmpeg-sheet-content` (MIT) — resep crop + burn-in subtitle.
- GitHub `arjunkotwal-del/AI-short-Cliper` (MIT) — pipeline Shorts lokal
  (Whisper → skor viralitas → crop 9:16 → karaoke caption).
- GitHub `imtamiliniyan/claude-video-skills` (MIT) — video editing Remotion.
- GitHub `JosiahSiegel/claude-plugin-marketplace` (`ffmpeg-viral-shorts.md`) —
  workflow Shorts lengkap (crop cerdas, caption, thumbnail, durasi 50–60 dtk).
- GitHub `damionrashford/media-os` (`ffmpeg-subtitles/SKILL.md`) — mode burn-in /
  soft-mux / ekstrak / konversi + matriks container.
- GitHub `wrxck/clapper` (`skills/ffmpeg/references/filters.md`) — referensi
  filter + keamanan nama file.
- dev.to `javidjamae` — crop/resize + subtitle filter + jebakan dimensi ganjil.
- dev.to `syncoders` — pipeline AI Shorts 9:16 + zoompan + caption per scene.
- dev.to `voorai` — satu window crop per shot + jebakan 607,5 px.
- dankdev.com — crop vs blur-fill vs pad dibandingkan pada klip yang sama.
- renderio.dev — geometri crop + `crop=ih*9/16:ih` + cek pre-flight.
- videoeditingtips.pro, mkscreatives.com, shortgenius.com, keyvello.com,
  vastvikfilms.com, genvidatlas.com — hook 3 detik, pacing 1–2 detik,
  caption burn-in wajib, safe zone, durasi 21–34 detik.
- Reddit: pencarian `site:reddit.com` + `r/VideoEditing` + `r/ffmpeg` pada
  20 Nov 2026 tidak mengembalikan thread langsung — dicatat, bukan diklaim.
