"""
SI-LAPOR
Sistem Manajemen Pengaduan Pelayanan Publik Berbasis Prioritas dan
Pengawasan Maladministrasi Terintegrasi dengan Ombudsman RI

Tugas Akhir Struktur Data - Kelompok 2 (versi disederhanakan)

Metode struktur data, dengan perumpamaan:
  1. Priority Queue : ruang UGD, yang paling gawat dilayani dulu
  2. Stack          : tumpukan piring, yang terakhir ditaruh diambil dulu
  3. Binary Search  : cari halaman buku, buka tengah lalu buang separuh
  4. Merge Sort     : bagi kartu jadi tumpukan kecil, gabung sambil diurutkan

Pembanding untuk Binary Search:
  Linear Search     : buka buku dari halaman 1, balik satu per satu
"""

import heapq
from time import perf_counter

# ======================================================================
# ATURAN
# ======================================================================
LABEL_PRIORITAS = {1: "Kritis", 2: "Mendesak", 3: "Reguler"}
SLA_JAM = {1: 6, 2: 48, 3: 168}              # batas waktu (jam)
PENALTI_SLA = {1: 30, 2: 20, 3: 10}          # poin hukuman jika telat
PENALTI_TUTUP_SEPIHAK = 15                   # poin hukuman jika asal tutup

STATUS_MENUNGGU = "Menunggu"
STATUS_DITANGANI = "Ditangani"
STATUS_SELESAI = "Selesai"
STATUS_DIAUDIT = "Diaudit Ombudsman"

# ======================================================================
# DATA UTAMA
# ======================================================================
daftar_tiket = []     # semua tiket, selalu urut nomor (syarat Binary Search)
antrean_audit = []    # ID tiket yang menunggu diperiksa Ombudsman (FIFO)
instansi = {}         # satu "map" per instansi: nama, nilai, antrean, tiket aktif
jam_sistem = 0        # jam pura-pura


# ======================================================================
# STACK : riwayat setiap tiket
# ======================================================================
def push_riwayat(tiket, jenis, pelaku, catatan):
    """Taruh catatan baru di puncak tumpukan."""
    tiket["riwayat_aksi"].append(
        {"jam": jam_sistem, "jenis": jenis, "pelaku": pelaku, "catatan": catatan}
    )


def pop_riwayat(tiket):
    """Ambil catatan paling atas."""
    return tiket["riwayat_aksi"].pop()


def peek_riwayat(tiket):
    """Intip catatan paling atas. Tidak pernah kosong: ada catatan 'dibuat'."""
    return tiket["riwayat_aksi"][-1]


# ======================================================================
# BINARY SEARCH : mencari tiket berdasarkan ID
# ======================================================================
def nomor_dari_id(id_tiket):
    """'LPR-2026-001' menjadi 1. None jika formatnya salah."""
    bagian = id_tiket.strip().upper().split("-")
    if len(bagian) == 3 and bagian[:2] == ["LPR", "2026"] and bagian[2].isdecimal():
        return int(bagian[2])
    return None


# data=daftar_tiket: biasanya mencari di daftar asli, tapi bisa diganti
# daftar lain untuk perbandingan.
def cari_tiket(id_tiket, data=daftar_tiket):
    """Mengembalikan (tiket, jumlah langkah). Tiket = None jika tidak ada."""
    target = nomor_dari_id(id_tiket)
    if target is None:
        return None, 0
    low, high, langkah = 0, len(data) - 1, 0
    while low <= high:
        langkah += 1
        mid = (low + high) // 2
        nomor = nomor_dari_id(data[mid]["id_tiket"])
        if nomor == target:
            return data[mid], langkah
        if nomor < target:
            low = mid + 1       # buang separuh kiri
        else:
            high = mid - 1      # buang separuh kanan
    return None, langkah


# ======================================================================
# LINEAR SEARCH : hanya untuk dibandingkan dengan Binary Search
# ======================================================================
def cari_tiket_linear(id_tiket, data=daftar_tiket):
    """Hasilnya sama dengan cari_tiket(), tapi diperiksa satu per satu."""
    target = nomor_dari_id(id_tiket)
    if target is None:
        return None, 0
    for langkah, tiket in enumerate(data, start=1):
        if nomor_dari_id(tiket["id_tiket"]) == target:
            return tiket, langkah
    return None, len(data)


