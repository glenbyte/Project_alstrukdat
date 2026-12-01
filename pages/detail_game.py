import requests
import streamlit as st

from auth import wajib_login
from helper_game import ambil_detail_game, beri_rating, rata_rating, rating_milik

st.set_page_config(page_title="Detail Game", page_icon="🎮", layout="wide")
user = wajib_login()

HALAMAN_KATALOG = "pages/katalog_dan_kompabilitas.py"

LABEL_SYARAT = {
    "os": "Sistem Operasi",
    "processor": "Prosesor",
    "memory": "Memori (RAM)",
    "graphics": "Kartu Grafis",
    "storage": "Penyimpanan",
}

# ---------------------------------------------------------------------------
# Game yang dipilih dari katalog
# ---------------------------------------------------------------------------
game_id = st.session_state.get("game_dipilih")

if game_id is None:
    st.title("🎮 Detail Game")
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

# ---------------------------------------------------------------------------
# Informasi utama
# ---------------------------------------------------------------------------
st.title(f"🎮 {game['title']}")

kiri, kanan = st.columns([2, 3], gap="large")

with kiri:
    if game.get("thumbnail"):
        st.image(game["thumbnail"], width="stretch")
    if game.get("game_url"):
        st.link_button("🔗 Kunjungi / Mainkan Game", game["game_url"])
    if game.get("freetogame_profile_url"):
        st.link_button("📄 Halaman di FreeToGame", game["freetogame_profile_url"])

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

    # --- Rating dari pengguna ---
    st.subheader("Rating")
    tempat_rating = st.empty()  # diisi setelah form diproses supaya langsung menampilkan nilai terbaru

    rating_lama = rating_milik(game_id, user)
    with st.form(f"form_rating_{game_id}"):
        nilai = st.radio(
            "Beri rating kamu",
            [1, 2, 3, 4, 5],
            index=(rating_lama - 1) if rating_lama else 4,
            format_func=lambda n: "⭐" * n,
            horizontal=True,
        )
        kirim = st.form_submit_button("Simpan Rating")
        if kirim:
            beri_rating(game_id, user, nilai)
            st.success("Rating kamu tersimpan.")

    rata, jumlah = rata_rating(game_id)
    with tempat_rating.container():
        if jumlah:
            st.metric("Rata-rata Rating", f"⭐ {rata} / 5", f"{jumlah} rating", delta_color="off")
        else:
            st.caption("Belum ada rating untuk game ini. Jadilah yang pertama!")

st.divider()

# ---------------------------------------------------------------------------
# Deskripsi, syarat sistem, screenshot
# ---------------------------------------------------------------------------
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
    url = s.get("image") if isinstance(s, dict) else s  # bisa berupa objek {"image": url} atau langsung url
    if isinstance(url, str) and url:
        screenshots.append(url)
if screenshots:
    st.subheader("Screenshot")
    for awal in range(0, min(len(screenshots), 6), 3):
        kolom = st.columns(3)
        for kol, url in zip(kolom, screenshots[awal : awal + 3]):
            kol.image(url, width="stretch")