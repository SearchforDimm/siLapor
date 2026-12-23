# SI-LAPOR

Program Python untuk mengatur antrean keluhan warga ke instansi pemerintah. Cara kerjanya mirip ruang UGD: laporan diurutkan dari yang paling gawat, jadi jembatan ambles ditangani sebelum lampu gang mati walaupun laporannya masuk belakangan. Petugas yang telat atau asal menutup laporan bisa diberi poin hukuman oleh Ombudsman.

Dibuat untuk Tugas Akhir Struktur Data oleh Kelompok 2, PTIK Universitas Negeri Jakarta, 2026.

## Cara menjalankan

Yang dibutuhkan cuma Python 3.

```bash
python si_lapor_sederhana.py
```

Kalau mau lewat Google Colab, salin seluruh isi [`si_lapor_sederhana.py`](si_lapor_sederhana.py) ke satu sel, lalu jalankan.

Laporan yang kamu buat akan hilang begitu program ditutup, karena datanya belum disimpan ke file.

## Alur laporan

```mermaid
flowchart TD
    A[Warga membuat laporan] --> B[Menunggu di antrean]
    B -->|paling gawat dipanggil| C[Ditangani petugas]
    C --> D[Selesai]
    D -->|disanggah warga| E[Diperiksa Ombudsman]
    B -->|telat| E
    C -->|telat| E
    E -->|dengan atau tanpa sanksi| B
```

Warga bisa membuat laporan, melacak tiketnya, dan menyanggah kalau tiket ditutup padahal masalahnya belum beres.

Petugas memanggil tiket dari antrean instansinya, mencatat progres, lalu menandainya selesai. Catatan terakhir bisa dibatalkan kalau salah tulis. Satu instansi cuma boleh memegang satu tiket, jadi yang sedang dikerjakan harus selesai dulu sebelum memanggil tiket berikutnya.

Ombudsman memajukan jam simulasi untuk mencari tiket yang telat, memeriksa tiket bermasalah, dan memutuskan perlu diberi sanksi atau tidak. Ombudsman juga bisa melacak tiket dan melihat Raport Merah, yaitu peringkat instansi dari poin hukuman terbanyak.

## Struktur data yang dipakai

| Metode | Ibaratnya | Dipakai untuk |
|:--|:--|:--|
| Priority Queue | Ruang UGD, yang paling gawat masuk dulu | Memilih tiket berikutnya |
| Stack | Tumpukan piring, yang diambil selalu yang paling atas | Riwayat tiket, undo, sanggahan |
| Binary Search | Mencari halaman buku dengan membuka bagian tengah, lalu membuang separuh yang salah | Mencari tiket dari ID |
| Merge Sort | Membagi kartu jadi tumpukan kecil, lalu menggabungkannya sambil diurutkan | Peringkat Raport Merah |

<details>
<summary>Letaknya di kode</summary>

- Priority Queue: `masuk_antrean()`, `panggil_tiket()`
- Stack: `push_riwayat()`, `pop_riwayat()`, `peek_riwayat()`
- Binary Search: `cari_tiket()`
- Linear Search (pembanding): `cari_tiket_linear()`, `tampil_perbandingan()`
- Merge Sort: `merge_sort()`, `susun_raport_merah()`

Selain itu ada Linear Scan di `pindai_sla()` untuk mencari tiket yang telat, dan antrean biasa (FIFO) di `antrean_audit` untuk tiket yang menunggu diperiksa Ombudsman.

</details>

## Binary Search dibanding Linear Search

Linear Search ibarat membuka buku dari halaman 1 lalu membaliknya satu per satu. Program ini mencari tiket dengan Binary Search, sedangkan Linear Search hanya ada untuk pembanding. Pilih menu `5` di menu utama untuk mencobanya.

| Jumlah tiket | Langkah Binary | Langkah Linear | Waktu Binary | Waktu Linear |
|--:|--:|--:|--:|--:|
| 7 | 2,4 | 4,0 | 0,0082 ms | 0,0065 ms |
| 100 | 5,7 | 50,5 | 0,0077 ms | 0,0497 ms |
| 1.000 | 9,2 | 501,0 | 0,0134 ms | 0,4711 ms |
| 10.000 | 12,5 | 5.001,0 | 0,0202 ms | 5,1819 ms |
| 50.000 | 14,8 | 25.001,0 | 0,0208 ms | 23,7511 ms |

