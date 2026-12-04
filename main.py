import streamlit as st

beranda = st.Page("pages/beranda.py", title="Beranda", default=True)
katalog = st.Page("pages/katalog_dan_kompabilitas.py", title="Katalog Game")
rekomendasi = st.Page("pages/rekomendai_AI_dan_statistik.py", title="Rekomendasi AI & Statistik")
wishlist = st.Page("pages/wishlist_dan_ekspor.py", title="Wishlist & Ekspor")
akun = st.Page("pages/akun_dan_riwayat.py", title="Akun & Riwayat")

try:
    detail = st.Page("pages/detail_game.py", title="Detail Game", icon="", visibility="hidden")
except TypeError:
    detail = st.Page("pages/detail_game.py", title="Detail Game", icon="")

pg = st.navigation([beranda, katalog, rekomendasi, wishlist, akun, detail])
pg.run()