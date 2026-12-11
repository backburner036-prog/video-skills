---
name: heygen
description: Membuat video AI HeyGen lewat konektor lokal tim (custom.heygen + helper heygen.py) — cek kuota dulu, estimasi biaya, generate avatar/video-agent, TTS gratis, lalu pantau status sampai selesai. Dipakai Habibie untuk kontes video HeyGen "KOPI UNTUK SEMAR" ($15.000, tutup 2 Des 2026) dan video avatar lain. Jujur soal kuota: video berbayar tidak bisa jalan bila wallet 0.
---

# heygen — Skill Video AI HeyGen (untuk Habibie)

> **Status: dibuat 25 Nov 2026, in-house, untuk Habibie.**
> Hunt GitHub + web 25 Nov 2026: **0 GO** — tidak ada skill yang layak diadopsi apa adanya. Pola yang dicomot (bukan disalin): estimasi kredit dulu + pola async submit-and-poll + cost ledger dari `lipnardo` (AgriciDaniel/lipnardo, MIT, 25★); aturan v3-only dari `heygen-video` (Shri-Phnx/claude-skills, 2★, tanpa file LICENSE di root — polanya saja); MCP-first + batas skrip ≤1500 karakter dari `heygen-script-to-mp4` (tony-hoang-ai-automation/mkt-skills). DITOLAK: `heygen-video` Graeham Watts (digital twin satu orang saja), `heygen-digital-avatar` Pluviobyte (profil pribadi + OAuth Creator-plan), `heygen` mollyrrose/super_code (salinan backup, lisensi tak terverifikasi, sarankan tempel key / URL MCP berisi api_key — tidak aman).
> Alasan tidak adopsi: semua kandidat mengasumsikan `HEYGEN_API_KEY` di env / CLI / MCP + saldo berbayar ($5 minimum). Tim ini memakai konektor `custom.heygen` + helper `heygen.py` dengan kunci lewat Secure Vault (surrogate `hsurr:`), dan saldo akun IDR saat ini 0 — jadi skill ini ditulis mengelilingi helper lokal, bukan kandidat di atas.

## Aturan keamanan (berdiri, dari IDR)

- Gratis dan tanpa KYC dokumen. Jangan keluar dana apa pun, jangan terima syarat berbayar tanpa perintah tegas IDR.
- **JANGAN PERNAH** minta, memakai, menyimpan, atau menulis password, seed phrase, private key, API key, atau token apa pun milik IDR ke file, chat, log, atau artifact. Kunci HeyGen hanya lewat Secure Vault via helper — jangan pernah tempel key ke chat, env, atau file (pola `~/.heygen/config.json` dari lipnardo DILARANG di tim ini).
- Kunci API bisa membelanjakan saldo wallet. Jangan generate video apa pun tanpa persetujuan IDR atas biayanya, atau tanpa jatah gratis kontes yang menutupinya.
- Jangan pakai install script, `curl|bash`, `wget|sh`, atau kode remote apa pun. Skill ini tidak mengandung perintah install.
- Jangan karang status kuota, harga, atau status video. Yang tidak diketahui ditulis `belum terverifikasi`.

## Konektor lokal (yang dipakai — bukan CLI/secret env)

- Konektor: `custom.heygen` — `~/workspace/custom-connectors/custom.heygen/CONNECTOR.md`, helper `~/workspace/custom-connectors/custom.heygen/bin/heygen.py` (kunci lewat Vault surrogate, tidak pernah dicetak).
- Host terdaftar: `api.heygen.com`, `upload.heygen.com`. Auth: header `X-Api-Key`. Redirect dimatikan pada request ber-auth.
- Akun: AKSARA YAYA, backburner036@gmail.com, billing type wallet.

## Status kuota — JUJUR, dicek live 24 Nov 2026 (Habibie, Fase 2)

| Hal | Status 24 Nov 2026 |
|---|---|
| Wallet / saldo utama | **0.0** |
| Main remaining quota | **0** |
| Video 1 / Video Agent / Avatar 6 | **SEMUA 402 `insufficient_credit`** — tagihannya ke kredit API utama (wallet 0.0), BUKAN ke bucket free-credit |
| `POST /v3/videos` avatar, engine `avatar_iv` | UNANSWERED, timeout jaringan 2× (egress tunnel); billing tidak diketahui. Idempotency-Key `kopi-semar-avatar-video-probe01` — aman di-retry dengan key yang sama |
| TTS `heygen-voice-1-turbo-free` | **200 + WAV, BERHASIL, $0 sampai 30 Nov 2026** |
| Suara Indonesia | TIDAK ADA suara publik (`language=id` → 0 hasil; `language=id-ID` → 400 Unsupported language code) |
| MCP | Ditagih ke subscription credits (juga 0); jatah MCP kontes belum diuji (butuh OAuth) |
| Free credit yang ada saat itu | avatar IV 3, generative element concept 3, design 3, b roll 1, image 3, speech cleanup 3, podcast 1, hyperframes render 3, hyperframes API render 5, TTS 180, TTS shared 600000 ms, hyperion render 1 — tapi video utama TIDAK memakai bucket ini |

**Artinya: sampai ada top-up gratis kontes, video avatar "KOPI UNTUK SEMAR" TIDAK BISA digenerate.** Jangan janji ke IDR bahwa video bisa dibuat sekarang. Remedy per Rules kontes §4.1: minta top-up gratis ke support@heygen.com — itu kirim email eksternal, butuh persetujuan IDR (approval gate Fase 0).

