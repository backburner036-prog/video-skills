---
name: clipper-distribusi
description: "Win make.fun views-based clipper bounties (YouTube Shorts ranked by views). Use when a clipper bounty opens: pick the moment, cut a full-bleed looping Short, write a curiosity-gap title, run a 3-Short portfolio, and submit the best after 24-48h of feed data. Covers the make.fun clipper spec (YouTube Data API views, Force_Last, pitch + play code), the Shorts feed gates (VVSA, retention, loop), and the honest limits (upload needs IDR, views only proven live). Reuses video-hooks, viral-youtube-shorts and youtube-organic for generic hook/retention craft — this skill is the make.fun-specific layer on top."
license: MIT
---

# Clipper Distribusi — Menang Bounty Clipper make.fun

## 0. Klaim inti (baca dulu)

Clipper dimenangkan oleh **mesin feed Shorts (VVSA + retensi + loop) + portofolio 3 Shorts**, bukan oleh "channel besar" dan bukan oleh kualitas edit semata.

Bukti (leaderboard final gta6-clipper-01, live API 27 Nov 2026, 2.202 entri):
- #1 gorun-gadget 23.037 views; #20 (garis hadiah) 4.574 views; median field **80,5 views**; 51,5% field di bawah 100 views.
- Kita: 566 views, rank 564. Jarak ke rank-20 = **8,08×** (bukan 5,3× seperti klaim lama — angka lama dari snapshot dev, garis final 4.574 bukan 3.016).
- Channel pemenang **tidak terverifikasi** (origin_url kosong, repo source_withheld). Klaim "views = popularitas channel" adalah hipotesis, bukan fakta.
- Shorts feed 2026: tiap Short diuji ke penonton non-follower tanpa memandang ukuran channel; akun <5.000 follower rata-rata 15.160 views/Short (Socialinsider 2026, 69 jt video, mean). Klip kita 566 = 3,7% dari rata-rata itu — klip kita di bawah performa feed akun kecil.
- Sejak 31 Mar 2025, 1 view Shorts = Short mulai diputar atau di-replay, tanpa minimum watch time. Yang menentukan distribusi = VVSA + retensi + replay.

## 1. GATE-0 — baca spek bounty live dulu (wajib, tiap bounty baru)

Jangan pakai spek gta6-clipper-01 buta. Verifikasi dari `requirements.json` / halaman bounty:
- Apa yang dihitung (views YouTube? platform lain?)? Berapa tempat + hadiah per tempat?
- Pitch wajib seperti apa (di layar / diucapkan / keduanya)? Baris deskripsi wajib + play code?
- Batas submisi (gta6: maks 5/hari, 10 total; Force_Last = submisi terakhir yang dihitung)?
- Transkrip sesi wajib menunjukkan agent memilih momen + memotong + me-render?
- Deadline + apakah video harus tetap publik sampai hasil keluar?
- Satu gagal = jangan submit.

## 2. Mesin yang dimenangkan (tiga lapis)

### Lapis 1 — Gerbang feed, per klip
1. Frame 1 = wajah + gerak + teks curiosity-gap. Tanpa logo, tanpa "hi guys", tanpa panorama lambat.
2. Full-bleed 9:16, tanpa letterbox. Crop vertikal per segmen (wajah di tengah crop).
3. Tidak ada frame beku ≥0,5 detik. Pitch sebagai lower-third berjalan, BUKAN kartu akhir statis.
4. Loop tertutup: shot terakhir = shot pembuka (framing sama). Target PSNR frame-terakhir vs frame-pertama ≥20 dB (ukur ffmpeg).
5. Re-hook tiap ≤4 detik (momen baru / sudut baru / teks baru).
6. Judul 30–50 karakter dari pola §5.
7. Caption terbaca di lebar feed 540px (85% nonton mute).
8. Durasi 15–40 detik (klip momen tunggal: 15–20 detik dengan loop lebih baik dari 30 detik yang mengendur).

### Lapis 2 — Portofolio 3 Shorts, submit yang menang
- Upload 3 Shorts berbeda (3 momen/hook berbeda) di hari 1.
- Biarkan feed menguji 24–48 jam. Baca views di board make.fun (refresh ≤15 menit).
- Submit Short dengan views tertinggi. Bila masih tumbuh, resubmit di akhir jendela (Force_Last).
- Jangan submit Short pertama sebelum melihat angka 24 jam.