def ukur_pencarian(cari, sampel, data):
    """Mengembalikan rata-rata (langkah, waktu dalam ms) per pencarian."""
    mulai = perf_counter()
    langkah = sum(cari(tiket["id_tiket"], data)[1] for tiket in sampel)
    waktu = (perf_counter() - mulai) * 1000
    return langkah / len(sampel), waktu / len(sampel)


# ======================================================================
# MERGE SORT : peringkat Raport Merah
# ======================================================================
def merge_sort(data, kunci):
    """Bagi dua sampai tinggal satu, lalu gabung sambil diurutkan."""
    if len(data) <= 1:
        return data
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], kunci)
    kanan = merge_sort(data[tengah:], kunci)
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        if kunci(kiri[i]) <= kunci(kanan[j]):
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    return hasil + kiri[i:] + kanan[j:]


def susun_raport_merah():
    """Poin terbesar dulu, lalu kasus terbanyak, lalu nama A-Z."""
    return merge_sort(
        list(instansi.values()),
        lambda inst: (-inst["poin"], -inst["kasus"], inst["nama"].lower()),
    )


def status_evaluasi(poin):
    if poin == 0:
        return "Baik"
    if poin < 30:
        return "Perhatian"
    if poin < 60:
        return "Buruk"
    return "Kritis"


# ======================================================================
# LOGIKA PROGRAM
# ======================================================================
def sisa_sla(tiket):
    """Sisa waktu dalam jam. Minus berarti sudah telat."""
    return tiket["waktu_masuk"] + tiket["batas_sla"] - jam_sistem


def kunci_heap(tiket):
    """Urutan antrean: paling gawat, lalu paling lama menunggu, lalu ID."""
    return (tiket["tingkat_prioritas"], tiket["waktu_masuk"], tiket["id_tiket"])


def masuk_antrean(tiket):
    """Priority Queue (enqueue)."""
    antrean = instansi[tiket["instansi_tujuan"]]["antrean_prioritas"]
    heapq.heappush(antrean, kunci_heap(tiket))


def kirim_ke_audit(tiket, alasan):
    tiket["status_tiket"] = STATUS_DIAUDIT
    tiket["alasan_audit"] = alasan
    antrean_audit.append(tiket["id_tiket"])


def buat_tiket(nama, lokasi, kode, keluhan, prioritas):
    tiket = {
        "id_tiket": f"LPR-2026-{len(daftar_tiket) + 1:03d}",
        "nama_pelapor": nama,
        "lokasi": lokasi,
        "instansi_tujuan": kode,
        "deskripsi_keluhan": keluhan,
        "tingkat_prioritas": prioritas,
        "batas_sla": SLA_JAM[prioritas],
        "waktu_masuk": jam_sistem,
        "status_tiket": STATUS_MENUNGGU,
        "riwayat_aksi": [],
        "alasan_audit": "",
        "sla_dinilai": False,      # True = sudah pernah dinilai telat
    }
    push_riwayat(tiket, "dibuat", "Warga", "Tiket dibuat")
    daftar_tiket.append(tiket)
    masuk_antrean(tiket)
    return tiket


def panggil_tiket(kode):
    """Priority Queue (dequeue). Mengembalikan (tiket atau None, pesan)."""
    inst = instansi[kode]
    if inst["tiket_aktif"]:
        return None, f"Selesaikan dahulu tiket aktif {inst['tiket_aktif']['id_tiket']}."
    if not inst["antrean_prioritas"]:
        return None, "Antrean kosong."
    id_tiket = heapq.heappop(inst["antrean_prioritas"])[2]
    tiket, _ = cari_tiket(id_tiket)
    tiket["status_tiket"] = STATUS_DITANGANI
    push_riwayat(tiket, "diambil", "Petugas", "Tiket mulai ditangani")
    inst["tiket_aktif"] = tiket
    return tiket, "Tiket berhasil dipanggil."


# Tiga fungsi berikut butuh tiket aktif. Pengecekannya satu kali di menu_petugas().
def catat_progres(kode, catatan):
    push_riwayat(instansi[kode]["tiket_aktif"], "progres", "Petugas", catatan)
    return "Catatan progres ditambahkan (push)."


