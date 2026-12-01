import math

import pandas as pd
import requests
import streamlit as st

from auth import wajib_login
from helper_game import ambil_semua_game, catat_riwayat, rata_rating
from sorting import ALGORITMA, bandingkan, urutkan

st.set_page_config(page_title="Katalog Game & Filter", page_icon="🗂️", layout="wide")
user = wajib_login()

PER_HALAMAN = 12
KOLOM_PER_BARIS = 4
OPSI_SORT_BY = {
    "Judul": "title",
    "Tanggal Rilis": "release_date",
    "Genre": "genre",
    "Rating": "rating",
}


# ---------------------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------------------
def _simpan(key_widget: str, key_simpan: str) -> None:
    """Menyimpan pilihan filter ke session_state supaya tidak hilang saat pindah halaman."""
    st.session_state[key_simpan] = st.session_state[key_widget]


def _index(opsi: list, nilai) -> int:
    return opsi.index(nilai) if nilai in opsi else 0


def _buka_detail(game_id: int) -> None:
    st.session_state["game_dipilih"] = int(game_id)
    st.switch_page("pages/detail_game.py")


def _ganti_halaman(selisih: int) -> None:
    st.session_state["f_halaman"] = st.session_state.get("f_halaman", 1) + selisih


def _teks_rating(game: dict) -> str:
    if game["jumlah_rating"] == 0:
        return "Belum ada rating"
    return f"⭐ {game['rating']} ({game['jumlah_rating']} rating)"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
st.title("🗂️ Katalog Game & Filter")
st.caption("Data dari FreeToGame API • Klik judul game (mode Kartu) atau pilih baris (mode Tabel) untuk melihat detail")

try:
    data_api = ambil_semua_game()
except requests.RequestException as exc:
    st.error(f"Gagal memuat data dari FreeToGame API: {exc}")
    st.stop()

if not data_api:
    st.warning("Data katalog kosong.")
    st.stop()

games = []
for g in data_api:
    nilai, jumlah = rata_rating(g["id"])
    games.append({**g, "rating": nilai, "jumlah_rating": jumlah})

# ---------------------------------------------------------------------------
# Sidebar: filter & pengurutan
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filter & Urutkan")

    keyword = st.text_input(
        "Cari judul atau genre",
        value=st.session_state.get("f_keyword", ""),
        placeholder="Contoh: combat, shooter, war...",
        key="w_keyword",
        on_change=_simpan,
        args=("w_keyword", "f_keyword"),
    )

    genre_list = ["Semua"] + sorted({g["genre"] for g in games if g.get("genre")})
    genre = st.selectbox(
        "Genre",
        genre_list,
        index=_index(genre_list, st.session_state.get("f_genre", "Semua")),
        key="w_genre",
        on_change=_simpan,
        args=("w_genre", "f_genre"),
    )

    platform_list = ["Semua"] + sorted({g["platform"] for g in games if g.get("platform")})
    platform = st.selectbox(
        "Platform",
        platform_list,
        index=_index(platform_list, st.session_state.get("f_platform", "Semua")),
        key="w_platform",
        on_change=_simpan,
        args=("w_platform", "f_platform"),
    )

    tahun_game = [
        int(g["release_date"][:4]) for g in games if str(g.get("release_date", ""))[:4].isdigit()
    ]
    rentang_tahun = None
    if tahun_game and min(tahun_game) < max(tahun_game):
        min_th, max_th = min(tahun_game), max(tahun_game)
        awal_a, awal_b = st.session_state.get("f_tahun", (min_th, max_th))
        awal = (max(min_th, min(awal_a, max_th)), max(min_th, min(awal_b, max_th)))
        rentang_tahun = st.slider(
            "Rentang Tahun Rilis",
            min_th,
            max_th,
            awal,
            key="w_tahun",
            on_change=_simpan,
            args=("w_tahun", "f_tahun"),
        )

    rating_min = st.slider(
        "Rating Minimum (dari pengguna)",
        0.0,
        5.0,
        float(st.session_state.get("f_rating", 0.0)),
        0.5,
        key="w_rating",
        on_change=_simpan,
        args=("w_rating", "f_rating"),
        help="FreeToGame API tidak punya data rating, jadi rating berasal dari pengguna aplikasi ini.",
    )

    st.divider()
    st.subheader("Pengurutan")

    opsi_algo = list(ALGORITMA)
    algoritma = st.selectbox(
        "Metode Sorting",
        opsi_algo,
        index=_index(opsi_algo, st.session_state.get("f_algo", "Merge Sort")),
        key="w_algo",
        on_change=_simpan,
        args=("w_algo", "f_algo"),
    )

    opsi_sort_by = list(OPSI_SORT_BY)
    sort_label = st.selectbox(
        "Urutkan Berdasarkan",
        opsi_sort_by,
        index=_index(opsi_sort_by, st.session_state.get("f_sort_by", "Judul")),
        key="w_sort_by",
        on_change=_simpan,
        args=("w_sort_by", "f_sort_by"),
    )

    opsi_urutan = ["Ascending", "Descending"]
    urutan = st.radio(
        "Urutan",
        opsi_urutan,
        index=_index(opsi_urutan, st.session_state.get("f_urutan", "Ascending")),
        horizontal=True,
        key="w_urutan",
        on_change=_simpan,
        args=("w_urutan", "f_urutan"),
    )

    st.divider()
    opsi_tampilan = ["Kartu", "Tabel"]
    tampilan = st.radio(
        "Tampilan Katalog",
        opsi_tampilan,
        index=_index(opsi_tampilan, st.session_state.get("f_tampilan", "Kartu")),
        horizontal=True,
        key="w_tampilan",
        on_change=_simpan,
        args=("w_tampilan", "f_tampilan"),
    )

