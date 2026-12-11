---
name: video-to-prompt
description: Bedah video jadi prompt Bahasa Inggris siap pakai untuk AI video generator (Kling, Veo, Sora, Runway, Seedance, Luma). Terima file video, ekstrak frame dengan ffmpeg, deskripsikan subjek, adegan, gerakan kamera, pencahayaan, gaya visual dan suasana dari frame, lalu susun jadi satu prompt Inggris terstruktur. Pakai saat IDR kirim video dan minta "bedah video ini jadi prompt", "promptnya video ini apa", "reverse video ini", atau mau replikasi gaya/gerakan video referensi. BUKAN prompt-to-video — jangan pakai skill ini untuk menulis prompt dari nol lalu generate video (itu muse-video-prompt-skill).
---

# Video-to-Prompt — Bedah Video Jadi Prompt

Metode: ekstrak frame dari video → baca/deskripsikan tiap frame dan gerakan antar frame → susun jadi satu prompt Bahasa Inggris terstruktur. Analisa dilakukan agent sendiri dari frame (vision), tanpa API berbayar, tanpa KYC, tanpa kredensial apa pun.

**PERINTAH IDR 11 Des 23:09 WIB — hasil prompt WAJIB SANGAT DETAIL, tools + skill DISIMPAN buat BOT dan DIPERBAIKI TERUS:** tiap bedah video harus sedetail mungkin (subjek, aksi, kamera, cahaya, warna, gaya, suasana, teknis) — BUKAN ringkas. Master prompt + varian per model wajib kaya detail: tiap lapis dideskripsikan spesifik dan lengkap, jangan dipadatkan jadi satu kalimat pendek. Skill ini disimpan permanen; tiap ada kekurangan dari hasil bedah, perbaiki skill ini terus.

Sumber metode: kerangka 4-lapis REA dari `Viniciuscarvalho/video-prompt-rea` + tata bahasa kamera dan beat spec dari `mollyrrose/super_code` (`reverse-engineer-video/SKILL.md`). Keduanya dievaluasi 11 Des 2026 dan TIDAK diinstall verbatim: SKILL.md keduanya merujuk script bawaan repo (`scripts/extract_frames.py` / `scripts/extract_frames.sh`) dan file referensi yang tidak ikut kalau cuma SKILL.md yang dicopy — skill ini ditulis ulang mandiri supaya semua perintahnya inline dan jalan di VM ini.

## 1. Intake video

- **Jalur utama: file lokal.** IDR kirim/upload file video (MP4/MOV/WebM). Pakai path itu apa adanya.
- **Direct MP4 URL:** download dulu dengan curl (`curl -L -o video.mp4 "<url>"`). Hanya URL file video langsung.
- **Link X — ADA JALUR, TERBUKTI 11 Des 23:14 WIB:** x.com diblokir 403 di browser cloud, tapi API FxTwitter v2 lewat curl dari VM JALAN dan video berhasil diunduh penuh (kasus PapaHyungYT 33 dtk 720x1280). Caranya: ekstrak id dari URL → `curl -s -A "tabyBot/1.0" "https://api.fxtwitter.com/2/status/<id>"` → ambil `media.videos[0].url` (pilih varian 720p) → `curl -sL -o video.mp4 "<url>"`. Cross-check dengan `https://api.vxtwitter.com/<handle>/status/<id>` (hasil sama). Jangan berhenti di 403 browser — coba jalur API ini dulu sebelum minta file ke IDR. Kalau API juga gagal, baru minta file atau 3–5 screenshot.
- **Link sosial lain (TikTok / YouTube / Instagram): TIDAK bisa diunduh langsung di VM** — `yt-dlp` tidak terpasang (dicek 11 Des 2026). Jangan klaim bisa download. Minta IDR kirim file videonya, atau minta 3–5 screenshot (awal, tengah, akhir) sebagai pengganti. Jangan install yt-dlp tanpa perintah IDR.
- **Jangan upload video IDR ke layanan pihak ketiga** (situs video-to-prompt online dsb) tanpa persetujuan eksplisit IDR. Semua proses lokal di VM.

## 2. Probe metadata (ffprobe)

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,avg_frame_rate,duration,codec_name \
  -show_entries format=duration \
  -of default=noprint_wrappers=1 "<video>"