def undo_progres(kode):
    tiket = instansi[kode]["tiket_aktif"]
    if peek_riwayat(tiket)["jenis"] != "progres":
        return "Tidak ada catatan progres yang dapat dibatalkan."
    return f"Catatan dibatalkan (pop): \"{pop_riwayat(tiket)['catatan']}\""


def selesaikan_tiket(kode):
    tiket = instansi[kode]["tiket_aktif"]
    push_riwayat(tiket, "selesai", "Petugas", "Laporan ditandai selesai")
    tiket["status_tiket"] = STATUS_SELESAI
    instansi[kode]["tiket_aktif"] = None
    return f"Tiket {tiket['id_tiket']} ditandai selesai."


def sanggah_tiket(id_tiket):
    """Warga protes: cabut status 'Selesai' (pop), kirim ke Ombudsman."""
    tiket, _ = cari_tiket(id_tiket)
    if tiket is None:
        return "Tiket tidak valid."
    if tiket["status_tiket"] != STATUS_SELESAI:
        return "Hanya tiket berstatus 'Selesai' yang dapat disanggah."
    pop_riwayat(tiket)
    kirim_ke_audit(tiket, "Sanggahan warga")
    return (f"Status 'Selesai' dibatalkan. Tiket {tiket['id_tiket']} "
            f"diteruskan ke antrean audit Ombudsman RI.")


def pindai_sla():
    """Linear Scan: periksa tiket satu per satu, tarik yang telat ke audit."""
    terlambat = []
    for tiket in daftar_tiket:
        belum_selesai = tiket["status_tiket"] in (STATUS_MENUNGGU, STATUS_DITANGANI)
        if not belum_selesai or tiket["sla_dinilai"] or sisa_sla(tiket) >= 0:
            continue
        inst = instansi[tiket["instansi_tujuan"]]
        if tiket["status_tiket"] == STATUS_MENUNGGU:
            inst["antrean_prioritas"].remove(kunci_heap(tiket))
            heapq.heapify(inst["antrean_prioritas"])      # rapikan lagi heap-nya
        else:
            inst["tiket_aktif"] = None
        tiket["sla_dinilai"] = True
        kirim_ke_audit(tiket, "Melewati batas SLA")
        terlambat.append(tiket)
    return terlambat


def proses_audit(jatuhkan_sanksi):
    """Periksa tiket terdepan, lalu kembalikan ke antrean instansinya."""
    tiket, _ = cari_tiket(antrean_audit.pop(0))
    poin = 0
    if jatuhkan_sanksi:
        if tiket["alasan_audit"] == "Melewati batas SLA":
            poin = PENALTI_SLA[tiket["tingkat_prioritas"]]
        else:
            poin = PENALTI_TUTUP_SEPIHAK
        inst = instansi[tiket["instansi_tujuan"]]
        inst["poin"] += poin
        inst["kasus"] += 1
    tiket["status_tiket"] = STATUS_MENUNGGU
    masuk_antrean(tiket)
    return poin


# ======================================================================
# DATA SIMULASI AWAL
# ======================================================================
def inisialisasi_data():
    global jam_sistem
    jam_sistem = 0
    daftar_tiket.clear()
    antrean_audit.clear()

    for kode, nama, kasus, poin in [
        ("KEL", "Kelurahan Rawamangun", 1, 10),
        ("KEC", "Kecamatan Pulogadung", 1, 20),
        ("BM", "Dinas Bina Marga", 3, 45),
        ("DISHUB", "Dinas Perhubungan", 2, 20),
        ("DISTAM", "Dinas Pertamanan", 0, 0),
    ]:
        instansi[kode] = {"nama": nama, "kasus": kasus, "poin": poin,
                          "antrean_prioritas": [], "tiket_aktif": None}

    for data in [
        ("Budi Santoso", "Jl. Raya Bogor km 5", "BM",
         "Jembatan penghubung ambles", 1),
        ("Siti Aminah", "Gang Melati RT 03", "BM",
         "Lampu penerangan gang mati", 3),
        ("Agus Salim", "Kantor Kelurahan Rawamangun", "KEL",
         "Antrean pengurusan KTP tidak jelas", 3),
        ("Rina Marlina", "Perempatan Jl. Pemuda", "DISHUB",
         "Traffic light mati di persimpangan padat", 2),
        ("Hendra Wijaya", "Jl. Rawamangun Raya", "BM",
         "Penutup gorong-gorong hilang", 2),
        ("Dewi Lestari", "Jl. Pemuda depan SD 05", "DISTAM",
         "Pohon tumbang menutup akses utama", 1),
        ("Joko Prasetyo", "Kantor Kecamatan Pulogadung", "KEC",
         "Pelayanan surat pengantar tertunda", 3),
    ]:
        buat_tiket(*data)

    # LPR-2026-003 sengaja ditutup tanpa dikerjakan, untuk bahan sanggahan
    panggil_tiket("KEL")
    selesaikan_tiket("KEL")