kata_kunci = keyword.strip()
field_urut = OPSI_SORT_BY[sort_label]
menaik = urutan == "Ascending"

# ---------------------------------------------------------------------------
# Catat riwayat pencarian (hanya jika kata kunci baru, supaya tidak tercatat berulang)
# ---------------------------------------------------------------------------
if kata_kunci:
    if kata_kunci != st.session_state.get("riwayat_terakhir"):
        catat_riwayat(user, kata_kunci, genre)
        st.session_state["riwayat_terakhir"] = kata_kunci
else:
    st.session_state["riwayat_terakhir"] = None

# ---------------------------------------------------------------------------
# Filter
# ---------------------------------------------------------------------------
def lolos_filter(g: dict) -> bool:
    if kata_kunci:
        k = kata_kunci.lower()
        if k not in str(g.get("title", "")).lower() and k not in str(g.get("genre", "")).lower():
            return False
    if genre != "Semua" and g.get("genre") != genre:
        return False
    if platform != "Semua" and g.get("platform") != platform:
        return False
    if rentang_tahun is not None:
        tahun_str = str(g.get("release_date", ""))[:4]
        if tahun_str.isdigit() and not (rentang_tahun[0] <= int(tahun_str) <= rentang_tahun[1]):
            return False
    if rating_min > 0 and g["rating"] < rating_min:
        return False
    return True


hasil_filter = [g for g in games if lolos_filter(g)]

# ---------------------------------------------------------------------------
# Sorting manual (Merge Sort / Quick Sort) -> lihat sorting.py
# ---------------------------------------------------------------------------
hasil, waktu_ms, jumlah_banding = urutkan(hasil_filter, field_urut, algoritma, menaik)

st.info(f"Menampilkan **{len(hasil)}** dari **{len(games)}** game")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Metode Sorting", algoritma)
m2.metric("Urut Berdasarkan", f"{sort_label} ({'A→Z' if menaik else 'Z→A'})")
m3.metric("Waktu Eksekusi", f"{waktu_ms:.3f} ms")
m4.metric("Jumlah Perbandingan", f"{jumlah_banding:,}")

