import io
import json
from fpdf import FPDF
import pandas as pd
import streamlit as st

<<<<<<< Updated upstream
st.divider()
st.subheader("Wishlist & Ekspor")
=======
from auth import wajib_login

st.set_page_config(page_title="Wishlist & Ekspor", page_icon="⭐", layout="wide")
user = wajib_login()

if "wishlist_f2p" not in st.session_state:
    st.session_state["wishlist_f2p"] = []
>>>>>>> Stashed changes

st.title("⭐ Wishlist Game Gratis")
st.caption("Game gratis yang kamu simpan dari halaman detail game")

daftar_wish = st.session_state["wishlist_f2p"]
ada_data = len(daftar_wish) > 0

df_ekspor = pd.DataFrame(
    [
        {
            "Judul": item.get("judul", "-"),
            "Genre": item.get("genre", "-"),
            "Platform": item.get("platform", "-"),
            "Tanggal Rilis": item.get("tanggal_rilis", "-"),
            "Status": "Free-to-Play",
        }
        for item in daftar_wish
    ]
)

buf_xlsx = io.BytesIO()
with pd.ExcelWriter(buf_xlsx, engine="openpyxl") as w:
    df_ekspor.to_excel(w, index=False)

pdf = FPDF()
pdf.add_page()
pdf.set_font("Helvetica", "B", 13)
pdf.cell(0, 10, "Daftar Wishlist Game Gratis", ln=True)
pdf.set_font("Helvetica", size=10)
for idx, item in enumerate(daftar_wish, start=1):
    baris = (
        f"{idx}. {item.get('judul', '-')} | {item.get('genre', '-')} | "
        f"{item.get('platform', '-')} | {item.get('tanggal_rilis', '-')} | Free-to-Play"
    )
    pdf.cell(0, 8, baris.encode("latin-1", errors="replace").decode("latin-1"), ln=True)

c1, c2, c3 = st.columns(3)
c1.download_button(
    "Export Excel",
    buf_xlsx.getvalue(),
    "wishlist_freetogame.xlsx",
    disabled=not ada_data,
    use_container_width=True,
)
c2.download_button(
    "Export PDF",
    bytes(pdf.output()),
    "wishlist_freetogame.pdf",
    disabled=not ada_data,
    use_container_width=True,
)
c3.download_button(
    "Export JSON",
    json.dumps(df_ekspor.to_dict(orient="records"), indent=2, ensure_ascii=False),
    "wishlist_freetogame.json",
    disabled=not ada_data,
    use_container_width=True,
)

st.divider()

if not daftar_wish:
    st.info("Wishlist masih kosong. Buka game di Katalog atau Beranda lalu klik **Tambah ke Wishlist**.")
else:
    for idx, item in enumerate(daftar_wish):
        ikon_url = item.get("thumbnail")
        col_ikon, col_teks, col_aksi = st.columns([0.8, 5, 1.2], vertical_alignment="center")
        with col_ikon:
            if ikon_url:
                st.image(ikon_url, width=56)
            else:
                st.write("•")
        with col_teks:
            st.write(
                f"{idx + 1}. {item.get('judul', '-')} — {item.get('genre', '-')} — "
                f"{item.get('platform', '-')} — Rilis: {item.get('tanggal_rilis', '-')} (Free-to-Play)"
            )
        with col_aksi:
            if st.button("Hapus", key=f"hapus_wish_{idx}_{item.get('id')}", use_container_width=True):
                st.session_state["wishlist_f2p"].pop(idx)
                st.rerun()