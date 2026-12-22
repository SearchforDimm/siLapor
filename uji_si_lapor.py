"""Membandingkan program asli dan versi sederhana. Jalankan: python uji_si_lapor.py

Kedua program diberi ketikan yang sama; tulisan di layarnya harus sama persis.
Satu perbedaan disengaja: menu Ombudsman [4] Lacak tiket, diuji terpisah.
"""

import builtins
import contextlib
import io
import random

import si_lapor_asli as asli
import si_lapor_sederhana as baru


def jalankan(modul, penjawab):
    """Menjalankan main() dengan jawaban otomatis, mengembalikan isi layar."""
    layar, posisi = io.StringIO(), 0

    def input_palsu(pesan):
        nonlocal posisi
        sejak_tadi = layar.getvalue()[posisi:]
        jawaban = penjawab(pesan, sejak_tadi)
        layar.write(f"{pesan}{jawaban}\n")
        posisi = len(layar.getvalue())
        return jawaban

    input_asli, builtins.input = builtins.input, input_palsu
    try:
        with contextlib.redirect_stdout(layar):
            try:
                modul.main()
            except EOFError:
                pass
    finally:
        builtins.input = input_asli
    return layar.getvalue()


def dari_daftar(jawaban):
    sisa = iter(jawaban)
    return lambda pesan, layar: next(sisa)


def acak(benih, jumlah=300):
    rng, hitung = random.Random(benih), 0
    di_ombudsman = False

    def jawab(pesan, layar):
        nonlocal hitung, di_ombudsman
        hitung += 1
        if hitung > jumlah:
            raise EOFError
        if "Input tidak valid" not in layar:      # salah ketik: menunya masih sama
            di_ombudsman = "[4] Lacak tiket" in layar
        if rng.random() < 0.05:
            return rng.choice(["", "abc", "-1", "9999", "  "])
        if "ID tiket" in pesan:
            return rng.choice([f"LPR-2026-{rng.randint(0, 15):03d}", "lpr-2026-3",
                               "LPR-2026-999", "LPR-2025-001", "ngawur"])
        if "Majukan jam" in pesan:
            return str(rng.choice([0, 1, 6, 7, 42, 48, 49, 170]))
        if pesan.startswith(("Pilih", "Urgensi")):
            maks = 3 if di_ombudsman else 5
            # angka 0 (keluar/kembali) dibuat jarang agar sesi panjang
            return str(rng.choice([0] + list(range(1, maks + 1)) * 2))
        return f"teks {rng.randint(1, 99)}"

    return jawab


# Alur T01-T10 pada laporan, ditambah sanksi tiket 005 sebelum Raport Merah
ALUR_LAPORAN = [
    "9", "4",
    "1", "1", "Uji", "Lokasi", "3", "Jalan amblas", "1",     # T02
    "2", "LPR-2026-008", "3", "LPR-2026-003", "0",            # T03, T04
    "2", "3", "1", "2", "satu", "2", "dua", "3", "4", "1", "0",  # T05-T07
    "3", "1", "60", "2", "1", "2", "2", "3",                  # T08, T09
    "2", "1", "3", "1", "10", "0", "0",                       # 005, T10, T11
]


def uji():
    a = jalankan(asli, dari_daftar(ALUR_LAPORAN))
    b = jalankan(baru, dari_daftar(ALUR_LAPORAN))
    assert a == b, "alur laporan berbeda"
    print("Alur laporan T01-T11: sama")

    aksi = {"dibatalkan (pop)": 0, "Status 'Selesai' dibatalkan": 0,
            "melewati SLA dan": 0, "Sanksi dijatuhkan": 0, "Tidak ada sanksi": 0,
            "Posisi antrean": 0, "Selesaikan dahulu": 0, "Antrean kosong.": 0,
            "Antrean audit kosong": 0, "Panggil tiket terlebih": 0,
            "Tidak ada catatan progres": 0, "RAPORT MERAH INSTANSI": 0}
    for benih in range(1000):
        a, b = jalankan(asli, acak(benih)), jalankan(baru, acak(benih))
        assert a == b, f"sesi acak {benih} berbeda"
        for teks in aksi:
            aksi[teks] += a.count(teks)
    assert all(aksi.values()), f"ada fitur yang tidak pernah teruji: {aksi}"
    print("1000 sesi acak: sama")
    print("  Berapa kali tiap kejadian muncul:", aksi)

    hasil = jalankan(baru, dari_daftar(["3", "4", "LPR-2026-005", "4", "xx", "0", "0"]))
    assert "Posisi antrean: 2 dari 3" in hasil and "Tiket tidak ditemukan." in hasil
    print("Lacak tiket di menu Ombudsman: benar")

    hasil = jalankan(baru, dari_daftar(["²", "1", "2", "LPR-2026-²", "0", "0"]))
    assert "Input tidak valid" in hasil and "Tiket tidak ditemukan." in hasil
    print("Ketikan aneh seperti '²' ditolak dengan aman: benar")


if __name__ == "__main__":
    uji()
    print("SEMUA LULUS")
