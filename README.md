# Queens Puzzle Solver – Brute Force Murni

## a. Penjelasan Singkat Program

Program ini adalah aplikasi GUI berbasis **PyQt5** untuk menyelesaikan permainan **Queens Puzzle** menggunakan algoritma *brute force murni*.

Aturan yang diterapkan:

- Tepat satu queen pada setiap baris.
- Tidak ada dua queen dalam kolom yang sama.
- Tidak boleh bersebelahan (termasuk diagonal, jarak = 1).
- Tidak boleh berada dalam region huruf yang sama.

Program membaca file `.txt` berisi papan NxN, kemudian mengevaluasi seluruh kemungkinan kombinasi hingga solusi ditemukan atau semua kemungkinan habis diperiksa.

Jika solusi ditemukan, hasil dapat disimpan dalam bentuk gambar `.png`.

---

## b. Requirement Program

### Jika Menjalankan File `.exe`

Tidak perlu instalasi Python atau library tambahan.

### Jika Menjalankan dari Source Code

- Python 3.9 atau lebih baru
- Library yang dibutuhkan:

```bash
pip install PyQt5 matplotlib
```

## c. Cara Mengkompilasi Program

Program dikompilasi dari file main.py menggunakan PyInstaller dengan perintah:

```bash
pyinstaller --onefile --windowed main.py --distpath bin
```

Hasil executable akan tersedia pada:
```bash
bin/main.exe
```

Karena file .exe sudah disediakan di folder bin/, pengguna tidak perlu melakukan kompilasi ulang.

## d. Cara Menjalankan dan Menggunakan Program
### Menjalankan Versi Executable (Disarankan)

Buka:
```bash
bin/main.exe
```

### Menjalankan dari Source Code
```bash
cd repo\src
```

```bash
python main.py
```

Cara Penggunaan
1. Klik tombol LOAD FILE TXT
2. Pilih file puzzle (.txt) berformat NxN
3. Program akan menjalankan brute force otomatis
4. Jika solusi ditemukan:

- Queen akan ditampilkan di papan

- Klik SIMPAN untuk menyimpan hasil sebagai gambar

5. Jika tidak ada solusi, program akan menampilkan pesan bahwa seluruh kombinasi telah diperiksa

### Format File Input

Contoh 4×4:
```bash
ABCD
ABCD
EFGH
EFGH
```

Ketentuan:
- Jumlah baris = jumlah kolom (NxN)
- Setiap baris memiliki panjang yang sama

## e. Author / Identitas Pembuat
Nama: Tengku Naufal Saqib

NIM: 13524012