## Helper (perintah yang ada — 24 Nov 2026)

```bash
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py me        # GET /v3/users/me — cek akun + saldo (read-only)
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py quota     # GET /v2/user/remaining_quota — cek sisa kuota (read-only, endpoint legacy)
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py generate <shot_id> <duration_s> <prompt_file>
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py video <video_id>
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py video_agent <prompt_file>
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py video_agent_status <session_id>
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py voices [type] [next_token]
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py tts <voice_id> <out_wav> <text_file>
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py avatar6 <image_url> <audio_url>
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py avatar_video <avatar_id> <voice_id> <script_file> [engine]
```

Catatan helper: endpoint kuota v2 itu legacy dan dokumentasinya bilang akan dihapus — utamakan `me` (GET /v3/users/me) untuk cek akun. Daftar voices memaginasi 10/halaman; param request untuk `next_token` BUKAN `next_token` (400 "Extra inputs are not permitted").

## Aturan versi API — v3 SAJA

- Jangan pernah panggil endpoint v1/v2 — sunset 31 Okt 2026, sudah pensiun.
- Video Agent: `POST /v3/video-agents`. Avatar video: `POST /v3/videos`. TTS: `POST /v3/models/audio/tts`. Avatar 6: `POST /v3/models/avatars`. Video 1: `POST /v3/models/videos` (minimum 5 detik — "video lebih pendek" bukan opsi bila 402).

## Alur kerja (per video)

### 0. Cek kuota dulu — SEBELUM janji apa pun

1. Jalankan `heygen.py me` + `heygen.py quota`. Catat saldo + sisa kuota + tanggal cek.
2. Bila saldo 0 dan tidak ada jatah gratis yang menutupi jenis video itu → STOP, lapor ke IDR: video tidak bisa digenerate, remedy-nya top-up gratis kontes (email support@heygen.com, butuh persetujuan IDR). Jangan coba-coba submit dengan harapan lolos.
3. Bila ada jatah → estimasi biaya dulu (pola lipnardo): Avatar III ~$1,00/menit, Video Agent (v3) ~$2,00/menit, Photo Avatar IV ~$3,00/menit, TTS Starfish ~$0,04/menit. Harga HeyGen yang menentukan; angka ini patokan, bukan tagihan.

### 1. Siapkan skrip + avatar

- Skrip ≤1500 karakter per video (soft cap TTS HeyGen) — lebih panjang = pecah jadi beberapa video.
- Avatar: pilih dari `GET /v3/avatars` (atau avatar_id yang sudah disetujui IDR). Jangan pilih avatar orang lain tanpa persetujuan.
- TTS saja (tanpa video): pakai model gratis `heygen-voice-1-turbo-free` selagi $0 (sampai 30 Nov 2026) — tapi ingat: tidak ada suara Indonesia.

### 2. Generate — async, submit-and-return (pola lipnardo)

1. POST create → terima `video_id` / `session_id`. Simpan id-nya + Idempotency-Key bila dipakai (retry aman dengan key yang sama).
2. JANGAN `--wait` / polling membabi-buta. Submit, kembali dengan id + link dashboard, lalu poll status berkala: `pending` | `processing` | `completed` | `failed`.
3. Bila `completed`: ambil `video_url` dan unduh SEGERA — URL unduhan kedaluwarsa setelah 7 hari.
4. Bila 402 `insufficient_credit`: berhenti. Itu bukan error teknis — itu saldo habis. Jangan retry berkali-kali (tiap retry yang lolos = tagihan).

### 3. Pulihkan dari error

- 401/403: cek dulu helper sudah membawa kredensial + host + placement benar. Bila request ber-kredensial tetap ditolak, minta IDR buat key baru (lewat halaman secure, bukan chat).
- 402: saldo habis — lihat langkah 0.
- Timeout / gagal jaringan: cek status saat ini dulu dengan read (`video <id>`) sebelum mencoba lagi — percobaan pertama mungkin sudah selesai.
- Setelah generate gagal/timeout, jangan klaim video "sudah jadi" tanpa bukti `video_url` yang bisa diunduh.

## Red flag

- Endpoint v1/v2, key ditempel di chat/env/file, generate tanpa cek kuota, janji video jadi padahal saldo 0, suara "Indonesia" yang diklaim ada (tidak ada suara publik id), retry 402 berkali-kali.

## Checklist sebelum generate (wajib)

1. `me` + `quota` sudah dicek + tanggal cek dicatat. [ ]
2. Biaya diestimasi + disetujui IDR (atau jatah gratis kontes menutupi). [ ]
3. Skrip ≤1500 karakter, avatar + voice sudah disetujui. [ ]
4. Idempotency-Key dicatat bila dipakai. [ ]
5. Rencana poll + unduh (URL kedaluwarsa 7 hari) sudah jelas. [ ]

## Yang masih blocked

- **Video "KOPI UNTUK SEMAR" (52 detik, kontes $15.000, 18 pemenang, tutup 2 Des 2026):** Fase 1 selesai, video siap; Fase 2 (submit via MCP) menunggu jatah gratis kontes / top-up. Kunci API HeyGen IDR sudah ada di Vault (bukan di chat).
- **TTS gratis berakhir 30 Nov 2026** (model `heygen-voice-1-turbo-free`) — setelah itu TTS pun berbayar bila tidak ada jatah.
- Kontes MCP allowance belum diuji (butuh OAuth) — jangan klaim MCP gratis sebelum diuji.
