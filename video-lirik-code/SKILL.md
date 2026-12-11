---
name: video-lirik-code
description: 'Build a code-style lyric video: dark code editor, huge cropped syntax-highlighted text, tilted camera, shallow depth-of-field blur, blinking cursor, red squiggle, blurry autocomplete dropdown — lyrics typed in sync with the song vocals, all local with Python PIL + ffmpeg, no Flow credits, no queue. Use when the user wants a lyric video that looks like code being typed (the trending Muse/X format), a "video lirik code-style", or a typed-code music clip. Companion: audiogram (waveform video), video-captions (burn SRT captions).'
license: MIT
metadata:
  category: video-editing
  level: Menengah
  built_from_scrap:
    - 'Referensi: video X @NeoHideyoshi 8 Des 2026 (48 dtk, 720x1280, 30 fps) — editor gelap, teks gede terpotong, miring, blur/glow, baris aktif tajam, dropdown autocomplete blur, tab kangen.ts, tanpa nomor baris / top bar / caption / progress bar'
    - 'v1-v5 dibangun + diverifikasi langsung di VM 8 Des 2026 (lihat ~/workspace/video-lirik-code/RENCANA.md): v1 silent + klik ketik, v2 + lagu, v3 lebih cepat, v4 mirip referensi banget, v5 sinkron lirik'
    - 'Ukur vokal: Gemini 3.5-flash-lite per 5 detik TERBUKTI akurat buat lirik; Whisper tiny di VM NGACO (halusinasi "gala-gala" di atas vokal punk) — jangan pakai tiny buat musik keras'
---

# Video Lirik Code-Style — Bikin Video Lirik Gaya Ngetik Kode

Video lirik yang tampilannya kayak lagi ngetik kode di editor gelap: teks syntax-highlight
gede sampai terpotong kiri-kanan, kamera miring, baris yang lagi diketik tajam, baris lain
blur, kursor berkedip, garis merah bergelombang, dropdown autocomplete blur di bawah
baris aktif. Lirik diketik ngikutin detik vokal lagu aslinya. Lokal, Python PIL + ffmpeg,
tanpa kredit Flow, tanpa antrean.

## Aturan keras

- **DRAF PRIVAT SAJA.** Lirik lagu berhak cipta (mis. NTRL "Lintang") cuma boleh dipakai
  buat tes privat. JANGAN publish/post ke X/YouTube/TikTok/Instagram/Shorts tanpa
  lisensi/izin + persetujuan eksplisit per-posting. Buat konten publish: pakai lirik
  orisinal / public domain / tulisan user sendiri.
- **JANGAN pakai kredit Google Flow** buat ini (Flow langka, disimpen buat AZ8/POSE).
- **JANGAN ganggu kerjaan video paralel** (WanGP di Kaggle buat POSE, AZ8 x Kling).
- Tanya dulu pilihan liriknya ke user sebelum build; jangan tebak lagu.
- Klaim "sudah X" cuma boleh sesudah baca hasil tool yang membuktikannya
  (ffprobe, frame yang dibaca, hasil kirim).

## Langkah 0 — Referensi + lagu

```bash
# Simpan referensi + frame + transkrip di ~/workspace/video-lirik-code/
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 ref.mp4
ffmpeg -y -v error -ss 8 -i ref.mp4 -frames:v 1 ref-frame-8s.jpg
ffmpeg -y -v error -i ref.mp4 -vn -c:a pcm_s16le ref.wav
```

Catat dari referensi: ukuran teks (gede/terpotong?), miring berapa derajat, ada tab
file apa, ada nomor baris / top bar / caption / progress bar atau tidak, kecepatan
ketik, dropdown ada atau tidak. Ini yang ditiru — bukan ditebak.

Lagu: download audio resmi (mis. YouTube Topic via yt-dlp) ke
`~/workspace/video-lirik-code/<lagu>-full.m4a`, catat durasi + video ID.

## Langkah 1 — Ukur detik vokal (WAJIB sebelum jadwal ketik)

**Coba LRCLIB dulu — gratis, tanpa key, timestamp per-baris.** Baru fallback ke probe
Gemini kalau lagunya tidak ada di LRCLIB.