# ======================================================================
# TAMPILAN & INPUT
# ======================================================================
def judul(teks):
    print("\n" + "=" * 64)
    print(teks.center(64))
    print("=" * 64)
    print(f"Jam sistem: {jam_sistem}".rjust(64))


def input_angka(pesan, pilihan):
    """Tanya terus sampai angkanya ada di pilihan."""
    while True:
        masukan = input(pesan).strip()
        if masukan.isdecimal() and int(masukan) in pilihan:
            return int(masukan)
        print("  Input tidak valid. Pilih salah satu angka pada menu.")


def input_teks(pesan):
    while True:
        masukan = input(pesan).strip()
        if masukan:
            return masukan
        print("  Input tidak boleh kosong.")


def pilih_menu(*opsi, nol="Kembali ke menu utama", pesan="Pilih menu: "):
    for nomor, teks in enumerate(opsi, start=1):
        print(f"[{nomor}] {teks}")
    print(f"[0] {nol}")
    return input_angka(pesan, range(len(opsi) + 1))


def pilih_instansi(pesan):
    """Mengembalikan kode instansi, atau None jika batal."""
    print("\nDaftar instansi:")
    for nomor, inst in enumerate(instansi.values(), start=1):
        print(f"  [{nomor}] {inst['nama']}")
    print("  [0] Batal")
    nomor = input_angka(pesan, range(len(instansi) + 1))
    return list(instansi)[nomor - 1] if nomor else None


def tampil_riwayat(tiket):
    print("  Riwayat tindakan (Stack, puncak di atas):")
    riwayat = tiket["riwayat_aksi"]
    for nomor in range(len(riwayat), 0, -1):
        aksi = riwayat[nomor - 1]
        penanda = "<- puncak" if nomor == len(riwayat) else ""
        print(f"   {nomor}. [jam {aksi['jam']:>3}] "
              f"{aksi['pelaku']}: {aksi['catatan']} {penanda}")


def tampil_detail(tiket):
    prioritas = tiket["tingkat_prioritas"]
    sisa = sisa_sla(tiket)
    ket_sisa = f"sisa {sisa} jam" if sisa >= 0 else f"lewat {-sisa} jam"
    print(f"  ID Tiket   : {tiket['id_tiket']}")
    print(f"  Pelapor    : {tiket['nama_pelapor']}")
    print(f"  Lokasi     : {tiket['lokasi']}")
    print(f"  Instansi   : {instansi[tiket['instansi_tujuan']]['nama']}")
    print(f"  Keluhan    : {tiket['deskripsi_keluhan']}")
    print(f"  Prioritas  : {prioritas} ({LABEL_PRIORITAS[prioritas]})")
    print(f"  Status     : {tiket['status_tiket']}")
    print(f"  Batas SLA  : {tiket['batas_sla']} jam "
          f"(masuk jam {tiket['waktu_masuk']}, {ket_sisa})")
    if tiket["status_tiket"] == STATUS_DIAUDIT:
        print(f"  Alasan audit: {tiket['alasan_audit']}")


def lacak_tiket():
    """Dipakai bersama oleh Warga dan Ombudsman."""
    tiket, langkah = cari_tiket(input_teks("Masukkan ID tiket (contoh LPR-2026-001): "))
    if tiket is None:
        print("Tiket tidak ditemukan.")
        return
    print(f"\nTiket ditemukan dengan Binary Search ({langkah} langkah, "
          f"dari {len(daftar_tiket)} tiket).")
    tampil_detail(tiket)
    tampil_riwayat(tiket)
    if tiket["status_tiket"] == STATUS_MENUNGGU:
        antrean = sorted(instansi[tiket["instansi_tujuan"]]["antrean_prioritas"])
        posisi = antrean.index(kunci_heap(tiket)) + 1
        print(f"  Posisi antrean: {posisi} dari {len(antrean)} "
              f"tiket menunggu di instansi ini")


