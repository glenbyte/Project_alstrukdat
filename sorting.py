"""Algoritma sorting manual: Merge Sort dan Quick Sort.

Modul ini murni Python (tanpa Streamlit) supaya algoritmanya mudah dibaca,
dijelaskan, dan diuji. Kedua algoritma dibuat sendiri, bukan memakai sorted()
atau sort_values().

Data yang diurutkan berupa list pasangan (kunci, game):
- kunci : tuple yang dipakai untuk membandingkan
- game  : dict data game dari FreeToGame API

Kunci selalu diakhiri judul dan id, sehingga tidak ada dua kunci yang sama.
Akibatnya Merge Sort dan Quick Sort selalu menghasilkan urutan yang persis sama;
yang berbeda hanya cara kerja dan jumlah langkahnya.
"""

import time


# ---------------------------------------------------------------------------
# Pembanding (semua perbandingan lewat sini supaya bisa dihitung)
# ---------------------------------------------------------------------------
def lebih_dulu(a, b, menaik: bool, hitung: dict) -> bool:
    """True jika kunci a harus berada SEBELUM kunci b. Setiap pemanggilan = 1 perbandingan."""
    hitung["n"] += 1
    return a < b if menaik else a > b


# ---------------------------------------------------------------------------
# MERGE SORT  (divide and conquer: bagi -> urutkan -> gabung)
# ---------------------------------------------------------------------------
def merge_sort(data: list, menaik: bool, hitung: dict) -> list:
    # Basis: list dengan 0 atau 1 elemen sudah terurut
    if len(data) <= 1:
        return list(data)

    # 1. BAGI data menjadi dua bagian di tengah
    tengah = len(data) // 2
    # 2. URUTKAN tiap bagian secara rekursif
    kiri = merge_sort(data[:tengah], menaik, hitung)
    kanan = merge_sort(data[tengah:], menaik, hitung)
    # 3. GABUNG dua bagian yang sudah terurut
    return _gabung(kiri, kanan, menaik, hitung)


def _gabung(kiri: list, kanan: list, menaik: bool, hitung: dict) -> list:
    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        # Ambil dari kanan hanya jika kanan benar-benar harus lebih dulu
        # (jika sama, ambil kiri -> urutan elemen sama tetap terjaga / stabil)
        if lebih_dulu(kanan[j][0], kiri[i][0], menaik, hitung):
            hasil.append(kanan[j])
            j += 1
        else:
            hasil.append(kiri[i])
            i += 1
    # Salah satu sisi habis; sisa sisi lainnya sudah terurut, tinggal ditempel
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


# ---------------------------------------------------------------------------
# QUICK SORT  (divide and conquer: pilih pivot -> partisi -> urutkan)
# ---------------------------------------------------------------------------
def quick_sort(data: list, menaik: bool, hitung: dict) -> list:
    arr = list(data)  # salinan, supaya data asli tidak berubah
    _quick(arr, 0, len(arr) - 1, menaik, hitung)
    return arr


def _quick(arr: list, rendah: int, tinggi: int, menaik: bool, hitung: dict) -> None:
    if rendah < tinggi:
        # 1. PARTISI: pivot ditempatkan di posisi finalnya
        posisi_pivot = _partisi(arr, rendah, tinggi, menaik, hitung)
        # 2. URUTKAN bagian kiri dan kanan pivot secara rekursif
        _quick(arr, rendah, posisi_pivot - 1, menaik, hitung)
        _quick(arr, posisi_pivot + 1, tinggi, menaik, hitung)


def _partisi(arr: list, rendah: int, tinggi: int, menaik: bool, hitung: dict) -> int:
    # Pivot = elemen tengah (dipindah ke ujung). Ini menghindari kasus terburuk
    # O(n^2) pada data yang sudah hampir terurut.
    tengah = (rendah + tinggi) // 2
    arr[tengah], arr[tinggi] = arr[tinggi], arr[tengah]
    pivot = arr[tinggi][0]

    batas = rendah  # elemen di kiri 'batas' sudah dipastikan "lebih dulu dari pivot"
    for j in range(rendah, tinggi):
        if lebih_dulu(arr[j][0], pivot, menaik, hitung):
            arr[batas], arr[j] = arr[j], arr[batas]
            batas += 1

    # Taruh pivot di antara bagian kiri dan kanan
    arr[batas], arr[tinggi] = arr[tinggi], arr[batas]
    return batas


# ---------------------------------------------------------------------------
# Fungsi bantu untuk dipakai halaman katalog
# ---------------------------------------------------------------------------
ALGORITMA = {
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}

INFO_ALGORITMA = {
    "Merge Sort": {
        "rata": "O(n log n)",
        "terburuk": "O(n log n)",
        "stabil": "Ya",
        "memori": "O(n) - butuh list bantu",
    },
    "Quick Sort": {
        "rata": "O(n log n)",
        "terburuk": "O(n²)",
        "stabil": "Tidak",
        "memori": "O(log n) - in-place",
    },
}


def buat_kunci(game: dict, field: str) -> tuple:
    """Kunci pembanding: (nilai field, judul, id). Judul & id menjadi pemutus seri."""
    nilai = game.get(field)
    if field == "rating":
        utama = float(nilai or 0)
    else:
        utama = str(nilai or "").lower()
    return (utama, str(game.get("title", "")).lower(), game.get("id", 0))


def urutkan(games: list[dict], field: str, algoritma: str, menaik: bool = True):
    """Mengurutkan games dengan algoritma pilihan.

    Mengembalikan (daftar_game_terurut, waktu_ms, jumlah_perbandingan).
    """
    pasangan = [(buat_kunci(g, field), g) for g in games]
    hitung = {"n": 0}

    mulai = time.perf_counter()
    terurut = ALGORITMA[algoritma](pasangan, menaik, hitung)
    waktu_ms = (time.perf_counter() - mulai) * 1000

    return [g for _, g in terurut], waktu_ms, hitung["n"]


def bandingkan(games: list[dict], field: str, menaik: bool = True):
    """Menjalankan kedua algoritma pada data yang sama.

    Mengembalikan (baris_tabel, hasil_identik).
    """
    baris, hasil_urut = [], []
    for nama in ALGORITMA:
        terurut, waktu_ms, banding = urutkan(games, field, nama, menaik)
        info = INFO_ALGORITMA[nama]
        hasil_urut.append([g.get("id") for g in terurut])
        baris.append(
            {
                "Algoritma": nama,
                "Waktu (ms)": round(waktu_ms, 3),
                "Jumlah Perbandingan": banding,
                "Kompleksitas Rata-rata": info["rata"],
                "Kompleksitas Terburuk": info["terburuk"],
                "Stabil": info["stabil"],
                "Memori Tambahan": info["memori"],
            }
        )
    return baris, hasil_urut[0] == hasil_urut[1]