```bash
curl -s "https://lrclib.net/api/get?artist_name=Netral&track_name=Lintang"
# kalau kosong: curl -s "https://lrclib.net/api/search?artist_name=Netral&track_name=Lintang"
```

Ambil `syncedLyrics` (`[mm:ss.xx] baris lirik`) — itu jadwal per-baris yang presisi.
Contoh nyata Lintang (id 10311614, durasi 184.0 dtk):

```
[01:19.16] Kau mutiara | [01:22.61] Cahya pelita | [01:26.38] Bintang kejora kami
[01:33.67] Lintang... | [01:40.89] Lintang... | [02:17.71] Lintang... | [02:25.00] Lintang...
```

**KOREKSI v5 (8 Des 13:30 WIB):** klaim "Lintang cuma diteriakin sekali terus ditahan"
SALAH — LRCLIB membuktikan 2x vokal "Lintang" di bridge (93.67 & 100.89) + 2x di outro.
Probe Gemini 5-detik kelewat yang kedua (jendela 100-105 dibilang "noise"). Jangan
percaya satu metode ukur — LRCLIB (data) menang lawan probe (tebakan model).

Fallback — probe Gemini 5-detik, satu klip per panggilan:

```bash
for s in 70 75 80 85 90 95 100 105; do
  ffmpeg -y -v error -ss $s -t 5 -i <lagu>-full.m4a probe5-$s.wav
done
```

Prompt tiap klip: "Transkrip lirik yang dinyanyikan dalam klip audio 5 detik ini,
dalam Bahasa Indonesia, sebutkan kata-katanya saja. Kalau tidak ada vokal, tulis
'INSTRUMENTAL'." Catat hasilnya per jendela, mis. (contoh nyata Lintang):

```
70-75 "ilmu segala" | 75-80 "pelajaran gampang diserap dicerna"
80-85 "mutiara cahaya pelita" | 85-90 "bintang kejora"
90-95 "kami / Lintang (ditahan)" | 95-105 INSTRUMENTAL
```

**Jujur soal batas:** resolusi ukur 5 detik = sinkron per-baris ±2 detik, BUKAN
per-kata sempurna. Kalau satu kata ditahan panjang (mis. "Lintang" diteriakin sekali
terus ditahan, bukan 4 kata terpisah), baris pengulangannya adalah gema visual di
atas instrumental — bilang begitu ke user, jangan ngaku sinkron sempurna.

Whisper tiny lokal NGACO buat vokal punk keras — jangan dipakai. Kalau mau
word-timestamp lokal, butuh model small ke atas, bukan tiny.

## Langkah 2 — Rencana + jadwal ketik per-baris

Tulis `~/workspace/video-lirik-code/RENCANA.md` dulu: perbandingan jalur (Muse video
gen / Flow / WanGP / manual PIL+ffmpeg) + keputusan (manual = jalur utama, karena
kontrol per-karakter/per-warna/per-kursor paling presisi) + spek + jadwal.

Jadwal = daftar `(start, end)` per baris, diselaraskan ke jendela vokal:

- Baris header (`async function lintang() {`) diketik saat instrumental / ekor bait
  sebelum vokal bridge mulai.
- Tiap baris lirik mulai di detik vokal kata pertamanya, selesai di akhir jendela
  vokalnya (kecepatan ketik per-baris = panjang baris / durasi jendela, ~0,19-0,25
  dtk/karakter buat jendela 5 detik).
- Baris pengulangan di atas instrumental: 1 baris per ~5 detik, pelan, sebagai gema.
  Tapi cek dulu LRCLIB — "pengulangan" itu bisa jadi vokal beneran yang terpisah
  (pelajaran v5/v6: 2x "Lintang" di bridge, bukan 1x ditahan).

## Langkah 2b — Detail manusiawi (temuan GitHub, dipraktekkan di v6)

Dari repo code-lyric-video (zmy16) + subtle, dicek 8 Des 2026 via `gh search` +
`gh api .../readme`. Yang diadopsi:

- **Typo + backspace:** ketik kata yang salah → jeda ragu → backspace cepat (kursor
  mundur) → ketik lirik aslinya. Implementasi: tiap baris punya fase
  (ketik salah 70% → ragu 8% → backspace 8% → ketik ulang 14%) + klik backspace
  beda nada (900-1200 Hz, lebih rendah dari klik ketik 1800-2800 Hz).
