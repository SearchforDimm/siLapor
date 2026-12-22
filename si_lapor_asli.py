"""
SI-LAPOR
Sistem Manajemen Pengaduan Pelayanan Publik Berbasis Prioritas dan
Pengawasan Maladministrasi Terintegrasi dengan Ombudsman RI

Tugas Akhir Struktur Data - Tahap 2 (Implementasi) - Kelompok 2

Metode struktur data:
  1. Priority Queue (min-heap, modul heapq) : antrean tiket per instansi
  2. Stack (list, push/pop)                 : riwayat tindakan pada tiket
  3. Binary Search                          : pencarian tiket berdasarkan ID
  4. Merge Sort                             : peringkat 'Raport Merah' instansi
"""

import heapq

# ======================================================================
# PARAMETER SISTEM
# ======================================================================
LABEL_PRIORITAS = {1: "Kritis", 2: "Mendesak", 3: "Reguler"}
SLA_JAM = {1: 6, 2: 48, 3: 168}              # batas waktu per prioritas (jam)
PENALTI_SLA = {1: 30, 2: 20, 3: 10}          # poin penalti keterlambatan SLA
PENALTI_TUTUP_SEPIHAK = 15                   # poin penalti penutupan sepihak

STATUS_MENUNGGU = "Menunggu"
STATUS_DITANGANI = "Ditangani"
STATUS_SELESAI = "Selesai"
STATUS_DIAUDIT = "Diaudit Ombudsman"

# ======================================================================
# DATA UTAMA
# ======================================================================
daftar_tiket = []          # list tiket, terurut menurut ID (untuk Binary Search)
antrean_prioritas = {}     # {kode_instansi: min-heap (prioritas, waktu_masuk, id)}
antrean_audit = []         # antrean tiket yang diperiksa Ombudsman (FIFO)
daftar_instansi = []       # list of dictionary instansi
tiket_aktif = {}           # {kode_instansi: id tiket yang sedang ditangani}
jam_sistem = 0             # jam simulasi
nomor_terakhir = 0         # penomor ID tiket


# ======================================================================
# STACK : riwayat_aksi pada setiap tiket
# ======================================================================
def push_riwayat(tiket, jenis, pelaku, catatan):
    """Push: menambahkan catatan di puncak Stack."""
    tiket["riwayat_aksi"].append(
        {"jam": jam_sistem, "jenis": jenis, "pelaku": pelaku, "catatan": catatan}
    )


def pop_riwayat(tiket):
    """Pop: mengambil dan menghapus catatan di puncak Stack."""
    return tiket["riwayat_aksi"].pop()


def peek_riwayat(tiket):
    """Melihat puncak Stack tanpa menghapus."""
    return tiket["riwayat_aksi"][-1] if tiket["riwayat_aksi"] else None


# ======================================================================
# BINARY SEARCH : mencari tiket berdasarkan ID
# ======================================================================
def nomor_dari_id(id_tiket):
    """Mengambil nomor urut dari ID 'LPR-2026-001'. None jika format salah."""
    bagian = id_tiket.strip().upper().split("-")
    if len(bagian) != 3 or bagian[0] != "LPR" or bagian[1] != "2026":
        return None
    if not bagian[2].isdigit():
        return None
    return int(bagian[2])


def cari_tiket(id_tiket):
    """Binary Search pada daftar_tiket. Mengembalikan (indeks, jumlah langkah)."""
    target = nomor_dari_id(id_tiket)
    if target is None:
        return -1, 0
    low, high, langkah = 0, len(daftar_tiket) - 1, 0
    while low <= high:
        mid = (low + high) // 2
        langkah += 1
        nomor_mid = nomor_dari_id(daftar_tiket[mid]["id_tiket"])
        if nomor_mid == target:
            return mid, langkah
        if nomor_mid < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, langkah