def tampil_raport_merah():
    print("\nRAPORT MERAH INSTANSI (Merge Sort, poin penalti tertinggi)")
    print(f"{'No':<4}{'Instansi':<24}{'Poin':>6}{'Kasus':>7}  Status")
    print("-" * 64)
    for no, inst in enumerate(susun_raport_merah(), start=1):
        print(f"{no:<4}{inst['nama']:<24}{inst['poin']:>6}{inst['kasus']:>7}  "
              f"{status_evaluasi(inst['poin'])}")


def tampil_ringkasan():
    judul("RINGKASAN SELURUH TIKET AKTIF")
    aktif = [t for t in daftar_tiket if t["status_tiket"] != STATUS_SELESAI]
    if not aktif:
        print("Tidak ada tiket aktif.")
        return
    print(f"{'ID Tiket':<14}{'Instansi':<9}{'P':<3}{'Status':<19}{'Sisa SLA':>9}")
    print("-" * 64)
    for t in aktif:
        print(f"{t['id_tiket']:<14}{t['instansi_tujuan']:<9}"
              f"{t['tingkat_prioritas']:<3}{t['status_tiket']:<19}{sisa_sla(t):>7} j")
    print(f"\nTotal tiket aktif: {len(aktif)} dari {len(daftar_tiket)} tiket")


