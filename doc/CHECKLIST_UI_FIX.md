# Checklist Verifikasi Manual — Perbaikan UI/UX, Admin Superadmin & Chatbot

Jalankan setelah `node tests/run_all.js` hijau. Buka aplikasi di browser
(`http://localhost:8080` jika via Docker, atau buka `websitekeuangan-v2/index.html`),
lalu ikuti urutan di bawah. Tandai `[x]` bila hasil sesuai.

Akun demo:
| Role | Email | Password |
|---|---|---|
| Super Admin | admin@duowallet.com | admin123 |
| Admin Keuangan | admin.finance@duowallet.com | admin123 |
| Admin AI | admin.ai@duowallet.com | admin123 |
| User | rina@example.com | password123 |
| User (partner) | dimas@example.com | password123 |

---

## 1. Login & Guard RBAC

- [ ] Login Super Admin → otomatis masuk **Admin Control Center**.
- [ ] Login Admin Keuangan → hanya melihat tab **Audit Keuangan** (tidak ada tab Pengguna/Fitur/Data/UI).
- [ ] Login Admin AI → hanya melihat tab **DuoAI**.
- [ ] Login user biasa → tidak bisa membuka Admin Center (akses ditolak / tombol tidak ada).
- [ ] Menu **Admin Center** muncul di sidebar desktop & Pengaturan untuk ketiga role admin saja.

## 2. Dashboard Admin — Overview

- [ ] Kartu Total Pengguna, Transaksi, Likuiditas tampil rapi (ada padding, border, sejajar).
- [ ] Status **DUOAI RUNTIME** berubah dari `MEMERIKSA...` menjadi `ONLINE` atau `OFFLINE` (jujur sesuai kondisi).
- [ ] Matriks RBAC dan daftar fitur aktif tampil.
- [ ] Tombol **Cetak PDF** membuka dialog print.

## 3. UI Website Mod (Super Admin)

- [ ] Ganti **Warna Utama** → seluruh aksen aplikasi berubah (tombol primary, bubble chat user, nav aktif, chip).
- [ ] Ganti **Nama Brand** & **Tagline** → judul tab browser dan brand sidebar berubah.
- [ ] Isi **Banner Pengumuman** → banner muncul di atas aplikasi (mobile & desktop), bisa ditutup.
- [ ] Aktifkan **Dark Mode** → tema gelap aktif; refresh halaman → tetap gelap.
- [ ] Klik salah satu **Preset Tema** → warna berubah dan tersimpan.
- [ ] **Refresh halaman** → semua perubahan (warna, brand, banner, dark mode) tetap ada.
- [ ] **Kembalikan Default** → semua kembali normal.
- [ ] Logout lalu login akun lain → perubahan UI tetap berlaku (config global).

## 4. Pengguna & RBAC

- [ ] **Tambah pengguna** (nama, email, password, role) → muncul di tabel & bisa login.
- [ ] Tambah dengan **email duplikat** → ditolak dengan pesan jelas.
- [ ] Tambah dengan **password < 6 karakter** → ditolak.
- [ ] **Edit** pengguna → form terisi; simpan → data berubah.
- [ ] Ubah **role** lewat dropdown → badge role berubah; login ulang akun tersebut → menu admin mengikuti role baru.
- [ ] **Reset PW** → prompt kata sandi baru; login dengan sandi baru berhasil.
- [ ] **Hapus** pengguna lain → hilang dari tabel & tidak bisa login.
- [ ] Coba **hapus akun sendiri** → tombol tidak tersedia.
- [ ] Turunkan role **Super Admin terakhir** → ditolak dengan pesan "Super Admin terakhir...".

## 5. Fitur (Toggles)

- [ ] Matikan **DuoAI Copilot** → tombol FAB & panel AI hilang; membuka chat menampilkan pesan dinonaktifkan.
- [ ] Matikan **Collab Space** → menu Bersama hilang; navigasi ke layar collab dialihkan + toast.
- [ ] Matikan **Safe-to-Spend** → widget/kuota aman belanja hilang di mobile & desktop.
- [ ] Matikan **Saran Cepat** → chip saran hilang di panel chat.
- [ ] Matikan **Ekspor Laporan** → menu ekspor hilang di Pengaturan.
- [ ] Nyalakan kembali semua → fitur muncul lagi tanpa reload.

## 6. Data User

