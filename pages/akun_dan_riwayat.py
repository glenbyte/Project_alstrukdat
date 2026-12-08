import pandas as pd
import streamlit as st
from database import ambil_riwayat, cari_akun
from auth import wajib_login

st.set_page_config(page_title="Akun Kamu", layout="wide")

user = wajib_login()

OPSI_GENRE = ["Shooter", "MMORPG", "MOBA", "Strategy", "RPG", "Sports", "Racing", "Fighting"]

if "riwayat_pencarian" not in st.session_state:
    st.session_state["riwayat_pencarian"] = [
        {"Nama Akun": "neo_demo", "Nama Game": "Valorant", "Genre": "Shooter"},
        {"Nama Akun": "glen_demo", "Nama Game": "Genshin Impact", "Genre": "RPG"},
    ]

st.title("Akun Kamu")

data_akun = cari_akun(user) or {}
col_a, col_b, col_c = st.columns(3)
col_a.metric("Username", user)
col_b.metric("Your Name", data_akun.get("nama_asli") or "-")
col_c.metric("Tanggal Lahir", data_akun.get("tanggal_lahir", "-"))

st.divider()
st.subheader("Riwayat Pencarian Game")

riwayat = ambil_riwayat(user)
if not riwayat:
    st.warning("Belum ada riwayat pencarian untuk akun ini.")
else:
    st.dataframe(pd.DataFrame(riwayat), width="stretch", hide_index=True)