Angkanya rata-rata dari sekitar 20 pencarian yang ID-nya tersebar merata. Jumlah langkahnya selalu sama, tapi waktunya berubah-ubah tergantung komputer. Baris pertama memakai tiket bawaan program, sisanya data tiruan.

Dengan 7 tiket, keduanya hampir sama cepat. Bedanya baru terasa saat tiketnya banyak, karena Linear Search harus melewati rata-rata separuh daftar. Binary Search cuma perlu sekitar satu langkah tambahan setiap kali jumlah tiketnya dua kali lipat, asalkan daftarnya sudah urut.

## Batas waktu dan hukuman

| Prioritas | Batas waktu | Hukuman jika telat |
|:--|--:|--:|
| 1 (Kritis) | 6 jam | 30 poin |
| 2 (Mendesak) | 48 jam | 20 poin |
| 3 (Reguler) | 168 jam | 10 poin |

Tiket yang asal ditutup lalu disanggah warga kena 15 poin, apa pun prioritasnya. Poin baru masuk setelah Ombudsman menjatuhkan sanksi, dan satu tiket hanya bisa dinilai telat satu kali.

## Coba dulu

Jalankan program, lalu ketik angka di kolom kiri dari atas ke bawah.

| Ketik | Yang terjadi |
|:--|:--|
| `2` `3` `1` | Petugas Bina Marga memanggil tiket paling gawat, LPR-2026-001 |
| `2`, lalu catatan bebas | Catatan ditaruh di puncak Stack |
| `3` | Catatan tadi dibatalkan |
| `4` `0` | Tiket selesai, kembali ke menu utama |
| `3` `1` `60` | Jam maju 60 jam, tiket yang telat ditarik ke Ombudsman |
| `2` `1` | Tiket terdepan diperiksa, instansinya kena sanksi |
| `3` | Raport Merah tampil |
| `0` `0` | Keluar |

Raport Merahnya akan seperti ini:

```text
No  Instansi                  Poin  Kasus  Status
----------------------------------------------------------------
1   Dinas Bina Marga            45      3  Buruk
2   Dinas Perhubungan           40      3  Buruk
3   Kecamatan Pulogadung        20      1  Perhatian
4   Kelurahan Rawamangun        10      1  Perhatian
5   Dinas Pertamanan             0      0  Baik
```

Instansi tanpa poin berstatus Baik. Di bawah 30 poin statusnya Perhatian, di bawah 60 Buruk, dan mulai 60 ke atas Kritis.

## Pengujian

```bash
python uji_si_lapor.py
```

Skrip ini menjalankan program lama dan program baru dengan ketikan yang sama, lalu membandingkan tulisan di layarnya. Yang dicoba adalah alur T01 sampai T11 dari laporan, ditambah 1.000 sesi dengan ketikan acak. Skrip ini juga memastikan Binary Search dan Linear Search selalu menemukan tiket yang sama. Kalau semuanya benar, muncul `SEMUA LULUS`.

## Isi repo

- [`si_lapor_sederhana.py`](si_lapor_sederhana.py): program yang dipakai
- [`si_lapor_asli.py`](si_lapor_asli.py): kode lama dari Colab Tahap 2, disimpan untuk pembanding
- [`uji_si_lapor.py`](uji_si_lapor.py): skrip pengujian

<details>
<summary>Perubahan dari versi lama</summary>

- Data instansi yang dulu tersebar di tiga tempat sekarang disatukan di `instansi`.
- `cari_tiket()` langsung mengembalikan tiketnya, atau `None` jika tidak ada. Dulu nomor urut, atau `-1`.
- `catat_progres()`, `undo_progres()`, `selesaikan_tiket()`, dan `sanggah_tiket()` hanya mengembalikan pesan, tanpa `True`/`False`.
- `panggil_tiket()` mengembalikan `(tiket, pesan)`.
- Ada menu `5` untuk membandingkan Binary Search dan Linear Search.
- Lacak tiket di menu Ombudsman juga menampilkan posisi antrean.
- Karakter aneh seperti `²` sekarang ditolak. Dulu programnya berhenti karena error.
- `catatan_audit` dihapus karena tidak pernah ditampilkan.

</details>
