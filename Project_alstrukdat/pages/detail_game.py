import matplotlib.pyplot as plt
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

if "wishlist_f2p" not in st.session_state:
    st.session_state["wishlist_f2p"] = []


def _ada_di_wishlist(gid: int) -> bool:
    return any(item.get("id") == gid for item in st.session_state["wishlist_f2p"])


def _toggle_wishlist(game_data: dict, rata_val: float) -> None:
    gid = game_data.get("id")
    daftar = st.session_state["wishlist_f2p"]
    for i, item in enumerate(daftar):
        if item.get("id") == gid:
            daftar.pop(i)
            return
    daftar.append(
        {
            "id": gid,
            "judul": game_data.get("title", "-"),
            "genre": game_data.get("genre", "-"),
            "platform": game_data.get("platform", "-"),
            "tanggal_rilis": game_data.get("release_date", "-"),
            "thumbnail": game_data.get("thumbnail", ""),
            "status": "Free-to-Play",
            "rating": rata_val,
        }
    )


def _hapus_rating_pengguna(gid: int, nama_user: str) -> None:
    semua = st.session_state.get("rating_game", {})
    data_game = semua.get(str(gid))
    if isinstance(data_game, dict) and nama_user in data_game:
        del data_game[nama_user]
        if not data_game:
            del semua[str(gid)]


def _ambil_rating_api_atau_lokal(game_data: dict, gid: int) -> tuple[float | None, int, str]:
    """Mengambil rating dari API jika tersedia; jika tidak ada, pakai rating pengguna."""
    for kunci in ("rating", "score", "user_rating"):
        mentah = game_data.get(kunci)
        if mentah is not None and str(mentah).strip() != "":
            try:
                nilai_num = float(mentah)
                if nilai_num > 0:
                    if nilai_num > 10:
                        nilai_num = (nilai_num / 100.0) * 5.0
                    elif nilai_num > 5:
                        nilai_num = (nilai_num / 10.0) * 5.0
                    return round(min(5.0, nilai_num), 1), 1, "API"
            except (TypeError, ValueError):
                pass

    rata_lokal, jumlah_lokal = rata_rating(gid)
    if jumlah_lokal > 0:
        return rata_lokal, jumlah_lokal, "Pengguna"
    return None, 0, "Belum ada"


def buat_chart_rating_donat(rata_bintang: float | None, jumlah_rating: int):
    """Chart donat rating: biru + '?' jika belum ditentukan; merah/kuning/hijau jika ada rating."""
    if rata_bintang is None or jumlah_rating <= 0:
        fig, ax = plt.subplots(figsize=(3.4, 3.4))
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("none")
        ax.pie(
            [100.0],
            startangle=90,
            colors=["#3B82F6"],
            wedgeprops={"width": 0.24, "edgecolor": "none"},
        )
        ax.text(
            0,
            0,
            "?",
            ha="center",
            va="center",
            fontsize=28,
            fontweight="bold",
            color="#3B82F6",
        )
        ax.set(aspect="equal")
        plt.tight_layout(pad=0.2)
        return fig

    persen = max(0.0, min(100.0, round((rata_bintang / 5.0) * 100.0)))
    teks_tengah = f"{int(persen)}%"

    if persen < 40:
        warna_aktif = "#E63946"
        warna_sisa = "#5C1D24"
    elif persen < 70:
        warna_aktif = "#F4B400"
        warna_sisa = "#5C4710"
    else:
        warna_aktif = "#2ECC71"
        warna_sisa = "#1A4D2E"

    fig, ax = plt.subplots(figsize=(3.4, 3.4))
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")

    ax.pie(
        [persen, max(0.0, 100.0 - persen)],
        startangle=90,
        counterclock=False,
        colors=[warna_aktif, warna_sisa],
        wedgeprops={"width": 0.24, "edgecolor": "none"},
    )
    ax.text(
        0,
        0,
        teks_tengah,
        ha="center",
        va="center",
        fontsize=24,
        fontweight="bold",
        color=warna_aktif,
    )
    ax.set(aspect="equal")
    plt.tight_layout(pad=0.2)
    return fig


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

rata_tampil, jumlah_tampil, sumber_rating = _ambil_rating_api_atau_lokal(game, game_id)

col_judul_game, col_wish_game = st.columns([4.5, 1.5], vertical_alignment="center")
with col_judul_game:
    st.title(f"🎮 {game['title']}")
with col_wish_game:
    label_wish = "✓ Di Wishlist (Hapus)" if _ada_di_wishlist(game_id) else "⭐ Tambah ke Wishlist"
    if st.button(label_wish, key=f"detail_wish_{game_id}", use_container_width=True):
        _toggle_wishlist(game, rata_tampil if rata_tampil is not None else 0.0)
        st.rerun()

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

    st.subheader("Rating")
    col_chart, col_form = st.columns([1.2, 2.2], vertical_alignment="center")

    with col_chart:
        fig_donat = buat_chart_rating_donat(rata_tampil, jumlah_tampil)
        st.pyplot(fig_donat, use_container_width=False)
        plt.close(fig_donat)
        if rata_tampil is not None and jumlah_tampil > 0:
            st.caption(f"Rata-rata ⭐ {rata_tampil} / 5 ({jumlah_tampil} rating • {sumber_rating})")
        else:
            st.caption("Belum ada rating")

    with col_form:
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

        rata_usr, jumlah_usr = rata_rating(game_id)
        with tempat_rating.container():
            if jumlah_usr:
                st.metric("Rating Pengguna", f"⭐ {rata_usr} / 5", f"{jumlah_usr} rating", delta_color="off")
            else:
                st.caption("Belum ada rating pengguna untuk game ini. Jadilah yang pertama!")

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