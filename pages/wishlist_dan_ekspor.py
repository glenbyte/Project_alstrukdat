import io
import json
from fpdf import FPDF
import pandas as pd
import streamlit as st
from database import ambil_wishlist, hapus_wishlist
from auth import wajib_login
from helper_game import rata_rating 

st.set_page_config(page_title="Wishlist", layout="wide")
user = wajib_login()

st.caption("Game gratis yang kamu simpan.")

def _buka_detail(game_id: int) -> None:
    st.session_state["game_dipilih"] = int(game_id)
    st.switch_page("pages/detail_game.py")

def _teks_rating(game_id: int) -> str:
    rata, jumlah = rata_rating(game_id)
    return "Belum ada rating" if jumlah == 0 else f"⭐ {rata} ({jumlah} rating)"

daftar_wish = ambil_wishlist(user)
ada_data = len(daftar_wish) > 0
KOLOM_PER_BARIS = 4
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
    st.caption(f"{len(daftar_wish)} game di wishlist kamu. Klik judul game untuk melihat detailnya.")
    
for awal in range(0, len(daftar_wish), KOLOM_PER_BARIS):
        kolom = st.columns(KOLOM_PER_BARIS)
        for kol, item in zip(kolom, daftar_wish[awal : awal + KOLOM_PER_BARIS]):
            with kol:
                with st.container(border=True):
                    if item.get("thumbnail"):
                        st.image(item["thumbnail"], width="stretch")
                    if st.button(
                        item.get("judul", "Tanpa Judul"),
                        key=f"buka_wish_{item['id']}",
                        width="stretch",
                        help="Klik untuk melihat detail game",
                    ):
                        _buka_detail(item["id"])
                    st.caption(f"{item.get('genre', '-')} • {item.get('platform', '-')}")
                    st.caption(f"Rilis: {item.get('tanggal_rilis', '-')}")
                    st.caption(_teks_rating(item["id"]))
                    if st.button(
                        "Hapus dari Wishlist",
                        key=f"hapus_wish_{item['id']}",
                        width="stretch",
                    ):
                        hapus_wishlist(user, item["id"])
                        st.rerun()