# ======================================================================
# MERGE SORT : peringkat Raport Merah
# ======================================================================
def merge_sort(data, kunci):
    """Merge Sort stabil, O(n log n). 'kunci' menghasilkan nilai pembanding."""
    if len(data) <= 1:
        return data[:]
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
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def susun_raport_merah():
    """Poin penalti (menurun), jumlah kasus (menurun), nama instansi (A-Z)."""
    return merge_sort(
        daftar_instansi,
        lambda x: (-x["total_poin_penalti"],
                   -x["jumlah_kasus_maladministrasi"],
                   x["nama_instansi"].lower()),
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
# LOGIKA PROGRAM (tanpa input/output)
# ======================================================================
def get_instansi(kode):
    for inst in daftar_instansi:
        if inst["kode_instansi"] == kode:
            return inst
    return None


def kunci_heap(tiket):
    return (tiket["tingkat_prioritas"], tiket["waktu_masuk"], tiket["id_tiket"])


def buat_tiket(nama, lokasi, kode_instansi, keluhan, prioritas):
    """Priority Queue (enqueue) + Stack (push status awal)."""
    global nomor_terakhir
    nomor_terakhir += 1
    tiket = {
        "id_tiket": f"LPR-2026-{nomor_terakhir:03d}",
        "nama_pelapor": nama,
        "lokasi": lokasi,
        "instansi_tujuan": kode_instansi,
        "deskripsi_keluhan": keluhan,
        "tingkat_prioritas": prioritas,
        "batas_sla": SLA_JAM[prioritas],
        "waktu_masuk": jam_sistem,
        "status_tiket": STATUS_MENUNGGU,
        "riwayat_aksi": [],
        "alasan_audit": "",
        "catatan_audit": [],
        "sla_dinilai": False,
    }
    push_riwayat(tiket, "dibuat", "Warga", "Tiket dibuat")
    daftar_tiket.append(tiket)          # ID berurutan, daftar tetap terurut
    heapq.heappush(antrean_prioritas[kode_instansi], kunci_heap(tiket))
    return tiket


def panggil_tiket(kode):
    """Priority Queue (dequeue): tiket prioritas tertinggi instansi."""
    if tiket_aktif[kode] is not None:
        return False, f"Selesaikan dahulu tiket aktif {tiket_aktif[kode]}.", None
    if not antrean_prioritas[kode]:
        return False, "Antrean kosong.", None
    _, _, id_tiket = heapq.heappop(antrean_prioritas[kode])
    idx, _ = cari_tiket(id_tiket)
    tiket = daftar_tiket[idx]
    tiket["status_tiket"] = STATUS_DITANGANI
    push_riwayat(tiket, "diambil", "Petugas", "Tiket mulai ditangani")
    tiket_aktif[kode] = id_tiket
    return True, "Tiket berhasil dipanggil.", tiket


def tiket_aktif_instansi(kode):
    id_tiket = tiket_aktif[kode]
    if id_tiket is None:
        return None
    return daftar_tiket[cari_tiket(id_tiket)[0]]


def catat_progres(kode, catatan):
    tiket = tiket_aktif_instansi(kode)
    if tiket is None:
        return False, "Panggil tiket terlebih dahulu."
    push_riwayat(tiket, "progres", "Petugas", catatan)
    return True, "Catatan progres ditambahkan (push)."


def undo_progres(kode):
    tiket = tiket_aktif_instansi(kode)
    if tiket is None:
        return False, "Panggil tiket terlebih dahulu."
    puncak = peek_riwayat(tiket)
    if puncak is None or puncak["jenis"] != "progres":
        return False, "Tidak ada catatan progres yang dapat dibatalkan."
    dibatalkan = pop_riwayat(tiket)
    return True, f"Catatan dibatalkan (pop): \"{dibatalkan['catatan']}\""


def selesaikan_tiket(kode):
    tiket = tiket_aktif_instansi(kode)
    if tiket is None:
        return False, "Panggil tiket terlebih dahulu."
    push_riwayat(tiket, "selesai", "Petugas", "Laporan ditandai selesai")
    tiket["status_tiket"] = STATUS_SELESAI
    tiket_aktif[kode] = None
    return True, f"Tiket {tiket['id_tiket']} ditandai selesai."


def sanggah_tiket(id_tiket):
    """Rollback status 'Selesai' (Stack pop) dan kirim ke antrean audit."""
    idx, langkah = cari_tiket(id_tiket)
    if idx == -1:
        return False, "Tiket tidak valid."
    tiket = daftar_tiket[idx]
    puncak = peek_riwayat(tiket)
    if tiket["status_tiket"] != STATUS_SELESAI or puncak["jenis"] != "selesai":
        return False, "Hanya tiket berstatus 'Selesai' yang dapat disanggah."
    pop_riwayat(tiket)
    tiket["status_tiket"] = STATUS_DIAUDIT
    tiket["alasan_audit"] = "Sanggahan warga"
    antrean_audit.append(tiket["id_tiket"])
    return True, (f"Status 'Selesai' dibatalkan. Tiket {tiket['id_tiket']} "
                  f"diteruskan ke antrean audit Ombudsman RI.")


def pindai_sla():
    """Linear Scan: tiket aktif yang melewati SLA ditarik ke antrean audit."""
    terlambat = []
    for tiket in daftar_tiket:
        if tiket["status_tiket"] not in (STATUS_MENUNGGU, STATUS_DITANGANI):
            continue
        if tiket["sla_dinilai"]:
            continue
        if jam_sistem - tiket["waktu_masuk"] > tiket["batas_sla"]:
            kode = tiket["instansi_tujuan"]
            if tiket["status_tiket"] == STATUS_MENUNGGU:
                antrean_prioritas[kode] = [
                    e for e in antrean_prioritas[kode] if e[2] != tiket["id_tiket"]
                ]
                heapq.heapify(antrean_prioritas[kode])
            else:
                tiket_aktif[kode] = None
            tiket["status_tiket"] = STATUS_DIAUDIT
            tiket["alasan_audit"] = "Melewati batas SLA"
            tiket["sla_dinilai"] = True
            antrean_audit.append(tiket["id_tiket"])
            terlambat.append(tiket)
    return terlambat


def proses_audit(jatuhkan_sanksi):
    """Memproses tiket terdepan antrean audit, lalu mengembalikannya ke heap."""
    id_tiket = antrean_audit.pop(0)
    tiket = daftar_tiket[cari_tiket(id_tiket)[0]]
    inst = get_instansi(tiket["instansi_tujuan"])
    poin = 0
    if jatuhkan_sanksi:
        if tiket["alasan_audit"] == "Melewati batas SLA":
            poin = PENALTI_SLA[tiket["tingkat_prioritas"]]
        else:
            poin = PENALTI_TUTUP_SEPIHAK
        inst["total_poin_penalti"] += poin
        inst["jumlah_kasus_maladministrasi"] += 1
    tiket["catatan_audit"].append(
        f"{tiket['alasan_audit']}: {'sanksi +' + str(poin) + ' poin' if poin else 'tanpa sanksi'}"
    )
    tiket["status_tiket"] = STATUS_MENUNGGU
    heapq.heappush(antrean_prioritas[tiket["instansi_tujuan"]], kunci_heap(tiket))
    return tiket, inst, poin


# ======================================================================
# DATA SIMULASI AWAL
# ======================================================================
def inisialisasi_data():
    global daftar_tiket, antrean_prioritas, antrean_audit, daftar_instansi
    global tiket_aktif, jam_sistem, nomor_terakhir
    daftar_tiket, antrean_audit = [], []
    jam_sistem, nomor_terakhir = 0, 0

    # (kode, nama, jumlah kasus awal, poin awal)
    data = [
        ("KEL", "Kelurahan Rawamangun", 1, 10),
        ("KEC", "Kecamatan Pulogadung", 1, 20),
        ("BM", "Dinas Bina Marga", 3, 45),
        ("DISHUB", "Dinas Perhubungan", 2, 20),
        ("DISTAM", "Dinas Pertamanan", 0, 0),
    ]
    daftar_instansi = [
        {"kode_instansi": k, "nama_instansi": n,
         "jumlah_kasus_maladministrasi": c, "total_poin_penalti": p}
        for k, n, c, p in data
    ]
    antrean_prioritas = {i["kode_instansi"]: [] for i in daftar_instansi}
    tiket_aktif = {i["kode_instansi"]: None for i in daftar_instansi}

    buat_tiket("Budi Santoso", "Jl. Raya Bogor km 5", "BM",
               "Jembatan penghubung ambles", 1)
    buat_tiket("Siti Aminah", "Gang Melati RT 03", "BM",
               "Lampu penerangan gang mati", 3)
    buat_tiket("Agus Salim", "Kantor Kelurahan Rawamangun", "KEL",
               "Antrean pengurusan KTP tidak jelas", 3)
    buat_tiket("Rina Marlina", "Perempatan Jl. Pemuda", "DISHUB",
               "Traffic light mati di persimpangan padat", 2)
    buat_tiket("Hendra Wijaya", "Jl. Rawamangun Raya", "BM",
               "Penutup gorong-gorong hilang", 2)
    buat_tiket("Dewi Lestari", "Jl. Pemuda depan SD 05", "DISTAM",
               "Pohon tumbang menutup akses utama", 1)
    buat_tiket("Joko Prasetyo", "Kantor Kecamatan Pulogadung", "KEC",
               "Pelayanan surat pengantar tertunda", 3)

    # Tiket yang sudah ditutup petugas tanpa progres (bahan simulasi sanggahan)
    panggil_tiket("KEL")          # LPR-2026-003 (Agus Salim)
    selesaikan_tiket("KEL")


# ======================================================================
# TAMPILAN & INPUT
# ======================================================================
def garis(karakter="=", panjang=64):
    print(karakter * panjang)


def judul(teks):
    print()
    garis()
    print(teks.center(64))
    garis()
    print(f"Jam sistem: {jam_sistem}".rjust(64))


def input_angka(pesan, pilihan):
    """Memvalidasi input angka agar tidak menyebabkan error."""
    while True:
        masukan = input(pesan).strip()
        if masukan.isdigit() and int(masukan) in pilihan:
            return int(masukan)
        print("  Input tidak valid. Pilih salah satu angka pada menu.")


def input_teks(pesan):
    while True:
        masukan = input(pesan).strip()
        if masukan:
            return masukan
        print("  Input tidak boleh kosong.")


def pilih_instansi(pesan):
    print("\nDaftar instansi:")
    for i, inst in enumerate(daftar_instansi, start=1):
        print(f"  [{i}] {inst['nama_instansi']}")
    print("  [0] Batal")
    nomor = input_angka(pesan, set(range(0, len(daftar_instansi) + 1)))
    if nomor == 0:
        return None
    return daftar_instansi[nomor - 1]["kode_instansi"]


def tampil_riwayat(tiket):
    print("  Riwayat tindakan (Stack, puncak di atas):")
    riwayat = tiket["riwayat_aksi"]
    for urutan, aksi in enumerate(reversed(riwayat)):
        penanda = "<- puncak" if urutan == 0 else ""
        print(f"   {len(riwayat) - urutan}. [jam {aksi['jam']:>3}] "
              f"{aksi['pelaku']}: {aksi['catatan']} {penanda}")


def tampil_detail(tiket, dengan_riwayat=True):
    inst = get_instansi(tiket["instansi_tujuan"])
    sisa = tiket["waktu_masuk"] + tiket["batas_sla"] - jam_sistem
    print(f"  ID Tiket   : {tiket['id_tiket']}")
    print(f"  Pelapor    : {tiket['nama_pelapor']}")
    print(f"  Lokasi     : {tiket['lokasi']}")
    print(f"  Instansi   : {inst['nama_instansi']}")
    print(f"  Keluhan    : {tiket['deskripsi_keluhan']}")
    print(f"  Prioritas  : {tiket['tingkat_prioritas']} "
          f"({LABEL_PRIORITAS[tiket['tingkat_prioritas']]})")
    print(f"  Status     : {tiket['status_tiket']}")
    ket_sisa = f"sisa {sisa} jam" if sisa >= 0 else f"lewat {-sisa} jam"
    print(f"  Batas SLA  : {tiket['batas_sla']} jam "
          f"(masuk jam {tiket['waktu_masuk']}, {ket_sisa})")
    if tiket["alasan_audit"] and tiket["status_tiket"] == STATUS_DIAUDIT:
        print(f"  Alasan audit: {tiket['alasan_audit']}")
    if dengan_riwayat:
        tampil_riwayat(tiket)


def tampil_tabel_prioritas():
    print("  Level prioritas:")
    for p in (1, 2, 3):
        print(f"   [{p}] {LABEL_PRIORITAS[p]:<9} batas SLA {SLA_JAM[p]} jam")


# ======================================================================
# MENU WARGA
# ======================================================================
def menu_warga():
    while True:
        judul("MENU WARGA")
        print("[1] Buat laporan baru")
        print("[2] Lacak status & riwayat tiket")
        print("[3] Sanggah / lapor Ombudsman")
        print("[0] Kembali ke menu utama")
        pilihan = input_angka("Pilih menu: ", {0, 1, 2, 3})

        if pilihan == 0:
            return
        if pilihan == 1:
            nama = input_teks("Nama pelapor      : ")
            lokasi = input_teks("Lokasi            : ")
            kode = pilih_instansi("Pilih instansi tujuan: ")
            if kode is None:
                continue
            keluhan = input_teks("Deskripsi keluhan  : ")
            tampil_tabel_prioritas()
            prioritas = input_angka("Urgensi (1-3)     : ", {1, 2, 3})
            tiket = buat_tiket(nama, lokasi, kode, keluhan, prioritas)
            print(f"\nTiket berhasil dibuat. ID Tiket: {tiket['id_tiket']}")
            print(f"Batas penyelesaian (SLA): {tiket['batas_sla']} jam")
        elif pilihan == 2:
            id_tiket = input_teks("Masukkan ID tiket (contoh LPR-2026-001): ")
            idx, langkah = cari_tiket(id_tiket)
            if idx == -1:
                print("Tiket tidak ditemukan.")
                continue
            tiket = daftar_tiket[idx]
            print(f"\nTiket ditemukan dengan Binary Search ({langkah} langkah, "
                  f"dari {len(daftar_tiket)} tiket).")
            tampil_detail(tiket)
            if tiket["status_tiket"] == STATUS_MENUNGGU:
                antrean = sorted(antrean_prioritas[tiket["instansi_tujuan"]])
                posisi = antrean.index(kunci_heap(tiket)) + 1
                print(f"  Posisi antrean: {posisi} dari {len(antrean)} "
                      f"tiket menunggu di instansi ini")
        elif pilihan == 3:
            id_tiket = input_teks("Masukkan ID tiket yang disanggah: ")
            ok, pesan = sanggah_tiket(id_tiket)
            print(pesan)


# ======================================================================
# MENU PETUGAS INSTANSI
# ======================================================================
def menu_petugas():
    kode = pilih_instansi("Pilih instansi Anda: ")
    if kode is None:
        return
    nama_inst = get_instansi(kode)["nama_instansi"]
    while True:
        judul(f"MENU PETUGAS - {nama_inst}".upper())
        aktif = tiket_aktif[kode]
        print(f"Antrean menunggu : {len(antrean_prioritas[kode])} tiket")
        print(f"Tiket aktif      : {aktif if aktif else '-'}")
        print("[1] Panggil laporan prioritas")
        print("[2] Catat progres lapangan")
        print("[3] Undo langkah terakhir")
        print("[4] Selesaikan laporan")
        print("[0] Kembali ke menu utama")
        pilihan = input_angka("Pilih menu: ", {0, 1, 2, 3, 4})

        if pilihan == 0:
            return
        if pilihan == 1:
            ok, pesan, tiket = panggil_tiket(kode)
            print(pesan)
            if ok:
                tampil_detail(tiket, dengan_riwayat=False)
        elif pilihan == 2:
            if tiket_aktif[kode] is None:
                print("Panggil tiket terlebih dahulu.")
                continue
            catatan = input_teks("Catatan progres: ")
            print(catat_progres(kode, catatan)[1])
            tampil_riwayat(tiket_aktif_instansi(kode))
        elif pilihan == 3:
            ok, pesan = undo_progres(kode)
            print(pesan)
            if tiket_aktif[kode] is not None:
                tampil_riwayat(tiket_aktif_instansi(kode))
        elif pilihan == 4:
            print(selesaikan_tiket(kode)[1])


# ======================================================================
# MENU OMBUDSMAN RI
# ======================================================================
def menu_ombudsman():
    global jam_sistem
    while True:
        judul("MENU OMBUDSMAN RI")
        print(f"Antrean audit    : {len(antrean_audit)} tiket")
        print("[1] Simulasi cek keterlambatan SLA")
        print("[2] Audit stack & penalti tiket")
        print("[3] Lihat raport merah instansi")
        print("[4] Lacak tiket (Binary Search)")
        print("[0] Kembali ke menu utama")
        pilihan = input_angka("Pilih menu: ", {0, 1, 2, 3, 4})

        if pilihan == 0:
            return
        if pilihan == 1:
            jam_maju = int(input_angka("Majukan jam sistem (0-1000 jam, 0 = tidak): ",
                                       set(range(0, 1001))))
            jam_sistem += jam_maju
            print(f"Jam sistem sekarang: {jam_sistem}")
            terlambat = pindai_sla()
            if not terlambat:
                print("Tidak ada tiket yang melewati batas SLA.")
            else:
                print(f"{len(terlambat)} tiket melewati SLA dan ditarik "
                      f"ke antrean audit:")
                for t in terlambat:
                    lewat = jam_sistem - t["waktu_masuk"] - t["batas_sla"]
                    print(f"  - {t['id_tiket']} | {t['instansi_tujuan']:<6} | "
                          f"P{t['tingkat_prioritas']} | terlambat {lewat} jam")
        elif pilihan == 2:
            if not antrean_audit:
                print("Antrean audit kosong.")
                continue
            id_tiket = antrean_audit[0]
            idx, langkah = cari_tiket(id_tiket)
            tiket = daftar_tiket[idx]
            print(f"\nTiket terdepan antrean audit (Binary Search {langkah} langkah):")
            tampil_detail(tiket)
            print("\n[1] Jatuhkan sanksi dan kembalikan ke antrean instansi")
            print("[2] Kembalikan ke antrean instansi tanpa sanksi")
            print("[0] Batal")
            aksi = input_angka("Pilih tindakan: ", {0, 1, 2})
            if aksi == 0:
                continue
            tiket, inst, poin = proses_audit(aksi == 1)
            if poin:
                print(f"Sanksi dijatuhkan: +{poin} poin untuk {inst['nama_instansi']} "
                      f"(total {inst['total_poin_penalti']}).")
            else:
                print("Tidak ada sanksi.")
            print(f"Tiket {tiket['id_tiket']} dikembalikan ke antrean "
                  f"{inst['nama_instansi']}.")
        elif pilihan == 3:
            tampil_raport_merah()
        elif pilihan == 4:
            id_tiket = input_teks("Masukkan ID tiket: ")
            idx, langkah = cari_tiket(id_tiket)
            if idx == -1:
                print("Tiket tidak ditemukan.")
            else:
                print(f"Tiket ditemukan ({langkah} langkah).")
                tampil_detail(daftar_tiket[idx])


def tampil_raport_merah():
    peringkat = susun_raport_merah()
    print("\nRAPORT MERAH INSTANSI (Merge Sort, poin penalti tertinggi)")
    print(f"{'No':<4}{'Instansi':<24}{'Poin':>6}{'Kasus':>7}  Status")
    garis("-")
    for no, inst in enumerate(peringkat, start=1):
        print(f"{no:<4}{inst['nama_instansi']:<24}{inst['total_poin_penalti']:>6}"
              f"{inst['jumlah_kasus_maladministrasi']:>7}  "
              f"{status_evaluasi(inst['total_poin_penalti'])}")


# ======================================================================
# RINGKASAN & MENU UTAMA
# ======================================================================
def tampil_ringkasan():
    judul("RINGKASAN SELURUH TIKET AKTIF")
    aktif = [t for t in daftar_tiket if t["status_tiket"] != STATUS_SELESAI]
    if not aktif:
        print("Tidak ada tiket aktif.")
        return
    print(f"{'ID Tiket':<14}{'Instansi':<9}{'P':<3}{'Status':<19}{'Sisa SLA':>9}")
    garis("-")
    for t in aktif:
        sisa = t["waktu_masuk"] + t["batas_sla"] - jam_sistem
        print(f"{t['id_tiket']:<14}{t['instansi_tujuan']:<9}"
              f"{t['tingkat_prioritas']:<3}{t['status_tiket']:<19}{sisa:>7} j")
    print(f"\nTotal tiket aktif: {len(aktif)} dari {len(daftar_tiket)} tiket")


def main():
    inisialisasi_data()
    pilihan = -1
    while pilihan != 0:
        judul("SI-LAPOR : SISTEM PENGADUAN PELAYANAN PUBLIK")
        print("[1] Warga")
        print("[2] Petugas Instansi Pemerintah")
        print("[3] Ombudsman RI")
        print("[4] Ringkasan seluruh tiket aktif")
        print("[0] Keluar")
        pilihan = input_angka("Pilih peran: ", {0, 1, 2, 3, 4})
        if pilihan == 1:
            menu_warga()
        elif pilihan == 2:
            menu_petugas()
        elif pilihan == 3:
            menu_ombudsman()
        elif pilihan == 4:
            tampil_ringkasan()
    print("\nTerima kasih telah menggunakan SI-LAPOR.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram dihentikan.")