def tampil_perbandingan():
    judul("BINARY SEARCH VS LINEAR SEARCH")
    print(f"{'':<10}{'Rata-rata langkah':>24}{'Rata-rata waktu (ms)':>28}")
    print(f"{'Tiket':<10}{'Binary':>12}{'Linear':>12}{'Binary':>14}{'Linear':>14}")
    print("-" * 64)
    tiruan = [{"id_tiket": f"LPR-2026-{n:03d}"} for n in range(1, 50001)]
    for data in (daftar_tiket, tiruan[:100], tiruan[:1000], tiruan[:10000], tiruan):
        jarak = max(1, len(data) // 20)
        sampel = data[jarak // 2::jarak]      # sekitar 20 ID, tersebar merata
        langkah_b, waktu_b = ukur_pencarian(cari_tiket, sampel, data)
        langkah_l, waktu_l = ukur_pencarian(cari_tiket_linear, sampel, data)
        print(f"{len(data):<10}{langkah_b:>12.1f}{langkah_l:>12.1f}"
              f"{waktu_b:>14.4f}{waktu_l:>14.4f}")
    print("\nBaris pertama memakai tiket yang ada sekarang, sisanya data tiruan.")


# ======================================================================
# MENU WARGA
# ======================================================================
def form_laporan():
    nama = input_teks("Nama pelapor      : ")
    lokasi = input_teks("Lokasi            : ")
    kode = pilih_instansi("Pilih instansi tujuan: ")
    if kode is None:
        return
    keluhan = input_teks("Deskripsi keluhan  : ")
    print("  Level prioritas:")
    for p, label in LABEL_PRIORITAS.items():
        print(f"   [{p}] {label:<9} batas SLA {SLA_JAM[p]} jam")
    prioritas = input_angka("Urgensi (1-3)     : ", LABEL_PRIORITAS)
    tiket = buat_tiket(nama, lokasi, kode, keluhan, prioritas)
    print(f"\nTiket berhasil dibuat. ID Tiket: {tiket['id_tiket']}")
    print(f"Batas penyelesaian (SLA): {tiket['batas_sla']} jam")


def menu_warga():
    while True:
        judul("MENU WARGA")
        pilihan = pilih_menu("Buat laporan baru", "Lacak status & riwayat tiket",
                             "Sanggah / lapor Ombudsman")
        if pilihan == 0:
            return
        if pilihan == 1:
            form_laporan()
        elif pilihan == 2:
            lacak_tiket()
        elif pilihan == 3:
            print(sanggah_tiket(input_teks("Masukkan ID tiket yang disanggah: ")))


# ======================================================================
# MENU PETUGAS INSTANSI
# ======================================================================
def menu_petugas():
    kode = pilih_instansi("Pilih instansi Anda: ")
    if kode is None:
        return
    inst = instansi[kode]
    while True:
        aktif = inst["tiket_aktif"]
        judul(f"MENU PETUGAS - {inst['nama']}".upper())
        print(f"Antrean menunggu : {len(inst['antrean_prioritas'])} tiket")
        print(f"Tiket aktif      : {aktif['id_tiket'] if aktif else '-'}")
        pilihan = pilih_menu("Panggil laporan prioritas", "Catat progres lapangan",
                             "Undo langkah terakhir", "Selesaikan laporan")
        if pilihan == 0:
            return
        if pilihan == 1:
            tiket, pesan = panggil_tiket(kode)
            print(pesan)
            if tiket:
                tampil_detail(tiket)
        elif aktif is None:
            print("Panggil tiket terlebih dahulu.")
        elif pilihan == 2:
            print(catat_progres(kode, input_teks("Catatan progres: ")))
            tampil_riwayat(aktif)
        elif pilihan == 3:
            print(undo_progres(kode))
            tampil_riwayat(aktif)
        elif pilihan == 4:
            print(selesaikan_tiket(kode))


# ======================================================================
# MENU OMBUDSMAN RI
# ======================================================================
def cek_sla():
    global jam_sistem
    jam_sistem += input_angka("Majukan jam sistem (0-1000 jam, 0 = tidak): ", range(1001))
    print(f"Jam sistem sekarang: {jam_sistem}")
    terlambat = pindai_sla()
    if not terlambat:
        print("Tidak ada tiket yang melewati batas SLA.")
        return
    print(f"{len(terlambat)} tiket melewati SLA dan ditarik ke antrean audit:")
    for t in terlambat:
        print(f"  - {t['id_tiket']} | {t['instansi_tujuan']:<6} | "
              f"P{t['tingkat_prioritas']} | terlambat {-sisa_sla(t)} jam")


def audit_tiket():
    if not antrean_audit:
        print("Antrean audit kosong.")
        return
    tiket, langkah = cari_tiket(antrean_audit[0])
    print(f"\nTiket terdepan antrean audit (Binary Search {langkah} langkah):")
    tampil_detail(tiket)
    tampil_riwayat(tiket)
    print()
    aksi = pilih_menu("Jatuhkan sanksi dan kembalikan ke antrean instansi",
                      "Kembalikan ke antrean instansi tanpa sanksi",
                      nol="Batal", pesan="Pilih tindakan: ")
    if aksi == 0:
        return
    poin = proses_audit(aksi == 1)
    inst = instansi[tiket["instansi_tujuan"]]
    if poin:
        print(f"Sanksi dijatuhkan: +{poin} poin untuk {inst['nama']} "
              f"(total {inst['poin']}).")
    else:
        print("Tidak ada sanksi.")
    print(f"Tiket {tiket['id_tiket']} dikembalikan ke antrean {inst['nama']}.")


def menu_ombudsman():
    while True:
        judul("MENU OMBUDSMAN RI")
        print(f"Antrean audit    : {len(antrean_audit)} tiket")
        pilihan = pilih_menu("Simulasi cek keterlambatan SLA",
                             "Audit stack & penalti tiket",
                             "Lihat raport merah instansi",
                             "Lacak tiket (Binary Search)")
        if pilihan == 0:
            return
        if pilihan == 1:
            cek_sla()
        elif pilihan == 2:
            audit_tiket()
        elif pilihan == 3:
            tampil_raport_merah()
        elif pilihan == 4:
            lacak_tiket()


# ======================================================================
# MENU UTAMA
# ======================================================================
def main():
    inisialisasi_data()
    while True:
        judul("SI-LAPOR : SISTEM PENGADUAN PELAYANAN PUBLIK")
        pilihan = pilih_menu("Warga", "Petugas Instansi Pemerintah", "Ombudsman RI",
                             "Ringkasan seluruh tiket aktif",
                             "Bandingkan Binary Search dan Linear Search",
                             nol="Keluar", pesan="Pilih peran: ")
        if pilihan == 0:
            break
        if pilihan == 1:
            menu_warga()
        elif pilihan == 2:
            menu_petugas()
        elif pilihan == 3:
            menu_ombudsman()
        elif pilihan == 4:
            tampil_ringkasan()
        elif pilihan == 5:
            tampil_perbandingan()
    print("\nTerima kasih telah menggunakan SI-LAPOR.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram dihentikan.")
