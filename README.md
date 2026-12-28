# vfmt

Validator format data simulasi dengan antarmuka web lokal. Python menyajikan halaman di perangkat yang sama. Browser memeriksa format MM/YY, ID 16 digit, Luhn, label 3 digit, duplikat dan konflik label.

## Menjalankan di Termux

Gunakan Python 3 dan Git. Tidak perlu memasang paket pip.

Jika belum punya salinan repo, jalankan sekali dari folder utama Termux.

```bash
git clone https://github.com/3luesky-dev/vfmt.git
```

Untuk memperbarui dan menjalankan aplikasi, gunakan perintah berikut.

```bash
cd ~/vfmt
git pull --ff-only
python vfmt.py
```

Biarkan Termux berjalan. Buka http://127.0.0.1:5000/ di Chrome pada HP yang sama. Isi expiry dan masukkan satu ID uji beserta label per baris, dipisahkan spasi. Tekan **Validasi** tanpa perlu mengetik END. Tekan **Bersihkan** untuk menghapus tampilan hasil. Untuk mematikan server, kembali ke Termux dan tekan Ctrl+C.

## Privasi dan batasan

Gunakan data sintetis saja. Jangan masukkan nomor kartu atau CVV asli. Input terlihat saat diketik dan dikosongkan setelah diproses. Aplikasi tidak mengirim data formulir ke server atau menyimpannya di database. Hasil hanya menampilkan empat digit terakhir ID tanpa expiry atau label.

Expiry hanya diperiksa formatnya. Luhn tidak menentukan status kartu. Duplikat identik dihitung sekali dalam hasil. ID dengan konflik label dikeluarkan dari hasil.

[Lisensi MIT](LICENSE)
