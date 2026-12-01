import pandas as pd
import streamlit as st

from auth import wajib_login

st.set_page_config(page_title="Akun & Riwayat Pencarian", page_icon="👤", layout="wide")

# Halaman ini hanya bisa dibuka setelah login (login/register ada di auth.py)
user = wajib_login()

OPSI_GENRE = ["Shooter", "MMORPG", "MOBA", "Strategy", "RPG", "Sports", "Racing", "Fighting"]

# Data riwayat pencarian sementara (hanya nama akun, nama game, dan genre)
if "riwayat_pencarian" not in st.session_state:
    st.session_state["riwayat_pencarian"] = [
        {"Nama Akun": "neo_demo", "Nama Game": "Valorant", "Genre": "Shooter"},
        {"Nama Akun": "glen_demo", "Nama Game": "Genshin Impact", "Genre": "RPG"},
    ]

st.title("👤 Akun & Riwayat Pencarian")

# --- Info akun ---
data_akun = st.session_state["akun_pengguna"].get(user, {})
col_a, col_b = st.columns(2)
col_a.metric("Nama Akun", user)
col_b.metric("Tanggal Lahir", data_akun.get("tanggal_lahir", "-"))

st.divider()

# --- Riwayat pencarian milik akun yang sedang login ---
st.subheader("Riwayat Pencarian Game")

df_riwayat = pd.DataFrame(st.session_state["riwayat_pencarian"])
df_tampil = df_riwayat[df_riwayat["Nama Akun"] == user]

if df_tampil.empty:
    st.warning("Belum ada riwayat pencarian untuk akun ini.")
else:
    st.dataframe(
        df_tampil[["Nama Akun", "Nama Game", "Genre"]],
        use_container_width=True,
        hide_index=True,
    )

st.divider()
st.markdown("**Simulasi Tambah Riwayat Pencarian (Preview)**")
with st.form("form_tambah_riwayat"):
    col1, col2 = st.columns(2)
    nama_game_cari = col1.text_input("Nama Game yang Dicari", placeholder="Contoh: Overwatch 2")
    genre_cari = col2.selectbox("Genre Game", OPSI_GENRE)
    tambah_riwayat = st.form_submit_button("Simpan ke Riwayat")

    if tambah_riwayat:
        if not nama_game_cari.strip():
            st.warning("Masukkan nama game terlebih dahulu.")
        else:
            st.session_state["riwayat_pencarian"].append(
                {
                    "Nama Akun": user,
                    "Nama Game": nama_game_cari.strip(),
                    "Genre": genre_cari,
                }
            )
            st.rerun()