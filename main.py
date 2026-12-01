import streamlit as st

beranda = st.Page("pages/beranda.py", title="Beranda", icon="🏠", default=True)
katalog = st.Page("pages/katalog_dan_kompabilitas.py", title="Katalog Game", icon="🗂️")
rekomendasi = st.Page("pages/rekomendai_AI_dan_statistik.py", title="Rekomendasi AI & Statistik", icon="📊")
wishlist = st.Page("pages/wishlist_dan_ekspor.py", title="Wishlist & Ekspor", icon="⭐")
akun = st.Page("pages/akun_dan_riwayat.py", title="Akun & Riwayat", icon="👤")

try:
    # visibility="hidden": tidak tampil di sidebar, tetapi tetap bisa dibuka lewat st.switch_page
    detail = st.Page("pages/detail_game.py", title="Detail Game", icon="🎮", visibility="hidden")
except TypeError:
    # Streamlit versi lama belum mengenal parameter visibility -> halaman tetap tampil di sidebar
    detail = st.Page("pages/detail_game.py", title="Detail Game", icon="🎮")

pg = st.navigation([beranda, katalog, rekomendasi, wishlist, akun, detail])
pg.run()