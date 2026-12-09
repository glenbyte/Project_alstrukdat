import re
import requests
import streamlit as st
from database import (
    MAKS_KOMENTAR,
    ada_di_wishlist,
    ambil_komentar,
    hapus_komentar,
    hapus_rating,
    hapus_wishlist,
    hitung_komentar,
    tambah_komentar,
    tambah_wishlist,
)

from auth import wajib_login
from helper_game import ambil_detail_game, beri_rating, rata_rating, rating_milik

st.set_page_config(page_title="Detail Game", page_icon="", layout="wide")
user = wajib_login()

HALAMAN_KATALOG = "pages/katalog_dan_kompabilitas.py"

LABEL_SYARAT = {
    "os": "Sistem Operasi",
    "processor": "Prosesor",
    "memory": "Memori (RAM)",
    "graphics": "Kartu Grafis",
    "storage": "Penyimpanan",
}

if "wishlist_f2p" not in st.session_state:
    st.session_state["wishlist_f2p"] = []

def _ada_di_wishlist(gid: int) -> bool:
    return ada_di_wishlist(user, gid)

def _toggle_wishlist(game_data: dict, rata_val: float) -> None:
    gid = game_data.get("id")
    if ada_di_wishlist(user, gid):
        hapus_wishlist(user, gid)
    else:
        tambah_wishlist(user, game_data)

def _hapus_rating_pengguna(gid: int, nama_user: str) -> None:
    hapus_rating(nama_user, gid)
    
def _teks_aman(teks: str) -> str:
    teks = re.sub(r"([\\`*_{}\[\]()#+\-.!|<>$~&])", r"\\\1", teks)
    return teks.replace("\n", "  \n")

game_id = st.session_state.get("game_dipilih")

if game_id is None:
    st.title("Detail Game")
    st.info("Belum ada game yang dipilih. Buka katalog, lalu klik judul game yang ingin dilihat.")
    if st.button("⬅ Ke Katalog Game"):
        st.switch_page(HALAMAN_KATALOG)
    st.stop()

if st.button("⬅ Kembali ke Katalog"):
    st.switch_page(HALAMAN_KATALOG)

try:
    game = ambil_detail_game(game_id)
except requests.RequestException as exc:
    st.error(f"Gagal memuat detail game dari FreeToGame API: {exc}")
    st.stop()

if not game or not game.get("title"):
    st.warning("Data game tidak ditemukan.")
    st.stop()

rata, jumlah = rata_rating(game_id)

col_judul_game, col_wish_game = st.columns([4.5, 1.5], vertical_alignment="center")
with col_judul_game:
    st.title(f"{game['title']}")
with col_wish_game:
    label_wish = "Hapus dari Wishlist" if _ada_di_wishlist(game_id) else "Tambah ke Wishlist"
    if st.button(label_wish, key=f"detail_wish_{game_id}", use_container_width=True):
        _toggle_wishlist(game, rata if jumlah > 0 else 0.0)
        st.rerun()

kiri, kanan = st.columns([2, 3], gap="large")

with kiri:
    if game.get("thumbnail"):
        st.image(game["thumbnail"], width="stretch")
    if game.get("game_url"):
        st.link_button("Kunjungi / Mainkan Game", game["game_url"])
    if game.get("freetogame_profile_url"):
        st.link_button("Halaman di FreeToGame", game["freetogame_profile_url"])