- **Auto-closing bracket ghost:** `)` redup di kanan kursor kalau `(` belum ditutup,
  kayak VS Code asli. Hilang begitu penutupnya diketik.
- **Film grain + vignette:** `Image.effect_noise` blend 0.05 + vignette ellipse blur —
  permukaan film halus. Harga: file lebih gede (v6 2,9 MB vs v5 1,9 MB, grain susah
  dikompres).
- **Yang DITOLAK (dengan alasan):** pipeline Remotion/WebGL 120fps (rewrite total,
  render jauh lebih berat, tidak sebanding buat draf); Whisper large-v3-turbo buat
  word-timing (butuh GPU/Colab, CPU VM terlalu lambat — LRCLIB + probe Gemini cukup).

**Caveat visibilitas (QC v6):** di baris panjang yang terpotong kanan gaya referensi
(shift dibatasi 120 px), efek di ujung baris — swap typo + ghost `)` — jatuh DI LUAR
LAYAR. Yang kelihatan cuma kursor mundur dikit + bunyi backspace. Kalau efeknya
harus kelihatan penuh, taruh typo di AWAL baris, atau naikin shift cap.

Contoh jadwal v5 (audio mulai detik 75 lagu asli, total 41,0 dtk):

```
(0.0, 4.0) intro | (4.5, 9.5) kau.mutiara(cahya. | (10.0, 15.0) pelita.bintang(kejora.
(15.5, 20.5) kami.lintang(lintang. | (21.0, 26.0) lintang | (26.5, 31.5) lintang
(32.0, 37.0) lintang | (37.5, 38.0) } | outro sampai 41,0
```

## Langkah 3 — Build (copy builder terakhir, jangan nulis dari nol)

Builder terakhir: `~/workspace/video-lirik-code/build_v5.py` (copy dari v4).
Gaya visual v4/v5 (yang paling mirip referensi):

- 720x1280, 24 fps, font 80 px, line height 125, margin X -60 (teks terpotong
  kiri-kanan), tanpa nomor baris, tanpa traffic-light top bar, tanpa caption bawah,
  tanpa progress bar.
- Tab atas `lintang.ts` + badge TS pink + breadcrumb `src > lintang.ts > fn lintang`.
- Baris pertama `async function lintang() {`; lirik ditulis gaya dot-chain tanpa
  tanda kutip, mis. `kau.mutiara(cahya.`, `pelita.bintang(kejora.`,
  `lintang.lintang(lintang.`
- Depth-of-field: downscale-blur + mask composite — baris aktif tajam, baris lain
  blur/redup. Dropdown cuma di baris lintang, sengaja diblur. Kursor cyan + halo,
  squiggle merah di bawah baris aktif. Miring 3 derajat, zoom 1.02→1.07.
- Di dalam builder, `typed_counts[i]` dihitung proporsional dalam durasi baris:
  `int((time_s - s) / (e - s) * LINE_LEN[i])` — BUKAN `CHAR_DT` uniform.

Render jalan di background (984 frame + blur + miring ≈ 5 menit). Jangan
poll — tunggu handoff selesai, lalu lanjut encode.

```bash
python3 ~/workspace/video-lirik-code/build_v5.py   # frames ke frames_v5/, "frames done"
```

## Langkah 4 — Encode + suara ketik + lagu

```bash
# Video tanpa lagu
ffmpeg -y -v error -framerate 24 -i frames_v5/f%04d.png -c:v libx264 -pix_fmt yuv420p \
  -crf 19 -preset medium -movflags +faststart v5-nolagu.mp4

# Klik ketik: 1 klik per karakter, waktunya ngikutin jadwal per-baris (bukan uniform)
# (generate ketik-v5.wav dari schedule + panjang tiap baris — lihat RENCANA.md / build script)

# Potong lagu dari offset audio (mis. detik 75, sepanjang durasi video), fade in/out
ffmpeg -y -v error -ss 75 -t 41 -i <lagu>-full.m4a \
  -af "afade=t=in:st=0:d=0.5,afade=t=out:st=40.5:d=0.5" <lagu>-75s-v5.m4a

# Mux: musik 0.9 + klik ketik 0.15
ffmpeg -y -v error -i v5-nolagu.mp4 -i <lagu>-75s-v5.m4a -i ketik-v5.wav \
  -filter_complex "[1:a]volume=0.9[m];[2:a]volume=0.15[k];[m][k]amix=inputs=2:duration=first:dropout_transition=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest v5-lagu.mp4
```