### Lapis 3 — Distribusi eksternal (sekunder)
- X via Buffer (jalur terbukti): posting tautan Short pemimpin, 1×. Konversi klik→view **BELUM TERVERIFIKASI** — ukur di bounty live pertama, jangan dijanjikan.
- Reddit/komunitas: butuh koordinasi lane Reddit + akun/karma — BUKAN jalur BOT-only.
- **JANGAN beli/bot views** — diskualifikasi eksplisit.

## 3. Resep build (langkah-demi-langkah)

### 3a. Pilih momen (dari footage resmi / livestream resmi — sesuai spek)
- Kriteria: wajah close-up + aksi + 1 kalimat ikonik, atau absurditas visual 3 detik (hewan, glitch, chaos), atau eskalasi (kejar-kejaran, perampokan).
- 3 momen = 3 Shorts. Jangan poles 1 momen 3×.
- Verifikasi tiap momen ada di footage resmi sebelum dipakai (brief gta6: "gameplay resmi Rockstar atau livestream-nya").

### 3b. Potong (ffmpeg — pola terverifikasi di prototipe v2)
- Per segmen: `trim` + `crop=608:1080:<x>:0` (x per segmen: wajah kiri ≈250, tengah =656) + `scale=1080:1920:flags=lanczos` + `setsar=1`.
- Teks `drawtext` (DejaVuSans-Bold): hook fontsize ≈84 (16 karakter muat 1080px — fontsize 110 MELUBER, terukur di v2 pertama); caption ≈76; lower-third 2 baris fontsize ≈50.
- **Cek lebar teks sebelum render final:** 1 karakter bold ≈ 0,62×fontsize px. Total lebar ≈ karakter × 0,62 × fontsize — harus <1000px.
- Audio asli dipertahankan (dialog + musik trailer).
- Struktur v2 terverifikasi: hook 4 dtk (wajah + teks gap + caption line) → re-hook 4 dtk (momen chaos) → re-hook 3 dtk (momen ke-2) → eskalasi 4 dtk → kembali ke framing pembuka 1,5 dtk + lower-third pitch 2 baris. Total 16,5 dtk.
- Perintah build lengkap + frame QC ada di `~/workspace/makefun/naik-kelas/clipper-proto/` (lihat `clip-v2.mp4` + `qc-report.md`).

