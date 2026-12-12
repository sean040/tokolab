# TokoLab

Aplikasi toko online kecil untuk lab kelas **Cyber Secure Coder**. Aplikasi ini **sengaja dibuat rentan** sebagai bahan latihan.

> **Penting:** jalankan TokoLab hanya di Codespace atau komputer milik Anda sendiri. Jangan jadikan port 5000 publik, dan jangan menyerang aplikasi atau situs lain.

## 1. Membuka lingkungan lab

1. Login ke GitHub, lalu buka halaman repo ini.
2. Klik tombol hijau **Code**, pilih tab **Codespaces**, lalu klik **Create codespace on main**.
3. Tunggu sampai proses persiapan selesai (pertama kali sekitar 5 sampai 10 menit).
4. VS Code akan terbuka di browser. Semua tools sudah terpasang.

Buat Codespace **sehari sebelum kelas** supaya tidak menunggu saat kelas berjalan.

## 2. Menjalankan aplikasi

Di terminal VS Code:

```bash
python app.py
```

Buka tab **Ports**, lalu klik ikon globe pada port **5000**. Hentikan aplikasi dengan `Ctrl+C`.

- Database dibuat ulang setiap kali aplikasi dijalankan, jadi data selalu kembali ke kondisi awal.
- Setelah pindah branch, hentikan aplikasi lalu jalankan lagi.
- Jika muncul error koneksi database, jalankan `docker compose up -d db` dan tunggu sampai PostgreSQL siap. Cek dengan `docker compose exec -T db pg_isready -U tokolab -d tokolab`.
- Jika Python masih gagal terhubung melalui `localhost` (misalnya muncul alamat IPv6 `::1`), jalankan ulang dari terminal Codespaces dengan `DB_HOST=127.0.0.1 python app.py`.

### Akun uji

| Nama | Email | Password |
|---|---|---|
| Budi Santoso | budi@contoh.id | budi123 |
| Ani Lestari | ani@contoh.id | ani123 |

### Pindah branch

```bash
git checkout lab-3
```

Branch yang tersedia: `lab-3`, `lab-4`, `lab-5`, `lab-6`, dan `solution`.

## 3. Panduan lab

### Lab 1: Riset CVE dan skor CVSS

1. Buka file `requirements.txt`.
2. Untuk `Flask`, `Werkzeug`, dan `requests`, cari CVE untuk versi tersebut di https://nvd.nist.gov.
3. Catat ID CVE, CWE, dan skor CVSS 3.1.
4. Hitung ulang skornya di https://www.first.org/cvss/calculator/3.1.
5. Urutkan prioritas perbaikan beserta alasannya.

### Lab 2: Threat modeling

Gunakan OWASP Threat Dragon (https://www.threatdragon.com) untuk memodelkan TokoLab: pengguna, aplikasi web, dan database PostgreSQL.

### Lab 3: Code review dan perbaikan

```bash
git checkout lab-3
```

Review `app.py`, `config.py`, dan folder `templates` memakai checklist keamanan dari slide. Temukan tiga masalah, catat nomor CWE-nya, perbaiki, lalu uji ulang di browser. Setelah selesai, ambil referensi solusi dan lihat perubahan contoh dari awal lab ke solusi:

```bash
git fetch origin solution:refs/remotes/origin/solution
git diff origin/lab-3 origin/solution -- app.py config.py templates/
```

Untuk membandingkan hasil kerja Anda saat ini dengan solusi (termasuk perubahan yang belum di-commit), gunakan `git diff origin/solution -- app.py config.py templates/`.

### Lab 4: Autentikasi, otorisasi, dan kripto

```bash
git checkout lab-4
```

1. Lihat cara password disimpan:
   ```bash
   psql -h localhost -U tokolab -d tokolab -c "SELECT email, password_hash FROM users;"
   ```
   Password database ada di file `.env`.
2. Ganti penyimpanan password menjadi bcrypt.
3. Login sebagai Budi, lalu coba buka invoice milik orang lain dengan mengganti angka di URL `/invoice/1`.
4. Perbaiki agar akses tersebut ditolak.
5. Enkripsi dan dekripsi file dengan OpenSSL:
   ```bash
   echo "data rahasia nasabah" > rahasia.txt
   openssl enc -aes-256-cbc -pbkdf2 -salt -in rahasia.txt -out rahasia.enc
   openssl enc -d -aes-256-cbc -pbkdf2 -in rahasia.enc -out hasil.txt
   ```
6. Periksa sertifikat TLS sebuah situs:
   ```bash
   openssl s_client -connect github.com:443 -servername github.com < /dev/null | openssl x509 -noout -subject -issuer -dates
   ```

### Lab 5: SQL injection, error, dan logging

```bash
git checkout lab-5
```

1. Di halaman login, isi email dengan `' OR '1'='1` dan password bebas. Amati hasilnya.
2. Isi email hanya dengan satu tanda petik `'`. Perhatikan pesan error yang muncul di browser.
3. Perbaiki query login memakai parameterized query, lalu ulangi serangan.
4. Ubah agar pesan error ke pengguna bersifat umum dan detailnya masuk ke log.
5. Tambahkan log untuk login berhasil dan gagal ke file `logs/security.log`.
6. Pastikan password tidak ikut tercatat di log.

### Lab 6: Memindai dengan tools

```bash
git checkout lab-6
mkdir -p reports
```

Jalankan aplikasi di satu terminal (`python app.py`), lalu buka terminal kedua untuk perintah berikut.

**Semgrep (SAST)**
```bash
semgrep scan --config p/owasp-top-ten .
```

**OWASP ZAP (DAST)**
```bash
docker run --rm --network host -v "$PWD/reports:/zap/wrk:rw" -t ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py -t http://localhost:5000 -r zap-report.html
```
Laporan ada di `reports/zap-report.html`. Klik kanan file itu di panel Explorer, pilih **Download**, lalu buka di browser.

**Dependency scanning**
```bash
pip-audit -r requirements.txt
```
Opsional, dengan OWASP Dependency-Check (unduhan data pertama bisa lama, lebih cepat bila memakai NVD API key):
```bash
docker run --rm -v "$PWD:/src" -v "$HOME/.dc-data:/usr/share/dependency-check/data" owasp/dependency-check:latest \
  --scan /src --enableExperimental --format HTML --out /src/reports --project TokoLab
```

**Gitleaks (secret scanning)**
```bash
gitleaks detect --source . -v
```

Setelah itu, pindah ke branch `solution` dan ulangi scan. Bandingkan jumlah temuannya.

### Lab 7: Analisis log serangan

Buka `logs/access.log`. Perintah yang membantu:

```bash
# IP dengan respons 401 terbanyak
grep '" 401 ' logs/access.log | awk '{print $1}' | sort | uniq -c | sort -rn | head

# Jejak SQL injection
grep -iE "union|%27|sqlmap" logs/access.log

# Semua aktivitas satu IP secara berurutan
grep "^203.0.113.45 " logs/access.log
```

Susun kronologi serangan dan tulis dua rekomendasi kontrol untuk mencegahnya.

## 4. Menjalankan di laptop sendiri (opsional)

Butuh Docker Desktop.

```bash
cp .env.example .env
docker compose --profile lokal up --build
```

Buka http://localhost:5000.