with kanan:
    st.subheader("Informasi Game")
    i1, i2 = st.columns(2)
    i1.markdown(f"**Genre**  \n{game.get('genre', '-')}")
    i2.markdown(f"**Platform**  \n{game.get('platform', '-')}")
    i3, i4 = st.columns(2)
    i3.markdown(f"**Tanggal Rilis**  \n{game.get('release_date', '-')}")
    i4.markdown(f"**Status**  \n{game.get('status', '-')}")
    i5, i6 = st.columns(2)
    i5.markdown(f"**Publisher**  \n{game.get('publisher', '-')}")
    i6.markdown(f"**Developer**  \n{game.get('developer', '-')}")

    st.divider()

    st.subheader("Rating")
    tempat_rating = st.empty()

    rating_lama = rating_milik(game_id, user)
    with st.form(f"form_rating_{game_id}"):
        nilai = st.radio(
            "Beri rating kamu",
            [1, 2, 3, 4, 5],
            index=(rating_lama - 1) if rating_lama else 4,
            format_func=lambda n: "⭐" * n,
            horizontal=True,
        )
        btn_simpan, btn_hapus = st.columns([1, 1])
        kirim = btn_simpan.form_submit_button("Simpan Rating", use_container_width=True)
        hapus = btn_hapus.form_submit_button("Hapus Rating", use_container_width=True)

        if kirim:
            beri_rating(game_id, user, nilai)
            st.success("Rating kamu tersimpan.")
            st.rerun()
        elif hapus:
            _hapus_rating_pengguna(game_id, user)
            st.success("Rating kamu dihapus.")
            st.rerun()

    rata, jumlah = rata_rating(game_id)
    with tempat_rating.container():
        if jumlah:
            st.metric("Rata-rata Rating", f"⭐ {rata} / 5", f"{jumlah} rating", delta_color="off")
        else:
            st.caption("Belum ada rating untuk game ini. Jadilah yang pertama!")

st.divider()

st.subheader("Deskripsi")
st.write(game.get("description") or game.get("short_description") or "Tidak ada deskripsi.")

syarat = game.get("minimum_system_requirements")
if isinstance(syarat, dict) and any(syarat.values()):
    st.subheader("Spesifikasi Minimum")
    for kunci, label in LABEL_SYARAT.items():
        if syarat.get(kunci):
            st.markdown(f"- **{label}:** {syarat[kunci]}")

screenshots = []
for s in game.get("screenshots") or []:
    url = s.get("image") if isinstance(s, dict) else s
    if isinstance(url, str) and url:
        screenshots.append(url)
if screenshots:
    st.subheader("Screenshot")
    for awal in range(0, min(len(screenshots), 6), 3):
        kolom = st.columns(3)
        for kol, url in zip(kolom, screenshots[awal : awal + 3]):
            kol.image(url, width="stretch")

st.divider()

jumlah_komentar = hitung_komentar(game_id)
st.subheader(f"Komentar ({jumlah_komentar})")

with st.form(f"form_komentar_{game_id}", clear_on_submit=True):
    isi_komentar = st.text_area(
        "Tulis komentar",
        placeholder="Tulis pendapat atau ulasanmu tentang game ini...",
        max_chars=MAKS_KOMENTAR,
    )
    kirim_komentar = st.form_submit_button("Kirim Komentar")
    if kirim_komentar:
        if not isi_komentar.strip():
            st.warning("Komentar tidak boleh kosong.")
        else:
            tambah_komentar(user, game_id, isi_komentar)
            st.rerun()

daftar_komentar = ambil_komentar(game_id)
if not daftar_komentar:
    st.caption("Belum ada komentar untuk game ini. Jadilah yang pertama!")
else:
    if jumlah_komentar > len(daftar_komentar):
        st.caption(f"Menampilkan {len(daftar_komentar)} komentar terbaru dari {jumlah_komentar}.")
    for k in daftar_komentar:
        with st.container(border=True):
            kepala, aksi = st.columns([5, 1], vertical_alignment="center")
            kepala.markdown(f"**{_teks_aman(k['nama'])}** (@{_teks_aman(k['username'])}) · {k['waktu'][:16]}")
            if k["username"] == user:    # tombol Hapus hanya muncul di komentar milik sendiri
                if aksi.button("Hapus", key=f"hapus_komentar_{k['id']}", width="stretch"):
                    hapus_komentar(k["id"], user)
                    st.rerun()
            st.markdown(_teks_aman(k["isi"]))