- [ ] Klik **Lihat** pada user yang punya data → ringkasan saldo + tabel transaksi tampil.
- [ ] Klik **Lihat** pada user tanpa data → empty state jelas.
- [ ] **Ekspor** → file JSON terunduh.
- [ ] **Hapus TX** (konfirmasi) → jumlah transaksi user tersebut menjadi 0.
- [ ] **Reset** (konfirmasi) → data user kembali ke kondisi awal.
- [ ] Reset/hapus data akun sendiri → data akun aktif ikut ter-reset dengan benar.

## 7. Chatbot Premium

- [ ] Header chat bergradien dengan avatar & status online berdenyut (mobile drawer & panel desktop).
- [ ] Kirim pertanyaan → muncul **typing dots** (3 titik beranimasi), bukan teks "...".
- [ ] Jawaban bot punya tombol **Salin** (hover) → isi tersalin ke clipboard + toast.
- [ ] Jawaban terakhir punya tombol **Ulangi** → jawaban dibuat ulang (loading dots muncul).
- [ ] Tombol **Hapus riwayat** di header → konfirmasi → riwayat bersih + welcome message baru.
- [ ] Dengan RAG aktif dan konteks ditemukan → muncul **chip sumber** (nama dokumen + skor %).
- [ ] Input: **Enter** mengirim, **Shift+Enter** menambah baris; textarea tumbuh otomatis (maks ±5 baris).
- [ ] Saat menunggu jawaban: input & tombol kirim **disabled**; kirim ganda tidak terjadi.
- [ ] Mode toggle **Scope** & **Mesin** masih berfungsi dan labelnya berubah.
- [ ] Bubble user memakai warna brand; bubble bot terang dengan border halus.
- [ ] Buka chat di mobile lalu di desktop → riwayat sama (tidak dobel render).

## 8. Profil & Password

- [ ] Pengaturan → **Ganti Kata Sandi**: sandi lama salah → ditolak; benar + konfirmasi cocok → sukses.
- [ ] Logout → login dengan sandi baru → berhasil.
- [ ] Edit profil (nama/email/foto) → tersimpan; logout-login → perubahan tetap ada.

## 9. Flow Keuangan (regresi)

- [ ] Tambah transaksi manual → saldo dompet berkurang, transaksi muncul, **refresh tetap ada**.
- [ ] Tambah pemasukan → saldo bertambah, persist setelah refresh.
- [ ] Split bill / Collab expense → tercatat shared, utang Dimas bertambah, persist.
- [ ] Settle Up → utang menjadi 0, riwayat rekonsiliasi tercatat.
- [ ] Transfer antar dompet → saldo kedua dompet berubah, persist.
- [ ] Buat/hapus Budget, Goal, Wallet → persist setelah refresh.
- [ ] Mark bill paid → status Paid, saldo terpotong, persist.
- [ ] Unshare transaksi → kembali private, persist.
- [ ] Filter feed (search & chip kategori) berfungsi.
- [ ] Toggle mask angka (ikon mata) menyensor nominal di dashboard & feed.
- [ ] Ganti bahasa ID → EN → SU → label UI berubah konsisten.

## 10. Endpoint AI

- [ ] Kosongkan endpoint → tersimpan sebagai mode same-origin (tidak ada URL tunnel lama).
- [ ] Isi URL tidak valid (tanpa http/https) → ditolak.
- [ ] Klik **Uji Sambungan AI** saat Ollama mati → toast **gagal** (bukan klaim sukses).
- [ ] Klik **Uji Sambungan AI** saat Ollama hidup → toast sukses + status ONLINE.

## 11. Konsol Browser

- [ ] Tidak ada `console.error` saat membuka: Login, Dashboard, Collab, Pengaturan, Admin (semua tab), Chat (mobile & desktop).
- [ ] Tidak ada tombol yang tidak merespons (klik setiap tombol utama di atas).

## 12. Regresi Review (isolasi & polish)

- [ ] Login sebagai Rina, kirim pesan berisi saldo ke DuoAI, lalu logout dan login sebagai Dimas di tab yang sama → riwayat chat Rina **tidak** terlihat dan panel tertutup.
- [ ] Gunakan "Beralih Akun" dari dashboard admin → riwayat chat juga kosong untuk akun baru.
- [ ] Kirim pertanyaan, lalu saat typing dots tampil tekan **Hapus riwayat** → setelah selesai, jawaban lama **tidak** muncul kembali.
- [ ] Dark mode: bottom nav mobile & widget Safe-to-Spend ikut gelap (tidak ada blok putih).
- [ ] Di HP/perangkat sentuh, tombol **Salin** & **Ulangi** pada bubble jawaban terlihat tanpa perlu hover.
- [ ] Banner pengumuman aktif → konten teratas tidak tertutup (ada jarak); setelah ditutup, jarak kembali normal.

