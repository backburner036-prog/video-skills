---
name: technical-editing
description: "Edit an existing technical document through four ordered passes — structural, line, copyedit, proofread — without changing its meaning, numbers, or code behavior. Use when the user asks to edit, review, polish, tighten, or proofread a README, runbook, tutorial, how-to, API reference, onboarding doc, proposal teknis, or any technical draft that already exists. Do NOT use to write a document from scratch (use dokumentasi-teknis) or to paraphrase academic text ID-EN (use lugas). Produces an edit report (pass, location, before → after, reason, severity) plus the revised document; gaps the editor cannot fill are listed for the author, never invented."
---

# Technical Editing

Menyunting dokumen teknis yang sudah ada — bukan menulis dari nol.
Satu aturan di atas semua: **jangan mengubah makna, angka, atau perilaku
kode tanpa seizin penulis.** Kalau perbaikan menyentuh makna, tandai sebagai
usulan, bukan suntingan diam-diam.

Skill ini adalah sintesis orisinal (bukan salinan verbatim) dari:
- Editage — 10 types of editing (developmental, structural, content, line,
  substantive, copyediting, proofreading, mechanical, academic, book editing)
- Editors Association of Canada — core skills: structural, stylistic,
  copy editing, proofreading
- Google Technical Writing One & Two — kejelasan, kalimat aktif, audiens
- The Good Docs Project / Diátaxis — empat tipe dokumen menurut tujuan pembaca
- Microsoft Writing Style Guide — prosedur, teks UI, konsistensi istilah

## Beda dengan skill tetangga

| Skill | Tugasnya | Bukan tugas skill ini |
|---|---|---|
| `dokumentasi-teknis` | Menulis dokumen dari nol (Diátaxis) | Menulis ulang dokumen yang sudah ada |
| `lugas` | Parafrase/terjemah akademik ID↔EN + guard makna | Parafrase akademik |
| `bahasa-teknis-terkendali` | Bahasa terkendali untuk teks dibaca mesin | Menyunting untuk pembaca manusia |
| `indonesian-writing` | Mutu + EYD V + anti-slop teks Indonesia umum | EYD sudah dirujuk dari sini, bukan disalin |

Kalau dokumennya belum ada, pakai `dokumentasi-teknis` dulu, lalu kembali
ke sini untuk menyunting hasilnya.

## Urutan 4 pass (jangan dibalik)

Developmental edit dulu — tidak ada gunanya memoles kalimat yang nanti
dihapus. Satu pass selesai sebelum pass berikut dimulai.

### Pass 1 — Struktural (apakah dokumennya benar?)

- Tipe dokumen cocok dengan tujuan pembaca? (tutorial / how-to / penjelasan
  konsep / referensi — Diátaxis.) Tutorial yang isinya referensi = salah tipe.
- Urutan: prasyarat sebelum langkah; konsep sebelum prosedur; "kenapa"
  sebelum "bagaimana".
- Setiap bagian menjawab satu pertanyaan pembaca? Bagian yang tidak menjawab
  apa pun: pindah atau hapus (usulkan, jangan hapus diam-diam).
- Ada yang hilang? Prasyarat, contoh, jalan keluar saat gagal, batasan.
  Yang hilang DICATAT untuk penulis, bukan dikarang.
- Panjang: satu dokumen satu tugas. Dua tugas besar = dua dokumen.

### Pass 2 — Line edit (apakah kalimatnya jernih?)

- Kalimat aktif sebagai bawaan; pasif hanya bila pelakunya memang tak penting.
- Satu kalimat satu gagasan; pecah kalimat >25 kata yang memuat dua perintah.
- Verba kuat, bukan bungkus nomina: *melakukan instalasi* → *menginstal*.
- Istilah konsisten: satu istilah satu konsep sepanjang dokumen. Buat
  lembar gaya (lihat bawah) saat menemukan dua istilah untuk satu hal.