```

Catat: durasi (detik), resolusi, aspek rasio (mis. 16:9, 9:16, 1:1), fps. Angka-angka ini masuk blok teknis prompt — jangan ditebak, pakai hasil probe.

## 3. Ekstrak frame (ffmpeg — sudah terpasang, /usr/bin/ffmpeg 8.1.2)

Buat folder kerja per video: `~/workspace/video-to-prompt/<slug>/frames/`

```bash
mkdir -p ~/workspace/video-to-prompt/<slug>/frames
# 1 frame per detik (maks ~24 frame; klip lebih panjang: ambil 1 fps tetap, tapi baca contact sheet)
ffmpeg -v error -i "<video>" -vf fps=1 ~/workspace/video-to-prompt/<slug>/frames/f_%03d.jpg
# Keyframe saja (cadangan kalau 1 fps terlalu banyak / scene cut penting)
ffmpeg -v error -i "<video>" -vf "select='eq(pict_type\,I)'" -vsync vfr ~/workspace/video-to-prompt/<slug>/frames/kf_%03d.jpg
# Contact sheet: seluruh arc gerakan dalam satu gambar (6 kolom)
ffmpeg -v error -i "<video>" -vf "fps=1,scale=320:-1,tile=6x4" ~/workspace/video-to-prompt/<slug>/contact-sheet.jpg
```

Aturan baca frame: baca contact sheet dulu (arc keseluruhan), lalu baca frame awal, tengah, dan akhir dengan `muse.read` (vision), plus frame di tiap pergantian adegan yang kelihatan di contact sheet. Jangan deskripsikan dari nama file — baca gambarnya sungguhan.

## 4. Analisa frame — yang dicari di tiap frame

Deskripsikan per frame/segmen, lalu rangkum gerakan ANTAR frame (bukan cuma frame statis):

- **Subjek:** siapa/apa subjek utama, penampilan, bahan (kaca, logam matte, kain, kulit), postur, jumlah subjek.
- **Aksi:** apa yang dilakukan subjek, arah gerakan, kecepatan relatif.
- **Lingkungan:** studio void, interior, arsitektur, alam, kabut atmosfer, latar belakang.
- **Pencahayaan & warna:** posisi key/fill/rim light, kualitas cahaya (softbox difus, matahari keras, neon, specular), palet warna dominan + aksen, gaya LUT (mis. Kodak 5207, high-key bersih, cyberpunk gelap).
- **Kamera (tata bahasa kamera):**
  - *Path shape* — orbit / dolly in-out / pan / tilt / crane / flythrough / handheld?
  - *Framing arc* — ukuran subjek berubah bagaimana sepanjang klip (wide → medium → close-up)?
  - *Beat count & rhythm* — berapa momen "settle", berapa lama tiap hold, secepat apa transisi antar beat.
  - *Bookends* — bagaimana klip dibuka dan ditutup.
  - *Signature move* — satu gerakan yang bikin klip ini terasa hidup.
  - *Focal length & depth* — wide 24mm, normal 50mm, tele 85mm + bokeh, shallow/deep depth of field.
- **Gaya visual & suasana:** sinematik, dokumenter, iklan produk, anime, UGC, horor, komedi; mood (tegang, tenang, energik, mewah).
- **Teks di layar / logo:** catat HANYA teks yang benar-benar terbaca di frame. Jangan menebak teks yang blur.
- **Audio:** skill ini TIDAK menganalisa audio. Kalau ada dialog/lirik penting, minta IDR sediakan transkrip, atau catat "audio tidak dianalisa".

## 5. Susun prompt Inggris — template terstruktur

Urutan tetap ini (strukturnya yang bikin output generator konsisten):

```
[Subject + appearance] + [Action + motion] + [Environment]
+ [Camera: movement, framing, lens] + [Lighting + color palette]
+ [Style + mood] + [Technical: duration, aspect ratio, fps]
```

### Master prompt (universal, Bahasa Inggris)

**ATURAN DETAIL — perintah IDR 11 Des 23:09 WIB: prompt hasil WAJIB SANGAT DETAIL, bukan ringkas.** Master prompt = satu sampai dua paragraf padat yang memuat SEMUA yang kelihatan di frame: penampilan subjek sampai bahan dan postur, aksi dan arah/kecepatan gerakan, lingkungan dan latar, gerakan kamera lengkap (path, framing arc, beat, bookends, signature move, lensa dan depth of field), pencahayaan (posisi dan kualitas key/fill/rim), palet warna dominan dan aksen, gaya visual dan suasana, plus teks di layar yang terbaca. Jangan persingkat jadi 2–3 kalimat generik — detail yang kelihatan di frame WAJIB masuk prompt, selama terbukti di frame (lihat §6). Skill ini disimpan permanen dan DIPERBAIKI TERUS tiap ada kekurangan dari hasil bedah — catat kekurangan itu di `prompt.md` video terkait supaya perbaikan berikutnya tidak mengulang kesalahan yang sama. Pelajaran realisme (11 Des 23:42 WIB): realistis berarti kulit bersih natural dan kondisi/gerakan nyata — JANGAN tambah jerawat, noda, atau cacat kulit atas nama realisme; badan dan wajah tetap seperti yang diminta IDR. Klarifikasi IDR 23:51 WIB: 'berisi' berarti dada + pinggul berisi (hourglass), BUKAN gendut — jangan samakan. Konsistensi orang: bila satu orang muncul di banyak adegan, tulis ciri yang TIDAK BOLEH berubah (wajah, rambut, tinggi, badan, aksesori) dan ulangi verbatim di tiap potong; orang yang beda-beda tiap adegan = gagal. Perbaikan 12 Des 00:04 WIB: character lock di atas SAJA tidak cukup — generator membaca tiap adegan terpisah, jadi tempel identity tag singkat yang sama di AWAL TIAP adegan. Ucapan hanya di adegan pertama; lokasi lain cukup teks layar nama tempat. Musik harus semangat dan jalan terus sampai akhir, jangan fade-out. 'Berisi' harus ditulis tegas (sangat berisi) — kata 'agak berisi' / 'full-figured' masih dibaca kurang. Revisi 12 Des 00:15 WIB: kalau IDR bilang jangan diomongin, hapus SEMUA dialog — sapaan jadi teks layar dengan gaya tipografi yang dideskripsikan (elegan, glow, garis emas). Angle drone: tulis gerakan drone per adegan (aerial, orbit, flyover, pull-back, tracking), jangan cuma 'drone shot' di satu tempat. Tinggi badan ditulis angka pasti (168 cm), dan 'berisi' bisa dikurangi atas perintah IDR — jangan pertahankan level lama kalau IDR minta dikurangi.
**ATURAN DETIK + MUSIK — perintah IDR 11 Des 23:20 WIB: prompt WAJIB ada detiknya per adegan + latar musik, supaya copy-paste langsung bisa dieksekusi.** Selain master prompt, selalu buat versi berdetik: tiap beat diberi rentang `[0:00-0:02]` dst berdasarkan frame 1 fps (total harus sama dengan durasi ffprobe), lalu tambahkan blok `Background music:` — genre, instrumen, tempo, tanpa vokal/dialog, plus kapan musik membesar/mengecil. Musik adalah ARAH GENERASI, bukan klaim musik asli video (audio asli tidak dianalisa — tulis itu di file). Untuk Veo 3 tempel utuh termasuk musik; untuk model visual saja, catat bahwa blok musik dipakai saat editing.

### Varian per model (sesuaikan sintaks, isi tetap sama)

- **Kling:** `[Subject and action], [scenery], [lighting]. Camera: [pan/tilt/zoom].` + `--camera-zoom [in/out] --camera-pan [left/right] --motion-magnitude [1-10]` (motion-magnitude: 1–3 lambat/halus, 4–6 sedang, 7–10 dinamis).
- **Veo 3:** kalimat naratif lengkap + dialog (kalau ada, tulis persis) + `cinematic, 35mm, shallow depth of field` sesuai frame.
- **Sora:** deskripsi adegan sinematik detail + gerakan kamera eksplisit + durasi.
- **Runway Gen-4:** `[Camera movement]: [Subject] [action]. [Lighting and environment]. [Lens & aesthetic tags].`
- **Seedance / Luma:** `[Camera move directive], [subject doing action], [lighting & physical realism], cinematic 4k.`

### Blok teknis (selalu sertakan, dari hasil probe — bukan tebakan)

- Duration: `<N>s` · Aspect ratio: `<16:9 / 9:16 / 1:1>` · FPS: `<24/30/60>` · Resolution: `<WxH>`

## 6. Verifikasi — baca balik prompt ke video (WAJIB sebelum serahkan)

Sebelum menyerahkan prompt ke IDR, cek ulang:

1. Setiap klaim di prompt harus kelihatan di minimal satu frame (subjek, aksi, gerakan kamera, cahaya, warna, gaya). Klaim tanpa frame pendukung = HAPUS.
2. Jangan mengarang detail: jangan tambah objek, warna, teks, logo, atau dialog yang tidak ada di frame. Kalau ragu, tulis `[unverified — not clearly visible]` di samping klaim itu, atau buang.
3. Durasi, aspek rasio, fps harus sama dengan hasil ffprobe.
4. Prompt akhir berbahasa Inggris. Penjelasan/analisa ke IDR berbahasa Indonesia.

## 7. Output

Serahkan ke IDR, jelas terpisah:

1. **Analisa sangat detail (Indonesia):** subjek, adegan, aksi dan gerakan, kamera, cahaya, warna, gaya, suasana, durasi, aspek rasio — sedetail mungkin, bukan 5–8 bullet ringkas; tiap poin yang kelihatan di frame ditulis.
2. **Prompt master (Inggris, copy-paste)** + varian per model yang IDR pakai (tanya modelnya kalau belum tahu; kalau tidak tahu, beri master + Kling + Veo).
3. **Blok teknis** (durasi, aspek rasio, fps).
4. Simpan semuanya ke `~/workspace/video-to-prompt/<slug>/prompt.md` (analisa + prompt + path frame), supaya bisa dipakai ulang. Sebut path file-nya ke IDR.

## Batasan (jujur ke IDR)

- Butuh file video asli. Link TikTok/YouTube/X/IG tidak bisa diunduh di VM (tanpa yt-dlp) — IDR kirim file atau screenshot.
- Gerakan kamera disimpulkan dari perubahan antar frame (bukan diukur dari metadata motion) — arah dan kecepatan bersifat perkiraan visual.
- Video panjang (>60 detik) hanya disampling 1 fps + contact sheet, bukan tiap frame.
- Tanpa analisa audio (dialog/musik/lirik) kecuali ada transkrip.
- Prompt hasil bedah meniru gaya/gerakan referensi — kualitas generate akhir tetap tergantung model video yang dipakai IDR, bukan jaminan sama persis dengan referensi.