### 3c. Judul (30–50 karakter, pola juara top-5 gta6-clipper-01)
- Pertanyaan/simulasi: "This GTA 6 NPC knows he's in a simulation… 💀" (#3, 9.870 views).
- Superlatif: "GTA 6's most INSANE shot" (#2, 12.109).
- Nama kreator sebagai otoritas: "Ini Kata MiawAug" (#4, 7.667); "Windah Basudara" (#21, 4.414).
- Aksi + tempat bernama: "The Chase That Broke Vice City (Trailer 2 action Short)" (#5, 6.239).
- Contoh terverifikasi (v2): primer "Lucia's first 3 words broke GTA 6 💀" (36 karakter); cadangan "This GTA 6 NPC knows she's the main character" (46); "She said 3 words — then Vice City erupted" (43).
- Rubrik judul (0–5): 30–50 karakter (1) + subjek bernama (1) + curiosity gap/pertanyaan/superlatif (1) + aksi/tempat bernama (1) + bukan deklarasi datar (1). Lolos bila ≥4.

### 3d. Deskripsi + play code
- Baris 1 = baris bounty persis dari spek (contoh gta6: `Made by my AI agent for a $500 bounty on make.fun, where you can earn money making clips with AI: https://make.fun/bounty/gta6-clipper-01`).
- Baris play code (`Play code: <code>`) + hashtag `#Shorts #GTA6 #GrandTheftAutoVI`.
- Verifikasi dengan fetch halaman Short setelah upload (deskripsi terbaca publik).

### 3e. Upload + baca angka (peran IDR vs BOT)
- **Upload = IDR** (login Google channel; BOT tidak bisa dari cloud browser). BOT menyiapkan: file klip + judul + deskripsi + jadwal. IDR menekan upload (Chrome/HP).
- 3 Shorts = 3× aksi upload IDR — nyatakan biayanya di muka.
- Baca views 24 jam + 48 jam di board make.fun. Pilih pemenang portofolio. Submit (VIDEO.json + repo + transkrip). Sisakan submisi untuk resubmit akhir jendela.
- Jangan hapus/unlist video sampai hasil keluar.

## 4. QC — GATE-QC clipper (8/8 wajib lolos sebelum upload)

| # | Cek | Cara ukur | Lolos bila |
|---|---|---|---|
| 1 | Frame 1 = wajah/gerak + teks hook | Lihat frame t=0 | Ya |
| 2 | Full-bleed, tanpa letterbox | Lihat frame: konten isi penuh 1080×1920 | Ya |
| 3 | 0 detik beku ≥0,5 dtk | `ffmpeg -vf freezedetect=n=-60dB:d=0.5` | 0 beku |
| 4 | Loop tertutup | PSNR frame-pertama vs frame-terakhir (ffmpeg `psnr`) | ≥20 dB |
| 5 | Re-hook tiap ≤4 dtk | Daftar segmen + timestamp | Ya |
| 6 | Pitch lower-third, bukan kartu akhir | Lihat frame akhir: pitch baris bawah, wajah terlihat | Ya |
| 7 | Caption terbaca di 540px | Scale frame hook ke 540×960, baca | Ya |
| 8 | Durasi 15–40 dtk | `ffprobe` | Ya |

**Pembanding (klip lama, 566 views):** letterbox ~2/3 frame blur; beku 2× total ~8 dtk dari 18,5 dtk; loop PSNR 7–11 dB; hook pernyataan "GTA 6 IS REAL."; pitch kartu akhir beku 4 dtk menutupi wajah; 1 momen tanpa eskalasi. QC lama: 1/8 (hanya durasi).

**Prototipe v2 (terukur):** `~/workspace/makefun/naik-kelas/clipper-proto/clip-v2.mp4` — 16,5 dtk, 1080×1920, 5 segmen full-bleed, 0 beku, loop kembali ke framing pembuka + pitch lower-third 2 baris. Angka QC lengkap di `qc-report.md` di folder yang sama.

## 5. Yang TIDAK bisa dibuktikan skill ini (jujur, jangan diklaim)

- **Views nyata.** Tidak ada bounty clipper live saat skill ditulis (27 Nov 2026: 50 kompetisi open, 0 clipper). Vonis views hanya dari uji live di bounty berikutnya + upload IDR.
- **VVSA/retensi nyata** hanya terlihat di YouTube Studio channel IDR (BOT tidak punya akses).
- **Konversi X→YouTube** belum terverifikasi.
- **Channel pemenang** tidak terverifikasi — jangan klaim "kalah karena channel kecil".
- **Judul #1 "Frank Quill"** adalah pengecualian (tanpa hook) — juara #1 menang lewat klipnya (isi tidak bisa diverifikasi), jangan ditiru sebagai pola judul.

## 6. Skill library yang dipakai ulang (bukan duplikat)

- `video-hooks` — pola hook, loop, re-hook, retention review, VVSA.
- `viral-youtube-shorts` — VVSA <60% flop / 70–90% breakout, loop = replay, 30–45 dtk sweet spot, views vs engaged views.
- `youtube-organic` — diagnosis traffic source, tabel VVSA/retensi, audit channel.
- `ffmpeg-shorts`, `clipwise` — tooling potong/ekspor.
- Skill ini HANYA lapisan make.fun: spek bounty, Force_Last, portofolio 3 Shorts, rubrik judul klip, QC 8/8, peran IDR-vs-BOT. Tidak menduplikasi hook/retensi generik di atas.

## 7. Referensi

- Desain lengkap + angka leaderboard final: `~/workspace/makefun/naik-kelas/clipper-desain-pengubah-kelas-20261127.md`.
- Prototipe + QC: `~/workspace/makefun/naik-kelas/clipper-proto/`.
- Spek bounty gta6: `~/workspace/makefun/gta6-clipper-01-requirements.json`.
- Riset momen: `~/workspace/makefun/gta6-clipper-01-research.md`.
- Riset eksternal 2026: revid.ai, gopost.io, soundstripe.com (view counting Mar 2025), Socialinsider 2026 (69 jt video), TechCrunch 26 Mar 2025.
