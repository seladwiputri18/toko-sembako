PANDUAN WEBSITE TOKO SEMBAKO

ISI WEBSITE
- Login Admin dan Kasir
- Dashboard ringkasan
- Daftar produk
- Tambah produk (khusus Admin)
- Transaksi satu jenis produk per transaksi
- Stok otomatis berkurang setelah transaksi berhasil
- Laporan penjualan
- Data tersimpan menggunakan SQLite

CARA MENJALANKAN (WINDOWS)
1. Ekstrak file ZIP ini terlebih dahulu.
2. Pastikan Python sudah terpasang di komputer/laptop.
   Unduh Python dari https://www.python.org/downloads/
   Saat memasang Python, centang pilihan "Add Python to PATH".
3. Buka folder hasil ekstrak.
4. Klik dua kali JALANKAN_WEBSITE.bat.
5. Tunggu proses pemasangan Flask selesai.
6. Buka Chrome atau browser lain.
7. Ketik alamat http://127.0.0.1:5000
8. Login menggunakan akun di bawah.

AKUN DEMONSTRASI
Admin:
Username: admin
Password: admin123

Kasir:
Username: kasir
Password: kasir123

CARA MENGHENTIKAN
Kembali ke jendela hitam yang menjalankan aplikasi, lalu tekan Ctrl + C.

CATATAN
- Website ini berjalan secara lokal di komputer, bukan otomatis online di internet.
- Jangan tutup jendela hitam selama website sedang digunakan.
- Database toko_sembako.db dibuat otomatis saat pertama kali dijalankan.
- Data produk dan transaksi tersimpan walaupun aplikasi ditutup.
- Akun di atas hanya untuk demonstrasi tugas. Ganti pengaturan keamanan sebelum penggunaan nyata.
- Fitur mengikuti batasan makalah: transaksi hanya satu jenis produk per transaksi.
- Edit/hapus produk, keranjang banyak produk, cetak struk, dan filter tanggal belum dibuat.