with st.expander("📚 Penjelasan & perbandingan Merge Sort vs Quick Sort"):
    baris, identik = bandingkan(hasil_filter, field_urut, menaik)
    st.markdown(f"**Perbandingan pada data yang sedang ditampilkan ({len(hasil_filter)} game)**")
    st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")
    if identik:
        st.caption("✅ Kedua algoritma menghasilkan urutan yang persis sama. Yang berbeda hanya cara kerja dan jumlah langkahnya.")
    st.caption("Waktu eksekusi bisa sedikit berbeda setiap kali dijalankan.")

    kiri, kanan = st.columns(2)
    with kiri:
        st.markdown(
            """
**Merge Sort**
1. **Bagi** data menjadi dua bagian sama besar, terus-menerus sampai tersisa 1 elemen.
2. **Gabung** (merge) dua bagian yang sudah terurut dengan membandingkan elemen terdepan masing-masing.
3. Selalu memerlukan sekitar *n log n* perbandingan, jadi waktunya **stabil** untuk semua jenis data.
4. Kekurangannya butuh memori tambahan untuk menampung hasil penggabungan.
"""
        )
    with kanan:
        st.markdown(
            """
**Quick Sort**
1. **Pilih pivot** (di sini elemen tengah).
2. **Partisi**: elemen yang harus tampil lebih dulu dari pivot dipindah ke kiri, sisanya ke kanan. Pivot kini berada di posisi akhirnya.
3. Ulangi (rekursif) pada bagian kiri dan kanan pivot.
4. Rata-rata cepat dan hemat memori (*in-place*), tetapi bisa turun menjadi *n²* bila pivot selalu buruk.
"""
        )

st.divider()

# ---------------------------------------------------------------------------
# Tampilan hasil
# ---------------------------------------------------------------------------
if not hasil:
    st.warning("Tidak ada game yang cocok dengan filter saat ini.")
    st.stop()

# Kembali ke halaman 1 jika filter/pengurutan berubah
tanda = (kata_kunci, genre, platform, rentang_tahun, rating_min, algoritma, sort_label, urutan, tampilan)
if st.session_state.get("f_tanda") != tanda:
    st.session_state["f_tanda"] = tanda
    st.session_state["f_halaman"] = 1

if tampilan == "Tabel":
    st.caption("Klik kotak di sisi kiri sebuah baris untuk membuka halaman detail game tersebut.")
    df_tabel = pd.DataFrame(
        [
            {
                "ID": g["id"],
                "Judul": g.get("title", "-"),
                "Genre": g.get("genre", "-"),
                "Platform": g.get("platform", "-"),
                "Tanggal Rilis": g.get("release_date", "-"),
                "Rating": _teks_rating(g) if g["jumlah_rating"] else "-",
                "Publisher": g.get("publisher", "-"),
                "Developer": g.get("developer", "-"),
            }
            for g in hasil
        ]
    )
    event = st.dataframe(
        df_tabel,
        hide_index=True,
        width="stretch",
        on_select="rerun",
        selection_mode="single-row",
        key="tabel_katalog",
    )
    if event.selection.rows:
        _buka_detail(hasil[event.selection.rows[0]]["id"])

else:
    total_halaman = max(1, math.ceil(len(hasil) / PER_HALAMAN))
    halaman = min(max(1, st.session_state.get("f_halaman", 1)), total_halaman)
    st.session_state["f_halaman"] = halaman

    potongan = hasil[(halaman - 1) * PER_HALAMAN : halaman * PER_HALAMAN]

    for awal in range(0, len(potongan), KOLOM_PER_BARIS):
        kolom = st.columns(KOLOM_PER_BARIS)
        for kol, g in zip(kolom, potongan[awal : awal + KOLOM_PER_BARIS]):
            with kol:
                with st.container(border=True):
                    if g.get("thumbnail"):
                        st.image(g["thumbnail"], width="stretch")
                    if st.button(
                        g.get("title", "Tanpa Judul"),
                        key=f"buka_{g['id']}",
                        width="stretch",
                        help="Klik untuk melihat detail game",
                    ):
                        _buka_detail(g["id"])
                    st.caption(f"{g.get('genre', '-')} • {g.get('platform', '-')}")
                    st.caption(f"Rilis: {g.get('release_date', '-')}")
                    st.caption(_teks_rating(g))

    nav_kiri, nav_tengah, nav_kanan = st.columns([1, 2, 1])
    nav_kiri.button(
        "◀ Sebelumnya",
        disabled=halaman <= 1,
        on_click=_ganti_halaman,
        args=(-1,),
        width="stretch",
    )
    nav_tengah.markdown(
        f"<div style='text-align:center'>Halaman <b>{halaman}</b> dari <b>{total_halaman}</b></div>",
        unsafe_allow_html=True,
    )
    nav_kanan.button(
        "Berikutnya ▶",
        disabled=halaman >= total_halaman,
        on_click=_ganti_halaman,
        args=(1,),
        width="stretch",
    )