- Hapus kalimat yang hanya menjelaskan dokumen itu sendiri ("bagian ini akan
  membahas…") — kecuali di changelog/release note.
- Contoh konkret menggantikan kata sifat: bukan "sangat cepat" tapi angka
  atau perbandingan yang terukur.

### Pass 3 — Copyedit (apakah mekaniknya benar?)

- **ID:** ejaan dan tanda baca mengikuti EYD V — rujuk
  `indonesian-writing/references/eyd-v.md` dan `references/kata-baku.md`,
  jangan hafalkan ulang di sini. Periksa khusus: `di-` dirangkai vs `di`
  dipisah, peluluhan (`mengubah` bukan `merubah`), pleonasme, koma sebelum
  konjungsi subordinatif.
- **EN:** ikuti satu panduan gaya yang dinyatakan (default: Microsoft
  Writing Style Guide); ejaan satu varian (US atau UK) sepanjang dokumen.
- Angka, satuan, format tanggal/waktu, kapitalisasi heading: konsisten
  dengan lembar gaya dokumen.
- Kode: nama perintah, flag, path, dan output HARUS sama persis antara teks
  dan blok kode. Perbedaan satu huruf = temuan Critical.
- Kutipan, tautan, nomor versi: periksa, jangan percaya ingatan.

### Pass 4 — Proofread (apakah hasil akhirnya bersih?)

- Baca hasil RENDER (bukan sumber Markdown mentah): heading, daftar,
  tabel, blok kode tampil seperti yang dimaksud.
- Setiap blok kode dan perintah: JALANKAN atau tandai `UNVERIFIED — belum
  dijalankan`. Contoh yang tidak jalan lebih buruk daripada tidak ada contoh.
- Setiap tautan dan anchor: KLIK atau tandai `UNVERIFIED`. Tautan mati =
  temuan High.
- Satu baca nyaring terakhir untuk ritme; satu pindai visual untuk typo
  yang lolos spell-check (kata yang benar ejaannya tapi salah maknanya).

## Kunci makna (meaning lock)

Pinjam prinsip dari `lugas`, berlaku di semua pass:

- Angka, nama, tanggal, versi, perintah, dan path TIDAK BOLEH berubah.
  Perubahan angka yang diperlukan = usulan ke penulis, bukan suntingan.
- Negasi, modalitas ("harus" vs "dapat"), dan cakupan ("semua" vs
  "sebagian") TIDAK BOLEH berubah.
- Klaim yang tidak bisa diverifikasi dari dokumen atau sumber yang
  diberikan: TANDAI `[PERLU VERIFIKASI]`, jangan perbaiki dengan karangan.
- Terjemahan istilah teknis yang sudah baku: jangan terjemahkan secara
  harfiah (mis. *machine learning* tetap, bukan "pembelajaran mesin" kaku
  bila audiens memakai istilah aslinya).

## Lembar gaya per dokumen

Buat di awal Pass 2, sertakan di laporan:

- Istilah yang dipakai + istilah yang ditolak (mis. *unduh* ✓ / *download* ✗
  untuk audiens ID umum; sebaliknya untuk audiens developer).
- Ejaan: varian EN (US/UK), kapitalisasi heading (sentence case default).
- Format: tanggal, angka, satuan, penulisan perintah (`code` inline).
- Nada: formal/konsultatif/santai — satu saja sepanjang dokumen.

## Laporan suntingan (wajib)

Serahkan dokumen revisi + laporan berbentuk tabel:

| Pass | Lokasi | Sebelum → Sesudah | Alasan | Severity |
|---|---|---|---|---|
| 1 | §2 | … | … | Critical/High/Medium/Low |

Severity:
- **Critical** — makna/angka/perintah salah, atau struktur menyesatkan.
- **High** — pembaca tidak bisa menyelesaikan tugas; tautan/contoh mati.
- **Medium** — kalimat berbelit, istilah tak konsisten, format salah.
- **Low** — typo, spasi, kapitalisasi.

Di akhir laporan: **yang TIDAK diperbaiki** (butuh penulis) — celah isi,
klaim tak terverifikasi, keputusan istilah yang belum diputuskan.
Jangan pernah menulis "sudah sempurna" — sebutkan apa yang masih terbuka.

## Yang tidak dilakukan

- Tidak menulis dokumen baru dari nol.
- Tidak mengarang contoh, angka, atau langkah yang hilang.
- Tidak mengubah arsitektur atau rekomendasi teknis dokumen.
- Tidak menjanjikan "lolos detector AI" atau "bebas kesalahan" — laporan
  selalu menyebut sisa risiko (bagian yang UNVERIFIED).