## Langkah 5 — QC frame (WAJIB baca frame-nya, bukan cuma percaya nama file)

```bash
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 v5-lagu.mp4
ffmpeg -y -v error -i v5-lagu.mp4 -vf "select='eq(n\,150)+eq(n\,360)+eq(n\,600)'" \
  -vsync vfr check5-%d.jpg
```

Baca 3 frame balik dan cek: baris aktif tajam + baris lain blur, kursor kelihatan,
squiggle merah ada, dropdown blur tapi kebaca, tab tidak ketutup, teks tidak
kepotong sampai nggak kebaca. Kalau ada yang salah (mis. v1 dulu: top bar nabrak +
teks kepotong kiri — diperbaiki dengan font 52→46, line height, centre Y, clip di
atas y=100), perbaiki builder dulu, baru render ulang.

## Langkah 6 — Serahin + opsi

Kirim file `v5-lagu.mp4` sebagai lampiran + ringkasan singkat: apa yang berubah,
durasi/ukuran, batas sinkron yang jujur, peringatan draf privat. Kasih opsi tap
bernomor di side chat pemilik: (1) lanjut final 1080p, (2) revisi (user tulis yang
diubah), (3) stop, (4) side chat baru buat follow-up. Update `RENCANA.md` dengan
bagian versi baru (jadwal, file, QC, batas).

## Riwayat versi (bukti, bukan janji)

- v1: 720x1280, 24 fps, 37,04 dtk, silent → + klik ketik 199 klik (`v1-suara-ketik.mp4`).
  Koreksi: user mau suara LAGU, bukan cuma klik.
- v2: + lagu (potong detik 74), 37,04 dtk, 1,4 MB. Batas: ketik 0,14 dtk/karakter
  lebih lambat dari vokal — vokal habis duluan, sisa instrumental.
- v3: ketik 0,09 dtk/karakter, 24,6 dtk, zoom, nomor baris 01-09. Lebih cepat/rapi
  tapi makin jauh dari referensi.
- v4: mirip referensi banget — font 80, miring 3°, blur DOF, tanpa chrome editor,
  ketik 0,20 dtk/karakter, 47,0 dtk, 2,0 MB. Batas: fps 24 vs referensi 30, sinkron
  vokal belum pas.
- v5: jadwal ketik per-baris ngikutin ukur vokal 5-detik, audio mulai detik 75,
  41,0 dtk, 1,9 MB. Sinkron per-baris ±2 dtk; **KOREKSI: klaim "Lintang cuma 1x
  ditahan" SALAH — LRCLIB membuktikan 2x (93.67 & 100.89).**
- v6: jadwal LRCLIB-exact (Kau mutiara 79.16, Cahya pelita 82.61, Bintang kejora
  kami 86.38, Lintang 93.67 & 100.89), 42,0 dtk, 2,9 MB. Plus typo+backspace
  ("kamu"→"kami"), ghost `)`, grain + vignette. QC: sinkron BENAR; typo/ghost
  sebagian off-screen di baris panjang (lihat caveat di Langkah 2b).

## Batas jujur

- Sinkron kata-per-kata sempurna TIDAK bisa dicapai dengan ukur 5-detik; butuh
  word-timestamp (model besar / layanan transkrip) buat naik ke per-kata.
- Render manual berat: ~1000 frame ≈ 5 menit di VM (blur + miring per frame).
  Final 1080x1920 bakal lebih berat/lambat dari 720p.
- fps 24 (bukan 30 kayak referensi) — pilihan hemat render; naik ke 30 fps =
  frame 25% lebih banyak.
- Kursor bisa keluar tepi kanan di baris panjang — itu efek cropping kayak
  referensi, bukan bug.
- Lirik berhak cipta = draf privat saja, jangan publish tanpa izin.
